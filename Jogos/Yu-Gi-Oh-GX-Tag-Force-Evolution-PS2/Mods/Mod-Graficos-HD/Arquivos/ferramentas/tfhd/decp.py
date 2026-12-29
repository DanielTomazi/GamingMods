"""decodifica GIM do PSP (desfaz swizzle; inclui DXT)"""
import numpy as np
BP={0:16,1:16,2:16,3:32,4:4,5:8}
def unsw(d,bpl,h):
    H=(h+7)//8*8; b=bpl//16
    a=np.frombuffer(d[:bpl*H].ljust(bpl*H,b'\0'),'u1').reshape(H//8,b,8,16)
    return a.transpose(0,2,1,3).reshape(H,bpl)[:h]
def pal(p,n):
    d=p['dados']
    if p['fmt']==3: q=np.frombuffer(d[:n*4].ljust(n*4,b'\0'),'u1').reshape(n,4)
    else: q=c16(np.frombuffer(d[:n*2].ljust(n*2,b'\0'),'<u2'),p['fmt'])
    return q
def c16(v,f):
    v=v.astype(int); e=lambda x,b:(x*255//((1<<b)-1))
    if f==0: r=[e(v&31,5),e(v>>5&63,6),e(v>>11,5),0*v+255]
    elif f==1: r=[e(v&31,5),e(v>>5&31,5),e(v>>10&31,5),(v>>15)*255]
    else: r=[e(v>>s&15,4) for s in(0,4,8,12)]
    return np.stack(r,-1).astype('u1')
def dxt(d,w,h,f):
    bw,bh=w//4,h//4; T=8 if f==8 else 16
    n=bw*bh; a=np.frombuffer(d[:n*T].ljust(n*T,b'\0'),'u1').reshape(n,T)
    ix=a[:,0:4].copy().view('<u4')[:,0]; c0=a[:,4:6].copy().view('<u2')[:,0]; c1=a[:,6:8].copy().view('<u2')[:,0]
    def rgb(v): v=v.astype(int); return np.stack([(v>>11)*255//31,(v>>5&63)*255//63,(v&31)*255//31],-1)
    A,B=rgb(c0),rgb(c1); g=(c0>c1)[:,None]|(f!=8)
    C=np.stack([A,B,np.where(g,(2*A+B)//3,(A+B)//2),np.where(g,(A+2*B)//3,0)],1)
    I=np.stack([ix>>(2*k)&3 for k in range(16)],1).astype(int)
    px=C[np.arange(n)[:,None],I]; al=np.where((~g)&(I==3),0,255)
    o=np.concatenate([px,al[...,None]],2).reshape(bh,bw,4,4,4).transpose(0,2,1,3,4).reshape(h,w,4)
    return o.astype('u1')
def rgba(i,p):
    w,h,f=i['w'],i['h'],i['fmt']
    if f>=8: return dxt(i['dados'],w,h,f)
    bpl=(w*BP[f]//8+i['pa']-1)//i['pa']*i['pa']
    if i['ordem']==1:
        bpl=(bpl+15)//16*16; b=unsw(i['dados'],bpl,h)
    else: b=np.frombuffer(i['dados'][:bpl*h].ljust(bpl*h,b'\0'),'u1').reshape(h,bpl)
    if f==5: return pal(p,256)[b][:,:w]
    if f==4: return pal(p,16)[np.stack([b&15,b>>4],2).reshape(h,-1)][:,:w]
    if f==3: return b.reshape(h,-1,4)[:,:w]
    return c16(b.reshape(h,-1,2).copy().view('<u2')[...,0],f)[:,:w]
