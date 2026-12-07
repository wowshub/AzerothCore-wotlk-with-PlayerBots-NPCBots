import struct as S, numpy as np, math, sys
from PIL import Image, ImageDraw
def load(m2,skin):
    m=open(m2,'rb').read();s=open(skin,'rb').read()
    nv,vo=S.unpack_from('<II',m,60);R=np.frombuffer(m,np.uint8,nv*48,vo).reshape(nv,48)
    D=dict(m=m,V=R[:,:12].copy().view('<f4').astype(float),W=R[:,12:16].astype(float)/255,B=R[:,16:20],
           UV=R[:,32:40].copy().view('<f4').astype(float))
    vin,vio=S.unpack_from('<II',s,4);ins,ino=S.unpack_from('<II',s,12);sn,so=S.unpack_from('<II',s,28);bn,bo=S.unpack_from('<II',s,36)
    vl=np.array(S.unpack_from('<%dH'%vin,s,vio));tr=np.array(S.unpack_from('<%dH'%ins,s,ino))
    D['sec']=[]
    for i in range(sn):
        g=S.unpack_from('<6H',s,so+48*i);st=g[4]+(g[1]<<16);D['sec'].append((g[0],vl[tr[st:st+g[5]]].reshape(-1,3)))
    D['batch']=[S.unpack_from('<BBH6H4H',s,bo+24*i) for i in range(bn)]
    nt,to=S.unpack_from('<II',m,80);D['types']=[S.unpack_from('<I',m,to+16*i)[0] for i in range(nt)]
    nl,lo=S.unpack_from('<II',m,128);D['look']=S.unpack_from('<%dH'%nl,m,lo)
    return D
def qdec(raw):
    v=np.array(S.unpack('<4h',raw),float);return np.where(v<0,v+32768,v-32767)/32767
def qmat(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def matrices(D,anim=0):
    m=D['m'];nb,bo=S.unpack_from('<II',m,44);ns,so=S.unpack_from('<II',m,28)
    seq=next(i for i in range(ns) if S.unpack_from('<HH',m,so+64*i)==(anim,0))
    flags=S.unpack_from('<I',m,so+64*seq+12)[0]
    def key(b,at,size):
        base=bo+88*b+at;gs=S.unpack_from('<h',m,base+2)[0];tn,to,vn,vo=S.unpack_from('<4I',m,base+4)
        if not tn: return None
        s=seq if seq<tn else 0;vc,v=S.unpack_from('<II',m,vo+8*s)
        return m[v:v+size] if vc and v+size<=len(m) else None
    out=[None]*nb
    def get(b):
        if out[b] is None:
            par=S.unpack_from('<h',m,bo+88*b+8)[0];piv=np.array(S.unpack_from('<3f',m,bo+88*b+76),float)
            t=key(b,16,12);r=key(b,36,8)
            t=np.array(S.unpack('<3f',t),float) if t else np.zeros(3);R=qmat(qdec(r)) if r else np.eye(3)
            L=np.eye(4);L[:3,:3]=R;L[:3,3]=piv+t-R@piv
            out[b]=L if par<0 else get(par)@L
        return out[b]
    return np.array([get(b) for b in range(nb)]),flags
def skinned(D,Ms):
    H=np.c_[D['V'],np.ones(len(D['V']))];out=np.zeros((len(H),3))
    for k in range(4): out+=D['W'][:,k:k+1]*np.einsum('nij,nj->ni',Ms[D['B'][:,k]],H)[:,:3]
    return out
def render(layers,yaw,H=640,W=640,sc=300,zmin=-.1):
    img=np.zeros((H,W,3),np.uint8)+225;zb=np.full((H,W),-1e9)
    c,s=math.cos(yaw),math.sin(yaw)
    for X,tris,col,uv,tex,bias,alpha in layers:
        d=X[:,0]*c+X[:,1]*s+bias;sx=(-X[:,0]*s+X[:,1]*c)*sc+W/2;sy=H-20-(X[:,2]-zmin)*sc
        for t in tris:
            a=X[t[0]];n=np.cross(X[t[1]]-a,X[t[2]]-a);ln=np.linalg.norm(n);shade=.45+.55*abs((n[0]*c+n[1]*s)/ln) if ln>0 else 1
            Xs=sx[t];Y=sy[t];x0,x1=max(int(Xs.min()),0),min(int(Xs.max())+1,W-1);y0,y1=max(int(Y.min()),0),min(int(Y.max())+1,H-1)
            den=(Y[1]-Y[2])*(Xs[0]-Xs[2])+(Xs[2]-Xs[1])*(Y[0]-Y[2])
            if abs(den)<1e-9 or x1<x0 or y1<y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            l0=((Y[1]-Y[2])*(gx-Xs[2])+(Xs[2]-Xs[1])*(gy-Y[2]))/den;l1=((Y[2]-Y[0])*(gx-Xs[2])+(Xs[0]-Xs[2])*(gy-Y[2]))/den;l2=1-l0-l1
            m=(l0>=-.001)&(l1>=-.001)&(l2>=-.001)
            dep=l0*d[t[0]]+l1*d[t[1]]+l2*d[t[2]];py=(gy-.5).astype(int);px=(gx-.5).astype(int);m&=dep>zb[py,px]
            if not m.any(): continue
            py,px,dep=py[m],px[m],dep[m]
            if tex is None: pix=np.tile(np.clip(np.array(col)*shade,0,255).astype(np.uint8),(len(py),1));ok=np.ones(len(py),bool)
            else:
                u=(l0*uv[t[0],0]+l1*uv[t[1],0]+l2*uv[t[2],0])[m];v=(l0*uv[t[0],1]+l1*uv[t[1],1]+l2*uv[t[2],1])[m]
                h,w=tex.shape[:2];tx=tex[(v%1*h).astype(int)%h,(u%1*w).astype(int)%w];pix=tx[:,:3];ok=tx[:,3]>127 if alpha else np.ones(len(py),bool)
            img[py[ok],px[ok]]=pix[ok];zb[py[ok],px[ok]]=dep[ok]
    return Image.fromarray(img)
