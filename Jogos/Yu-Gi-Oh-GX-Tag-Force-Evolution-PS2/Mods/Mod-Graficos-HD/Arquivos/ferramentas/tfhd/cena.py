"""cena 2D: desenha quads EHF; monta PSP em HD e recorta nas texturas do PS2"""
import numpy as np,struct,cv2,os,json
from .pega import *
from .ehf import Ehf
from . import cfg,gimx,dec,decp
T=cfg.PACOTE
def quads(e,L,f):
    """lista de (idx_tex, uv 4x2 0..1, xy 4x2 em pixels de cena, alfa)"""
    r=[]
    for me,A,dp,al in e.desenha(L,f):
        n=me[3]&0xffff; v=np.frombuffer(e.d[me[4]:me[4]+10*n],'<i2').reshape(n,5)
        uv=v[:,:2]/2047.; xy=(np.c_[v[:,2:4],np.ones(n)]@A[:2].T)/20
        r.append(((me[0]&0xffff)//16,uv,xy,al,dp))
    return r
def aff(uv,xy,w,h):
    """matriz 2x3 texel->cena"""
    s=np.c_[uv*[w,h],np.ones(len(uv))]; m,_,_,_=np.linalg.lstsq(s,xy,rcond=None); return m.T
def nomes(e):
    r=[]
    for i in range(e.tsz//16):
        b=e.d[e.tex+16*i:e.tex+16*i+16].split(b'\0')[0].decode(); r.append(b)
    return r
def pinta(C,tex,uv,xy,K,off=(0,0)):
    """compoe tex premult float na cena C (K px por unidade)"""
    h,w=tex.shape[:2]; m=aff(uv,xy,w,h); 
    # centro de texel
    A=np.array([[K*m[0,0],K*m[0,1],K*(m[0,2]-off[0])],[K*m[1,0],K*m[1,1],K*(m[1,2]-off[1])]])
    A[:,2]+=A[:,:2]@[.5,.5]-.5
    H,W=C.shape[:2]
    t=cv2.warpAffine(tex,A,(W,H),flags=cv2.INTER_CUBIC if K*m[0,0]>.9 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    q=np.zeros((H,W),np.float32); a,b=(xy.min(0)-off)*K,(xy.max(0)-off)*K
    x0,y0,x1,y1=[int(round(v)) for v in(*a,*b)]; q[max(y0,0):max(y1,0),max(x0,0):max(x1,0)]=1
    t=np.clip(t,0,1)*q[...,None]; C[:]=C*(1-t[...,3:])+t
def pm(a,mx): 
    x=a.astype(np.float32); al=np.clip(x[...,3:]/mx,0,1); return np.concatenate([x[...,:3]/255*al,al],2)
class Bust:
    def __init__(s,q,ps2):
        s.q=q; s.e={n:Ehf(q[n+'.ehf'],ps2) for n in('body','mouth') if n+'.ehf' in q}; s.fr={n:e.quadros() for n,e in s.e.items()}; s.nm={n:nomes(e) for n,e in s.e.items()}; s.g={}; s.ps2=ps2
    def tex(s,n):
        if n not in s.g:
            i,p=gimx.ler(s.q[n+'.gim']); a=(dec if s.ps2 else decp).rgba(i,p); s.g[n]=pm(a,127 if s.ps2 else 255)
        return s.g[n]
    def quads(s,n,f):
        f=min(f,s.e[n].frames-1); return [(s.nm[n][i],uv,xy,al,dp) for i,uv,xy,al,dp in quads(s.e[n],s.fr[n][f],f)]
    def cena(s,fb,fm,K,W,H,tex=None):
        C=np.zeros((H*K,W*K,4),np.float32)
        for n,f in(('body',fb),('mouth',fm)):
            if n not in s.e or f is None: continue
            for t,uv,xy,al,dp in s.quads(n,f): pinta(C,(tex or s.tex)(t),uv,xy,K)
        return C
def pacotes():
    P=ehp(arq(I2,'UMD/FIELD/BUSTUP.EHP')); t1=arvore(I1); r={}
    for n,d in P.items():
        c='PSP_GAME/USRDIR/field/bustup/'+n
        if c in t1: r[n]=(ehp(gz(d)),ehp(gz(arq(I1,c))),c)
    return r
