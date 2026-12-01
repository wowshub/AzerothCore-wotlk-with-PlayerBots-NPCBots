# -*- coding: utf-8 -*-
"""Shared definitions for the Fading Island port (map 907). Reads archives only."""
import ctypes, glob, os, sys, io, struct, pickle, collections, hashlib, shutil

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
exec(open(r'D:\_zsdc\fading\survey.py', encoding='utf-8').read().split("PACK = u'")[0].replace(
    "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)", ''))
J = os.path.join
W = r'D:\_zsdc\fading'
OUT = J(W, 'out')
ROOT = r'C:\000ref\WarcraftXL试装_client\Data'
SRV = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend'
DBC = J(SRV, 'Data', 'dbc')
CL = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendclient\newrebornWOWli20261130beAscend\Data'
PACK = u'D:\\game\\ascend\\coa新地图\\fading-island\\patch-ZZZZZB.MPQ'
MID, DIR, ART = 907, 'AzzarArchipelago', 'FadingIsland'
MAPDIR = 'World' + B + 'Maps' + B + DIR
# CoA area id -> our area id.  10110 (another map's island, used on the ocean chunks) and 0 become the sea area.
OLD_AREAS = [10019, 10111, 10163] + list(range(10164, 10195))
AREA = {a: 16200 + k for k, a in enumerate(OLD_AREAS)}
ZONE, SEA = AREA[10163], AREA[10019]
RETAG = dict(AREA)
RETAG[10110] = SEA
RETAG[0] = SEA
pk = mpq(PACK)
coa_root = r'D:\game\ascend\coaWOW\coawowClinet20260925OFFICIAL\Data'
coa = sorted(((os.path.basename(p), mpq(p)) for p in glob.glob(coa_root + B + '*') if p.lower().endswith('.mpq') and os.path.isfile(p)),
             key=lambda x: (x[0].lower().startswith('patch'), x[0].lower()), reverse=True)
ours = [(p[len(ROOT) + 1:], mpq(p)) for p in sorted(glob.glob(ROOT + B + '*') + glob.glob(ROOT + B + 'enUS' + B + '*')) if p.lower().endswith('.mpq') and os.path.isfile(p)]


def rank(a):
    n = os.path.basename(a).lower()
    return (0 if a.lower().startswith('enus') else 1 if not n.startswith('patch') else 2, len(n.split('.')[0]) > 7, n)


ours.sort(key=lambda x: rank(x[0]), reverse=True)


def find(archives, name):
    nb = name.encode('latin1')
    for a, h in archives:
        if L.SFileHasFile(h, nb):
            return a, h
    return None, None


def get(archives, name):
    a, h = find(archives, name)
    return (a, read(h, name)) if a else (None, None)


def source(name):
    """the donor copy: the community patch first, then the CoA client"""
    if L.SFileHasFile(pk, name.encode('latin1')):
        return 'community', read(pk, name)
    a, d = get(coa, name)
    return ('coa ' + a, d) if a else (None, None)


def chunks(d):
    i = 0
    while i + 8 <= len(d):
        n = struct.unpack_from('<I', d, i + 4)[0]
        yield d[i:i + 4], d[i + 8:i + 8 + n], i
        i += 8 + n


names_ = lambda c: [s.decode('latin-1') for s in c.split(b'\0') if s]
sha = lambda d: hashlib.sha256(d).hexdigest()
fb = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
bf = lambda v: struct.unpack('<f', struct.pack('<I', v))[0]


class Dbc:
    def __init__(self, d):
        _, n, nf, rs, ss = struct.unpack_from('<4sIIII', d)
        assert rs == nf * 4, (nf, rs)
        self.raw, self.nf, self.rs = d, nf, rs
        self.recs = [list(struct.unpack_from('<%dI' % nf, d, 20 + i * rs)) for i in range(n)]
        self.strs = bytearray(d[20 + n * rs:])
        self.before = n
        self.index = {r[0]: r for r in self.recs}

    def get(self, k):
        return self.index.get(k)

    def text(self, o):
        return self.strs[o:self.strs.index(0, o)].decode('utf-8', 'replace')

    def add(self, s):
        if not s:
            return 0
        o = len(self.strs)
        self.strs += s.encode('utf-8') + b'\0'
        return o

    def append(self, r):
        assert len(r) == self.nf and r[0] not in self.index, r[0]
        self.recs.append(r)
        self.index[r[0]] = r

    def blob(self):
        out = struct.pack('<4sIIII', b'WDBC', len(self.recs), self.nf, self.rs, len(self.strs)) + b''.join(
            struct.pack('<%dI' % self.nf, *r) for r in self.recs) + bytes(self.strs)
        n = self.before
        assert out[20:20 + n * self.rs] == self.raw[20:20 + n * self.rs]
        assert out[20 + len(self.recs) * self.rs:].startswith(self.raw[20 + n * self.rs:])
        return out


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)
