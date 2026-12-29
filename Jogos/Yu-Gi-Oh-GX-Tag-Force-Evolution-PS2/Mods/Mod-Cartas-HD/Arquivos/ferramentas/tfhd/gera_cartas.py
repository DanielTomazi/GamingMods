"""cria todas as imagens do mod Cartas HD"""
from .cartas import *; import re,time,collections
from . import extrai,nome
o=extrai.tudo(); t0=time.time(); cont=collections.Counter()
def bruto(caminho,_c={}):
    """bytes do pacote que contem o GIM (para ler alem do fim da paleta)"""
    p=caminho.split('|'); d=None
    for q in p[:-1]:
        if d is None: 
            if q not in _c: _c.clear(); _c[q]=gz(arq(I2,q))
            d=_c[q]
        else: d=gz(ehp(d)[q])
    return d
def pals(c,i,p,n,passo):
    """paletas 0..n-1 com os bytes que vem depois no arquivo"""
    d=bruto(c); k=d.index(p['dados'][:4096 if len(p['dados'])>4096 else len(p['dados'])]); return [dict(p,dados=d[k+j*passo:k+j*passo+1024]) for j in range(n)]
ONDE='UMD/CARD/'
# molduras
feitos={}
cores={n:mold(a)[8*K:9*K,20*K:100*K,:3].mean((0,1)) for a,n in CL.items()}
for c,i,p in o:
    b=c.split('|')[-1]
    if not p and b!='cim_0000.gim': continue
    if b in('frame.gim','card_frame_all.gim') and i['w']==256 and i['h']==128 and p['w']==160:
        for j,q in enumerate(pals(c,i,p,7,640)):
            nm=nome.nome(i,q)
            if nm in saida.FEITO: continue
            a=dec.rgba(i,q)[8,20:100,:3].mean(0)/255; g=min(cores,key=lambda n:np.abs((cores[n]-cores[n].mean())-(a-a.mean())).sum()); feitos[j]=g
            A={v:k for k,v in CL.items()}[g]; saida.grava(MOD,'molduras',i,q,mold(A),b+f'#{j}'); cont['moldura']+=1
    elif b=='cis_all.gim' and c.startswith('UMD/DECK'):
        S=['4007_4396','4397_4821','4823_5291','5292_5766','5767_6209','6210_6678','6679_6957']
        for j in range(7):
            x=dict(i,dados=i['dados'][512*512*j:512*512*(j+1)]); q=dict(p,dados=p['dados'][1024*j:1024*j+1024])
            if len(x['dados'])<512*512: continue
            nm=nome.nome(x,q)
            if nm in saida.FEITO: continue
            P=le(T+f'Tiny/{S[j]}.png'); a=dec.rgba(x,q)[...,:3]/255.; l=cv2.resize(P[...,:3],(512,512),interpolation=cv2.INTER_AREA); saida.grava(MOD,'miniaturas',x,q,P,b+f'#{j}'); cont['folha']+=1
    elif b=='ciss.gim' and c.startswith('UMD/DECK'): saida.grava(MOD,'miniaturas',i,p,le(T+'Tiny/000000002b111cee96b49979.png'),b); cont['ciss']+=1
    elif b=='icon01.gim' and i['w']==128 and i['h']==128: saida.grava(MOD,'icones',i,p,le(T+'frame/icons_attribute_race.png'),b); cont['icone']+=1
    elif b in('icon07.gim','card_icon07.gim') and i['w']==128 and i['h']==128: saida.grava(MOD,'icones',i,p,pecas((dec.rgba(i,p)/[255,255,255,127.]).astype(np.float32)),b); cont['pecas']+=1
    elif b=='card_spell_trap.gim' and nome.nome(i,p) not in saida.FEITO:
        lo=[x for x in o if x[0]=='UMD/DUEL/BASIC_BE.EHP|'+b]; cont['spelltrap']+=1
        ing=nome.nome(i,p)==nome.nome(*lo[0][1:]) if lo else False
        saida.grava(MOD,'icones',i,p,le(T+'frame/icons_spell_trap.png') if ing else ampliar.x4a((dec.rgba(i,p)/[255,255,255,127.]).astype(np.float32)),b)
    elif re.search(r'^(cil_0000|cim_0000|cim_4006|dmy_card00|card_back_j)|@f5420$',b) and i['w'] in(256,128,64):
        nm=nome.nome(i,p)
        if nm in saida.FEITO: continue
        if i['w']==256:
            B=le(T+'frame/cardlarge.png'); al=B[...,3]>.5; xs=np.where(al[:200].any(0))[0][-1]+1; ys=np.where(al[:,:200].any(1))[0][-1]+1
            a=dec.rgba(i,p)[...,:3].max(2)>12; X=np.where(a[:150].any(0))[0][-1]+1; Y=np.where(a[:,:100].any(1))[0][-1]+1
            O=np.zeros((1024,1024,4),np.float32); O[...,3]=1; O[:Y*4,:X*4]=rs(B[:ys,:xs],X*4,Y*4)
        else: O=le(T+'frame/cardsmall.png') if not b.startswith('cim_4006') else le(T+'small/4007.png')
        saida.grava(MOD,'verso',i,p,O,b); cont['verso']+=1
FIXO=arq(I2,'SLES_550.17')[0x2c530:0x2c530+2304]  # completa a imagem de 110 para 128 linhas, como faz o remendo da ISO
fx=lambda w,h:dict(fmt=5,w=w,h=h)
def uma(C,k,g):
    r=C.raw(k); p=dict(dados=r[128:1152])
    if g: 
        i=dict(fx(128,128),dados=r[1232:1232+14080]+FIXO); a=crgba(r,128,110)/[255,255,255,127.]; a=np.vstack([a,np.zeros((18,128,4))]).astype(np.float32); h=grande(k,a); e='pacote'
        if h is None: h=ampliar.x4a(a); e='ampliada'
        saida.grava(MOD,'grandes',i,p,h,f'{k[0]}_{k[1]}')
    else:
        i=dict(fx(64,64),dados=r[1232:1232+4096]); h=pequena(k,None); e='pacote'
        if h is None: h=ampliar.x4a((crgba(r,64,64)/[255,255,255,127.]).astype(np.float32)); e='ampliada'
        saida.grava(MOD,'pequenas',i,p,h,f'{k[0]}_{k[1]}')
    cont[('grande ' if g else 'pequena ')+e]+=1
for f,g in(('CARDH_E.CIP',1),('CARDM_E.CIP',0)):
    C=Cip(arq(I2,ONDE+f))
    for n_,k in enumerate(sorted(C.o)):
        uma(C,k,g)
        if n_%200==0: print(f,n_,'de',len(C.o),f'{time.time()-t0:.0f}s',flush=True)
