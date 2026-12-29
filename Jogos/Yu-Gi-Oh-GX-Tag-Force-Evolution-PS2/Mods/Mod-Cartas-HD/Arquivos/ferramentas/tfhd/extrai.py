"""todas as texturas GIM da ISO do PS2: [(caminho, imagem, paleta)]"""
import struct,zlib,re
from . import cfg,gimx
from .iso import arvore
U=struct.unpack_from
out=[]
def ehp(d):
    n,=U('<I',d,12); r=[]
    for i in range(n):
        no,do=U('<2I',d,16+8*i); e=d.index(b'\0',no); r.append((d[no:e].decode('latin1'),d[do:do+U('<I',d,e+1)[0]]))
    return r
def abre(c,d,nivel=0):
    if d[:4]==b'EHP\x03' and nivel<6:
        try: L=ehp(d)
        except Exception as ex: print('ehp ruim',c,ex); return
        for n,x in L: abre(c+'|'+n,x,nivel+1)
        return
    if d[:2]==b'\x1f\x8b':
        try: abre(c,zlib.decompress(d,31),nivel+1)
        except Exception as ex: print('gz ruim',c,ex)
        return
    ps=[m.start() for m in re.finditer(rb'MIG\.00\.1',d)]
    for k,p in enumerate(ps):
        f=ps[k+1] if k+1<len(ps) else len(d)
        g=gimx.ler(d[p:f])
        if g: out.append((c+('' if p==0 else f'@{p:x}'),)+g)
        else: print('gim ruim',c,hex(p))
def tudo():
    if out: return out
    f=open(cfg.PS2,'rb')
    for n,(a,s) in sorted(arvore(cfg.PS2).items()):
        if '/MOVIE/' in n or n.endswith(('BGM.BIN','.PSS')) or 'UPDATE' in n: continue
        f.seek(a*2048); abre(n,f.read(s))
    return out
