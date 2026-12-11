import pickle,os,subprocess,struct,sys
T=os.environ['TEMP']
rows=pickle.load(open(T+r'\rw.pkl','rb')); P,maps=pickle.load(open(T+r'\rwp.pkl','rb'))
info={r[0]:r for r in rows}
gp=pickle.load(open(r'D:\_zsdc\gil\closure654.pkl','rb'))['seen']
cand={}
for m in ('test','ExilesReach','Harandar','ForbiddenReach','RetailGilneas'):
    fs=P.get(m,{}) or ([f for f,k in gp.items() if k=='wmo'] if m=='RetailGilneas' else [])
    for f in fs:
        if f not in info: continue
        r=info[f]; sx,sy,sz=r[5]
        if 8<=min(sx,sy) and max(sx,sy)<=55 and 6<=sz<=60 and r[4]>=1: cand.setdefault(f,m)
print(len(cand))
out=r'D:\_zsdc\rh\conv'; os.makedirs(out,exist_ok=True)
names=[]
for f in cand:
    names.append('retail/%d.wmo'%f); names+=['retail/%d_%03d.wmo'%(f,i) for i in range(info[f][3])]
ini=r'D:\_zsdc\slim\stage\Data\Retail\collect.ini'
bad=0
chunk=[];todo=[]
for f in cand:
    g=['retail/%d.wmo'%f]+['retail/%d_%03d.wmo'%(f,i) for i in range(info[f][3])]
    lst=r'D:\_zsdc\rh\l.txt'; open(lst,'w',newline='\n').write(''.join(n+'\n' for n in g))
    r=subprocess.run([r'D:\_zsdc\home64f\w\build-x64\Release\RetailAssetProbe.exe',ini,'--batch',lst],env=dict(os.environ,PROBE_OUT=out),capture_output=True,text=True,errors='replace',cwd=r'D:\_zsdc\rh')
    b=[l for l in r.stdout.splitlines() if not l.startswith('ok ')]
    if b: bad+=1; print(f,b[:2])
print('bad',bad,'files',len(os.listdir(out)))
pickle.dump(cand,open(r'D:\_zsdc\rh\cand.pkl','wb'))
