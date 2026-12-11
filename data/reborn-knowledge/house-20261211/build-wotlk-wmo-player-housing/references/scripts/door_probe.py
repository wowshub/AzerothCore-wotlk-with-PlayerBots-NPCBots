import pickle,struct,math,sys
exec(open('gap.py',encoding='utf-8').read().split("H=[r for r in ALL")[0].split("exec(loop)")[0]) if False else None
sys.stdout.reconfigure(encoding='utf-8')
S=r'C:\Users\beyourself\AppData\Local\Temp\claude\13e62b1f4c6e9545\fa9c3502-2dde-4655-88f8-81f729475152\scratchpad'
sys.path.insert(0,S+'/h1'); import base
src=open('gap.py',encoding='utf-8').read(); exec('def floors'+src.split('def floors')[1].split('def probe(')[0])
H=pickle.load(open('H.pkl','rb'))
def walls(groups,h):
    seg=[]
    for g in groups:
        sub=dict(base.chunks(dict(base.chunks(g))[b'MOGP'],68))
        V=[struct.unpack_from('<3f',sub[b'MOVT'],i*12) for i in range(len(sub[b'MOVT'])//12)]
        I=struct.unpack('<%dH'%(len(sub[b'MOVI'])//2),sub[b'MOVI']); py=sub[b'MOPY']
        for t in range(len(py)//2):
            fl=py[t*2]
            if fl&0x04 and not fl&0x08: continue
            P=[V[I[t*3+k]] for k in range(3)]
            if not min(p[2] for p in P)<h<max(p[2] for p in P): continue
            pts=[]
            for k in range(3):
                a,b=P[k],P[(k+1)%3]
                if (a[2]-h)*(b[2]-h)<0:
                    u=(h-a[2])/(b[2]-a[2]); pts.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u))
            if len(pts)==2: seg.append((pts[0],pts[1]))
    return seg
def hits(seg,a,b):
    ax,ay=a; rx,ry=b[0]-ax,b[1]-ay
    for p,q in seg:
        sx,sy=q[0]-p[0],q[1]-p[1]; den=rx*sy-ry*sx
        if abs(den)<1e-9: continue
        t=((p[0]-ax)*sy-(p[1]-ay)*sx)/den; u=((p[0]-ax)*ry-(p[1]-ay)*rx)/den
        if 0<=t<=1 and 0<=u<=1: return True
    return False
def exit_dist(ol,p,d):
    best=None
    for k in range(len(ol)):
        a,b=ol[k],ol[(k+1)%len(ol)]
        ex,ey=b[0]-a[0],b[1]-a[1]; den=d[0]*ey-d[1]*ex
        if abs(den)<1e-9: continue
        t=((a[0]-p[0])*ey-(a[1]-p[1])*ex)/den; u=((a[0]-p[0])*d[1]-(a[1]-p[1])*d[0])/den
        if t>=0 and -1e-3<=u<=1.001 and (best is None or t>best): best=t
    return best
class Grid:
    def __init__(s,T):
        s.c={}
        for t in T:
            xs=[p[0] for p in t]; ys=[p[1] for p in t]
            for i in range(int(math.floor(min(xs))),int(math.floor(max(xs)))+1):
                for j in range(int(math.floor(min(ys))),int(math.floor(max(ys)))+1): s.c.setdefault((i,j),[]).append(t)
    def h(s,x,y,lo,hi):
        return height(s.c.get((int(math.floor(x)),int(math.floor(y))),()),x,y,lo,hi)
def floor_level(G,ol):
    xs=[p[0] for p in ol]; ys=[p[1] for p in ol]
    hist={}
    x=min(xs)
    while x<=max(xs):
        y=min(ys)
        while y<=max(ys):
            for z0 in (-1.0,-0.5,0.0,0.5,1.0,1.5):
                h=G.h(x,y,z0,z0+0.499)
                if h is not None: hist[z0]=hist.get(z0,[])+[h]
            y+=0.7
        x+=0.7
    if not hist: return None,0
    k=max(hist,key=lambda k:len(hist[k])); v=sorted(hist[k])
    return v[len(v)//2],len(v)*0.49
def find(r):
    groups=r['groups']; ol=base.outline(groups); G=Grid(floors(groups))
    z,area=floor_level(G,ol)
    if z is None: return None,area,[]
    W=[walls(groups,z+k) for k in (0.75,1.3,1.8)]
    cx=sum(p[0] for p in ol)/len(ol); cy=sum(p[1] for p in ol)/len(ol)
    found=[]
    for ang in range(0,360,45):
        d=(round(math.cos(math.radians(ang)),6),round(math.sin(math.radians(ang)),6)); px,py=-d[1],d[0]
        cand=[]
        for k in range(-60,61):
            s=k*0.3
            bx,by=cx+px*s,cy+py*s
            # interior floor point nearest the centre on this line
            inner=None
            for m in [0]+[v*sg for v in range(1,16) for sg in (-0.5,0.5)]:
                x,y=bx+d[0]*m,by+d[1]*m
                if G.h(x,y,z-0.4,z+0.4) is not None: inner=(x,y,m); break
            if inner is None: continue
            x,y,m=inner
            L=exit_dist(ol,(x,y),d)
            if L is None or L<1: continue
            end=(x+d[0]*(L+0.8),y+d[1]*(L+0.8))
            if any(hits(w,(x+px*o,y+py*o),(end[0]+px*o,end[1]+py*o)) for w in W for o in (-0.55,0,0.55)): continue
            cand.append((k,s,x,y,L))
        runs=[]
        for c in cand:
            if runs and c[0]-runs[-1][-1][0]==1: runs[-1].append(c)
            else: runs.append([c])
        for run in runs:
            wd=len(run)*0.3+1.1
            mid=run[len(run)//2]
            found.append(dict(ang=ang,d=d,width=wd,x=mid[2],y=mid[3],L=mid[4]))
    stairs=[]
    for f in found:
        d=f['d']; x,y=f['x'],f['y']; cur=z; last=0.0; m=0.0
        h0=G.h(x,y,z-0.4,z+0.4); cur=h0 if h0 is not None else z
        # follow the model's own floor (porch, ramp, built-in steps) outwards
        miss=0
        while m<40:
            m+=0.25
            h=G.h(x+d[0]*m,y+d[1]*m,cur-0.5,cur+0.5)
            if h is None:
                miss+=1
                if miss>2: break
                continue
            miss=0; cur=h; last=m
        tx,ty=x+d[0]*last,y+d[1]*last
        L=exit_dist(ol,(tx,ty),d)
        stairs.append(dict(x=tx,y=ty,z=cur,nx=d[0],ny=d[1],deck=max(0.0,L or 0.0),w=min(max(f['width'],2.2),4.0),width=f['width'],ang=f['ang']))
    # widest first, axis directions preferred, one per side
    stairs.sort(key=lambda s:(-(min(s['width'],5.0)*(1.0 if s['ang']%90==0 else 0.6)),s['deck']))
    pick=[]
    for s in stairs:
        if all((s['nx']*p['nx']+s['ny']*p['ny'])<0.5 for p in pick): pick.append(s)
        if len(pick)==3: break
    return z,area,pick
