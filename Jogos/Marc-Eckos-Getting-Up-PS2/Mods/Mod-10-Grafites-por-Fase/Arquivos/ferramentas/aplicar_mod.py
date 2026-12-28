"""Aplica o mod 10 Grafites por Fase (Marc Ecko's Getting Up, PS2, SLUS-21032).

Criar uma copia com o mod:   python aplicar_mod.py "jogo.iso" "saida.iso"
Alterar a propria ISO:       python aplicar_mod.py "jogo.iso"
Desfazer na propria ISO:     python aplicar_mod.py --remover "jogo.iso"

Serve para a ISO original e para a ISO que ja tem o mod Grafites Novos."""
import sys,os,json,shutil,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from asm import asm
AQ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
# o executavel principal (REINITC.BIN) fica sem compressao no setor 701 e e carregado em 0x1df080
INICIO,BASE=701*2048,0x1df080
def main():
    a=sys.argv[1:]; tirar='--remover' in a; a=[x for x in a if x!='--remover']
    if not 1<=len(a)<=2 or tirar and len(a)!=1: sys.exit(__doc__)
    novo,_=asm(open(os.path.join(AQ,'codigo.s'),encoding='utf-8').read(),0,{'str_copia':0x5fb280,'str_nova':0x5fb3e0})
    orig={int(k,16):int(v,16) for k,v in json.load(open(os.path.join(AQ,'original.json'))).items()}
    if set(orig)!=set(novo): sys.exit('codigo.s e original.json nao combinam.')
    with open(a[0],'rb') as f:
        atual={}
        for e in novo: f.seek(INICIO+e-BASE); atual[e]=struct.unpack('<I',f.read(4).ljust(4,b'\0'))[0]
    if atual==novo and not tirar: sys.exit('Esta ISO ja tem o mod. Nada foi alterado.')
    if atual==orig and tirar: sys.exit('Esta ISO nao tem o mod. Nada foi alterado.')
    if atual not in(orig,novo): sys.exit('Esta ISO nao e a versao esperada (SLUS-21032) ou foi alterada por outro mod. Nada foi alterado.')
    alvo=a[-1]
    if len(a)==2:
        if os.path.exists(alvo): sys.exit('O arquivo de saida ja existe: '+alvo)
        shutil.copyfile(a[0],alvo)
    quer=orig if tirar else novo
    with open(alvo,'r+b') as f:
        for e,w in quer.items(): f.seek(INICIO+e-BASE); f.write(struct.pack('<I',w))
        f.flush()
        for e,w in quer.items():
            f.seek(INICIO+e-BASE); assert f.read(4)==struct.pack('<I',w)
    print('ok','mod removido' if tirar else 'mod aplicado',len(quer),'instrucoes')
if __name__=='__main__': main()
