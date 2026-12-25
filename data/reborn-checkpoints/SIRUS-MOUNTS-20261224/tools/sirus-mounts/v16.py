import os,hashlib,collections
from sm_common import *
R='D:/000rebornWOW/000RebornWOWHighForkPRO/000Ascendupdate/000Ascendupdate20261224/'
OUT=R+'claudefix_20261224_阶段BIGFIX1A_V16_补全脚步声编号_Claude/'
print('FTL from',osrc('DBFilesClient\\FootstepTerrainLookup.dbc'),'SE from',osrc('DBFilesClient\\SoundEntries.dbc'))
SEs=sirdbc('SoundEntries'); SEd=odbc('SoundEntries'); FTs=DBC(sfind('DBFilesClient\\FootstepTerrainLookup.dbc')); FTd=odbc('FootstepTerrainLookup')
csd=odbc('CreatureSoundData')
sc=sirdbc('CreatureSoundData')
used=set()
for k,r in csd.idx.items():
    s=sc.idx.get(k-9500000) if k>=9500000 else None
    if s and s[9] and not r[9]: used.add(s[9])
have={r[1] for r in FTd.idx.values()}
need=sorted(u for u in used if u not in have)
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
nrows=0
for r in sorted(FTs.idx.values(),key=lambda r:r[0]):
    if r[1] in need and 9700000+r[0] not in FTd.idx:
        row=list(r); row[0]=9700000+r[0]
        row[3]=se_for(r[3]); row[4]=se_for(r[4]); FTd.add(row); nrows+=1
fixed=0
for k,r in csd.idx.items():
    s=sc.idx.get(k-9500000) if k>=9500000 else None
    if s and s[9] and not r[9]: r[9]=s[9]; fixed+=1
print('need',need,'FTL rows',nrows,'CSD fixed',fixed,dict(notes),len(files),'problems',problems[:5],len(problems))
import shutil
V15=R+'claudefix_20261224_阶段BIGFIX1A_V15_补脚步声表与召唤音效_Claude/'
shutil.copytree(V15+'01_导入Patch-ZD',OUT+'01_导入Patch-ZD',dirs_exist_ok=True)
os.makedirs(OUT+'99_撤销/DBFilesClient',exist_ok=True)
for nm,T in (('FootstepTerrainLookup',FTd),('SoundEntries',SEd),('CreatureSoundData',csd)):
    open(OUT+'01_导入Patch-ZD/DBFilesClient/'+nm+'.dbc','wb').write(T.dump())
for nm in ('FootstepTerrainLookup','SoundEntries','CreatureSoundData','CreatureModelData','SpellVisual','SpellVisualKit','Spell'):
    open(OUT+'99_撤销/DBFilesClient/'+nm+'.dbc','wb').write(open(V15+'99_撤销/DBFilesClient/'+nm+'.dbc','rb').read() if os.path.exists(V15+'99_撤销/DBFilesClient/'+nm+'.dbc') else oget('DBFilesClient\\'+nm+'.dbc'))
for p,d in files.items():
    f=OUT+'01_导入Patch-ZD/'+p.replace('\\','/'); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(d)
