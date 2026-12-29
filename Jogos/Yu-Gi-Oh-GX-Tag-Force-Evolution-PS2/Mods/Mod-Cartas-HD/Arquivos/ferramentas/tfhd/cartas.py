"""Mod das cartas: recorta o pacote do PSP no layout do PS2"""
import numpy as np,cv2,os,struct
from .cip import Cip,rgba as crgba; from .cartas_db import db; from . import cfg,saida,ampliar,gimx,dec
from .pega import *
T=cfg.PACOTE+'cards/'
MOD='cartas'; K=4
def le(f):
    a=cv2.imdecode(np.fromfile(f,'u1'),cv2.IMREAD_UNCHANGED)
    if a.ndim==2: a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)
    if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255,'u1')])
    return a[...,[2,1,0,3]].astype(np.float32)/255
rs=lambda a,w,h:np.clip(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA if w<a.shape[1] else cv2.INTER_CUBIC),0,1)
arqv=lambda d,k:next((p for p in [T+f"{d}/{k[0]}{'' if k[1]==0 else chr(96+k[1])}.png"] if os.path.exists(p)),None)
# ---------------- molduras
def moldura(n):
    """moldura do pacote -> textura do PS2 (4x)"""
    # o jogo le cada pedaco ate um texel depois da borda (134 em vez de 133): com a imagem ampliada esse texel aparece,
    # entao cada pedaco e esticado ate cobrir tambem ele e nao sobra vao entre um pedaco e outro
    F=le(T+f'frame/{n}.png'); O=np.zeros((128*K,256*K,4),np.float32)
    def mapa(src,xs,xd,ys,yd,ox,oy):
        """xs,ys: pontos na origem (px); xd,yd: pontos no PS2 (texels, relativos)"""
        xd,yd=[[v*(e[-1]+1)/e[-1] for v in e] for e in(xd,yd)]
        w,h=int(round(xd[-1]*K)),int(round(yd[-1]*K))
        mx=np.interp((np.arange(w)+.5)/K,xd,xs)-.5; my=np.interp((np.arange(h)+.5)/K,yd,ys)-.5
        a=cv2.remap(src,np.tile(mx.astype(np.float32),(h,1)),np.tile(my.astype(np.float32)[:,None],(1,w)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        O[oy*K:oy*K+h,ox*K:ox*K+w]=a
    X=[0,14.5,32,52.5,380,399,416.5,432]; Xd=[0,4,10,15.5,117.5,123,129,133]
    mapa(F[:136,:432],X,Xd,[0,14.5,27.5,87,128,136],[0,4,10,29,42,45],0,0)
    mapa(F[256:424,:432],X,Xd,[0,6,26,137,153,168],[0,3.5,9,50,56,60],0,46)
    e=F[136:196,:312].transpose(1,0,2)[::-1]; d=F[196:256,:312].transpose(1,0,2)[::-1]  # faixa deitada -> em pe (fora fica a esquerda)
    L=[0,312]; Y=[0,104]
    mapa(e,[0,15,52,60],[0,4,15.5,18],L,Y,134,0); mapa(d,[0,8,45,60],[0,2.5,14,18],L,Y,153,0)
    O[...,3]=(O[...,3]>0)*1.; return O
CL={0:'normal',1:'effect',2:'fusion',3:'ritual',9:'token',13:'spell',14:'trap'}
MO={}
def mold(a):
    n=CL.get(a,'effect')
    if n not in MO: MO[n]=moldura(n)
    return MO[n]
def icones():
    A=le(T+'frame/icons_attribute_race.png'); r={}
    s=A.shape[1]/128
    # linha 5: luz trevas agua fogo terra vento magia; linha 6: armadilha, divino
    C={1:(0,4),2:(1,4),3:(2,4),4:(3,4),5:(4,4),6:(5,4),8:(6,4),9:(5,5),7:(6,5)}
    for a,(x,y) in C.items(): r[a]=A[int((68+17*(y-4))*s):int((85+17*(y-4))*s),int(17*x*s):int(17*(x+1)*s)]
    return r
IC=None
def sobre(O,a,x,y):
    h,w=a.shape[:2]; r=O[y:y+h,x:x+w]; al=a[...,3:]; r[...,:3]=r[...,:3]*(1-al)+a[...,:3]*al
def nome_ps2(o):
    S=np.concatenate([o[19*i:19*i+19,98:128,:3] for i in range(3)],1)@np.float32([.3,.59,.11]); q=S[3:16,3:87]
    md=np.median(q); m=[(q<md-.22),(q>md+.16)]; t=max(m,key=lambda v:v.sum()); xs=np.where(t.any(0))[0]; ys=np.where(t.any(1))[0]
    return (xs[0]+3,xs[-1]+4,ys[0]+3,ys[-1]+4) if len(xs)>2 else None
def grande(k,o):
    """o: original 128x128 rgba 0..1"""
    f=arqv('large',k); d=db().get(k[0])
    if f is None or d is None: return None
    A=le(f); s=A.shape[1]//128; c=lambda x,y,w,h:A[y*s:(y+h)*s,x*s:(x+w)*s]
    arte=np.concatenate([c(0,0,78,60),np.concatenate([c(80,0,48,18),c(80,20,30,18)],1)],0)[...,:3]
    O=np.zeros((128*K,128*K,4),np.float32); O[...,3]=0
    O[:104*K,:97*K,:3]=rs(arte,97*K,104*K); O[104*K:105*K]=O[104*K-1]; O[:105*K,97*K:98*K]=O[:105*K,97*K-1:97*K]; O[:105*K,:98*K,3]=1
    # barra do nome, com uma folga em cima e embaixo: a ultima linha de cada pedaco e tambem a primeira do seguinte
    x_,y_=134/133*K,46/45*K; M=cv2.warpAffine(mold(d['attr']),np.float32([[x_,0,10*x_],[0,21/19*y_,9*y_]])@np.float32([[1/K,0,0],[0,1/K,0],[0,0,1]]),(113*K,19*K),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    N=np.concatenate([c(80,40,48,12),np.concatenate([c(80,52,48,8),c(0,60,48,4)],0)],1); bb=nome_ps2(o); al=N[...,3]; xs=np.where((al>.35).any(0))[0]
    if len(xs) and bb:
        x0,x1=xs[0]/s,(xs[-1]+1)/s; X0,X1=max(bb[0],2.5),min(bb[1],88.5); sx=min((X1-X0)/(x1-x0),1.6); sy=YS
        N=np.dstack([ampliar.sangra(N[...,:3],al),al]); W=np.float32([[sx*K/s,0,(X0-x0*sx)*K],[0,sy*K/s,YO*K]]); t=cv2.warpAffine(N,W,(M.shape[1],M.shape[0]),flags=cv2.INTER_CUBIC,borderValue=0).clip(0,1)
        sobre(M,t,0,0)
    global IC
    if IC is None: IC=icones()
    if d['kind'] in IC: sobre(M,rs(IC[d['kind']],16*K,16*K),97*K,2*K)
    for i in range(4): w=(23 if i==3 else 30)*K; O[19*K*i:19*K*(i+1),98*K:98*K+w]=M[:,30*K*i:30*K*i+w]
    O[76*K:77*K,98*K:]=O[76*K-1,98*K:]; O[57*K:77*K,121*K:122*K]=O[57*K:77*K,121*K-1:121*K]; O[:77*K,97*K+1:98*K]=O[:77*K,98*K:98*K+1]   # folga em volta de cada pedaco
    O[...,:3]=ampliar.sangra(O[...,:3],O[...,3],6); return O
def pecas(o):
    """folha com atributos, estrela, ATK/DEF e numeros da carta grande; o: original 128x128 rgba 0..1. O jogo le um texel a mais
    em cada numero, que e a primeira coluna do vizinho: por isso o desenho fica sempre longe da borda da celula"""
    A=le(T+'frame/icons_attribute_race.png'); s=A.shape[1]/128; Q=8; O=np.zeros((128*Q,128*Q,4),np.float32)
    def tinta(a,m=.25): v=a[...,3]>m; x,y=np.where(v.any(0))[0],np.where(v.any(1))[0]; return x[0],y[0],x[-1]+1,y[-1]+1
    def poe(cel,dst,margem=0,sangria=0):
        x,y,w,h=cel; a=A[int(y*s):int((y+h)*s),int(x*s):int((x+w)*s)]; x0,y0,x1,y1=tinta(a,.1); a=a[y0:y1,x0:x1]
        X,Y,W,H=dst; b=tinta(o[Y:Y+H,X:X+W]); x0,x1=max(X+b[0],X+margem),X+b[2]; y0,y1=Y+b[1],Y+b[3]
        w,h=int((x1-x0)*Q)-2*sangria,int((y1-y0)*Q)-2*sangria; al=a[...,3:]; c=cv2.resize(np.concatenate([a[...,:3]*al,al],2),(w,h),interpolation=cv2.INTER_CUBIC if w>a.shape[1] else cv2.INTER_AREA).clip(0,1)
        O[y0*Q+sangria:y0*Q+sangria+h,x0*Q+sangria:x0*Q+sangria+w]=np.concatenate([c[...,:3]/np.maximum(c[...,3:],1e-3),c[...,3:]],2).clip(0,1)
    AT=[(0,68),(17,68),(34,68),(51,68),(68,68),(85,68),(102,68),(102,85),(85,85)]      # luz trevas agua fogo terra vento magia divino armadilha
    for i,(x,y) in enumerate(AT):
        poe((x,y,17,17),(20*(i%6),20*(i//6),20,20)); poe((x,y,17,17),(16*i,42,16,16) if i<8 else (112,26,16,16))
    poe((48,120,8,8),(96,25,10,10),sangria=1)
    def letras(cels,alvo,y0,y1,x0,passo,larg):
        """letras de uma linha, todas na mesma escala, para o traco ter a mesma grossura"""
        R=[A[int(y*s):int((y+h)*s),int(x*s):int((x+w)*s)] for x,y,w,h in cels]; B=[tinta(a,.3) for a in R]; c0,c1=min(b[1] for b in B),max(b[3] for b in B)
        ex=alvo/max(b[2]-b[0] for b in B)*Q
        for i,(a,b) in enumerate(zip(R,B)):
            g=a[c0:c1,max(b[0]-2,0):b[2]+2,3]; w=int(round(g.shape[1]*ex)); g=cv2.resize(g,(w,int((y1-y0)*Q)),interpolation=cv2.INTER_CUBIC).clip(0,1)
            x=int((x0+passo*i+larg/2)*Q-w/2); r=O[int(y0*Q):int(y0*Q)+g.shape[0],x:x+w,3]; r[:]=np.maximum(r,g)
    letras([(0,90,20,9),(20,90,20,9)],20.5,60.3,70.6,1,35,21.5); letras([(7*i,99,7,9) for i in range(11)],4.6,73.2,83.8,1,6,5)
    O[...,:3]=ampliar.sangra(O[...,:3],O[...,3],8); return O
YS,YO=1.35,1.6
AR=(7.5,5,248,186.5) # area da arte na miniatura (256)
def pequena(k,o):
    f=arqv('small',k)
    if f: return rs(le(f),256,256)
    b,g=arqv('small',(k[0],0)),arqv('large',k)
    if b and g:
        O=rs(le(b),256,256); A=le(g); s=A.shape[1]//128; c=lambda x,y,w,h:A[y*s:(y+h)*s,x*s:(x+w)*s]
        arte=np.concatenate([c(0,0,78,60),np.concatenate([c(80,0,48,18),c(80,20,30,18)],1)],0); x0,y0,x1,y1=8,5,248,187
        O[y0:y1,x0:x1,:3]=rs(arte,x1-x0,y1-y0)[...,:3]; return O
