"""artes do pacote cujo recorte no PS2 e outro: eventos, mapa da ilha, locais, jokenpo e lojistas"""
from .retratos import *
from . import extrai,dec
o=None
def ori(c):
    global o
    if o is None: o={x:(i,p) for x,i,p in extrai.tudo()}
    i,p=o[c]; a=dec.rgba(i,p).astype(np.float32); return i,p,np.dstack([a[...,:3]/255,np.clip(a[...,3]/max(a[...,3].max(),1),0,1)])
S=cv2.SIFT_create(6000,contrastThreshold=.01)
def cinza(a): return (np.clip(a[...,:3]@np.float32([.3,.59,.11]),0,1)*255).astype('u1')
def acha(lo,hd,red,afim=True):
    """matriz pack->ps2 (px)"""
    h=cv2.resize(hd,None,fx=red,fy=red,interpolation=cv2.INTER_AREA)
    k1,d1=S.detectAndCompute(cinza(lo),None); k2,d2=S.detectAndCompute(cinza(h),None)
    if d1 is None or d2 is None: return None,0
    m=[a for a,b in cv2.BFMatcher().knnMatch(d2,d1,k=2) if a.distance<.75*b.distance]
    if len(m)<8: return None,0
    M,i=cv2.estimateAffine2D(np.float32([k2[a.queryIdx].pt for a in m]),np.float32([k1[a.trainIdx].pt for a in m]),ransacReprojThreshold=1.2,maxIters=8000)
    return (None,0) if M is None else (M@np.diag([red,red,1]),int(i.sum()))
def encaixa(lo,hd,M,K=4,fe=96,barra=None,tom=False):
    """leva hd para lo*K; fora da area usa a ampliacao com o tom do pacote"""
    H,W=lo.shape[:2]; Z=M.copy(); Z=np.array([[K,0,0],[0,K,0],[0,0,1.]])@np.vstack([Z,[0,0,1]]); 
    c=np.dstack([hd[...,:3],np.ones(hd.shape[:2],np.float32)]); s=Z[0,0]
    g=cv2.warpAffine(c if s>=.95 else cv2.GaussianBlur(c,(0,0),.35/s,borderType=cv2.BORDER_REPLICATE),Z[:2],(W*K,H*K),flags=cv2.INTER_CUBIC); cob=(g[...,3]>.99).astype(np.float32); g=np.clip(g[...,:3],0,1)
    l=cv2.resize(np.dstack([g,cob]),(W,H),interpolation=cv2.INTER_AREA); m=l[...,3]>.99
    if barra is not None: m&=barra>.5
    
    if tom:
        T2=np.linalg.lstsq(np.c_[l[...,:3][m],np.ones(m.sum())],lo[...,:3][m],rcond=None)[0].astype(np.float32); g=np.clip(g@T2[:3]+T2[3],0,1); l[...,:3]=l[...,:3]@T2[:3]+T2[3]
    X=np.c_[lo[...,:3][m],np.ones(m.sum())]; T_=np.linalg.lstsq(X,l[...,:3][m],rcond=None)[0]
    e=float(np.abs(X@T_-l[...,:3][m]).mean()); u=ampliar.x4([lo[...,:3]])[0]; u2=u if tom else np.clip(u@T_[:3].astype(np.float32)+T_[3].astype(np.float32),0,1)
    b=cv2.blur(cv2.erode(cv2.copyMakeBorder(cob,fe,fe,fe,fe,cv2.BORDER_REPLICATE),np.ones((fe+1,fe+1)),borderValue=1),(fe,fe))[fe:-fe,fe:-fe,None]
    r=g*b+u2*(1-b)
    if barra is not None: q=cv2.resize(barra.astype(np.float32),(W*K,H*K),interpolation=cv2.INTER_NEAREST)[...,None]; r=r*q+u*(1-q)
    return r,e,float(cob.mean())
def dupla(a,b):
    ia,pa,A=ori(a); ib,pb,B=ori(b); return np.hstack([A,B]),((a,ia,pa,0,A.shape[1]),(b,ib,pb,A.shape[1],A.shape[1]+B.shape[1]))
def solta(r,ps,cat,orig,K=4):
    for c,i,p,x0,x1 in ps:
        q=r[:,x0*K:x1*K]; al=dec.rgba(i,p)[...,3].astype(np.float32); al=np.ones_like(al) if al.min()>=127 else al/128; saida.grava('graficos',cat,i,p,np.dstack([q,cv2.resize(al,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_LINEAR)]),orig)
le=lambda f:lepac(f).astype(np.float32)/255
def especiais():
    EV={f:le('events/'+f)[:1024,:1920] for f in sorted(os.listdir(T+'events')) if f.endswith('.png')}
    ori('UMD/FIELD/EVENT/EVE_01.EHP|0.gim'); vis=set()
    for c in [x for x in o if x.startswith('UMD/FIELD/EVENT') and x.endswith('|0.gim')]:
        lo,ps=dupla(c,c[:-5]+'1.gim'); n0=nome_=saida.nome.nome(*ps[0][1:3])
        ln=np.where(lo[...,:3].max(2).max(1)>.2)[0]; y0,y1=ln[0],ln[-1]+1; barra=np.zeros(lo.shape[:2]); barra[y0:y1]=1
        best=max(((acha(lo[y0:y1],h,1/3),f) for f,h in EV.items()),key=lambda t:t[0][1]); (M,n),f=best
        if n<40 or 'EVE_13' in c: solta(ampliar.x4([lo[...,:3]])[0],ps,'eventos','ampliada'); continue
        M=M.copy(); M[1,2]+=y0; r,e,cb=encaixa(lo,EV[f],M,barra=barra,tom=True); solta(r,ps,'eventos',f)
    for w,n in(('DAY','day'),('SUNSET','afternoon'),('NIGHT','night')):
        b=f'UMD/FIELD/BIG_MAP/W_{w}.EHP|'; lo,ps=dupla(b+'bm_island_1.gim',b+'bm_island_2.gim'); hd=le(f'map/backgrounds/academy_{n}.png')[:1024,:1920]
        barra=np.zeros(lo.shape[:2]); barra[:448]=1; M,k=acha(lo[:448],hd,1/3); r,e,cb=encaixa(lo,hd,M,barra=barra); solta(r,ps,'mapa',n)
        tr=le(f'map/backgrounds/travel_{n}.png')
        for q,lin in(('bm_parts_1',4),('bm_parts_2',2)):
            i,p,a=ori(b+q+'.gim'); r=ampliar.x4a(a)
            for y in range(lin):
                for x in range(3):
                    k_=(0 if lin==4 else 12)+y*3+x; cx,cy=k_%5*408,k_//5*332; cel=tr[cy:cy+332,cx:cx+408]; l=a[y*128:y*128+128,x*164:x*164+164]; M,k=acha(l,cel,.4)
                    if k<12: continue
                    U_=ampliar.x4([l[...,:3]])[0]; Z=np.diag([4,4,1.])[:2,:2]@M; g=cv2.warpAffine(np.dstack([cel[...,:3],np.ones((332,408),np.float32)]),Z,(656,512),flags=cv2.INTER_CUBIC)
                    cb=cv2.copyMakeBorder((g[...,3]>.99).astype(np.float32),12,12,12,12,cv2.BORDER_REPLICATE); cb=cv2.blur(cv2.erode(cb,np.ones((13,13)),borderValue=1),(12,12))[12:-12,12:-12,None]
                    d=np.clip(g[...,:3],0,1)*cb+U_*(1-cb); e=np.abs(cv2.resize(d,(164,128),interpolation=cv2.INTER_AREA)-l[...,:3]).mean()
                    if e<.1: r[y*512:y*512+512,x*656:x*656+656,:3]=d
            saida.grava('graficos','mapa',i,p,r,n)
    # jokenpo
    for c in [x for x in o if x.endswith('|jnk_card01.gim')]:
        i,p,a=ori(c); 
        if saida.nome.nome(i,p) in saida.FEITO: continue
        hd=le('ui/janken.png'); r=ampliar.x4a(a); M,k=acha(a,hd,.25)
        if k>40:
            h=hd[...,:4].copy(); g=cv2.warpAffine(np.concatenate([h[...,:3]*h[...,3:],h[...,3:]],2),np.diag([4,4,1.])[:2,:2]@M,(2048,2048),flags=cv2.INTER_LINEAR); l=cv2.resize(g,(512,512),interpolation=cv2.INTER_AREA); al=a[...,3:]; dif=np.abs(l-np.concatenate([a[...,:3]*al,al],2)).mean(2)
            bl=cv2.resize((cv2.blur(dif,(9,9))<.12).astype(np.float32),(2048,2048),interpolation=cv2.INTER_NEAREST)[...,None]; gg=np.concatenate([np.where(g[...,3:]>1e-3,g[...,:3]/np.maximum(g[...,3:],1e-3),0),g[...,3:]],2); r=gg*bl+r*(1-bl)
        saida.grava('graficos','duelo',i,p,r,'janken')
    # lojistas
    q2=ehp(arq(I2,'UMD/SHOP/ALL_E.EHP')); c1='PSP_GAME/USRDIR/shop/all_e.ehp'; q1=ehp(arq(I1,c1))
    for n in('pc_sei','pc_tome'):
        f=lambda q:dict({k:v for k,v in q.items() if k.startswith(n)},**{'body.ehf':q[n+'_e.ehf'],'mouth.ehf':q[n+'_m.ehf']}); A,B=f(q2),f(q1)
        g=TAB['encaixe'][n]; rel=[]; gera(n,A,B,c1,g,rel,cat='lojistas')
