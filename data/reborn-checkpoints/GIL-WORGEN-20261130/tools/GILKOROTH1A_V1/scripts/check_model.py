# -*- coding: utf-8 -*-
"""KOROTH1A: let the client's reader open the retail ettin through the aliases we are going to ship, list its
textures and animations, and keep the decoded cache for the slim folder."""
import io, os, sys, struct, subprocess, shutil, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
W = r'D:\_zsdc\gil\koroth'
PROBE = r'D:\_zsdc\fx\build\Release\RetailAssetProbe.exe'
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
MODEL, SKINS = 329844, {329842: 'Ettin_Yellow_01', 329843: 'Ettin_Yellow_02'}
ALIAS = [(MODEL, B.join(['Creature', 'Ettin', 'Ettin.m2']))] + [(f, B.join(['Creature', 'Ettin', n + '.blp'])) for f, n in SKINS.items()]
shutil.rmtree(J(W, 'stage'), ignore_errors=True)
os.makedirs(J(W, 'stage'))
open(J(W, 'stage', 'aliases.csv'), 'wb').write(''.join('%d;%s\r\n' % a for a in ALIAS).encode())
base = 'mode=local\npath=D:/wow12/World of Warcraft69587\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\naliases=aliases.csv\n' % BUILD
open(J(W, 'stage', 'probe.ini'), 'w', newline='\n').write(base)


def run(names, ini='probe.ini', dump=None):
    lst = J(W, 'stage', 'list.lst')
    open(lst, 'w', newline='\n').write(''.join(n + '\n' for n in names))
    env = dict(os.environ)
    if dump:
        os.makedirs(dump, exist_ok=True)
        env['PROBE_DUMP'] = dump
    r = subprocess.run([PROBE, J(W, 'stage', ini), '--batch', lst], capture_output=True, cwd=J(W, 'stage'), env=env, timeout=900)
    return r.stdout.decode('utf-8', 'replace').split('\n')


# raw model for its file references
run(['retail/%d.bin' % MODEL])
cache = J(W, 'stage', 'CdnCache', 'wow-' + BUILD, '2', 'strict')
raw = open(J(cache, 'id-%d.bin' % MODEL), 'rb').read()[16:]
ch = {}
o = 0
while o + 8 <= len(raw):
    n = struct.unpack_from('<I', raw, o + 4)[0]
    ch[raw[o:o + 4]] = raw[o + 8:o + 8 + n]
    o += 8 + n
md = ch[b'MD21']
u = lambda k: struct.unpack_from('<%dI' % (len(ch.get(k, b'')) // 4), ch.get(b'' + k, b''))
print('chunks', [k.decode() for k in ch])
nseq, oseq = struct.unpack_from('<II', md, 0x1C)
anims = sorted({struct.unpack_from('<H', md, oseq + i * 64)[0] for i in range(nseq)})
print('animations', len(anims), 'stand/death/walk/run/attack present:', [a for a in (0, 1, 4, 5, 16, 17, 18) if a in anims], 'all', anims)
ntex, otex = struct.unpack_from('<II', md, 0x50)
txid = u(b'TXID')
types = [struct.unpack_from('<I', md, otex + i * 16)[0] for i in range(ntex)]
print('texture slots (type, file):', list(zip(types, txid)), '| skins', u(b'SFID'))
views = struct.unpack_from('<I', md, 0x44)[0]
names = [ALIAS[0][1].replace(B, '/')] + ['Creature/Ettin/Ettin%02d.skin' % i for i in range(min(views, 4))]
names += [a[1].replace(B, '/') for a in ALIAS[1:]] + ['retail/%d.blp' % f for t, f in zip(types, txid) if f]
aid = []
if b'AFID' in ch:
    for i in range(len(ch[b'AFID']) // 8):
        a, s, f = struct.unpack_from('<HHI', ch[b'AFID'], i * 8)
        if f:
            names.append('Creature/Ettin/Ettin%04d-%02d.anim' % (a, s))
            aid.append(f)
out = run(names, dump=J(W, 'stage', 'out'))
ok = [l for l in out if l.startswith('ok ')]
bad = [l.strip() for l in out if l.startswith('fail ')]
print('reader:', len(names), 'names, ok', len(ok), 'fail', len(bad), bad)
assert not bad and len(ok) == len(names)
# decoded cache of every file the model needs (slim client), proven without the retail install
need = [MODEL] + list(SKINS) + [f for f in u(b'SFID') if f] + [f for f in txid if f] + aid + [f for f in u(b'SKID') if f]
run(['retail/%d.bin' % f for f in need])
have = [f for f in need if os.path.exists(J(cache, 'id-%d.bin' % f))]
print('needed files', len(set(need)), 'cached', len(set(have)), 'missing', sorted(set(need) - set(have)))
open(J(W, 'stage', 'offline.ini'), 'w', newline='\n').write(base.replace('D:/wow12/World of Warcraft69587', 'D:/_zsdc/no-such-install'))
out = run(names, ini='offline.ini')
print('without the retail install: ok', sum(l.startswith('ok ') for l in out), 'of', len(names))
# standing height of the model, from the vertices of the converted model
m = open(J(W, 'stage', 'out', 'Creature_Ettin_Ettin.m2'), 'rb').read()
nv, ov = struct.unpack_from('<II', m, 0x3C)
z = [struct.unpack_from('<f', m, ov + i * 48 + 8)[0] for i in range(nv)]
print('vertices', nv, 'height at scale 1: %.2f' % (max(z) - min(z)))
