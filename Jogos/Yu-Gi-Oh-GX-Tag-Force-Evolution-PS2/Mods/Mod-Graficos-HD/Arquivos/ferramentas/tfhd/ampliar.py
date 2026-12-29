"""Real-ESRGAN x4 anime (pesos oficiais) em PyTorch puro. x4(lista de arrays RGB float 0..1) """
from . import cfg
import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,os,cv2
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__()
        for i in range(5): setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1))
    def forward(s,x):
        l=[x]
        for i in range(4): l.append(F.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(l,1)),.2))
        return s.conv5(torch.cat(l,1))*.2+x
class RRDB(nn.Module):
    def __init__(s): super().__init__(); s.rdb1,s.rdb2,s.rdb3=RDB(),RDB(),RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s,nb=6):
        super().__init__(); C=lambda a,b:nn.Conv2d(a,b,3,1,1)
        s.conv_first=C(3,64); s.body=nn.Sequential(*[RRDB() for _ in range(nb)]); s.conv_body=C(64,64)
        s.conv_up1=C(64,64); s.conv_up2=C(64,64); s.conv_hr=C(64,64); s.conv_last=C(64,3)
    def forward(s,x):
        f=s.conv_first(x); f=f+s.conv_body(s.body(f)); L=lambda v:F.leaky_relu(v,.2)
        f=L(s.conv_up1(F.interpolate(f,scale_factor=2,mode='nearest'))); f=L(s.conv_up2(F.interpolate(f,scale_factor=2,mode='nearest')))
        return s.conv_last(L(s.conv_hr(f)))
_n=None
def net():
    global _n
    if _n is None:
        d=torch.load(cfg.PESOS,weights_only=True,map_location='cpu')
        _n=Net(); _n.load_state_dict(d.get('params_ema',d)); _n=_n.eval().cuda().half()
    return _n
@torch.no_grad()
def x4(L,borda=8,modo='reflect'):
    r=[]
    for a in L:
        a=np.ascontiguousarray(a[...,:3],np.float32); b=min(borda,a.shape[0]-1,a.shape[1]-1)
        t=torch.from_numpy(np.pad(a,((b,b),(b,b),(0,0)),modo)).permute(2,0,1)[None].cuda().half()
        o=net()(t)[0].clamp(0,1).float().permute(1,2,0).cpu().numpy(); o=o[4*b:o.shape[0]-4*b,4*b:o.shape[1]-4*b]
        # devolve as cores do original: a rede puxa quase-branco para branco
        h,w=a.shape[:2]; d=cv2.GaussianBlur(a-cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA),(0,0),1.2)
        r.append(np.clip(o+cv2.resize(d,(4*w,4*h),interpolation=cv2.INTER_LINEAR),0,1).astype(np.float32))
    return r
def sangra(rgb,al,n=8):
    """estende a cor para dentro do transparente (rgb nao premultiplicado, al 0..1)"""
    c=(rgb*al[...,None]).astype(np.float32); w=al.astype(np.float32); o=rgb.copy(); feito=al>.5
    for _ in range(n):
        c2,w2=cv2.blur(c,(3,3)),cv2.blur(w,(3,3)); v=(~feito)&(w2>1e-3); o[v]=c2[v]/w2[v][:,None]; c[v]=o[v]; w[v]=1; feito|=v
    return o
def limpa(A,al):
    """zera o alfa que surgiu onde o original e vazio (al: alfa original, em qualquer escala)"""
    m=cv2.dilate((al>0).astype('u1'),np.ones((5,5))).astype(np.float32); return A if m.min()>0 else A*cv2.resize(m,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_LINEAR)
def x4a(rgba):
    """RGBA float 0..1 nao premultiplicado -> 4x"""
    al=rgba[...,3]; rgb=sangra(rgba[...,:3],al); c,=x4([rgb])
    if al.min()>=.99: A=np.ones(c.shape[:2],np.float32)
    else: A=x4([np.repeat(al[...,None],3,2)])[0].mean(2)
    return np.dstack([c,limpa(A,al)])
