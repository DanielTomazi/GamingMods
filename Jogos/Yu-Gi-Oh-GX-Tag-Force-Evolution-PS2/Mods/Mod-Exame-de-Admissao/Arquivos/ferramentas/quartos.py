"""Os quartos do jogador no Ra e no Obelisco.

O jogo guarda no programa onde ficam a cama (passos 1 a 6 da linha 4), o computador (passos 3 e 4 da linha 6)
e a porta (coluna 12, linhas 5 e 6). O guarda-roupa, que o mod acrescenta, fica nos passos 8 e 9 das linhas 1 e 2. Os quartos novos respeitam esses pontos; o resto e livre."""
import numpy as np

from kit import Cena
from moveis import *


def quarto_ra(ac):
    """papel amarelo, assoalho encerado e moveis de madeira: arrumado, de aluno estudioso"""
    c = Cena(ac, 6, 7, 3)
    c.luz(1.2, 1.5, .9, (.5, .38, .2), 3.2, .8)
    c.sala('piso_taco', 'par_papel', 3.3, corp=(1, .95, .86), corw=(1.02, .87, .5), teto='madeira')
    c.lambri(.95)
    c.cama(.1, .32, 3.05, 1.5, 'x', (1.1, .92, .42), 'madeira')
    c.tapete('tapete_ouro', 1.5, 2.12, 5.5, 4.4)
    # escrivaninha do computador
    c.caixa(.06, 2.5, .74, 1.55, .06, 'madeira', y=.62, bloq=False, sombra=False)
    c.caixa(.06, 2.52, .68, .42, .62, 'madeira', 'gaveta', uv=(0, 0, 1, 3), bloq=False, sombra=False)
    c.caixa(.06, 3.95, .68, .07, .62, 'madeira', bloq=False, sombra=False)
    c.bloq(.06, 2.5, .8, 4.05); c.somb(.06, 2.5, .8, 4.05)
    micro(c, .16, 3.12, .68); livrinhos(c, .2, 3.78, .68, 3); abajur(c, .3, 2.72, .68)
    c.cadeira(.82, 3.16, 2, 'madeira', almofada=(.95, .72, .2))
    # estudos
    formulas(c, 'x', 2.55, 4.05, 1.45, 2.55, (.55, .4, .2)); c.faixa('x', 'madeira', 1.34, .05, 2.5, 4.1, prof=.22)
    c.janela('z', 1.65, 1.25, 1.7, 1.25, marco='madeira', cort=(1.1, .85, .35))
    jaqueta = (.27, .47, .67, 1)
    guarda_roupa(c, 3.93, .03, 1.02, 2.25, (('02_07_seihuku_white', jaqueta, .28, .56, .74, (1.5, 1.12, .3)), ('02_07_seihuku_white', jaqueta, .64, .56, .74, (1.4, 1.4, 1.4))), 'madeira')
    c.estante(5.02, .03, 'z', .85, 2.25, .42)
    criado(c, 3.3, .1, .5, .45, .52, 'madeira')
    estandarte(c, 'x', 1.1, 1.45, .7, 1.45, AMAR)
    relogio(c, 'z', 3.3, 2.2, .46)
    # canto de receber os amigos
    c.tapete('tapete_vermelho', 1., 4.75, 4.6, 6.75, cor=(1.1, .8, .45))
    c.peca('kotatsu', 2.8, 5.75, 0, 0, .95)
    c.sofa(.12, 4.75, 1.9, 0, 'estofado', (.95, .72, .2))
    c.quadro('x', 'poster', 5.65, 1.5, 1.2, 1.2, .08, moldura='madeira')
    baralho(c, 2.6, 5.6, .5, 4)
    comoda(c, 4.75, 4.9, .55, 1.3, .8, 1, 3)
    c.cil(5.02, 5.2, .12, .2, 'ouro', y=.8, n=10, bloq=False, sombra=False); arranjo(c, 5.02, 1., 5.2, .42); livrinhos(c, 4.9, 5.75, .8, 4)
    vaso(c, 5.45, 6.45, 1.05)
    lampada(c, 'x', 4.4, 2.15)
    return c


def quarto_obelisco(ac):
    """suite de luxo: marmore, frisos de ouro, cama de casal estofada e sala de estar"""
    AZ = (.42, .6, 1.12)
    M = (1.5, 1.2, 1.2)
    c = Cena(ac, 6, 10, 3)
    c.luz(3., 3., 6.4, (.5, .42, .28), 5.5, .8); c.luz(.9, 1.6, 1., (.4, .32, .18), 2.6, .8)
    c.sala('piso_marmore', 'par_papel', 4., corw=(.78, .87, 1.04), teto='marmore_branco')
    c.lambri(1., 'lambri_branco', (.96, .97, 1), capa='ouro')
    for l in 'xz':
        c.faixa(l, 'ouro', 3.68, .06, prof=.12)
    # cama com cabeceira alta
    c.cama(.12, .16, 3.15, 1.72, 'x', AZ, 'madeira_escura')
    c.caixa(.06, .1, .12, 1.84, 1.35, 'estofado', y=.4, cor=(.25, .36, .8), bloq=False, sombra=False)
    c.caixa(.05, .06, .17, 1.92, .08, 'ouro', y=1.75, bloq=False, sombra=False)
    for z in (.04, 1.9):
        c.caixa(.05, z, .17, .08, 1.83, 'ouro', bloq=False, sombra=False)
    c.caixa(1., .15, .5, 1.74, .03, 'tecido', y=.475, cor=(1.1, .86, .4), bloq=False, sombra=False)
    c.quadro('x', 'brasao', 1.02, 2.1, .8, .8, .1, (.6, .8, 1.3), moldura='ouro')
    c.tapete('tapete_azul', 1.4, 2.1, 5.7, 4.35)
    c.janela('z', 1.75, 1.35, 1.9, 1.7, marco='marmore_branco', cort=(.25, .42, 1.))
    # escrivaninha
    c.caixa(.06, 2.42, .82, 1.75, .07, 'marmore_branco', y=.62, bloq=False, sombra=False)
    c.caixa(.05, 2.41, .84, 1.77, .025, 'ouro', y=.6, bloq=False, sombra=False)
    for z in (2.46, 3.68):
        c.caixa(.06, z, .72, .44, .6, 'madeira_escura', 'gaveta', cor=M, corl=(.62, .42, .42), uv=(0, 0, 1, 3), bloq=False, sombra=False)
    c.bloq(.06, 2.42, .88, 4.17); c.somb(.06, 2.42, .88, 4.17)
    micro(c, .2, 3.02, .69); abajur(c, .32, 2.66, .69); livrinhos(c, .22, 3.8, .69, 4)
    c.cadeira(.86, 3.12, 2, 'madeira_escura', almofada=(.2, .35, .95))
    c.quadro('x', 'tela', 3.3, 1.55, 1.7, .95, .1, lum=True, moldura='ouro')
    # guarda-roupa com os casacos do dormitorio e trofeu
    casaco = (.1, 0, .84, 1)
    guarda_roupa(c, 3.75, .03, 1.35, 2.4, (('02_07_seihuku_white', casaco, .64, .85, 1.3, (1.4, 1.4, 1.4)), ('02_07_seihuku_blue', casaco, .32, .85, 1.3, (1.5, 1.6, 1.9))), 'madeira_escura', M)
    c.cil(5.5, .5, .24, .8, 'ouro', 'marmore_branco', n=14)
    for r, y, h, q in ((.15, .86, .05, .15), (.045, .91, .18, .045), (.07, 1.09, .24, .22)):
        c.cil(5.5, .5, r, h, None, 'ouro', y=y, r2=q, n=12, bloq=False, sombra=False)
    # sala de estar
    c.tapete('tapete_ouro', .9, 5., 5.1, 9.)
    c.sofa(.14, 5.6, 2.7, 0, 'couro', (.24, .38, .95))
    c.sofa(1.7, 8.75, 2.2, 3, 'couro', (.24, .38, .95))
    c.mesa(2.15, 6.35, 1.5, 1.1, .42, 'marmore_branco')
    c.caixa(2.12, 6.32, 1.56, 1.16, .025, 'ouro', y=.39, bloq=False, sombra=False)
    baralho(c, 2.6, 6.7, .43, 6); arranjo(c, 3.3, .43, 7.1, .42)
    c.caixa(4.95, 5.7, .55, 2.1, .5, 'marmore_branco', 'madeira_escura', corl=M)
    c.caixa(5.1, 5.95, .1, 1.6, .92, None, y=.58, cor=(.14, .15, .18), bloq=False, sombra=False)
    c.quad('tela', (5.095, .63, 6.), (5.095, .63, 7.5), (5.095, 1.45, 7.5), (5.095, 1.45, 6.), (-1, 0, 0), 'fit', lum=True)
    c.janela('x', 6.95, 1.35, 2.3, 1.9, marco='marmore_branco', cort=(.25, .42, 1.))
    estandarte(c, 'x', 4.9, 1.5, .8, 2., AZUL)
    comoda(c, .1, 8.75, .6, 1.1, .95, 1, 4, 'madeira_escura', M); globo(c, .4, 9.25, .95)
    vaso(c, 5.4, 9.4, 1.25); vaso(c, 5.45, 4.75, 1.)
    lustre(c, 3.3, 3.1, 7.7)
    lampada(c, 'z', 3.35, 2.3); lampada(c, 'x', 8.7, 2.3)
    return c


QUARTOS = {1: quarto_ra, 2: quarto_obelisco}
# passos que tem de estar livres: cama, computador, porta, visitas e onde o jogador acorda e entra
LIVRES = [(4, x) for x in range(2, 7)] + [(6, 3), (6, 4), (5, 12), (6, 12), (6, 11), (5, 5), (3, 7), (7, 8), (5, 7),
          (2, 8), (2, 9)]             # os dois ultimos: em frente ao guarda-roupa
