"""caminhos informados na linha de comando"""
import argparse, os
PS2 = PSP = PACOTE = SAIDA = PESOS = None
AQUI = os.path.dirname(os.path.abspath(__file__))


def ler(texto):
    global PS2, PSP, PACOTE, SAIDA, PESOS
    p = argparse.ArgumentParser(description=texto)
    p.add_argument('--ps2', required=True, help='ISO de Tag Force Evolution (SLES-55017)')
    p.add_argument('--psp', required=True, help='ISO de GX Tag Force para PSP (ULUS-10136)')
    p.add_argument('--pacote', required=True, help='pasta do GX Remaster (a que contem cards, ui, characters...)')
    p.add_argument('--saida', required=True, help='pasta onde criar as texturas')
    p.add_argument('--pesos', required=True, help='arquivo RealESRGAN_x4plus_anime_6B.pth')
    a = p.parse_args()
    PS2, PSP, SAIDA, PESOS = a.ps2, a.psp, os.path.abspath(a.saida), a.pesos
    PACOTE = a.pacote.replace('\\', '/').rstrip('/') + '/'
    for f in (PS2, PSP, PESOS):
        if not os.path.isfile(f): p.error('arquivo nao encontrado: ' + f)
    if not os.path.isdir(PACOTE + 'cards/large'): p.error('a pasta do pacote deve conter cards/large')
    os.makedirs(SAIDA, exist_ok=True)
    return a
