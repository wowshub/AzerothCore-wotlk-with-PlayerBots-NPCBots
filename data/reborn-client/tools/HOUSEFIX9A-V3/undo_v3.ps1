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
# 回到装 V3 之前、原版文件生效的状态（等同 V2）
$problem = @()
foreach ($line in $tables) {
  $rel, $old, $new, $file = $line.Split("`t")
  $now = Get-Sha (Join-Path $Client $rel)
  if ($now -eq $old) { continue }
  if ($now -ne $new) { $problem += ('表文件又被别处改过: ' + $rel) }
  if ((Get-Sha (Join-Path $origdir $rel)) -ne $old) { $problem += ('留底缺失: ' + $rel) }
}
if ($problem.Count -gt 0) { $problem | ForEach-Object { Write-Host $_ -ForegroundColor Red }; Write-Host '没有改任何文件。' -ForegroundColor Red; exit 1 }
$back = 0
foreach ($line in $tables) {
  $rel, $old, $new, $file = $line.Split("`t")
  $target = Join-Path $Client $rel
  if ((Get-Sha $target) -eq $old) { continue }
  Copy-Item -LiteralPath (Join-Path $origdir $rel) -Destination $target -Force; $back++
}
$gone = 0
foreach ($line in $copies) {
  $dst, $src, $sum = $line.Split("`t")
  $to = Join-Path $pack $dst
  if ((Get-Sha $to) -eq $sum) { Remove-Item -LiteralPath $to; $gone++ }
}
Write-Host ('还原路径表 {0} 个，删除单独路径上的复制件 {1} 个。原版文件仍然生效。' -f $back, $gone) -ForegroundColor Green
Write-Host '再把 03 目录里的原表导入 Patch-XA。'
