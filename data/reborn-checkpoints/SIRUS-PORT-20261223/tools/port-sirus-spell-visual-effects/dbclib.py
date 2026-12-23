import struct
class DBC:
    def __init__(self,data=None):
        self.recs=[]; self.strs=bytearray(b'\0'); self._smap={'':0}; self.f=0
        if data:
            c,f,rs,ss=struct.unpack('<4xIIII',data[:20]); self.f=f
            sb=20+c*rs; self.strs=bytearray(data[sb:sb+ss])
            for i in range(c): self.recs.append(list(struct.unpack('<%dI'%f,data[20+i*rs:20+(i+1)*rs])))
            self.idx={r[0]:r for r in self.recs}
        else: self.idx={}
    def S(self,o):
        e=self.strs.index(b'\0',o); return bytes(self.strs[o:e]).decode('utf8','ignore')
    def addstr(self,s):
        if not s: return 0
        b=s.encode('utf8')
        k=bytes(b)
        if k in self._smap: return self._smap[k]
        o=len(self.strs); self.strs+=b+b'\0'; self._smap[k]=o; return o
    def add(self,row):
        assert len(row)==self.f; self.recs.append(row); self.idx[row[0]]=row
    def dump(self):
        out=bytearray(b'WDBC'+struct.pack('<IIII',len(self.recs),self.f,self.f*4,len(self.strs)))
        for r in self.recs: out+=struct.pack('<%dI'%self.f,*r)
        out+=self.strs; return bytes(out)
