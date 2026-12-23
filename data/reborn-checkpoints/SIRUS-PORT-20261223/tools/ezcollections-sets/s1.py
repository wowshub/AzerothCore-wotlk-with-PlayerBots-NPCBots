import struct,collections,pickle
D='D:/000rebornWOW/000RebornWOWHighForkPRO/beascendserver/imrebornwowServer/Data/dbc/'
def load(n):
    d=open(D+n,'rb').read()
    c,f,rs,ss=struct.unpack('<4xIIII',d[:20]); return d,c,f,rs,ss
d,c,f,rs,ss=load('Spell.dbc'); print(c,f,rs)
fam={}
for i in range(c):
    r=d[20+i*rs:20+(i+1)*rs]; sid=struct.unpack_from('<I',r,0)[0]
    fam[sid]=struct.unpack_from('<I',r,208*4)[0]
cnt=collections.Counter(fam.values()); print(sorted(cnt.items())[:20])
d,c,f,rs,ss=load('ItemSet.dbc'); sb=20+c*rs
def S(o):
    e=d.index(b'\0',sb+o); return d[sb+o:e].decode('utf8','replace')
sets={}
for i in range(c):
    v=struct.unpack('<%dI'%(rs//4),d[20+i*rs:20+(i+1)*rs])
    sets[v[0]]=dict(name=S(v[1]),items=[x for x in v[18:35] if x],spells=[x for x in v[35:43] if x],skill=v[51])
res={}
for k,s in sets.items():
    fs=collections.Counter(fam.get(sp,-1) for sp in s['spells'])
    res[k]=fs
agg=collections.Counter()
for k,fs in res.items():
    nz=[x for x in fs if x>0]
    agg[tuple(sorted(set(nz)))]+=1
print(agg.most_common(25))
pickle.dump((sets,res),open('setfam.pkl','wb'))
