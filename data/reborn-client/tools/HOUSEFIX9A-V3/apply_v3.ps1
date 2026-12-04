param([string]$Client)
$ErrorActionPreference = 'Stop'
$default = 'C:\000ref\WarcraftXL试装_client'
if (-not $Client) { $Client = Read-Host ('客户端根目录 [回车=' + $default + ']'); if (-not $Client) { $Client = $default } }
$pack = Join-Path $Client 'Data\Patch-Housing.MPQ'
if (-not (Test-Path -LiteralPath $pack -PathType Container)) { Write-Host ('找不到目录: ' + $pack) -ForegroundColor Red; exit 1 }
$run = @(Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($Client, [StringComparison]::OrdinalIgnoreCase) -and $_.Name -like 'Wow*' })
if ($run.Count -gt 0) { Write-Host '这个客户端还在运行，请先退出游戏。' -ForegroundColor Red; exit 1 }
$backup = Join-Path $Client '_housing_shadow_backup'
$origdir = Join-Path $backup '_v3_original'
function Read-List([string]$n) { @(Get-Content -LiteralPath (Join-Path $PSScriptRoot $n) -Encoding UTF8 | Where-Object { $_.Trim() }) }
function Get-Sha([string]$p) { if (Test-Path -LiteralPath $p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash } else { '' } }
function New-Parent([string]$p) { New-Item -ItemType Directory -Force -Path (Split-Path $p -Parent) | Out-Null }
$shadow = Read-List 'list_shadow.tsv'
$copies = Read-List 'list_copy.tsv'
$tables = Read-List 'list_tables.tsv'
# 1. 全部先检查，任何一项不符就不改任何文件
$problem = @()
foreach ($line in $tables) {
  $rel, $old, $new, $file = $line.Split("`t")
  $now = Get-Sha (Join-Path $Client $rel)
  if ($now -ne $old -and $now -ne $new) { $problem += ('表文件和打包时不一样: ' + $rel) }
  if ((Get-Sha (Join-Path $PSScriptRoot ('files\' + $file))) -ne $new) { $problem += ('包内文件损坏: ' + $file) }
}
$plan = @()
foreach ($line in $copies) {
  $dst, $src, $sum = $line.Split("`t")
  $to = Join-Path $pack $dst
  if ((Get-Sha $to) -eq $sum) { continue }
  if (Test-Path -LiteralPath $to) { $problem += ('单独路径上已有不同内容的文件: ' + $dst); continue }
  $from = ''
  foreach ($c in @((Join-Path $backup $src), (Join-Path $pack $src))) { if ((Get-Sha $c) -eq $sum) { $from = $src; break } }
  if (-not $from) { $problem += ('找不到高版本原文件: ' + $src); continue }
  $plan += ,@($to, $src, $sum)
}
if ($problem.Count -gt 0) {
  $problem | Select-Object -First 15 | ForEach-Object { Write-Host $_ -ForegroundColor Red }
  Write-Host ('共 {0} 个问题，没有改任何文件。' -f $problem.Count) -ForegroundColor Red; exit 1
}
# 2. 盖住原版的文件移到备份（装过 V2 的话这里是 0 个）
$moved = 0
foreach ($line in $shadow) {
  $rel, $sum = $line.Split("`t")
  $src = Join-Path $pack $rel; $dst = Join-Path $backup $rel
  if ((Get-Sha $src) -ne $sum) { continue }
  if (Test-Path -LiteralPath $dst) { if ((Get-Sha $dst) -eq $sum) { Remove-Item -LiteralPath $src; $moved++ }; continue }
  New-Parent $dst; Move-Item -LiteralPath $src -Destination $dst; $moved++
}
# 3. 高版本文件复制到单独路径
$made = 0
foreach ($c in $plan) {
  $to, $src, $sum = $c
  $from = Join-Path $backup $src
  if ((Get-Sha $from) -ne $sum) { $from = Join-Path $pack $src }
  New-Parent $to; Copy-Item -LiteralPath $from -Destination $to; $made++
}
# 4. 换路径表（原件留底）
$swapped = 0
foreach ($line in $tables) {
  $rel, $old, $new, $file = $line.Split("`t")
  $target = Join-Path $Client $rel
  if ((Get-Sha $target) -eq $new) { continue }
  $keep = Join-Path $origdir $rel
  if ((Get-Sha $keep) -ne $old) { New-Parent $keep; Copy-Item -LiteralPath $target -Destination $keep -Force }
  Copy-Item -LiteralPath (Join-Path $PSScriptRoot ('files\' + $file)) -Destination $target -Force; $swapped++
}
$bad = 0
foreach ($line in $copies) { $dst, $src, $sum = $line.Split("`t"); if ((Get-Sha (Join-Path $pack $dst)) -ne $sum) { $bad++ } }
foreach ($line in $shadow) { $rel, $sum = $line.Split("`t"); if (Test-Path -LiteralPath (Join-Path $pack $rel)) { $bad++ } }
Write-Host ('移出盖住原版的文件 {0} 个，复制到单独路径 {1} 个，替换路径表 {2} 个。' -f $moved, $made, $swapped) -ForegroundColor Green
if ($bad -eq 0) { Write-Host '核对通过。接着按 README 把 01 目录的表导入 Patch-XA。' -ForegroundColor Green } else { Write-Host ('核对发现 {0} 处不对，请把这个窗口截图。' -f $bad) -ForegroundColor Red; exit 1 }
