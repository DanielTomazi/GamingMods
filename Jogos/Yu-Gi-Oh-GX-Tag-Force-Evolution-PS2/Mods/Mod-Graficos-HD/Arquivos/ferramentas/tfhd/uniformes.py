"""uniformes do mod Exame de Admissao: a arte em alta do pacote com as mesmas cores que o jogo poe em cada variacao"""
import importlib.util,os
import cv2,numpy as np,torch,torch.nn.functional as F
from . import cfg,dec,gimx,saida
from .extrai import ehp
PASTA=os.path.join(os.path.dirname(os.path.abspath(__file__)),*['..']*4,'Mod-Exame-de-Admissao','Arquivos','ferramentas')
def modulo():
    p=os.path.join(PASTA,'uniforme.py')
    if not os.path.isfile(p): return None
    s=importlib.util.spec_from_file_location('uniforme',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def cores_hd(H,nat,rec,trocadas):
    """H: folha em alta (float 0..255, rgba); nat, rec: a mesma folha no tamanho do jogo; trocadas: lista de paletas novas {receita: cor}.
    Cada ponto em alta e lido como mistura de duas cores vizinhas do desenho do jogo, e so essas duas mudam"""
    h,w=nat.shape[:2]; k=H.shape[0]//h; al=nat[...,3]>0
    q=np.dstack([nat[...,:3].astype(int),rec]); E,ix=np.unique(q[al],axis=0,return_inverse=True); m=np.full((h,w),-1); m[al]=ix.reshape(-1)
    # cor de cada tinta na arte em alta: a do meio dos pontos
    c=H[k//2::k,k//2::k][:h,:w,:3]; op=H[k//2::k,k//2::k][:h,:w,3]>100
    V=np.array([np.median(c[(m==i)&op],0) if ((m==i)&op).any() else E[i,:3] for i in range(len(E))],np.float32); n=len(E)
    Y,X=np.nonzero(H[...,3]>0)
    M=torch.zeros(1,n,h,w,device='cuda'); yy,xx=np.nonzero(m>=0); M[0,m[yy,xx],yy,xx]=1; M=F.max_pool2d(M,3,1,1)[0]>0; S=torch.zeros(1,n,h,w,device='cuda'); S[0,m[yy,xx],yy,xx]=1; gr=torch.tensor(np.stack([(X+.5)/(w*k)*2-1,(Y+.5)/(h*k)*2-1],1).astype(np.float32),device='cuda')
    x=torch.tensor(H[Y,X,:3],device='cuda'); v=torch.tensor(V,device='cuda'); a,b=torch.triu_indices(n,n,device='cuda')
    d=v[b]-v[a]; dd=(d*d).sum(1).clamp(min=1e-3); I=[]; T=[]; yn=torch.tensor(Y//k,device='cuda'); xn=torch.tensor(X//k,device='cuda')
    for o in range(0,len(Y),60000):
        p=x[o:o+60000]; ok=M[:,yn[o:o+60000],xn[o:o+60000]].T; pe=F.grid_sample(S,gr[o:o+60000][None,None],mode='bilinear',align_corners=False)[0,:,0].T; f=((p[:,None]-v[a][None])*d[None]).sum(2)/dd; f=f.clamp(0,1)
        e=((p[:,None]-v[a][None]-f[...,None]*d[None])**2).sum(2)+12*(a!=b); e+=60*(2-(pe[:,a]+pe[:,b])); e[~(ok[:,a]&ok[:,b])]=1e9; j=e.argmin(1); I.append(j); T.append(f[torch.arange(len(j)),j])
    I=torch.cat(I); T=torch.cat(T)[:,None]; A,B=a[I],b[I]; R=[]
    for t in trocadas:
        N=torch.tensor(np.array([t[int(r)] if r>=0 else V[i] for i,r in enumerate(E[:,3])],np.float32),device='cuda'); D=N-v
        z=H.copy(); z[Y,X,:3]=(x+D[A]*(1-T)+D[B]*T).clamp(0,255).cpu().numpy(); R.append(z)
    return R
def chapada(nat,k,sigma=.55,ss=4):
    """amplia desenho de poucas cores com areas chapadas e borda lisa, como as folhas do pacote"""
    al=nat[...,3]>0; q=np.where(al[...,None],nat[...,:3].astype(int),-1); E,ix=np.unique(q.reshape(-1,3),axis=0,return_inverse=True); h,w=al.shape; m=torch.tensor(ix.reshape(h,w),device='cuda'); K=k*ss
    r=int(1.5*K); t=(torch.arange(-r,r+1,device='cuda').float())/K; g=torch.exp(-t*t/(2*sigma*sigma)); g/=g.sum(); melhor=torch.full((h*K,w*K),-1.,device='cuda'); qual=torch.zeros((h*K,w*K),dtype=torch.long,device='cuda')
    for i in range(len(E)):
        M=F.interpolate((m==i).float()[None,None],scale_factor=K,mode='nearest'); M=F.conv2d(F.conv2d(M,g[None,None,None],padding=(0,r)),g[None,None,:,None],padding=(r,0))[0,0]; v=M>melhor; melhor=torch.where(v,M,melhor); qual[v]=i
    c=torch.tensor(np.c_[np.maximum(E,0),(E[:,0]>=0)].astype(np.float32),device='cuda')[qual]
    c=F.avg_pool2d((c*torch.cat([c[...,3:]]*3+[torch.ones_like(c[...,3:])],-1)).permute(2,0,1)[None],ss)[0].permute(1,2,0).cpu().numpy(); a=c[...,3:]
    return np.dstack([c[...,:3]/np.maximum(a,1e-3),a*128]).astype(np.float32)
def uniformes(iso,pronto):
    """pronto(imagem, paleta): a textura em alta ja criada para a textura original"""
    u=modulo()
    if u is None: return 0
    f=open(iso,'rb'); arv={}
    from .iso import arvore
    arv=arvore(iso)
    def arq(c): a,s=arv[c]; f.seek(a*2048); return f.read(s)
    def hd(g): return pronto(*gimx.ler(g))
    def grava(g,n,z,o):
        z=z/255; z[...,3]=np.clip(z[...,3]*255/128,0,1); saida.grava('graficos','uniformes',*gimx.ler(u.vestir(g,n)),z,o)
    k=0
    for v in('sla','ver'):
        E=ehp(arq(f'UMD/FIELD/SC_{v.upper()}.EHP')); E=dict(E); g=E[f'sd_play_{v}.gim']; al=E[f'sd_mjm_b_{v}.gim']; H,HA=hd(g),hd(al)
        if H is None: return k
        if HA is None or HA.shape!=H.shape: HA=chapada(u.ler(al)[0],H.shape[0]//256)   # o pacote nao tem esta folha
        for casaco in(0,1):
            r,rec,dele=u.quadros(u.ler(g)[0],u.ler(al)[0] if casaco else None); q=H.shape[0]//r.shape[0]; m=cv2.resize(dele.astype('u1'),None,fx=q,fy=q,interpolation=cv2.INTER_NEAREST)[...,None]>0
            base=np.where(m,HA,H).astype(np.float32); fora=cv2.resize((cv2.dilate((r[...,3]>0).astype('u1'),np.ones((3,3)))).astype(np.float32),None,fx=q,fy=q,interpolation=cv2.INTER_LINEAR); base[...,3]*=np.where(m[...,0],np.clip(fora*2-1,0,1),1)
            novo=u.gravar_tinta(g,r,rec); N=range(10,15) if casaco else range(10); L=[]
            for n in N: K=u.chaves(n); L.append({c:K[c>>3]+(K[min((c>>3)+1,24)]-K[c>>3])*(c&7)/8 for c in range(200)})
            for n,z in zip(N,cores_hd(base,r,rec,L)):
                grava(novo,n,H.astype(np.float32) if n==0 else z,f'uniforme {n}'); k+=1
    g=dict(ehp(arq('UMD/T_MENU/T_MENU_E.EHP')))['mdl_bup01.gim']; a,_=arv['UMD/DUEL/CUTIN.EHP']; f.seek(a*2048); cab=f.read(1<<16)
    import struct
    for i in range(struct.unpack_from('<I',cab,12)[0]):
        no,do=struct.unpack_from('<2I',cab,16+8*i); e=cab.index(b'\0',no)
        if cab[no:e]==b'cutin_player01.ehp': f.seek(a*2048+do); m=dict(ehp(f.read(struct.unpack_from('<I',cab,e+1)[0])))['mini_bu_001.gim']
    for g0,fn,peq in((g,u.folha_retratos,0),(m,u.mini,1)):
        H=hd(g0)
        if H is None: continue
        s=H.shape[0]//(1 if peq else 8); lado=s*40//64 if peq else s
        for n in range(15):
            z=H.astype(np.float32); z[:s,:s]=u.pintar(z[:s,:s],u.retrato(z[:s,:s],*u.lugar((s,s),lado,bool(peq)),n>9),n) if n else z[:s,:s]
            grava(fn(g0,n>9),n,z,f'retrato {n}'); k+=1
    return k
