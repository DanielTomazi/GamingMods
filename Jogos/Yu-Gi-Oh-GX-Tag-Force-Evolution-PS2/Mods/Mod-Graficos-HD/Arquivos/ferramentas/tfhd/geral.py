"""todas as demais texturas do PS2: 1:1 do pacote quando o desenho e o mesmo, senao ampliacao"""
from .especiais import *
from . import extrai,dec
import collections,re
CARTAS=r'\|(frame|card_frame_all|cis_all|ciss|card_spell_trap|spelltrap|cil_0000|cim_0000|cim_4006|dmy_card00|card_back_j|(card_)?icon0[17])\.gim$|@f5420$'   # ficam com o mod Cartas HD
def cat(c):
    q=c.split('|')[0].upper()
    for k,v in (('FACE/','rostos'),('FACES','rostos'),('CUTIN','personagens3d'),('BUSTUP','personagens'),('MAIL','rostos'),('SDCHR','figurantes'),('SC_','figurantes'),('CHR','figurantes'),('BIG_MAP','mapa'),('EVENT','eventos'),('/MAP/','cenarios'),('DUEL/BG','campos'),('DUEL','duelo'),('SHOP','loja'),('DECK','deck'),('T_MENU','menu')):
        if k in q: return v
    return 'interface'
def tile(a):
    """borda ciclica se o desenho emenda de um lado no outro"""
    g=np.abs(np.diff(a[...,:3],axis=0)).mean()+np.abs(np.diff(a[...,:3],axis=1)).mean()+1e-3
    s=np.abs(a[0]-a[-1])[...,:3].mean()+np.abs(a[:,0]-a[:,-1])[...,:3].mean(); return s<1.6*g
def ampl(a):
    if a[...,3].min()>.99: m='wrap' if tile(a) else 'reflect'; return np.dstack([ampliar.x4([a],modo=m)[0],np.ones((a.shape[0]*4,a.shape[1]*4),np.float32)])
    return ampliar.x4a(a)
def geral():
    q=collections.Counter(); t0=time.time(); L=extrai.tudo()
    for n,(c0,i,p) in enumerate(L):
        if n%2000==0: print(f'demais texturas {n}/{len(L)} {time.time()-t0:.0f}s',flush=True)
        if '/CARD/CARD' in c0 or re.search(CARTAS,c0) or 'BUSTUP' in c0: continue
        nm=saida.nome.nome(i,p)
        if nm in TAB['das_cartas']: continue
        if nm in saida.FEITO: q['ja feito']+=1; continue
        raw=dec.rgba(i,p).astype(np.float32); mx=raw[...,3].max()
        if mx==0 or i['w']<4 or i['h']<4: q['vazia']+=1; continue
        am=128 if mx<=128 else mx; a=np.dstack([raw[...,:3]/255,raw[...,3]/(127. if 120<mx<=127 else am)]).clip(0,1); f_=TAB['pares'].get(c0); r=None; ct=cat(c0); o_='ampliada'
        if f_ and os.path.exists(T+f_) and mx<=128:
            hd=le(f_); r=hd; l=reduz_=saida.reduz(hd,a.shape[1],a.shape[0]); e=float(np.abs(l-np.dstack([a[...,:3]*a[...,3:],a[...,3]])).mean()); o_=f_
            if abs(hd.shape[1]/hd.shape[0]-a.shape[1]/a.shape[0])>.02: r=None; q['proporcao']+=1
            elif hd.shape[0]<=a.shape[0]: r=None; q['pacote sem ganho']+=1
            else: q['pacote']+=1
        if r is None: r=ampl(a); q['ampliada']+=1; o_='ampliada'
        saida.grava('graficos',ct,i,p,r,c0 if o_=='ampliada' else o_,amax=min(am,255))
        if i['fmt']!=3 and len(set(p['dados'][32:64]))>1:
            n2=saida.nome.nome(i,p,True)
            if n2!=nm and any(s in c0 for s in('BREAD','DUEL/BG','CUTIN','SC_')): saida.grava('graficos',ct,i,p,r,o_,linear=True,amax=min(am,255))
    return q
