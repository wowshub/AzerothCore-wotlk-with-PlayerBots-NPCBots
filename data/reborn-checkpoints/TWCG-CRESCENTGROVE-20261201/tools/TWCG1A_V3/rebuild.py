# -*- coding: utf-8 -*-
"""Rebuild the server's Kalimdor collision tree from the SERVER'S OWN placements, first unchanged (must reproduce
what the server has), then with only the entrance changes found between the 'base' and 'graft' extractions."""
import os, sys, struct, glob, shutil, subprocess, collections

SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\Data\vmaps'
W = r'D:\_vm\tw3'
J = os.path.join


def spawn_at(d, o):
    """(raw bytes of one ModelSpawn, id, (name, placement), next offset)"""
    start = o
    flags, adt, uid = struct.unpack_from('<IHI', d, o); o += 10
    place = struct.unpack_from('<7f', d, o); o += 28
    if flags & 4:
        o += 24
    n = struct.unpack_from('<I', d, o)[0]; o += 4
    name = d[o:o + n]; o += n
    key = (name.rstrip(b'\0').lower(), tuple(round(v, 1) for v in place))
    return d[start:o], uid, key, o


def server_tiles():
    out = []
    for p in sorted(glob.glob(J(SRV, '001_*.vmtile'))):
        if os.path.basename(p) == '001_26_11.vmtile':          # left over from 2023, not part of this tree
            continue
        x, y = (int(v) for v in os.path.basename(p)[4:9].split('_'))
        d = open(p, 'rb').read()
        assert d[:8] == b'VMAP_4.7'
        n, o = struct.unpack_from('<I', d, 8)[0], 12
        for _ in range(n):
            raw, uid, key, o = spawn_at(d, o)
            o += 4
            out.append((x, y, raw, uid, key))
        assert o == len(d), p
    return out


def dir_bin(mode):
    d = open(J(W, mode, 'run', 'Buildings', 'dir_bin'), 'rb').read()
    o, out = 0, []
    while o < len(d):
        mid, x, y = struct.unpack_from('<III', d, o); o += 12
        raw, uid, key, o = spawn_at(d, o)
        if mid == 1:
            out.append((x, y, raw, uid, key))
    return out


STUB = b'Jar03.m2'


def assemble(tag, entries, raw_from):
    """The tree depends only on bounds and ids. Give the assembler a stand-in record per placement (no model flag, one
    known model name) so it keeps the stored bounds, then write the real records back into the tiles it made."""
    root = J(W, tag)
    shutil.rmtree(root, ignore_errors=True)
    shutil.copytree(J(W, raw_from, 'run', 'Buildings'), J(root, 'Buildings'))
    real = {}
    with open(J(root, 'Buildings', 'dir_bin'), 'wb') as f:
        for x, y, raw, uid, key in entries:
            flags = struct.unpack_from('<I', raw)[0]
            assert flags & 4 and not flags & 2, ('no stored bounds', key, flags)
            assert real.setdefault(uid, raw) == raw, ('one id, two records', uid)
            stub = struct.pack('<I', 4) + raw[4:62] + struct.pack('<I', len(STUB)) + STUB
            f.write(struct.pack('<III', 1, x, y) + stub)
    os.makedirs(J(root, 'vmaps'))
    shutil.copy2(J(W, raw_from, 'run', 'vmap4_assembler_fix.exe'), root)
    with open(J(root, 'assemble.log'), 'wb') as log:
        rc = subprocess.run([J(root, 'vmap4_assembler_fix.exe'), 'Buildings', 'vmaps'], cwd=root, stdout=log,
                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=3600).returncode
    text = open(J(root, 'assemble.log'), 'rb').read()
    assert rc == 0 and b'cmpfail' not in text and b'error converting' not in text, (rc, text[-600:])
    for p in glob.glob(J(root, 'vmaps', '001_*.vmtile')):
        d = open(p, 'rb').read()
        n, o = struct.unpack_from('<I', d, 8)[0], 12
        out = bytearray(d[:12])
        for _ in range(n):
            _, uid, _, o = spawn_at(d, o)
            out += real[uid] + d[o:o + 4]
            o += 4
        open(p, 'wb').write(bytes(out))
    return J(root, 'vmaps')


def compare(out, label):
    made = {f for f in os.listdir(out) if f.startswith('001')}
    have = {f for f in os.listdir(SRV) if f.startswith('001')}
    diff = [f for f in sorted(made & have) if open(J(out, f), 'rb').read() != open(J(SRV, f), 'rb').read()]
    print(label, 'files', len(made), 'server', len(have), 'missing', sorted(have - made)[:4], 'extra', sorted(made - have)[:4], 'changed', len(diff))
    return diff, made - have, have - made


srv = server_tiles()
ids = collections.defaultdict(set)
for x, y, raw, uid, key in srv:
    ids[uid].add(raw)
assert all(len(v) == 1 for v in ids.values()), 'one id, several placements'
print('server placements', len(srv), 'unique', len(ids))
step = sys.argv[1]
if step == 'roundtrip':
    out = assemble('rt', srv, 'base')
    diff, extra, missing = compare(out, 'round trip')
    a, b = open(J(out, '001.vmtree'), 'rb').read(), open(J(SRV, '001.vmtree'), 'rb').read()
    print('tree', len(a), len(b), 'identical' if a == b else 'differs')
    print('changed tiles', diff[:8])
    sys.exit(0)

base, graft = dir_bin('base'), dir_bin('graft')
built = {}
for p in glob.glob(J(W, 'graft', 'run', 'vmaps', '001_*.vmtile')):
    d = open(p, 'rb').read(); n, o = struct.unpack_from('<I', d, 8)[0], 12
    for _ in range(n):
        raw, uid, key, o = spawn_at(d, o); o += 4
        built[key] = raw
bk = {(x, y, k) for x, y, _, _, k in base}
gk = {(x, y, k) for x, y, _, _, k in graft}
added = [e for e in graft if (e[0], e[1], e[4]) not in bk]
removed_keys = {k for x, y, k in bk - gk}
moved = {k for x, y, k in bk - gk if any(g[2] == k for g in gk)}
assert not moved, moved
# the server leaves out models that have no collision for it (torches): follow that
server_names = {k[0] for *_, k in srv}
skipped = collections.Counter(e[4][0] for e in added if e[4][0] == b'generaltorch01.m2')
added = [e for e in added if e[4][0] != b'generaltorch01.m2']
print('add', len(added), collections.Counter(e[4][0].decode() for e in added))
print('torches left out like the server does', dict(skipped))
gone_ids = {uid for x, y, raw, uid, key in srv if key in removed_keys}
print('remove', len(removed_keys), sorted(k[0].decode() for k in removed_keys), '-> server ids', len(gone_ids))
assert len(gone_ids) == len(removed_keys), 'a removed object was not found on the server'
kept = [e for e in srv if e[3] not in gone_ids]
next_id, new_ids = max(ids) + 1, {}
for x, y, raw, uid, key in added:
    if key not in new_ids:
        new_ids[key] = next_id
        next_id += 1
    b = bytearray(built[key])
    struct.pack_into('<I', b, 6, new_ids[key])
    kept.append((x, y, bytes(b), new_ids[key], key))
print('new unique placements', len(new_ids), 'tiles touched', sorted({(e[0], e[1]) for e in added}))
out = assemble('final', kept, 'graft')
diff, extra, missing = compare(out, 'final')
print('changed', diff[:10], len(diff))
