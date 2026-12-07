import hzr,numpy as np,struct as S,math
from pathlib import Path
b=hzr.load('sgreal/Patch-YQ.mpq__3490792.m2','sgreal/Patch-YQ.mpq__349079200.skin');V=b['V'];UV=b['UV'];old=b['m']
LEG={501,502,503,504,505,902,903};PANTS={1301,1104}
def centres(ids):
    z=V[ids,2];edges=np.arange(z.min()-1e-3,z.max()+.12,.10);mid=[];c=[]
    for a,bb in zip(edges[:-1],edges[1:]):
        s=ids[(z>=a)&(z<bb)]
        if len(s)<3: continue
        mid.append((a+bb)/2);c.append(((V[s,0].min()+V[s,0].max())/2,(V[s,1].min()+V[s,1].max())/2))
    mid=np.array(mid);c=np.array(c)
    return lambda zz:(np.interp(zz,mid,c[:,0]),np.interp(zz,mid,c[:,1]))
def angle_u(i,cen):
    cx,cy=cen(V[i,2]);u=abs(math.atan2(V[i,1]-cy,V[i,0]-cx))/math.pi
    return .5+.5*min(max(u,.004),.996)
m=bytearray(old);nv,vo=S.unpack_from('<II',m,60);changed=0
for g,t in b['sec']:
    ids=np.unique(t)
    if not len(ids) or not (UV[ids,0]>=.999).all(): continue
    body=centres(ids)
    legs={s:centres(ids[(V[ids,1]>0)==s]) for s in (True,False) if ((V[ids,1]>0)==s).sum()>5}
    for i in ids:
        side=bool(V[i,1]>0)
        if g in LEG: u=angle_u(i,legs[side])
        elif g in PANTS:
            w=min(max((V[i,2]-.95)/.25,0),1)       # below the crotch wrap each leg, above it the body
            u=angle_u(i,legs[side])*(1-w)+angle_u(i,body)*w
        else: u=angle_u(i,body)
        S.pack_into('<f',m,vo+48*int(i)+32,u);changed+=1
allowed={vo+48*i+32+k for i in range(nv) for k in range(4)}
diff=[k for k in range(len(old)) if m[k]!=old[k]]
assert len(m)==len(old) and all(k in allowed for k in diff)
Path('sgreal/3490792.m2').write_bytes(m);print("vertices updated",changed,"bytes changed",len(diff))
