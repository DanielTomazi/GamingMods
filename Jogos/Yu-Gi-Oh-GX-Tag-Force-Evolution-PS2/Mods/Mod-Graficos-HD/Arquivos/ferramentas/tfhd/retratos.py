from .cena import *
import time
from . import cfg,saida,ampliar,gimx
TAB=json.load(open(os.path.join(cfg.AQUI,'tabelas.json'),encoding='utf-8')); PK=TAB['psp']
def desp(p): # premult -> normal
    a=p[...,3:]; return np.concatenate([np.where(a>1e-3,p[...,:3]/np.maximum(a,1e-3),0),a],2)
def lepac(f):
    a=cv2.imdecode(np.fromfile(T+f,'u1'),cv2.IMREAD_UNCHANGED)
    if a.ndim==2: a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGRA)
    if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255,'u1')])
    return a[...,[2,1,0,3]]
AJ=[]
def ecc(alvo,lo):
    m=(lo[...,4]>.99); m=cv2.erode(m.astype('u1'),np.ones((5,5),'u1'),borderValue=1)*(alvo[...,3]>.9)
    if m.mean()<.12: return None
    cz=lambda x:(x[...,:3]@np.float32([.3,.59,.11])+.5*(x[...,3])).astype(np.float32)
    a,b=cz(alvo),cz(lo); d0=(np.abs(alvo-lo[...,:4]).mean(2)*m).sum()/m.sum(); best=None
    for modo in (cv2.MOTION_TRANSLATION,cv2.MOTION_AFFINE):
        if modo==cv2.MOTION_AFFINE and min(a.shape)<128: continue
        try: _,E=cv2.findTransformECC(a,b,np.eye(2,3,dtype=np.float32),modo,(3,80,1e-5),m,3)
        except cv2.error: continue
        h,w=a.shape; cant=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1.]]); 
        if np.abs(cant@E.T-cant[:,:2]).max()>4: continue
        q=cv2.warpAffine(lo[...,:4],E,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); d=(np.abs(alvo-q).mean(2)*m).sum()/m.sum()
        if d<d0*.985: d0,best=d,E
    AJ.append(None if best is None else best.round(3).tolist()); return best
K=4; OX,OY=60,60; W,H=600,400  # margem da cena PSP
falta=[]
def gera(n,a,b,cam,G,rel,mod='graficos',cat='personagens'):
    A,B=Bust(a,1),Bust(b,0); hd={}
    def tex(t):
        if t not in hd:
            f=PK.get(cam+'|'+t+'.gim')
            if f is None: falta.append(cam+'|'+t); q=ampliar.x4a(desp(B.tex(t)).astype(np.float32)); hd[t]=pm((q*255),255)
            else: hd[t]=pm(lepac(f).astype(np.float32),255)
        return hd[t]
    C={}
    def comp(fb,fm):
        if (fb,fm) not in C:
            c=np.zeros((H*K,W*K,4),np.float32); r=np.zeros((H*K,W*K),np.float32)
            for m,f in(('body',fb),('mouth',fm)):
                if m not in B.e: continue
                for t,uv,xy,al,dp in B.quads(m,f):
                    pinta(c,tex(t),uv,xy,K,(-OX,-OY)); (x0,y0),(x1,y1)=((xy.min(0)+[OX,OY])*K).round().astype(int),((xy.max(0)+[OX,OY])*K).round().astype(int); r[max(y0,0):y1,max(x0,0):x1]=1
            C[fb,fm]=np.dstack([c,r]); 
            if len(C)>4: C.pop(next(iter(C)))
        return C[fb,fm]
    feito=set(); ruim=0
    for m in A.e:
        for f in range(A.e[m].frames):
            for t,uv,xy,al,dp in A.quads(m,f):
                if t in feito: continue
                feito.add(t); o=desp(A.tex(t)).astype(np.float32); h,w=o.shape[:2]
                c=comp(f if m=='body' else 0, f if m=='mouth' else 0)
                M=aff(uv,xy,w,h) # texel->cena PS2
                S=np.array([[1/G[0],0,-G[2]/G[0]],[0,1/G[1],-G[3]/G[1]],[0,0,1]]); Q=S@np.vstack([M,[0,0,1]])
                # pixel hd p -> texel (p+.5)/4 -> cena psp -> pixel da composicao
                P=np.array([[1/K,0,.5/K],[0,1/K,.5/K],[0,0,1]]); R=np.array([[K,0,OX*K-.5],[0,K,OY*K-.5],[0,0,1]])
                Z=(R@Q@P)[:2]
                fw=lambda v,fl:cv2.warpAffine(v,Z,(w*K,h*K),flags=fl|cv2.WARP_INVERSE_MAP); g=np.dstack([fw(c[...,:4],cv2.INTER_CUBIC),fw(c[...,4],cv2.INTER_LINEAR)])
                ajusta=ecc(A.tex(t),cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA))
                if ajusta is not None: # ajuste em texels: amostra em p' = E p
                    E_=np.vstack([ajusta,[0,0,1]]); U_=np.array([[K,0,K*.5-.5],[0,K,K*.5-.5],[0,0,1]]); Z=(np.vstack([Z,[0,0,1]])@U_@E_@np.linalg.inv(U_))[:2]
                    g=np.dstack([fw(c[...,:4],cv2.INTER_CUBIC),fw(c[...,4],cv2.INTER_LINEAR)])
                cob=(g[...,4]>.999).astype(np.float32); g=np.clip(g[...,:4],0,1); g[...,:3]=np.minimum(g[...,:3],g[...,3:])
                lo=cv2.resize(np.dstack([g,cob]),(w,h),interpolation=cv2.INTER_AREA)
                ker=np.ones((3,3),'u1'); ab=lambda x:cv2.dilate(cv2.erode(x.astype('u1'),ker),ker)
                a0=o[...,3]; furo=ab((a0<.1)&(lo[...,3]>.9)&(lo[...,4]>.99)); sobra=ab((a0>.9)&(lo[...,3]<.1))
                cb=cob*(1-cv2.resize(cv2.dilate(sobra,ker),(w*K,h*K),interpolation=cv2.INTER_NEAREST))
                fe=9; cb=cv2.blur(cv2.erode(cb,np.ones((fe*2+1,)*2),borderValue=1),(fe,fe))[...,None]
                if cb.min()<.999:
                    u=ampliar.x4a(o); u=np.concatenate([u[...,:3]*u[...,3:],u[...,3:]],2); g=g*cb+u*(1-cb)
                furo=cv2.erode(furo,ker,borderValue=1); g*=(1-cv2.resize(furo,(w*K,h*K),interpolation=cv2.INTER_NEAREST))[...,None]
                e=float(np.abs(cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA)-A.tex(t)).mean()); rel.append((e,n,t))
                if e>.1: u=ampliar.x4a(o); g=np.concatenate([u[...,:3]*u[...,3:],u[...,3:]],2)   # encaixe falhou: so amplia
                g=g*(ampliar.limpa(np.ones(g.shape[:2],np.float32),o[...,3]))[...,None]; i,p=gimx.ler(a[t+'.gim']); saida.grava(mod,cat,i,p,np.dstack([ampliar.sangra(desp(g)[...,:3],g[...,3],6),g[...,3]]),n+'|'+t)
    return feito
def retratos():
    t0=time.time(); P=pacotes()
    for k,(n,(a,b,c)) in enumerate(P.items()): gera(n,a,b,c,TAB['encaixe'][n],[]); print(f'retratos {k+1}/{len(P)} {time.time()-t0:.0f}s',flush=True)
