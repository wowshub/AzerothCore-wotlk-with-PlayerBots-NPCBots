# -*- coding: utf-8 -*-
"""Read only: every model named by the converted tiles and buildings has a converted file."""
import glob, os, struct

W = r'D:\_zsdc\gil\m'


def chunks(d):
    o = 0
    while o + 8 <= len(d):
        t = d[o:o + 4][::-1]
        n = struct.unpack_from('<I', d, o + 4)[0]
        yield t, d[o + 8:o + 8 + n]
        o += 8 + n


names = set()
for p, key in [(p, b'MMDX') for p in glob.glob(os.path.join(W, 'adt', '*.adt'))] + [(p, b'MODN') for p in glob.glob(os.path.join(W, 'wmo', '*.wmo'))]:
    for t, d in chunks(open(p, 'rb').read()):
        if t == key:
            names.update(x.decode('latin1').lower().replace(chr(92), '/') for x in d.split(b'\0') if x)
miss = sorted(n for n in names if not os.path.exists(os.path.join(W, 'm2', n.split('/')[-1].rsplit('.', 1)[0] + '.m2')))
print('models named', len(names), '| converted files', len(glob.glob(os.path.join(W, 'm2', '*.m2'))), '| not converted', len(miss), miss[:8])
