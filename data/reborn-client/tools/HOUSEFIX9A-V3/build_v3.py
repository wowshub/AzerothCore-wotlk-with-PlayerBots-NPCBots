# -*- coding: utf-8 -*-
"""HOUSEFIX9A V3: give the retail housing files private paths and repoint the path tables."""
import hashlib, os, shutil, struct, subprocess, sys
exec(open(r'D:\_zsdc\housefix\plan.py', encoding='utf-8').read())
R = u'D:/000rebornWOW/000RebornWOWHighForkPRO'
DAY = R + u'/000Ascendupdate/000Ascendupdate20261204'
PKG = DAY + u'/claudefix_20261204_阶段HOUSEFIX9A_V3_高版本房屋模型改放单独路径_原版与房屋互不覆盖_Claude'
assert not os.path.exists(PKG), 'package already exists'
sha = lambda b: hashlib.sha256(b).hexdigest().upper()
fsha = lambda p: sha(open(p, 'rb').read())
V2 = DAY + u'/claudefix_20261204_阶段HOUSEFIX9A_V2_房屋素材盖掉的原版模型全部还原_移出296个文件_Claude'
v2list = [l.split('\t') for l in open(V2 + '/list.tsv', encoding='utf-8-sig').read().split('\n') if l.strip()]
v2list = [(a.strip(), b.strip()) for a, b in v2list]
assert len(v2list) == 296


def priv(p):
    p = low(p)
    return B.join(['world', 'rbhd', p[6:] if p.startswith('world' + B) else p])


# ---- what to copy: destination -> source file (pack or backup)
copy = {}


def want(dst, srckey):
    q = files[srckey]
    root = BK if q.startswith(BK) else HP
    rel = os.path.relpath(q, root).replace('/', B)
    old = copy.get(dst)
    assert old is None or fsha(files[low(old[0])]) == fsha(q), (dst, old, rel)
    copy[dst] = (rel, fsha(q))


newm, newt = {}, {}
shadowset = set(shadow)
for i, v in mf.items():
    p = low(v)
    if p in shadowset and p.endswith('.m2'):
        newm[i] = priv(p); want(priv(p), p)
for i, (p, best, m) in skinsrc.items():
    newm[i] = priv(p); want(priv(p), best)
for i, v in tf.items():
    p = low(v)
    if p in shadowset:
        newt[i] = priv(p); want(priv(p), p)
for i, (p, best) in extra.items():
    newt[i] = priv(p); want(priv(p), best)
covered = {low(mf[i]) for i in newm} | {low(tf[i]) for i in newt}
assert shadowset <= covered, shadowset - covered
for d in copy:
    assert not stockhas(d) and d not in files, ('private path already used', d)
print('repoint model table', len(newm), 'texture table', len(newt), 'files to copy', len(copy))


def patch_db2(name, new):
    t = bytearray(open(HP + 'DBFilesClient/' + name, 'rb').read())
    rc = struct.unpack_from('<I', t, 4)[0]; sts = struct.unpack_from('<I', t, 16)[0]; tfc = struct.unpack_from('<I', t, 48)[0]
    rec = 84 + tfc * 4; st = rec + rc * 8
    blob = bytearray(); off = {}
    done = 0
    for k in range(rc):
        i = struct.unpack_from('<I', t, rec + k * 8)[0]
        if i in new:
            s = new[i]
            if s not in off:
                off[s] = sts + len(blob); blob += s.encode('utf-8') + bytes(1)
            struct.pack_into('<I', t, rec + k * 8 + 4, off[s]); done += 1
    assert done == len(new)
    struct.pack_into('<I', t, 16, sts + len(blob))
    return bytes(t[:st + sts]) + bytes(blob) + bytes(t[st + sts:])


def read_table(data):
    rc = struct.unpack_from('<I', data, 4)[0]; tfc = struct.unpack_from('<I', data, 48)[0]
    rec = 84 + tfc * 4; st = rec + rc * 8; out = {}
    for k in range(rc):
        i, o = struct.unpack_from('<II', data, rec + k * 8); out[i] = data[st + o:data.index(bytes(1), st + o)].decode('utf-8')
    return out


def put(rel, data):
    q = os.path.join(PKG, rel); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'wb').write(data)


tables = []  # (target relative to client root, original sha, new sha, package file)
for name, new, orig in (('ModelFilePath.db2', newm, mf), ('TextureFilePath.db2', newt, tf)):
    data = patch_db2(name, new)
    after = read_table(data)
    assert len(after) == len(orig) and all(after[i] == new.get(i, orig[i]) for i in orig)
    put(u'files/' + name, data)
    tables.append((B.join(['Data', 'Patch-Housing.MPQ', 'DBFilesClient', name]), fsha(HP + 'DBFilesClient/' + name), sha(data), name))
    print(name, 'verified', len(after))

# ---- server_catalog.tsv: the panel matches server pieces by model path
catp = C + 'Extensions/wxl-housing/server_catalog.tsv'
cat = open(catp, 'rb').read()
lines = cat.split(b'\n'); changed = []
shadowm = {s.replace(B, '/') for s in shadow if s.endswith('.m2')}
for n, l in enumerate(lines):
    f = l.rstrip(b'\r').split(b'\t')
    if len(f) == 2 and f[0].isdigit() and f[1].decode().lower() in shadowm:
        path = f[1].decode().lower()
        lines[n] = f[0] + b'\t' + priv(path).replace(B, '/').encode() + (b'\r' if l.endswith(b'\r') else b'')
        changed.append((int(f[0]), path))
cat2 = b'\n'.join(lines)
put(u'files/server_catalog.tsv', cat2)
tables.append((B.join(['Extensions', 'wxl-housing', 'server_catalog.tsv']), sha(cat), sha(cat2), 'server_catalog.tsv'))
print('server catalog rows changed', len(changed))


# ---- GameObjectDisplayInfo: the 16 server pieces load by path
def patch_godi(data):
    magic, rc, nf, rs, sz = struct.unpack_from('<4s4I', data)
    assert magic == b'WDBC'
    body = bytearray(data[20:20 + rc * rs]); strs = data[20 + rc * rs:]; add = bytearray(); ids = []
    for k in range(rc):
        i, o = struct.unpack_from('<II', body, k * rs)
        s = strs[o:strs.index(bytes(1), o)].decode('utf-8')
        if 920000 <= i < 930000 and low(s) in shadowset:
            struct.pack_into('<I', body, k * rs + 4, sz + len(add)); add += priv(s).encode() + bytes(1); ids.append(i)
    return struct.pack('<4s4I', magic, rc, nf, rs, sz + len(add)) + bytes(body) + strs + bytes(add), ids


a, cur = get(ours, B.join(['DBFilesClient', 'GameObjectDisplayInfo.dbc']))
assert a == 'Patch-XA.mpq' and sha(cur).startswith('FE81198BD7E338ED'), (a, sha(cur))
godi = []
for label, data, rel in (
        ('client', cur, u'01_导入Patch-XA_1个表/DBFilesClient/GameObjectDisplayInfo.dbc'),
        ('server', open(J(DBC, 'GameObjectDisplayInfo.dbc'), 'rb').read(), u'02_覆盖到服务端根目录_下次重启即可/Data/dbc/GameObjectDisplayInfo.dbc'),
):
    new, ids = patch_godi(data)
    assert len(ids) == len(changed) == 16, (label, len(ids), len(changed))
    put(rel, new); put(u'03_撤销用原表/' + rel, data)
    godi.append((label, sha(data), sha(new)))
    print(label, 'GODI', sha(data)[:16], '->', sha(new)[:16], ids[:3])

# ---- scripts
HEAD = u'''param([string]$Client)
$ErrorActionPreference = 'Stop'
$default = 'C:\\000ref\\WarcraftXL试装_client'
if (-not $Client) { $Client = Read-Host ('客户端根目录 [回车=' + $default + ']'); if (-not $Client) { $Client = $default } }
$pack = Join-Path $Client 'Data\\Patch-Housing.MPQ'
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
'''
APPLY = HEAD + u'''# 1. 全部先检查，任何一项不符就不改任何文件
$problem = @()
foreach ($line in $tables) {
  $rel, $old, $new, $file = $line.Split("`t")
  $now = Get-Sha (Join-Path $Client $rel)
  if ($now -ne $old -and $now -ne $new) { $problem += ('表文件和打包时不一样: ' + $rel) }
  if ((Get-Sha (Join-Path $PSScriptRoot ('files\\' + $file))) -ne $new) { $problem += ('包内文件损坏: ' + $file) }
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
  Copy-Item -LiteralPath (Join-Path $PSScriptRoot ('files\\' + $file)) -Destination $target -Force; $swapped++
}
$bad = 0
foreach ($line in $copies) { $dst, $src, $sum = $line.Split("`t"); if ((Get-Sha (Join-Path $pack $dst)) -ne $sum) { $bad++ } }
foreach ($line in $shadow) { $rel, $sum = $line.Split("`t"); if (Test-Path -LiteralPath (Join-Path $pack $rel)) { $bad++ } }
Write-Host ('移出盖住原版的文件 {0} 个，复制到单独路径 {1} 个，替换路径表 {2} 个。' -f $moved, $made, $swapped) -ForegroundColor Green
if ($bad -eq 0) { Write-Host '核对通过。接着按 README 把 01 目录的表导入 Patch-XA。' -ForegroundColor Green } else { Write-Host ('核对发现 {0} 处不对，请把这个窗口截图。' -f $bad) -ForegroundColor Red; exit 1 }
'''
UNDO = HEAD + u'''# 回到装 V3 之前、原版文件生效的状态（等同 V2）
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
'''
BAT = '@echo off\r\npowershell -NoProfile -ExecutionPolicy Bypass -File "%~dpn0.ps1" %*\r\npause\r\n'


def text(name, t):
    put(name, t.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8-sig'))


text('list_shadow.tsv', ''.join('%s\t%s\n' % x for x in v2list))
text('list_copy.tsv', ''.join('%s\t%s\t%s\n' % (d, s, h) for d, (s, h) in sorted(copy.items())))
text('list_tables.tsv', ''.join('%s\t%s\t%s\t%s\n' % x for x in tables))
text('apply_v3.ps1', APPLY)
text('undo_v3.ps1', UNDO)
for n in ('apply_v3.bat', 'undo_v3.bat'):
    put(n, BAT.encode('ascii'))
pickle.dump(dict(P=PKG, copy=copy, tables=tables, newm=newm, newt=newt, changed=changed, godi=godi, v2list=v2list), open(r'D:\_zsdc\housefix\v3.pkl', 'wb'))
print('package written', len(copy))
