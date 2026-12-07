import struct,subprocess,sys,os,hashlib
def dbc(p):
    b=open(p,'rb').read();c,f,rs,ss=struct.unpack_from('<4I',b,4);return b,c,f,rs
b,c,f,rs=dbc('c_idi.dbc');st=b[20+c*rs:];R={}
for i in range(c):
    r=struct.unpack_from('<%dI'%f,b,20+i*rs);m=sum(1<<k for k in range(8) if r[15+k] and st[r[15+k]])
    R[r[0]]=m
S=r"D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261201Ascend\Data\dbc"
b2,c2,f2,rs2=dbc(os.path.join(S,'Item.dbc'));ids={struct.unpack_from('<I',b2,20+i*rs2+20)[0] for i in range(c2)}
q="select distinct displayid from item_template where inventorytype in (3,4,5,6,7,8,9,10,16,19,20);"
o=subprocess.run([sys.executable,'db.py'],input=q,capture_output=True,text=True,timeout=60)
assert o.returncode==0
ids|={int(x) for x in o.stdout.split() if x.isdigit()}
new={i:R[i] for i in ids if R.get(i)}
assert 0<len(new)<=65536 and all(0<v<256 for v in new.values())
out=struct.pack('<III',0x56434253,1,len(new))+b''.join(struct.pack('<II',i,new[i]) for i in sorted(new))
open('dk/EsteriaDrakonidCoverage.bin','wb').write(out)
old=open('dk/Patch-YB.mpq__EsteriaDrakonidCoverage.bin','rb').read();n=struct.unpack_from('<I',old,8)[0]
O=dict(struct.unpack_from('<II',old,12+8*i) for i in range(n))
print('new entries',len(new),'bytes',len(out),'sha',hashlib.sha256(out).hexdigest()[:16],'old sha',hashlib.sha256(old).hexdigest()[:16])
names="ArmU ArmL Hand TorsoU TorsoL LegU LegL Foot".split()
txt=lambda m:'+'.join(x for i,x in enumerate(names) if m>>i&1) or '无'
for label,gear in (('druid T14',(111909,111907,111904,111903)),('rogue? 109505',(109505,109508))):
    a=bb=0
    for g in gear:a|=O.get(g,0);bb|=new.get(g,0)
    print(label,'old:',txt(a),'| new:',txt(bb),'| listed',[g in new for g in gear])
