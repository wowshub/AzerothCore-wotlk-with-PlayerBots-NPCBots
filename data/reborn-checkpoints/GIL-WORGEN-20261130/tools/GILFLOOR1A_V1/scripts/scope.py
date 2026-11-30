# -*- coding: utf-8 -*-
"""Read only: which building groups were wrongly emptied (name says antiportal, flags say otherwise) and which were missed."""
import io, sys, struct, glob, os, hashlib, time, collections, re

sys.stdout.reconfigure(encoding='utf-8')
J = os.path.join


def chunks(x):
    k = 0
    while k + 8 <= len(x):
        n = struct.unpack_from('<I', x, k + 4)[0]
        yield x[k:k + 4][::-1], x[k + 8:k + 8 + n]
        k += 8 + n


ANTI = 0x4000000
src = r'D:\_zsdc\gil\m\wmo'
wrong, right, missed = [], [], []
for root in glob.glob(J(src, '*.wmo')):
    if re.search(r'_\d{3}\.wmo$', root):
        continue
    ch = dict(chunks(open(root, 'rb').read()))
    if b'MOHD' not in ch:
        continue
    names, info = ch.get(b'MOGN', b''), ch.get(b'MOGI', b'')
    for g in range(len(info) // 32):
        o = struct.unpack_from('<i', info, g * 32 + 28)[0]
        named = o >= 0 and names[o:names.find(b'\0', o)] == b'antiportal'
        gp = '%s_%03d.wmo' % (root[:-4], g)
        if not os.path.exists(gp):
            continue
        mogp = dict(chunks(open(gp, 'rb').read()))[b'MOGP']
        flags = struct.unpack_from('<I', mogp, 8)[0]
        own = struct.unpack_from('<I', mogp, 0)[0]
        own_name = names[own:names.find(b'\0', own)] if own < len(names) else b''
        real = bool(flags & ANTI) or own_name == b'antiportal'
        sub = dict(chunks(mogp[68:]))
        tris = len(sub.get(b'MOVI', b'')) // 6
        key = (os.path.basename(root), g, hex(flags), tris, own_name.decode('latin1'))
        if named and not real:
            wrong.append(key)
        elif named and real:
            right.append(key)
        elif real:
            missed.append(key)
print('emptied wrongly (real geometry):', len(wrong), 'triangles', sum(w[3] for w in wrong))
for w in sorted(wrong, key=lambda w: -w[3]):
    print('  ', w)
print('emptied correctly:', len(right), '| real antiportals that were NOT emptied:', len(missed), 'triangles', sum(m[3] for m in missed))
for m in sorted(missed, key=lambda m: -m[3])[:12]:
    print('  ', m)
# which packages shipped server vmaps / mmaps for this map after the first one
U = r'D:\000rebornWOW\000RebornWOWHighForkPRO\000Ascendupdate'
S = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data'
for p in sorted(glob.glob(J(U, '*', u'claudefix_*', '**', 'Data', 'vmaps'), recursive=True) + glob.glob(J(U, '*', u'claudefix_*', '**', 'Data', 'mmaps'), recursive=True)):
    f = [x for x in os.listdir(p) if x.startswith('12654') or x.endswith('.vmo')]
    if any(x.startswith('12654') for x in f):
        same = sum(1 for x in f if os.path.exists(J(S, os.path.basename(p), x)) and open(J(S, os.path.basename(p), x), 'rb').read() == open(J(p, x), 'rb').read())
        print(os.path.basename(p), p.split('000Ascendupdate' + os.sep)[-1][:90], 'files', len(f), 'same as server', same)
for d in ('vmaps', 'mmaps'):
    live = glob.glob(J(S, d, '12654*'))
    print('server', d, 'files for 12654', len(live), 'newest', time.strftime('%m-%d %H:%M', time.localtime(max(os.path.getmtime(x) for x in live))))
