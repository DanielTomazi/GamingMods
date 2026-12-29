"""Nome que o PCSX2 da a uma textura (TEX0Hash-CLUTHash-bits), calculado so com os dados do jogo."""
import numpy as np,xxhash
def _coluna(r0,passo,meia):
    """uma coluna da memoria do GS; a posicao de cada texel em T8/T4"""
    r0=np.array(r0); s=r0+1; sw=lambda v:v.reshape(-1,2,4)[:,::-1].reshape(-1)
    a=np.stack([r0,r0+passo,sw(s),sw(s)+passo,sw(r0)+meia,sw(r0)+meia+passo,s+meia,s+meia+passo]); return np.vstack([a,a+2*meia])
C32=np.array([[0,1,4,5,8,9,12,13],[2,3,6,7,10,11,14,15]])
TB={'32':np.vstack([C32+16*k for k in range(4)]),'8':_coluna([0,4,16,20,32,36,48,52,2,6,18,22,34,38,50,54],8,64),
    '4':_coluna([0,8,32,40,64,72,96,104,2,10,34,42,66,74,98,106,4,12,36,44,68,76,100,108,6,14,38,46,70,78,102,110],16,128)}; INV={}
for n,t in TB.items():
    q=np.empty(t.size,int); q[t.ravel()]=np.arange(t.size); INV[n]=q   # posicao na memoria -> posicao linear
sw=np.arange(256); sw=(sw&~0x18)|((sw&8)<<1)|((sw&16)>>1)
def l2(x): return max(0,(x-1).bit_length())
def blocos(I,n):
    """I: indices (h,w) ou (h,w) u32; bytes dos blocos em ordem"""
    bh,bw=TB[n].shape; h,w=I.shape
    B=I.reshape(h//bh,bh,w//bw,bw).transpose(0,2,1,3).reshape(-1,bh*bw)[:,INV[n]]
    if n=='4': B=(B[:,0::2]|(B[:,1::2]<<4)).astype('u1')
    return B.tobytes()
def tex0(fmt,I):
    h,w=I.shape; n={3:'32',5:'8',4:'4'}[fmt]; bh,bw=TB[n].shape
    if w<bw or h<bh: 
        # linhas de indices sem swizzle; em 32 bits, 4 bytes por texel
        return xxhash.xxh3_64_intdigest(I.tobytes())
    return xxhash.xxh3_64_intdigest(blocos(I,n))
def indices(img):
    """dados lineares -> matriz potencia de 2 (h,w)"""
    w,h=1<<l2(img['w']),1<<l2(img['h']); d=img['dados']
    if img['fmt']==3: return np.frombuffer(d[:w*h*4].ljust(w*h*4,b'\0'),'<u4').reshape(h,w)
    if img['fmt']==5: return np.frombuffer(d[:w*h].ljust(w*h,b'\0'),'u1').reshape(h,w)
    b=np.frombuffer(d[:w*h//2].ljust(w*h//2,b'\0'),'u1'); return np.stack([b&15,b>>4],1).reshape(h,w)
def paletas(fmt,pal,linear=False):
    d=pal['dados']; n=1024 if fmt==5 else 64; P=np.frombuffer(d[:n].ljust(n,b'\0'),'<u4')
    return P if fmt==4 or linear else P[sw]
def nome(img,pal,linear=False):
    f=img['fmt']; I=indices(img); h,w=I.shape; t=tex0(f,I); bits=l2(w)<<6|l2(h)<<10|{3:0,5:0x13,4:0x14}[f]
    if f==3: return '%x-%08x'%(t,bits)
    return '%x-%x-%08x'%(t,xxhash.xxh3_64_intdigest(paletas(f,pal,linear).tobytes()),bits)
