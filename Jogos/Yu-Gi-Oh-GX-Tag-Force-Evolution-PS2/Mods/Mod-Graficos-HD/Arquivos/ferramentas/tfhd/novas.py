"""texturas do mod Novas Areas, que ficam depois do fim da ISO original"""
from .geral import *
from . import cfg,gimx,extrai,dec
import re,zlib
FIM=1252327424
def areas(iso,base,fim=FIM):
    f=open(iso,'rb'); f.seek(fim); d=f.read(); N={}
    def abre(x,c,n=0):
        if x[:2]==b'\x1f\x8b': x=zlib.decompressobj(31).decompress(x)
        if x[:4]==b'EHP\x03' and n<5:
            for k,v in ehp(x).items(): abre(v,c+'|'+k,n+1)
            return
        for m in re.finditer(rb'MIG\.00\.1',x):
            g=gimx.ler(x[m.start():m.start()+400000])
            if g and g[1] and len(g[0]['dados'])>=g[0]['w']*g[0]['h']*{3:4,5:1,4:.5}[g[0]['fmt']] and x.count(b'MIG.',m.start(),m.start()+g[0]['ini']+len(g[0]['dados']))==1: N.setdefault(saida.nome.nome(*g),(c,)+g)
    for q in range(0,len(d),2048):
        if d[q:q+4] in(b'EHP\x03',b'MIG.') or d[q:q+3]==b'\x1f\x8b\x08':
            try: abre(d[q:q+8000000],'')
            except Exception: pass   # nao era um pacote inteiro
    G={}; ini=lambda g:(g['w'],g['h'],g['fmt'],g['dados'][:256])
    for v in [x for x in base if x[2]]+list(N.values()): G.setdefault(ini(v[1]),set()).add(v[1]['dados'].rstrip(b'\0'))
    def cortada(g): a=g['dados'].rstrip(b'\0'); return any(len(b)>len(a) and b.startswith(a[:-1]) for b in G[ini(g)])
    return {k:v for k,v in N.items() if not cortada(v[1])}
# pasta do mod Novas Areas, quando o repositorio foi baixado inteiro
FOTOS=os.path.join(os.path.dirname(os.path.abspath(__file__)),*['..']*4,'Mod-Novas-Areas','Arquivos','fotos')
def fotos(iso):
    """fotos do canto do mapa: o arquivo do mod Novas Areas tem mais resolucao que a copia gravada na ISO"""
    if not os.path.isdir(FOTOS): return 0
    f=open(iso,'rb'); f.seek(FIM)
    if f.read(16)!=b'MOD-NOVAS-AREAS1': return 0
    k=0
    for n in sorted(x for x in os.listdir(FOTOS) if x.endswith('.jpg')):
        f.seek(FIM+2048*(1+9*int(n[:3]))); g=gimx.ler(f.read(9*2048)); a=cv2.imdecode(np.fromfile(os.path.join(FOTOS,n),'u1'),1)[...,::-1].astype(np.float32)/255
        m=cv2.copyMakeBorder(cv2.resize(a,(1008,1008),interpolation=cv2.INTER_CUBIC),8,8,8,8,cv2.BORDER_REPLICATE).clip(0,1)
        l=dec.rgba(*g)[...,:3]/255.; e=float(np.abs(cv2.blur(cv2.resize(m,(128,128),interpolation=cv2.INTER_AREA)-l,(5,5))).mean()); assert e<.03,(n,e)   # a foto e a da ISO
        saida.grava('graficos','areas_fotos',*g,np.dstack([m,np.ones(m.shape[:2],np.float32)]),n)
        k+=1
    return k
TINTA=b'DORM'   # paletas com esta marca trocam de cor no jogo: quem cuida delas e uniformes.py
def novas():
    k=0; iso,base=cfg.PS2,extrai.tudo()
    if os.path.getsize(iso)<=FIM: return 0   # ISO sem os outros mods
    fotos(iso); fora={saida.nome.nome(i,p) for c,i,p in base if p and re.search(CARTAS,c)}
    for nm,(c,i,p) in areas(iso,base).items():
        if nm in saida.FEITO or nm in fora or p['dados'][1008:1012]==TINTA: continue
        raw=dec.rgba(i,p).astype(np.float32); mx=raw[...,3].max()
        if mx==0: continue
        r=ampl(np.dstack([raw[...,:3]/255,raw[...,3]/(127. if 120<mx<=127 else max(mx,128))]).clip(0,1)); k+=1
        saida.grava('graficos','areas_novas',i,p,r,c.split('|')[-1],amax=max(128,min(mx,255)))
    return k
