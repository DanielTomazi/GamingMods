import numpy as np
sw=np.arange(256); sw=(sw&~0x18)|((sw&8)<<1)|((sw&16)>>1)
def paleta(i,p):
    n=256 if i['fmt']==5 else 16
    P=np.frombuffer(p['dados'][:n*4].ljust(n*4,b'\0'),'u1').reshape(n,4)
    return P[sw] if n==256 else P
def suave(P,I): 
    q=P.astype(int); q=q*(q[:,3:]>0); return np.abs(np.diff(q[I],axis=1)).mean()
def rgba(i,p,linear=False):
    w,h=i['w'],i['h']; d=i['dados']; a=i['pa']*(2 if i['fmt']==4 else 1 if i['fmt']==5 else 1); W0=w; w=(w+a-1)//a*a if i['fmt']!=3 else w
    if i['fmt']==3: return np.frombuffer(d[:w*h*4],'u1').reshape(h,w,4)
    if i['fmt']==5: I=np.frombuffer(d[:w*h].ljust(w*h,b'\0'),'u1').reshape(h,w)
    else:
        b=np.frombuffer(d[:w*h//2].ljust(w*h//2,b'\0'),'u1').reshape(h,w//2); I=np.stack([b&15,b>>4],2).reshape(h,w)
    P=paleta(i,p)
    if linear and i['fmt']==5: P=P[sw]
    return P[I][:,:W0]
