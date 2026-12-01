# -*- coding: utf-8 -*-
"""Read only: is every file of MAPSCALE1A V1 in place?"""
import io, os, sys, glob, filecmp, subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
WS = r'D:\000rebornWOW\000RebornWOWHighForkPRO'
P = glob.glob(J(WS, '000Ascendupdate', '000Ascendupdate20261127', 'claudefix_*MAPSCALE1A_V1_*'))[0]
pairs = ((u'client', J(P, u'01_覆盖到客户端根目录'), u'C:\\000ref\\WarcraftXL试装_client'),
         (u'server', J(P, u'02_覆盖到服务端根目录'), J(WS, 'beascendserver', 'wowshub_playerbot_npcbot_newrace20261122Ascend')))
for label, src, dst in pairs:
    total, missing, diff = 0, [], []
    for root, _, files in os.walk(src):
        for f in files:
            rel = os.path.relpath(J(root, f), src)
            total += 1
            t = J(dst, rel)
            if not os.path.exists(t):
                missing.append(rel)
            elif not filecmp.cmp(J(root, f), t, shallow=False):
                diff.append(rel)
    print(label, 'files', total, '| missing', len(missing), '| different', len(diff), (missing + diff)[:3])
print([l for l in subprocess.run('tasklist', capture_output=True).stdout.decode('gbk', 'replace').splitlines() if any(w in l.lower() for w in ('wow', 'worldserver', 'mpqeditor'))])
