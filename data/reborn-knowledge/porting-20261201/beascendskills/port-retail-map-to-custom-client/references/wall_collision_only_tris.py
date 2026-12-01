import struct,glob,os,math,itertools
J=os.path.join
def chunks(d,start=0,end=None):
    o=start;end=end or len(d)
    while o+8<=end:
        t=d[o:o+4][::-1];s=struct.unpack('<I',d[o+4:o+8])[0];yield t,o+8,s;o+=8+s
K=17066.666
pos=(18671.91796875,181.43551635742188,16220.7041015625);rotY=36.00006103515625
# MODF bbox (ADT)
for f in glob.glob(J('exile','obj','*.adt')):
    d=open(f,'rb').read()
    for t,o,s in chunks(d):
        if t==b'MODF':
            for k in range(s//64):
                b=d[o+k*64:o+k*64+64]
                if struct.unpack('<I',b[:4])[0]==3069822:
                    bmin=struct.unpack('<3f',b[32:44]);bmax=struct.unpack('<3f',b[44:56])
root=open(J('exile','wmo','3069822.wmo'),'rb').read()
gfid=[]
for t,o,s in chunks(root):
    if t==b'GFID': gfid=list(struct.unpack('<%dI'%(s//4),root[o:o+s]))
groups=[]
for i in range(13):
    d=open(J('exile','grp','%d.wmo'%gfid[i]),'rb').read()
    for t,o,s in chunks(d):
        if t==b'MOGP':
            ch={}
            for tt,oo,ss in chunks(d,o+68,o+s): ch[tt.decode('latin1')]=(oo,ss)
            V=[struct.unpack('<3f',d[ch['MOVT'][0]+k*12:ch['MOVT'][0]+k*12+12]) for k in range(ch['MOVT'][1]//12)]
            I=struct.unpack('<%dH'%(ch['MOVI'][1]//2),d[ch['MOVI'][0]:ch['MOVI'][0]+ch['MOVI'][1]])
            P=d[ch['MOPY'][0]:ch['MOPY'][0]+ch['MOPY'][1]]
            groups.append((i,V,I,P))
best=None
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1,-1),repeat=3):
        for rs in (1,-1):
            a=math.radians(rotY*rs);c,s_=math.cos(a),math.sin(a)
            def tr(v):
                u=[signs[j]*v[perm[j]] for j in range(3)]
                # rotate about ADT y axis (up)
                x=u[0]*c+u[2]*s_;z=-u[0]*s_+u[2]*c;y=u[1]
                return (pos[0]+x,pos[1]+y,pos[2]+z)
            inside=tot=0
            for i,V,I,P in groups[:3]:
                for v in V[::50]:
                    p=tr(v);tot+=1
                    if all(bmin[j]-3<=p[j]<=bmax[j]+3 for j in range(3)): inside+=1
            if best is None or inside>best[0]: best=(inside,tot,perm,signs,rs)
print(best)
inside,tot,perm,signs,rs=best
a=math.radians(rotY*rs);c,s_=math.cos(a),math.sin(a)
def tr(v):
    u=[signs[j]*v[perm[j]] for j in range(3)]
    x=u[0]*c+u[2]*s_;z=-u[0]*s_+u[2]*c;y=u[1]
    return (pos[0]+x,pos[1]+y,pos[2]+z)
def game(p): return (K-p[2],K-p[0],p[1])
# collision-only triangles near X=833
hits=[]
for i,V,I,P in groups:
    for k in range(len(P)//2):
        f=P[k*2]
        if f&0x08 and not f&0x20:
            tri=[game(tr(V[I[k*3+j]])) for j in range(3)]
            cx=sum(t[0] for t in tri)/3;cy=sum(t[1] for t in tri)/3;cz=sum(t[2] for t in tri)/3
            xs=[t[0] for t in tri]
            if 825<=cx<=841 and -1700<=cy<=-1300 and max(xs)-min(xs)<3:   # near-vertical plane at X ~ 833
                hits.append((i,round(cx,1),round(cy,1),round(cz,1)))
print(len(hits))
import collections
print(collections.Counter(h[0] for h in hits))
print(sorted(hits,key=lambda h:h[2])[:3],sorted(hits,key=lambda h:h[2])[-3:])
