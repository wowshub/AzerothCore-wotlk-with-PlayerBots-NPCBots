import struct,json,collections
from sm_common import *
MOVE={1532,1533,1722,1724,1524,234,364,556,558,233,560,1528,269,1530,1704,1678,552,553,1520,1521,322,626,240,11,1606,93,554,555,1522,1523,321,628,241,12,1608,92,550,551,562,563,1147,242,1146,13,564,565,646,640,1472,1474,1486,1030,1032}
STAT={548,549,1628,1604,1728,618,229,232,193,422}
def seqs(b):
    n,of=struct.unpack_from('<II',b,28)
    return [struct.unpack_from('<HHIfI',b,of+i*64) for i in range(n)]
def models():
    o=json.load(open('sm_out.json',encoding='utf-8'))
    cdi=odbc('CreatureDisplayInfo');cmd=odbc('CreatureModelData'); m={}
    for x in o:
        if x['pet'] or x['kind']!='Flying': continue
        p=cmd.S(cmd.idx[cdi.idx[850000+x['i']][1]][2]).replace('.mdx','.m2'); m.setdefault(p.lower(),(p,x['zh']))
    return m
if __name__=='__main__':
    for low,(p,zh) in models().items():
        b=oget(p); s=seqs(b)
        emb=lambda a:bool(a[4]&0x20)
        has42=any(a[0]==42 and a[1]==0 and emb(a) for a in s)
        carried=[(a[0],emb(a)) for a in s if a[0] in MOVE|STAT]
        ne=[a[0] for a in s if not emb(a)]
        print(zh,p.split('\\')[-1],osrc(p),'42',has42,'carry',carried,'nonemb',len(ne))
