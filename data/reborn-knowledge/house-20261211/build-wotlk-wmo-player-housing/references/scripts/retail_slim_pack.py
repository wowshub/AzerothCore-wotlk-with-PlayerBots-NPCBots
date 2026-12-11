import io,os,sys,pickle,shutil,subprocess,struct
exec(open(r'D:\_zsdc\slim\collect.py',encoding='utf-8').read().split('def main():')[0].replace(
 "sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)",''))
sys.stdout.reconfigure(encoding='utf-8')
W=r'D:\_zsdc\rh'
OUT=pickle.load(open(W+r'\pack.pkl','rb'))['OUT']
roots=[6700918,1247680,255414]
seen={}; wave={f:'wmo' for f in roots}
while wave:
    fetch(sorted(wave),'rh')
    seen.update(wave); nxt={}
    for f,k in wave.items():
        b=raw(f)
        if b is None or k=='leaf': continue
        for g,gk in refs(f,k,b):
            if g not in seen and nxt.get(g,'leaf')=='leaf': nxt[g]=gk
    wave=nxt
missing=[f for f in seen if raw(f) is None]
SL=OUT+r'\05_瘦身包_只给没有高版本数据的客户端'
n=0;size=0
for f in seen:
    if raw(f) is None: continue
    d=os.path.join(SL,REL,'2','strict'); os.makedirs(d,exist_ok=True)
    shutil.copyfile(path_of(f),os.path.join(d,'id-%d.bin'%f)); n+=1; size+=os.path.getsize(path_of(f))
print('files',n,'MB %.0f'%(size/2**20),'missing',len(missing),missing[:10])
# offline check: only the shipped files, retail installation unreachable
V=W+r'\offline\Data\Retail'; shutil.rmtree(W+r'\offline',ignore_errors=True)
shutil.copytree(SL+r'\Data',W+r'\offline\Data')
open(V+r'\off.ini','w',newline='\n').write('mode=local\npath=D:/_zsdc/rh/no_such_folder\nproduct=wow\nregion=us\nbuild=%s\nlocale=2\n'%BUILD)
names=[]
for f,k in seen.items():
    b=raw(f)
    if b is None: continue
    if k=='m2': names.append('retail/%d.m2'%f)
    elif b[:4]==b'BLP2': names.append('retail/%d.blp'%f)
ok=fail=0; bad=[]
for i in range(0,len(names),100):
    lst=W+r'\v.lst'; open(lst,'w',newline='\n').write(''.join(x+'\n' for x in names[i:i+100]))
    r=subprocess.run([PROBE,V+r'\off.ini','--batch',lst],capture_output=True,cwd=V,timeout=900)
    L=r.stdout.decode('utf-8','replace').splitlines()
    ok+=sum(l.startswith('ok ') for l in L); bad+=[l for l in L if l.startswith('fail ')]
print('offline opened',ok,'of',len(names),'fail',len(bad),bad[:5])
