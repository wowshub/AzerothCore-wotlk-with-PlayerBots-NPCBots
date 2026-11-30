# -*- coding: utf-8 -*-
"""ZEPHQ2 creature models: read every file of the non-humanoid Forever looks, stage the new ones as overlay files,
give them client paths, and let the client's reader open each model, skin, animation and texture.
Writes q1/models.pkl, q1/overlay/ and q1/aliases.csv."""
import io, os, sys, pickle, struct, shutil, subprocess, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
B = chr(92)
W = r'D:\_zsdc\forever\q2'
FW = r'D:\_zsdc\forever\work'
RAW = J(FW, 'raw')
TOOL = r'D:\_zsdc\forever\tool\fprobe.exe'
PROBE = r'D:\_zsdc\fx\build\Release\RetailAssetProbe.exe'
src = open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read()
exec(src[src.index('def chunks('):src.index('def fetch(')])
P = pickle.load(open(J(W, 'region.pkl'), 'rb'))
S = pickle.load(open(J(W, 'sel.pkl'), 'rb'))
M1 = pickle.load(open(r'D:\_zsdc\forever\q1\models.pkl', 'rb'))
B1 = pickle.load(open(r'D:\_zsdc\forever\q1\built.pkl', 'rb'))
#   looks shown by a stock display instead: the crab with a new skin, two small pets
SUB = {139449, 144905, 136594}
looks = {}
for e in S['keep']:
    if e in S['own1']:
        continue
    for d, sc in P['md'][e][:4]:
        v = P['looks'].get(d)
        if v and not v['extra'] and d > 32000 and d not in SUB and d not in B1['display']:
            looks[d] = v
#   model file -> short folder/file name used in the client (new in this batch)
NAMES = {1721534: 'Construct', 2029316: 'Flutterfly', 5789476: 'Skyhopper', 7581774: 'Shriekling', 7581788: 'Sprite', 7581792: 'Lightning', 7704354: 'GaleSteed',
         7704356: 'SwiftSteed', 7749919: 'Prideclaw', 7749924: 'Cloudrunner', 7811194: 'Galestrider', 7926156: 'Vortex'}
FOLDER = dict(M1['names'])
FOLDER.update(NAMES)
assert {v['fid'] for v in looks.values()} <= set(FOLDER), {v['fid'] for v in looks.values()} - set(FOLDER)
assert not set(NAMES) & set(M1['names'])
STATE = J(W, 'state.pkl')
state = pickle.load(open(STATE, 'rb')) if os.path.exists(STATE) else {}


def fetch(fids):
    todo = [f for f in fids if f not in state]
    if not todo:
        return
    lst = J(FW, 'list_q2.txt')
    open(lst, 'w', newline='\n').write(''.join('%d\n' % f for f in todo))
    r = subprocess.run([TOOL, 'forever.ini', 'retail.ini', lst, 'raw'], capture_output=True, cwd=FW, timeout=900)
    for line in r.stdout.decode('ascii', 'replace').split('\n'):
        p = line.split()
        if len(p) == 4:
            state[int(p[0])] = (p[1], int(p[2]), int(p[3]))
    pickle.dump(state, open(STATE, 'wb'))
    assert all(f in state for f in todo), ('not read', [f for f in todo if f not in state])


body = lambda f: open(J(RAW, '%d.bin' % f), 'rb').read() if os.path.exists(J(RAW, '%d.bin' % f)) else None
closure = {}
for fid in NAMES:
    seen, frontier = {}, {fid: 'm2'}
    while frontier:
        fetch(list(frontier))
        nxt = {}
        for f, k in frontier.items():
            seen[f] = k
            b = body(f)
            if b is None or k == 'leaf':
                continue
            for g, gk in refs(f, k, b):
                if g not in seen:
                    nxt[g] = gk
        frontier = nxt
    closure[fid] = seen
tex = {t for v in looks.values() for t in v['tex'] if t and t not in M1['texname']}
fetch(sorted(tex))
allf = set(tex).union(*[set(c) for c in closure.values()])
print('files', len(allf), collections.Counter(state[f][0] for f in allf))
assert not [f for f in allf if state[f][0] == 'none'], [f for f in allf if state[f][0] == 'none']
# model facts
info = {}
for fid, name in NAMES.items():
    b = body(fid) if state[fid][0] != 'retailonly' else None
    assert b and b[:4] == b'MD21', (name, state[fid])
    ch = {}
    o = 0
    while o + 8 <= len(b):
        n = struct.unpack_from('<I', b, o + 4)[0]
        ch[b[o:o + 4]] = b[o + 8:o + 8 + n]
        o += 8 + n
    md = ch[b'MD21']
    u = lambda k: struct.unpack_from('<%dI' % (len(ch.get(k, b'')) // 4), ch.get(k, b''))
    ntex, otex = struct.unpack_from('<II', md, 0x50)
    types = [struct.unpack_from('<I', md, otex + i * 16)[0] for i in range(ntex)]
    txid = u(b'TXID')
    nseq, oseq = struct.unpack_from('<II', md, 0x1C)
    anims = sorted({struct.unpack_from('<H', md, oseq + i * 64)[0] for i in range(nseq)})
    aid = []
    if b'AFID' in ch:
        aid = [struct.unpack_from('<HHI', ch[b'AFID'], i * 8) for i in range(len(ch[b'AFID']) // 8)]
    views = struct.unpack_from('<I', md, 0x44)[0]
    info[fid] = dict(name=name, types=types, txid=txid, anims=anims, afid=aid, views=views)
    print('%-12s %d  textures %s  anims %d (stand %s walk %s death %s attack %s)  chunks %s' % (name, fid, list(zip(types, txid)), len(anims), 0 in anims, 4 in anims, 1 in anims,
          any(a in anims for a in (16, 17, 18)), [k.decode() for k in ch]))
# overlay and aliases
ovl = J(W, 'overlay')
shutil.rmtree(ovl, ignore_errors=True)
os.makedirs(ovl)
live = u'C:\\000ref\\WarcraftXL试装_client\\Data\\Retail\\TwoFormsTables'
new = sorted(f for f in allf if state[f][0] == 'new')
for f in new:
    if not os.path.exists(J(live, '%d.bin' % f)):
        shutil.copyfile(J(RAW, '%d.bin' % f), J(ovl, '%d.bin' % f))
alias = []
folder = lambda name: B.join(['Creature', 'Zephras' + name])
for fid, name in NAMES.items():
    alias.append((fid, folder(name) + B + 'Zephras%s.m2' % name))
texname = dict(M1['texname'])
for d, v in sorted(looks.items()):
    for t in v['tex']:
        if t and t not in texname:
            n = FOLDER[v['fid']]
            texname[t] = 'Zephras%s_%d' % (n, t)
            alias.append((t, folder(n) + B + texname[t] + '.blp'))
open(J(W, 'aliases.csv'), 'wb').write(''.join('%d;%s\r\n' % a for a in alias).encode())
print('overlay files', len(os.listdir(ovl)), 'already in the client overlay', len(new) - len(os.listdir(ovl)), '| alias lines', len(alias))
# the client reader opens everything through the aliases
BUILD = 'c9fa1a64b0170829cc5c5c98c71025c3'
stage = J(W, 'stage')
shutil.rmtree(stage, ignore_errors=True)
os.makedirs(stage)
shutil.copytree(ovl, J(stage, 'overlay'))
for f in os.listdir(live):                       # files an earlier package already installed
    k = f[:-4]
    if k.isdigit() and int(k) in new and not os.path.exists(J(stage, 'overlay', f)):
        shutil.copyfile(J(live, f), J(stage, 'overlay', f))
shutil.copyfile(J(W, 'aliases.csv'), J(stage, 'aliases.csv'))
base = 'mode=local\npath=D:/wow12/World of Warcraft69587\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\naliases=aliases.csv\noverlay=overlay\n' % BUILD
open(J(stage, 'probe.ini'), 'w', newline='\n').write(base)
names = []
for fid, name in NAMES.items():
    stem = 'Creature/Zephras%s/Zephras%s' % (name, name)
    names.append(stem + '.m2')
    i = info[fid]
    b = body(fid)
    for k in range(min(i['views'], 4)):
        names.append(stem + '%02d.skin' % k)
    for a, s, f in i['afid']:
        if f:
            names.append(stem + '%04d-%02d.anim' % (a, s))
    names += ['retail/%d.blp' % f for f in i['txid'] if f]
names += ['Creature/Zephras%s/%s.blp' % (FOLDER[v['fid']], texname[t]) for d, v in looks.items() for t in v['tex'] if t and t not in M1['texname']]
names = list(dict.fromkeys(names))
open(J(stage, 'check.lst'), 'w', newline='\n').write(''.join(n + '\n' for n in names))


def run(ini):
    r = subprocess.run([PROBE, J(stage, ini), '--batch', J(stage, 'check.lst')], capture_output=True, cwd=stage, timeout=900, env=dict(os.environ, PROBE_DUMP=J(stage, 'out')))
    out = r.stdout.decode('utf-8', 'replace').split('\n')
    return sum(x.startswith('ok ') for x in out), [x.strip() for x in out if x.startswith('fail ')]


os.makedirs(J(stage, 'out'))
ok, bad = run('probe.ini')
print('client reader: names', len(names), 'ok', ok, 'fail', len(bad), bad[:8])
assert not bad and ok == len(names)
# slim cache for the files still served by the retail install, proven without it
rest = sorted(f for f in allf if state[f][0] != 'new')
open(J(stage, 'rest.lst'), 'w', newline='\n').write(''.join('retail/%d.bin\n' % f for f in rest))
subprocess.run([PROBE, J(stage, 'probe.ini'), '--batch', J(stage, 'rest.lst')], capture_output=True, cwd=stage, timeout=900)
cache = J(stage, 'CdnCache', 'wow-' + BUILD, '2', 'strict')
have = sorted(f for f in rest if os.path.exists(J(cache, 'id-%d.bin' % f)))
open(J(stage, 'offline.ini'), 'w', newline='\n').write(base.replace('D:/wow12/World of Warcraft69587', 'D:/_zsdc/no-such-install'))
ok2, bad2 = run('offline.ini')
print('slim cache', len(have), 'of', len(rest), '| without the retail install ok', ok2, 'fail', len(bad2), bad2[:5])
# standing size of each model from its converted vertices
for fid, name in NAMES.items():
    m = open(J(stage, 'out', 'Creature_Zephras%s_Zephras%s.m2' % (name, name)), 'rb').read()
    nv, ov = struct.unpack_from('<II', m, 0x3C)
    pts = [struct.unpack_from('<3f', m, ov + i * 48) for i in range(nv)]
    lo = [min((p[k] for p in pts), default=-0.5) for k in range(3)]
    hi = [max((p[k] for p in pts), default=0.5) for k in range(3)]
    print('%-12s vertices %d' % (name, nv))
    info[fid]['box'] = (lo, hi)
    print('%-12s size %.2f x %.2f x %.2f' % (name, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]))
allinfo = dict(M1['info'])
allinfo.update(info)
pickle.dump(dict(looks=looks, info=allinfo, names=NAMES, folder=FOLDER, texname=texname, alias=alias, overlay=new, slim=have), open(J(W, 'models.pkl'), 'wb'))
