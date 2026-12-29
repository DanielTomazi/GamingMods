"""grava texturas do pacote: nome do PCSX2 + PNG com alfa na escala do PS2"""
import os,json,cv2,numpy as np
from . import cfg,nome
RAIZ=cfg.SAIDA; FEITO={}
def grava(mod,cat,img,pal,rgba,origem,linear=False,amax=128):
    """rgba float 0..1 nao premultiplicado"""
    n=nome.nome(img,pal,linear)
    if n in FEITO: return n
    d=os.path.join(RAIZ,mod,cat); os.makedirs(d,exist_ok=True); p=os.path.join(d,n+'.png')
    a=(np.clip(rgba,0,1)*[255,255,255,amax]+.5).astype('u1'); 
    cv2.imencode('.png',a[...,[2,1,0,3]],[cv2.IMWRITE_PNG_COMPRESSION,4])[1].tofile(p); FEITO[n]=(mod,cat,origem); return n
def reduz(rgba,w,h):
    x=rgba.astype(np.float32); al=x[...,3:]; q=cv2.resize(np.concatenate([x[...,:3]*al,al],2),(w,h),interpolation=cv2.INTER_AREA); return q   # premultiplicada
def salva(nome_):
    json.dump(FEITO,open(os.path.join(RAIZ,nome_+'.json'),'w'),indent=0)
