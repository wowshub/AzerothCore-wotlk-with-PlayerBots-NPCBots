exec(open('rt.py',encoding='utf-8').read())
import shutil,hashlib
exec(open('fill.py',encoding='utf-8').read().replace("exec(open('build2.py',encoding='utf-8').read())","exec(open('doors.py',encoding='utf-8').read())\n"
     "code=open(S+'/h1/base.py',encoding='utf-8').read(); exec(open('build2.py',encoding='utf-8').read().split('AUTO=')[0].split('S1=S+')[1].join(['S1=S+','']) if False else open('build2.py',encoding='utf-8').read().split('AUTO=')[0])"))
STAGE=r'D:\_zsdc\rh\land\stagert'
STONE=r'World\wmo\Northrend\Buildings\Human\ND_Human_House02'
S2=open('chapelpack.py',encoding='utf-8').read()
src=open(S+'/h1/thumbs.py',encoding='utf-8').read().split('def render')[0]
exec(src.split('def chunks')[0])
D=r'C:\000ref'+'\\'+'WarcraftXL试装_client\\Data'
arcs=[]
for nm in ('patch-3.MPQ','patch-2.MPQ','patch.MPQ','lichking.MPQ','expansion.MPQ','common-2.MPQ','common.MPQ'):
    a_=ctypes.c_void_p()
    if L.SFileOpenArchive(os.path.join(D,nm),0,0x100,ctypes.byref(a_)): arcs.append(a_)
for a_ in arcs:
    nd=read(a_,STONE+r'\ND_Human_House02.wmo')
    if nd: break
TEX=next(n.decode('latin1') for n in dict(base.chunks(nd))[b'MOTX'].split(b'\0') if n.upper().endswith(b'HUMAN_ROCKWALLMID.BLP'))
SPEC={'FPCottage':dict(x=1.0,y=8.5,z=-0.55,nx=0.0,ny=1.0,w=3.0),'IsleHouse':dict(x=6.0,y=5.7,z=-0.28,nx=1.0,ny=0.0,w=2.4),'GilneasHouse':dict(x=0.4,y=-14.6,z=-0.1,nx=0.0,ny=-1.0,w=3.0)}
for h in H3:
    root,groups=load(h); T=tris(groups)
    pts=[v for p in T for v in p]; zmin=min(v[2] for v in pts)
    low=[(round(v[0],2),round(v[1],2)) for v in pts if v[2]<max(zmin+0.8,0.4)]
    hl=base.hull(low); cx=sum(p[0] for p in hl)/len(hl); cy=sum(p[1] for p in hl)/len(hl)
    ol=[(x-(x-cx)/(math.hypot(x-cx,y-cy) or 1)*0.3, y-(y-cy)/(math.hypot(x-cx,y-cy) or 1)*0.3) for x,y in hl]
    r2,mi=base.add_material(root,TEX)
    ns['outline']=lambda g,ol=ol:ol; ns['TOP']=round(zmin+0.12,2); ns['DEPTH']=ns['TOP']+6.85
    nroot,ngroup,box,sides,faces=ns['build3'](r2,[groups[0]],mi,[dict(SPEC[h['name']])],None,())
    h['base']=h['dst'].replace('_Open.wmo','_Base')
    os.makedirs(os.path.dirname(os.path.join(STAGE,h['base'])),exist_ok=True)
    open(os.path.join(STAGE,h['base']+'.wmo'),'wb').write(nroot)
    for g,b in enumerate(groups+[ngroup]): open(os.path.join(STAGE,h['base']+'_%03d.wmo'%g),'wb').write(b)
    p=h['box']; h['dbox']=[p[0],p[1],box[2],p[3],p[4],p[5]]; h['n']=len(groups)+1
    print(h['name'],'zmin',round(zmin,2),'outline',len(ol),'span x',round(min(q[0] for q in ol),1),round(max(q[0] for q in ol),1),'y',round(min(q[1] for q in ol),1),round(max(q[1] for q in ol),1),'faces',faces)
pickle.dump(H3,open('H3b.pkl','wb'))
# preview
def blp(n):
    m=re.search(r'(\d+)\.blp',n.lower())
    if m:
        for s in ('slim','gil','dung'):
            q=r'D:\_zsdc\%s\stage\Data\Retail\CdnCache\wow-c9fa1a64b0170829cc5c5c98c71025c3\2\strict\id-%s.bin'%(s,m.group(1))
            if os.path.exists(q): return open(q,'rb').read()[16:]
    for a_ in arcs:
        b=read(a_,n)
        if b: return b
def get(n):
    q=os.path.join(STAGE,n)
    if os.path.exists(q): return open(q,'rb').read()
    return blp(n)
full=open(S+'/h1/thumbs.py',encoding='utf-8').read()
body_=('def chunks'+full.split('def chunks')[1].split('rows=json.load')[0]).replace('SIZE=128','SIZE=520').replace('az=math.radians(35)','az=math.radians(AZ)').replace('el=math.radians(28)','el=math.radians(24)')
exec(body_)
sheet=Image.new('RGB',(1560,520),(20,18,16))
for i,h in enumerate(H3):
    st=SPEC[h['name']]; AZ=90-math.degrees(math.atan2(st['ny'],st['nx']))+40
    render(h['base']+'.wmo','t.png'); sheet.paste(Image.open('t.png').convert('RGB'),(i*520,0))
sheet.save('rtbase.png')
