import ctypes,glob,os,struct
L=ctypes.CDLL(r'D:\_zsdc\pkg\StormLib.dll'); vp=ctypes.c_void_p
L.SFileOpenArchive.argtypes=[ctypes.c_wchar_p,ctypes.c_uint,ctypes.c_uint,vp]
L.SFileOpenFileEx.argtypes=[vp,ctypes.c_char_p,ctypes.c_uint,vp]
L.SFileHasFile.argtypes=[vp,ctypes.c_char_p]; L.SFileHasFile.restype=ctypes.c_bool
L.SFileGetFileSize.argtypes=[vp,vp]; L.SFileGetFileSize.restype=ctypes.c_uint
L.SFileReadFile.argtypes=[vp,vp,ctypes.c_uint,vp,vp]
L.SFileCloseFile.argtypes=[vp]
root=r'D:\game\sirus wow\World of Warcraft Sirus\Data'
def _key(f):
    b=os.path.basename(f).lower(); return (0 if b.startswith(('common','expansion','lichking')) else 1,b)
_fs=sorted(set(glob.glob(root+r'\*.[mM][pP][qQ]')),key=_key)+sorted(set(glob.glob(root+r'\ruRU\*.[mM][pP][qQ]')),key=lambda f:os.path.basename(f).lower())
sir=[]
for f in _fs:
    h=vp()
    if L.SFileOpenArchive(f,0,0x100,ctypes.byref(h)): sir.append((os.path.basename(f),h))
def sget(h,p):
    fh=vp()
    if not L.SFileOpenFileEx(h,p.encode(),0,ctypes.byref(fh)): return None
    n=L.SFileGetFileSize(fh,None); b=ctypes.create_string_buffer(n); r=ctypes.c_uint(); L.SFileReadFile(fh,b,n,ctypes.byref(r),None); L.SFileCloseFile(fh)
    return b.raw[:r.value]
def sfind(p):
    p=p.replace('/','\\')
    for _,h in reversed(sir):
        if L.SFileHasFile(h,p.encode()): return sget(h,p)
