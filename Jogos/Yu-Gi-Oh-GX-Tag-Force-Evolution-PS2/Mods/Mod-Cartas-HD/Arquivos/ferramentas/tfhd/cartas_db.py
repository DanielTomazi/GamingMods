from . import cfg
from .pega import *; import numpy as np,collections
_c=None
def db():
    global _c
    if _c: return _c
    t=arvore(I2); k='UMD/DUELSYS/CI_ENG.EHP'
    e=ehp(arq(I2,k)); g=lambda s:gz([v for n,v in e.items() if n.upper().startswith(s)][0])
    P=np.frombuffer(g('CARD_PROP'),'<u8'); N=g('CARD_NAME'); X=np.frombuffer(g('CARD_INDX'),'<u4').reshape(-1,2); r={}
    for i,v in enumerate(P):
        v=int(v); hi=v>>32; b=N[X[i][0]:X[i+1][0]] if i+1<len(X) else b''
        r[v&0x1fff]=dict(atk=v>>13&0x1ff,df=v>>22&0x1ff,attr=hi&15,kind=hi>>4&15,nivel=hi>>8&15,p5=hi>>12&7,tipo=hi>>15&31,p6=hi>>20&7,b7=hi>>24&255,nome=b.decode('utf-16le','replace').split('\0')[0])
    _c=r; return r
