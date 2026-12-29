"""Moveis de uso repetido dos quartos."""
import math

import numpy as np

OURO = (1, .78, .3)
AZUL = (.45, .65, 1)
AMAR = (1.15, 1.02, .6)
BR = (1, 1, 1)


def micro(c, x, z, y, dir_=0, tela='monitor'):
    """computador de mesa: pe, moldura, tela acesa, teclado e mouse"""
    b = (.2, .22, .26)
    if dir_ == 0:
        c.caixa(x - .02, z + .18, .2, .2, .02, 'metal_escuro', y=y, bloq=False, sombra=False)
        c.caixa(x + .02, z + .25, .05, .06, .12, 'metal_escuro', y=y, bloq=False, sombra=False)
        c.caixa(x, z, .07, .58, .42, None, y=y + .1, cor=b, bloq=False, sombra=False)
        X = x + .075
        c.quad(tela, (X, y + .135, z + .55), (X, y + .135, z + .03), (X, y + .49, z + .03), (X, y + .49, z + .55), (1, 0, 0), 'fit', lum=True)
        c.caixa(x + .25, z + .06, .19, .42, .025, 'teclado', 'metal', y=y, uvt=(0, 1, 1, 0), bloq=False, sombra=False)
        c.caixa(x + .28, z + .52, .1, .06, .025, None, y=y, cor=(.9, .92, .95), bloq=False, sombra=False)
    else:
        c.caixa(x + .18, z - .02, .2, .2, .02, 'metal_escuro', y=y, bloq=False, sombra=False)
        c.caixa(x + .25, z + .02, .06, .05, .12, 'metal_escuro', y=y, bloq=False, sombra=False)
        c.caixa(x, z, .58, .07, .42, None, y=y + .1, cor=b, bloq=False, sombra=False)
        Z = z + .075
        c.quad(tela, (x + .03, y + .135, Z), (x + .55, y + .135, Z), (x + .55, y + .49, Z), (x + .03, y + .49, Z), (0, 0, 1), 'fit', lum=True)
        c.caixa(x + .06, z + .25, .42, .19, .025, 'teclado', 'metal', y=y, uvt='fit', bloq=False, sombra=False)
        c.caixa(x + .52, z + .28, .06, .1, .025, None, y=y, cor=(.9, .92, .95), bloq=False, sombra=False)


def vaso(c, x, z, e=1., y=0, cor=(.95, .93, .9), planta=None):
    """vaso torneado com planta: folhagem em arco, arbusto podado ou flores"""
    k = np.array(cor, float)
    P = ((.0, .17), (.03, .19), (.05, .15), (.10, .17), (.26, .245), (.33, .25), (.35, .28), (.40, .28))
    for (h0, r0), (h1, r1) in zip(P, P[1:]):
        c.cil(x, z, r0 * e, max(h1 - h0, .004) * e, None, 'pedra_lisa', y=y + h0 * e, r2=r1 * e, n=14, cor=k * (1.08 if h0 >= .33 else .8 + h0 * .6), bloq=False, sombra=False)
    c.cil(x, z, .26 * e, .01, 'solo', None, y=y + .385 * e, n=14, bloq=False, sombra=False)
    c.bloq(x - .26 * e, z - .26 * e, x + .26 * e, z + .26 * e)
    if y < .05:
        c.somb_oval(x, z, .46 * e, f=.45)
    l = np.minimum(c._luz(np.array([[x, y + .8, z]]), np.array([[0, 1., 0]]))[0], 1.08)
    planta = planta or ('folhagem' if c.R.random() < .7 else 'flor')
    if planta == 'folhagem':
        for a, t, f in ((-.05, .92, .86), (.05, 1.02, 1.)):
            q = c.R.choice((0, 1))
            c.placa('folhagem', x + a * e, y + .34 * e, z + a * e, 1.12 * t * e, 1.12 * t * e, l * f, uv=(q, 0, 1 - q, 1), corp=l * f * .82)
    else:
        for a, b, t in ((-.12, -.05, .62), (.12, -.05, .62), (0, .06, .7)):
            c.florada(x + (a + b) * e, z + (b - a) * e, y + .36 * e, t * e, None if planta == 'flor' else planta, sombra=False)


def cortina(c, lado, a, b, y, h, cor=(.75, .1, .12), tex='cortina'):
    """cortina pregueada com sanefa e galao dourado"""
    c.quadro(lado, tex, (a + b) / 2, y, b - a, h, .1, cor, uv=(0, 0, max(1, round((b - a) / .9)), 1))
    c.faixa(lado, 'ouro', y + h - .06, .06, a - .06, b + .06, prof=.16)


def lustre(c, x, y, z, cor=(255, 214, 140)):
    """lustre de cristal com dois aros de velas"""
    c.cil(x, z, .02, 1.1, None, 'ouro', y=y + .1, n=5, bloq=False, sombra=False)
    for r, dy, n in ((.62, 0, 8), (.34, .3, 5)):
        c.cil(x, z, r, .06, None, 'ouro', y=y + dy, n=14, bloq=False, sombra=False, cor=(1.1, 1.1, 1.1))
        for i in range(n):
            a = i * 2 * math.pi / n + .3
            p, q = x + r * math.cos(a), z + r * math.sin(a)
            c.cil(p, q, .03, .15, None, None, y=y + dy + .06, n=5, cor=(1, .97, .86), bloq=False, sombra=False, lum=True)
            c.brilho(p, y + dy + .27, q, .17, cor)
            c.placa('halo', p, y + dy - .07, q, .09, .14, (.7, .85, 1), 'h', pe=False)
    c.brilho(x, y + .25, z, 1.35, cor, 95)


def lampada(c, lado, p, y, cor=(255, 226, 170), r=.45):
    """arandela na parede: suporte de latao, cupula e luz"""
    a, b = (.13, p) if lado == 'x' else (p, .13)
    c.caixa(*((0, p - .05, .1, .1) if lado == 'x' else (p - .05, 0, .1, .1)), .16, 'ouro', y=y - .12, bloq=False, sombra=False)
    c.cil(a, b, .06, .17, None, None, y=y, n=8, r2=.12, cor=(1, .95, .8), bloq=False, sombra=False, lum=True)
    c.brilho(a + .05, y + .15, b + .05, r, cor, 170)


def abajur(c, x, z, y=0, cor=(1, .86, .6)):
    """luminaria de cabeceira"""
    c.cil(x, z, .1, .03, 'ouro', 'ouro', y=y, n=10, bloq=False, sombra=False)
    c.cil(x, z, .025, .2, None, 'ouro', y=y + .03, n=6, bloq=False, sombra=False)
    c.cil(x, z, .17, .2, None, 'tecido', y=y + .2, r2=.1, n=12, cor=cor, bloq=False, sombra=False, lum=True)
    c.brilho(x, y + .3, z, .5, (255, 214, 140), 150)


def criado(c, x, z, w=.55, d=.5, h=.5, tex='madeira_escura', luz=True, cor=BR):
    """criado-mudo com gavetas"""
    c.bloco(x, z, w, d, h, tex, 'gaveta', uv=(0, 0, 1, 2), cor=cor, sombra=True, bloq=True)
    if luz:
        abajur(c, x + w / 2, z + d / 2, h)


def comoda(c, x, z, w, d, h, n=2, m=3, tex='madeira', cor=BR):
    """comoda de n colunas e m gavetas"""
    c.caixa(x, z, w, d, h, tex, 'gaveta', cor=cor, uv=(0, 0, n, m))
    c.filete(x, z, w, d, h + .003, tex, cor)


def escrivaninha(c, x, z, lado='x', w=1.6, d=.7, h=.68, tex='madeira', cor=BR):
    """mesa de estudo com gaveteiro. lado = parede onde encosta"""
    W, D = (d, w) if lado == 'x' else (w, d)
    c.bloco(x, z, W, D, .06, tex, y=h - .06, cor=cor)
    if lado == 'x':
        c.caixa(x, z + .02, d - .06, .42, h - .06, tex, 'gaveta', cor=cor, uv=(0, 0, 1, 3), bloq=False, sombra=False)
        c.caixa(x, z + w - .08, d - .06, .07, h - .06, tex, cor=np.array(cor) * .85, bloq=False, sombra=False)
    else:
        c.caixa(x + .02, z, .42, d - .06, h - .06, tex, 'gaveta', cor=cor, uv=(0, 0, 1, 3), bloq=False, sombra=False)
        c.caixa(x + w - .08, z, .07, d - .06, h - .06, tex, cor=np.array(cor) * .85, bloq=False, sombra=False)
    c.bloq(x, z, x + W, z + D)
    c.somb(x, z, x + W, z + D)


def livrinhos(c, x, z, y, n=4):
    """pilha de livros"""
    for i in range(n):
        k = ((.65, .2, .2), (.2, .36, .66), (.75, .6, .25), (.25, .5, .32), (.5, .32, .6))[c.R.randrange(5)]
        a, b = c.R.uniform(-.03, .03), c.R.uniform(-.03, .03)
        c.caixa(x + a, z + b, .3, .22, .06, 'capa', 'paginas', y=y + i * .062, cor=k, corl=(1, 1, 1), uvt='fit', bloq=False, sombra=False)


def baralho(c, x, z, y, n=4):
    """cartas espalhadas sobre a mesa e um monte"""
    c.caixa(x, z, .13, .19, .06, 'verso_carta', 'paginas', y=y, uvt='fit', bloq=False, sombra=False)
    for i in range(n):
        a, b = x + .2 + i * .16, z + c.R.uniform(-.03, .03)
        u = c.R.randrange(4) / 4
        c.quad('cartas', (a, y + .008, b + .19), (a + .13, y + .008, b + .19), (a + .13, y + .008, b), (a, y + .008, b), (0, 1, 0), (u, 0, u + .25, 1))


def estandarte(c, lado, p, y=1.5, w=.8, h=1.9, cor=AZUL, prof=.07):
    """estandarte de dormitorio: pano com ponta, galao e brasao"""
    c.faixa(lado, 'ouro', y + h, .07, p - w * .6, p + w * .6, prof=prof + .08)
    c.quadro(lado, 'tecido', p, y, w, h, prof, cor, uv=(0, 0, 1, 2))
    for q in (-1, 1):
        c.quadro(lado, 'ouro', p + q * (w / 2 - .035), y, .05, h, prof + .012)
    c.faixa(lado, 'ouro', y - .02, .07, p - w / 2, p + w / 2, prof=prof + .02)
    c.quadro(lado, 'brasao', p, y + h * .45, w * .72, w * .72, prof + .02, tipo='c')


def lixeira(c, x, z, cor=(.5, .58, .66)):
    c.cil(x, z, .17, .5, None, 'metal', r2=.2, n=10, cor=cor)
    c.cil(x, z, .22, .06, 'metal_escuro', 'metal', y=.5, n=10, cor=cor, bloq=False, sombra=False)


def relogio(c, lado, p, y=2.3, t=.5):
    c.quadro(lado, 'relogio', p, y, t, t, .09, tipo='c')


def bau(c, x, z, w=1., d=.62, dir_='z', cor=BR, aberto=False):
    """bau de madeira com cintas de metal"""
    W, D_ = (w, d) if dir_ == 'z' else (d, w)
    c.caixa(x, z, W, D_, .42, 'madeira_velha', cor=np.array(cor) * (1.2, 1.05, .9))
    c.bloco(x - .03, z - .03, W + .06, D_ + .06, .16, 'madeira_escura', y=.42, cor=cor)
    for q in (.16, .8):
        if dir_ == 'z':
            c.caixa(x + W * q - .04, z - .04, .08, D_ + .08, .6, 'ouro', cor=(.8, .75, .7), bloq=False, sombra=False)
        else:
            c.caixa(x - .04, z + D_ * q - .04, W + .08, .08, .6, 'ouro', cor=(.8, .75, .7), bloq=False, sombra=False)
    if dir_ == 'z':
        c.caixa(x + W / 2 - .07, z + D_, .14, .06, .18, 'ouro', y=.32, bloq=False, sombra=False)
    else:
        c.caixa(x + W, z + D_ / 2 - .07, .06, .14, .18, 'ouro', y=.32, bloq=False, sombra=False)


def bola(c, x, z, r, cor, y=0):
    """bola de gomos: tres aneis"""
    for a, b, k in ((0, .5, .75), (.5, 1.1, 1.), (1.1, 1.57, 1.15)):
        r0, r1 = [r * math.cos(v - .5) if v < 1.5 else 0.01 for v in (a, b)]
        y0, y1 = [y + r * .5 + r * math.sin(v - .5) for v in (a, b)]
        c.cil(x, z, r0, y1 - y0, None, None, y=y0, r2=r1, n=10, cor=np.minimum(np.array(cor) * k, 1), bloq=False, sombra=a == 0)


def globo(c, x, z, y=0):
    c.cil(x, z, .16, .05, 'madeira_escura', 'madeira_escura', y=y, n=10, bloq=False)
    c.cil(x, z, .03, .16, None, 'ouro', y=y + .05, n=6, bloq=False, sombra=False)
    bola(c, x, z, .2, (.3, .6, .85), y + .22)


def formulas(c, lado, a, b, y0, y1, cor=BR):
    """as contas que o Bastion escreve nas paredes"""
    c.quadro(lado, 'formulas', (a + b) / 2, y0, b - a, y1 - y0, .055, cor, uv=(0, 0, (b - a) / 2, (y1 - y0) / 2), tipo='c')


def arranjo(c, x, y, z, e=.8):
    """arranjo de flores para vasos e mesas"""
    e *= .72
    if e > .4:
        q = c.R.choice((0, 1))
        c.placa('folhagem', x, y - .04, z, e * 1.1, e * .95, (.95, 1, .95), uv=(q, 0, 1 - q, 1))
    for a, b, t in ((-.24, .0, .8), (.24, .0, .8), (0, .16, .92)):
        c.florada(x + (a + .08) * e, z + (-a + .08) * e, y - .05 + b * e, t * e, sombra=False)


def guarda_roupa(c, x, z, w, h, roupas, tex='madeira_escura', cor=BR, p=.46):
    """guarda-roupa aberto, de frente para +z: uniformes no cabideiro, gavetas embaixo e cornija.
    roupas: (textura do jogo, recorte da textura, meio, largura, altura, cor)"""
    k = np.array(cor, float)
    e, g = .06, .46

    def cx(a, b, y, l, d, t, f=1.):
        c.caixa(x + a, z + b, l, d, t, tex, y=y, cor=k * f, bloq=False, sombra=False)
    cx(0, 0, 0, w, p, .08, .8)
    c.caixa(x, z, w, p - .01, g - .08, tex, 'gaveta', y=.08, cor=k, uv=(0, 0, 2, 1), bloq=False, sombra=False)
    for a in (0, w - e):
        cx(a, 0, g, e, p, h - g, .95)
    cx(-.04, 0, h, w + .08, p + .05, .09, 1.05)
    c.filete(x - .04, z, w + .08, p + .05, h + .093, tex, k)
    c.quad(tex, (x + e, g, z + .04), (x + w - e, g, z + .04), (x + w - e, h, z + .04), (x + e, h, z + .04), (0, 0, 1), (0, 0, 1, 1), k * .5)
    c.caixa(x + e, z + p * .42, w - 2 * e, .035, .04, 'ouro', y=h - .14, bloq=False, sombra=False)
    for i, (t, uv, m, l, a, q) in enumerate(roupas):
        X, Y, Z = x + w * m, h - .13, z + p * (.55 + .16 * i)
        c.quad(t, (X - l / 2, Y - a, Z), (X + l / 2, Y - a, Z), (X + l / 2, Y, Z), (X - l / 2, Y, Z), (0, 0, 1), uv, q, 'c')
    c.bloq(x, z, x + w, z + p)
    c.somb(x, z, x + w, z + p)
