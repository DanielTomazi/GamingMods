"""le arquivos das ISOs e dos pacotes EHP"""
import struct,zlib
from .iso import arvore
from . import cfg
I2=cfg.PS2; I1=cfg.PSP
_t={}
def arq(iso,n):
    t=_t.setdefault(iso,arvore(iso)); a,s=t[n]; f=open(iso,'rb'); f.seek(a*2048); return f.read(s)
def ehp(d):
    U=struct.unpack_from; n,=U('<I',d,12); r={}
    for i in range(n):
        no,do=U('<2I',d,16+8*i); e=d.index(b'\0',no); r[d[no:e].decode('latin1')]=d[do:do+U('<I',d,e+1)[0]]
    return r
def gz(d): return zlib.decompress(d,31) if d[:2]==b'\x1f\x8b' else d
