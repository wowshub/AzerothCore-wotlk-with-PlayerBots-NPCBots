import struct,glob,sys,collections,os
sys.stdout.reconfigure(encoding='utf-8')
def ch(d,o=0,e=None):
    e=e or len(d)
    while o+8<=e:
        t=d[o:o+4][::-1];s=struct.unpack('<I',d[o+4:o+8])[0];yield t,o+8,s;o+=8+s
def scan(pat):
    tot=0;bad=[]
    for f in glob.glob(pat):
        d=open(f,'rb').read()
        for t,o,s in ch(d):
            if t==b'MOGP':
                sub={}
                for t2,o2,s2 in ch(d,o+68,o+s):
                    sub.setdefault(t2,[]).append((o2,s2))
                if b'MOCV' in sub:
                    n=0;z=0;tl=0
                    for o2,s2 in sub[b'MOCV']:
                        for k in range(s2//4):
                            a=d[o2+k*4+3];tl+=1
                            if a<16:z+=1
                    if tl and z/tl>0.3: bad.append((os.path.basename(f),len(sub[b'MOCV']),tl,z))
                tot+=1
    return tot,bad
for n,p in [('forbidden','D:/_zsdc/forbidden/grp/*.wmo'),('exile','D:/_zsdc/scanwork/exile/grp/*.wmo')]:
    t,b=scan(p);print(n,'groups',t,'groups with >30% MOCV alpha<16:',len(b));print(b[:8])
