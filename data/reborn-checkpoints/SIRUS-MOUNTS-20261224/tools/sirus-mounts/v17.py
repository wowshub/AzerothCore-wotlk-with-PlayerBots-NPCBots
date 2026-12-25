import os,hashlib,collections
from sm_common import *
R='D:/000rebornWOW/000RebornWOWHighForkPRO/000Ascendupdate/000Ascendupdate20261224/'
OUT=R+'claudefix_20261224_阶段BIGFIX1A_V17_飞行坐骑展翅与上游坐骑声音_Claude/'
print('FTL from',osrc('DBFilesClient\\FootstepTerrainLookup.dbc'),'SE from',osrc('DBFilesClient\\SoundEntries.dbc'))
SEs=sirdbc('SoundEntries'); SEd=odbc('SoundEntries'); FTs=DBC(sfind('DBFilesClient\\FootstepTerrainLookup.dbc')); FTd=odbc('FootstepTerrainLookup')
csd=odbc('CreatureSoundData')
sc=sirdbc('CreatureSoundData')
used=set()
for k,r in csd.idx.items():
    s=sc.idx.get(k-9500000) if k>=9500000 else None
    if s and s[9] and not r[9]: used.add(s[9])
have={r[1] for r in FTd.idx.values()}
need=[]
files={}; notes=collections.Counter(); problems=[]; se_map={}
def put(p,data): files[p.replace('/','\\')]=data
def se_strs(r): return (SEs.S(r[2]),tuple(SEs.S(r[k]) for k in range(3,13)),SEs.S(r[23]))
def se_for(sid):
    if not sid: return 0
    if sid in se_map: return se_map[sid]
    r=SEs.idx.get(sid)
    if r is None: se_map[sid]=sid if sid in SEd.idx else 0; return se_map[sid]
    # already ported in V4?
    if 9600000+sid in SEd.idx: se_map[sid]=9600000+sid; return se_map[sid]
    o=SEd.idx.get(sid)
    if o is not None and (SEd.S(o[2]),tuple(SEd.S(o[k]) for k in range(3,13)),SEd.S(o[23]))==se_strs(r): se_map[sid]=sid; return sid
    name,fl,dirb=se_strs(r); ship=[]; rename=False
    for f in fl:
        if not f: continue
        p=dirb+'\\'+f; sd=sfind(p)
        if sd is None: problems.append(('sound file missing',p)); continue
        od=oget(p)
        if od is None: ship.append((p,sd))
        elif hashlib.md5(od).digest()!=hashlib.md5(sd).digest(): rename=True; ship.append((p,sd))
    if rename:
        ndir=dirb+'_sir'
        for f in fl:
            if f and sfind(dirb+'\\'+f): put(ndir+'\\'+f,sfind(dirb+'\\'+f)); notes['sound _sir']+=1
    else:
        ndir=dirb
        for p,sd in ship: put(p,sd); notes['sound new']+=1
    nid=9600000+sid; row=list(r); row[0]=nid; row[2]=SEd.addstr(name)
    for k in range(3,13): row[k]=SEd.addstr(fl[k-3]) if fl[k-3] else 0
    row[23]=SEd.addstr(ndir); SEd.add(row); se_map[sid]=nid; return nid
import struct,json,re,shutil
from fly1 import MOVE,STAT,seqs,models
CDI=odbc('CreatureDisplayInfo'); CMD=odbc('CreatureModelData'); CSD=csd; SP=odbc('Spell'); SV=odbc('SpellVisual'); SK=odbc('SpellVisualKit')
SC=sc
# ---- csd porting
needfoot=set(); ported=[]
def port_csd(s):
    if s in CSD.idx: return s
    if 9500000+s in CSD.idx: return 9500000+s
    r=SC.idx.get(s)
    if not r: return 0
    row=list(r); row[0]=9500000+s
    for k in range(1,len(row)):
        if k==9:
            if row[k]: needfoot.add(row[k])
            continue
        if row[k]: row[k]=se_for(row[k])
    CSD.add(row); ported.append(s); return row[0]
# 1) CMD sound fix for every CMD used by Sirus mounts (850000+) and MPACK displays
sql=open(R+'../000Ascendupdate20261221/claudefix_20261221_阶段MPACK1A_V1_补充211个坐骑_Claude/05_SQL/01_world库_坐骑.sql',encoding='utf-8').read()
disp={int(a):int(b) for a,b in re.findall(r"VALUES \((96\d{4}),0,(\d+),",sql)}
print('mpack creatures',len(disp))
cmdfix=[]
def fixcmd(did):
    d=CDI.idx.get(did)
    if not d: return None
    m=CMD.idx.get(d[1])
    if not m: return None
    s=m[13]
    if s:
        n=port_csd(s)
        if n and n!=s: m[13]=n; cmdfix.append((d[1],s,n))
    return m
o=json.load(open('sm_out.json',encoding='utf-8'))
for x in o:
    if not x['pet']: fixcmd(850000+x['i'])
for c,d in disp.items(): fixcmd(d)
print('csd ported',ported,'cmd repointed',len(cmdfix))
# 2) summon sound for MPACK spells
newkit={}; sl=[]
for c,d in sorted(disp.items()):
    spell=9800000+(c-960000); a=SP.idx.get(spell)
    if not a: continue
    dd=CDI.idx.get(d); m=CMD.idx.get(dd[1]) if dd else None
    snd=0
    if m and m[13] and m[13] in CSD.idx:
        cr=CSD.idx[m[13]]
        for k in (10,13,14,3):
            if cr[k]: snd=cr[k]; break
    base=SV.idx[a[131]]; bk=SK.idx[base[2]]
    key=(a[131],snd)
    if key not in newkit:
        nk=list(bk); nk[0]=9400000+len(newkit); nk[15]=snd; SK.add(nk)
        nv=list(base); nv[0]=nk[0]; nv[2]=nk[0]; SV.add(nv); newkit[key]=nv[0]
    a[131]=newkit[key]; sl.append((spell,disp and c,snd))
print('mpack spells updated',len(sl),'silent',sum(1 for x in sl if not x[2]))
# 3) footsteps for newly ported csd
have={r[1] for r in FTd.idx.values()}
nrows=0
for r in sorted(FTs.idx.values(),key=lambda r:r[0]):
    if r[1] in needfoot and r[1] not in have and 9700000+r[0] not in FTd.idx:
        row=list(r); row[0]=9700000+r[0]; row[3]=se_for(r[3]); row[4]=se_for(r[4]); FTd.add(row); nrows+=1
print('FTL rows',nrows)
# 4) flying fix
def cpseq(b,src,tgt,nB,oB,oSeq):
    def cp(base):
        it,gs,nT,oT,nV,oV=struct.unpack_from('<HhIIII',b,base)
        if gs!=-1: return
        if nT>max(src,tgt): b[oT+tgt*8:oT+tgt*8+8]=b[oT+src*8:oT+src*8+8]
        if nV>max(src,tgt): b[oV+tgt*8:oV+tgt*8+8]=b[oV+src*8:oV+src*8+8]
    for bi in range(nB):
        for tr in range(3): cp(oB+bi*88+16+tr*20)
    for hoff,esz,offs in ((0x48,40,(0,20)),(0x58,20,(0,)),(0x60,60,(0,20,40))):
        cnt,ofs=struct.unpack_from('<II',b,hoff)
        for e in range(cnt):
            for to in offs: cp(ofs+e*esz+to)
    cnt,ofs=struct.unpack_from('<II',b,0x100)
    for e in range(cnt):
        base=ofs+e*36+24
        it,gs,nT,oT=struct.unpack_from('<HhII',b,base)
        if gs!=-1: continue
        if nT>max(src,tgt): b[oT+tgt*8:oT+tgt*8+8]=b[oT+src*8:oT+src*8+8]
    rec=bytes(b[oSeq+src*64:oSeq+src*64+64]); o=oSeq+tgt*64
    keep=bytes(b[o:o+4]); b[o:o+64]=rec; b[o:o+4]=keep
    struct.pack_into('<hH',b,o+60,-1,tgt)
LEVEL={1532,1533,1722,1724,1524,234,364,556,558,233,560}
PROT=MOVE|STAT|{5,143,187,42,41}
def flyfix(orig):
    b=bytearray(orig); nSeq,oSeq=struct.unpack_from('<II',b,28); nB,oB=struct.unpack_from('<II',b,44)
    rec=[struct.unpack_from('<HHIfI',b,oSeq+i*64) for i in range(nSeq)]
    emb=lambda i: bool(rec[i][4]&0x20)
    def find(id_): 
        for i,r in enumerate(rec):
            if r[0]==id_ and r[1]==0 and emb(i): return i
    flap=find(42); idle=find(41)
    if flap is None: return None,'no42'
    if idle is None: idle=flap
    n=0
    for i,r in enumerate(rec):
        if emb(i): continue
        if r[0] in MOVE: cpseq(b,flap,i,nB,oB,oSeq); n+=1
        elif r[0] in STAT: cpseq(b,idle,i,nB,oB,oSeq); n+=1
    have_level=any(r[0] in LEVEL for r in rec)
    added=0
    if not have_level:
        cand=[i for i,r in enumerate(rec) if not emb(i) and r[0] not in PROT]
        if cand:
            i=cand[0]; struct.pack_into('<H',b,oSeq+i*64,234); cpseq(b,flap,i,nB,oB,oSeq); added=1; n+=1
    return (bytes(b) if n else None),(n,added,have_level)
fr=[]; ffiles={}
for low,(p,zh) in models().items():
    orig=oget(p); new,info=flyfix(orig)
    fr.append((zh,p.split('\\')[-1],info))
    if new: ffiles[p]=(new,orig)
print('fly models fixed',len(ffiles),'of',len(fr)); 
for x in fr:
    if not (isinstance(x[2],tuple) and x[2][0]): print('  unchanged',x)
print('no level carried & added slot:',[x[0] for x in fr if isinstance(x[2],tuple) and x[2][1]])
print('no level & no slot:',[x[0] for x in fr if isinstance(x[2],tuple) and not x[2][2] and not x[2][1]])
# ---- write
V16=R+'claudefix_20261224_阶段BIGFIX1A_V16_补全脚步声编号_Claude/'
shutil.copytree(V16+'01_导入Patch-ZD',OUT+'01_导入Patch-ZD',dirs_exist_ok=True)
os.makedirs(OUT+'99_撤销/DBFilesClient',exist_ok=True)
for nm,T in (('FootstepTerrainLookup',FTd),('SoundEntries',SEd),('CreatureSoundData',CSD),('CreatureModelData',CMD),('SpellVisual',SV),('SpellVisualKit',SK),('Spell',SP)):
    open(OUT+'01_导入Patch-ZD/DBFilesClient/'+nm+'.dbc','wb').write(T.dump())
    open(OUT+'99_撤销/DBFilesClient/'+nm+'.dbc','wb').write(oget('DBFilesClient\\'+nm+'.dbc'))
for p,d in files.items():
    f=OUT+'01_导入Patch-ZD/'+p.replace('\\','/'); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(d)
for p,(new,orig) in ffiles.items():
    for d,data in (('01_导入Patch-ZD/',new),('99_撤销_原模型/',orig)):
        f=OUT+d+p.replace('.mdx','.m2').replace('\\','/'); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(data)
open(OUT+'上游坐骑召唤声清单.txt','w',encoding='utf-8').write('\n'.join(map(str,sl)))
