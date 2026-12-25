import struct,json,os,hashlib
from sm_common import *
TRACKS=[(0x48,40,(0,20)),(0x58,20,(0,)),(0x60,60,(0,20,40))]   # header offset of count, element size, track offsets (M2Track)
def fix(orig):
    b=bytearray(orig); nSeq,oSeq=struct.unpack_from('<II',b,28); nB,oB=struct.unpack_from('<II',b,44)
    ids=[struct.unpack_from('<H',b,oSeq+i*64)[0] for i in range(nSeq)]
    vars_=[struct.unpack_from('<H',b,oSeq+i*64+2)[0] for i in range(nSeq)]
    runs=[i for i,x in enumerate(ids) if x==5 and vars_[i]==0]
    if not runs: return None,[],0
    run=runs[0]
    tg=[i for i,x in enumerate(ids) if x in (143,187) and not struct.unpack_from('<I',b,oSeq+i*64+12)[0]&0x20]
    if not tg: return None,[],0
    rs=bytes(b[oSeq+run*64:oSeq+run*64+64]); n=0
    def cp(base):
        nonlocal n
        it,gs,nT,oT,nV,oV=struct.unpack_from('<HhIIII',b,base)
        if gs!=-1: return
        for t in tg:
            if nT>max(run,t): b[oT+t*8:oT+t*8+8]=b[oT+run*8:oT+run*8+8]; n+=1
            if nV>max(run,t): b[oV+t*8:oV+t*8+8]=b[oV+run*8:oV+run*8+8]
    for t in tg:
        o=oSeq+t*64; sid=bytes(b[o:o+2]); b[o:o+64]=rs; b[o:o+2]=sid; b[o+2:o+4]=b'\0\0'
    for bi in range(nB):
        for tr in range(3): cp(oB+bi*88+16+tr*20)
    for hoff,esz,offs in TRACKS:
        cnt,ofs=struct.unpack_from('<II',b,hoff)
        for e in range(cnt):
            for to in offs: cp(ofs+e*esz+to)
    cnt,ofs=struct.unpack_from("<II",b,0x100)   # events: timestamps-only track at +24
    for e in range(cnt):
        base=ofs+e*36+24
        it,gs,nT,oT=struct.unpack_from('<HhII',b,base)
        if gs!=-1: continue
        for t in tg:
            if nT>max(run,t): b[oT+t*8:oT+t*8+8]=b[oT+run*8:oT+run*8+8]; n+=1
    return bytes(b),tg,n
if __name__=='__main__':
    o=json.load(open('sm_out.json',encoding='utf-8'))
    cd=DBC(oget('DBFilesClient\\CreatureDisplayInfo.dbc')); cm=DBC(oget('DBFilesClient\\CreatureModelData.dbc'))
    models={}
    for x in o:
        if x['pet']: continue
        r=cd.idx[850000+x['i']]; p=cm.S(cm.idx[r[1]][2]); models[p.lower().replace('.mdx','.m2')]=p
    print(len(models),'mount models')
    R='D:/000rebornWOW/000RebornWOWHighForkPRO/000Ascendupdate/000Ascendupdate20261224/'
    V13=R+'claudefix_20261224_阶段BIGFIX1A_V13诊断_跑步别名序列复制跑步数据_Claude/99_撤销_原模型/'
    OUT=R+'claudefix_20261224_阶段BIGFIX1A_V14_全部Sirus坐骑模型修正跑步别名序列_Claude/'
    rep=[]
    for low,p in sorted(models.items()):
        rel=p.replace('.mdx','.m2').replace('.MDX','.m2')
        base=V13+rel.replace('\\','/')
        orig=open(base,'rb').read() if os.path.isfile(base) else oget(rel)
        if orig is None: rep.append((rel,'MISSING')); continue
        new,tg,n=fix(orig)
        if new is None: rep.append((rel,'ok-no-change')); continue
        for d,data in (('01_导入Patch-ZD/',new),('99_撤销_原模型/',orig)):
            out=OUT+d+rel.replace('\\','/'); os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(data)
        rep.append((rel,'fixed',tg,n,osrc(rel)))
    import collections
    print(collections.Counter(r[1] for r in rep))
    open(OUT+'模型处理清单.txt','w',encoding='utf-8').write('\n'.join(map(str,rep)))
    for r in rep:
        if r[1]!='ok-no-change': print(r)
