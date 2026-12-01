import struct,sys,os
sys.stdout.reconfigure(encoding='utf-8')
def ch(d,o=0,e=None):
    e=e or len(d)
    while o+8<=e:
        t=d[o:o+4][::-1];s=struct.unpack('<I',d[o+4:o+8])[0];yield t,o+8,s;o+=8+s
r=open('D:/_zsdc/forbidden/wmo/4235933.wmo','rb').read()
for t,o,s in ch(r):
    if t==b'GFID': g=struct.unpack('<%dI'%(s//4),r[o:o+s])
for i,f in enumerate(g):
    p='D:/_zsdc/forbidden/grp/%d.wmo'%f
    if not os.path.exists(p): print(i,f,'MISSING');continue
    d=open(p,'rb').read()
    for t,o,s in ch(d):
        if t==b'MOGP':
            fl=struct.unpack('<I',d[o+8:o+12])[0]
            bb=struct.unpack('<6f',d[o+12:o+36])
            sub={t2:(o2,s2) for t2,o2,s2 in ch(d,o+68,o+s)}
            ntri=sub[b'MOVI'][1]//6 if b'MOVI' in sub else 0
            nbat=sub[b'MOBA'][1]//24 if b'MOBA' in sub else 0
            # collision/render tris
            rend=coll=0
            if b'MOPY' in sub:
                oo,ss=sub[b'MOPY']
                for k in range(ss//2):
                    f1=d[oo+k*2]
                    if f1&0x20: rend+=1
                    if f1&0x08: coll+=1
            if i<20 or ntri>0 and i%17==0:
                print(i,f,'flags',hex(fl),'bbox',[round(x) for x in bb],'tris',ntri,'batches',nbat,'render',rend,'coll',coll)
