import struct,sys,pickle,collections
sys.stdout.reconfigure(encoding='utf-8')
b=open(r'D:/game/sirus wow/World of Warcraft Sirus/Cache/WDB/ruRU/creaturecache.wdb','rb').read()
print(b[:4],struct.unpack_from('<IIII',b,4))
pos=24; cre={}
while pos+8<=len(b):
    entry,size=struct.unpack_from('<II',b,pos); pos+=8
    if entry==0 or size==0: continue
    rec=b[pos:pos+size]; pos+=size
    # strings: 4 names, subname, iconname
    p=0; strs=[]
    for i in range(6):
        e=rec.index(b'\0',p); strs.append(rec[p:e].decode('utf8','ignore')); p=e+1
    typeflags,ctype,family,rank,k1,k2,d1,d2,d3,d4=struct.unpack_from('<IIIIIIIIII',rec,p)
    cre[entry]=dict(name=strs[0],sub=strs[4],displays=[x for x in (d1,d2,d3,d4) if x],ctype=ctype,family=family)
print(len(cre)); 
for k in list(cre)[:5]: print(k,cre[k])
pickle.dump(cre,open('wdb_creatures.pkl','wb'))
# coverage of store spells
D=pickle.load(open('ssd.pkl','rb'))
SB=r'D:/game/sirus wow/World of Warcraft Sirus/dbc/Spell.dbc'
d=open(SB,'rb').read(); c,f,rs,ss=struct.unpack('<4xIIII',d[:20])
rows={}
for i in range(c):
    v=struct.unpack('<%dI'%f,d[20+i*rs:20+(i+1)*rs]); rows[v[0]]=v
cov=collections.Counter(); miss=[]
for e in D['entries']:
    if e['catName'] not in ('Транспорт','Спутники'): continue
    for p in e['products']:
        v=rows.get(p['spellID'])
        if not v: continue
        ent=[v[110+i] for i in range(3) if v[71+i] in (6,28) and (v[95+i]==78 or v[71+i]==28) and v[110+i]]
        if not ent: cov[e['catName']+' noentry']+=1; continue
        cov[e['catName']+(' in_wdb' if ent[0] in cre else ' not_in_wdb')]+=1
print(cov)
