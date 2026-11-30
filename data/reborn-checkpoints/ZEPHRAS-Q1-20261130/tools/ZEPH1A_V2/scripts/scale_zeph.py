# -*- coding: utf-8 -*-
"""ZEPH1: run the MAPSCALE tool (dung/scale_map.py) with the Forever files as its source."""
import sys
src = open(r'D:\_zsdc\dung\scale_map.py', encoding='utf-8').read()
a = src.index('def read(fid):')
b = src.index('# take the scaling functions')
src = src[:a] + '''def read(fid):
    p = os.path.join(r'D:/_zsdc/forever/work/raw', '%d.bin' % fid)
    return open(p, 'rb').read() if os.path.exists(p) else None


''' + src[b:]
sys.argv = ['scale_map', '7198644', '93000000', r'D:\_zsdc\forever\work\scaled']
exec(compile(src, 'scale_map', 'exec'))
