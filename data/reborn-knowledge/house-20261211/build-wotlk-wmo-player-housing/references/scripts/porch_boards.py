exec(open('build2.py',encoding='utf-8').read())
# porch fill: every spot in front of a recessed door where the model has nothing underneath gets boards at walkway height
CELL=0.35
def occupied(groups,u_of,v_of,zlo,zhi):
    occ=set()
    for g in groups:
        sub=dict(base.chunks(dict(base.chunks(g))[b'MOGP'],68))
        V=[struct.unpack_from('<3f',sub[b'MOVT'],i*12) for i in range(len(sub[b'MOVT'])//12)]
        I=struct.unpack('<%dH'%(len(sub[b'MOVI'])//2),sub[b'MOVI'])
        for t in range(len(I)//3):
            a,b,c=(V[I[t*3+k]] for k in range(3))
            if max(a[2],b[2],c[2])<zlo or min(a[2],b[2],c[2])>zhi: continue
            long=max(math.dist(a,b),math.dist(b,c),math.dist(a,c)); n=int(long/0.15)+1
            for i in range(n+1):
                for j in range(n+1-i):
                    p=[a[k]+(b[k]-a[k])*i/n+(c[k]-a[k])*j/n for k in range(3)]
                    if zlo<=p[2]<=zhi: occ.add((int(math.floor(u_of(p)/CELL)),int(math.floor(v_of(p)/CELL))))
    return occ
def inside(ol,x,y):
    hit=False
    for k in range(len(ol)):
        a,b=ol[k],ol[(k+1)%len(ol)]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: hit=not hit
    return hit
def porch(groups,ol,st):
    d_=st.get('deck',0)
    if d_<0.6: return None
    nx,ny=st['nx'],st['ny']; px,py=-ny,nx
    tx,ty=st['x']-nx*d_,st['y']-ny*d_          # threshold
    u_of=lambda p:(p[0]-tx)*nx+(p[1]-ty)*ny
    v_of=lambda p:(p[0]-tx)*px+(p[1]-ty)*py
    occ=occupied(groups,u_of,v_of,-8.0,st['z']+0.2)
    xy=lambda u,v:(tx+nx*u+px*v,ty+ny*u+py*v)
    umin=int(math.floor(-1.5/CELL)); umax=int(math.ceil((d_+6.0)/CELL))
    def free(c):
        i,j=c
        if not umin<=i<=umax or abs(j*CELL)>30: return False
        return c not in occ and inside(ol,*xy((i+0.5)*CELL,(j+0.5)*CELL))
    seeds=[(i,j) for i in range(0,int(d_/CELL)+1) for j in range(int(-st['w']/2/CELL)-1,int(st['w']/2/CELL)+2) if free((i,j))]
    seen=set(seeds); todo=list(seeds)
    while todo:
        i,j=todo.pop()
        for n in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if n not in seen and free(n): seen.add(n); todo.append(n)
    if not seen: return None
    # tuck the boards a little way under whatever stands next to them, so no slit of grass remains
    grown=set(seen)
    for i,j in seen:
        for n in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if n in occ and inside(ol,*xy((n[0]+0.5)*CELL,(n[1]+0.5)*CELL)): grown.add(n)
    return dict(cells=grown,occ=occ,xy=xy,z=st['z']-0.015,area=len(seen)*CELL*CELL)
# extend the foundation builder with the porch boards and their front face
body=body.replace('def build2(root,groups,material,stairs=(),slab=None):','def build3(root,groups,material,stairs=(),slab=None,porches=()):')
body=body.replace("    for st in stairs:\n        d_=st.get('deck',0)\n","""    for P_ in porches:
        cells=P_['cells']; xy=P_['xy']; z=P_['z']
        def pt(u,v,zz): x_,y_=xy(u,v); return (x_,y_,zz)
        for i in sorted({c[0] for c in cells}):
            js=sorted(c[1] for c in cells if c[0]==i); a=0
            while a<len(js):
                b=a
                while b+1<len(js) and js[b+1]==js[b]+1: b+=1
                u0,u1,v0,v1=i*CELL,(i+1)*CELL,js[a]*CELL,(js[b]+1)*CELL
                quad([pt(u0,v0,z),pt(u1,v0,z),pt(u1,v1,z),pt(u0,v1,z)],(0,0,1),[(v0/TILE,u0/TILE),(v0/TILE,u1/TILE),(v1/TILE,u1/TILE),(v1/TILE,u0/TILE)])
                a=b+1
        # front face: outward edges only (towards the yard)
        edge=sorted((c[1],c[0]) for c in cells if (c[0]+1,c[1]) not in cells and (c[0]+1,c[1]) not in P_['occ'])
        a=0
        while a<len(edge):
            b=a
            while b+1<len(edge) and edge[b+1][1]==edge[b][1] and edge[b+1][0]==edge[b][0]+1: b+=1
            u=(edge[a][1]+1)*CELL; v0,v1=edge[a][0]*CELL,(edge[b][0]+1)*CELL
            n_=pt(u+1,v0,0); o_=pt(u,v0,0)
            quad([pt(u,v0,bottom),pt(u,v1,bottom),pt(u,v1,z),pt(u,v0,z)],(n_[0]-o_[0],n_[1]-o_[1],0),[(v0/TILE,(z-bottom)/TILE),(v1/TILE,(z-bottom)/TILE),(v1/TILE,0),(v0/TILE,0)])
            a=b+1
    for st in stairs:
        d_=st.get('deck',0)
""")
ns=dict(base.__dict__); ns['CELL']=CELL; exec(body,ns); build3=ns['build3']
