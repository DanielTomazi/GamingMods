"""As areas novas. Cada funcao monta uma sala com o kit.

lugar = item do mapa do campus que ganha a area na lista:
0 Slifer, 1 Ra, 2 Obelisco masculino, 3 Obelisco feminino, 4 Academia, 5 penhasco, 6 porto,
7 dormitorio abandonado, 8 floresta, 9 vulcao, 10 praia, 11 laboratorio."""
import math
import numpy as np
from kit import Cena

AREAS = []
FORA, DENTRO, ESCURO = '07_01', '11_01', '10_01'
OURO = (1, .78, .3)
AZUL = (.45, .65, 1)
BR = (1, 1, 1)


def area(nome, lugar, luz=DENTRO):
    def f(fn):
        AREAS.append(dict(nome=nome, lugar=lugar, luz=luz, fn=fn))
        return fn
    return f


# ================================================================ moveis de uso repetido
def carteira(c, x, z, n=1, cor=(1, 1, 1)):
    """bancada de aula comprida, clara, com monitor embutido, virada para x menor"""
    d = 1.1 * n
    c.caixa(x + .06, z + .05, .38, d - .1, .56, 'metal', cor=np.array(cor) * (.78, .84, .92), bloq=False, sombra=False)
    c.bloco(x - .02, z - .04, .56, d + .08, .07, 'madeira_clara', y=.56, cor=cor)
    c.bloq(x, z, x + .5, z + d)
    c.somb(x, z, x + .5, z + d)
    for i in range(n):
        q = z + i * 1.1 + .3
        if c.R.random() < .7:
            c.caixa(x + .16, q, .26, .36, .025, 'livro_aberto' if c.R.random() < .5 else 'papeis', 'paginas', y=.63, uvt='fit', bloq=False, sombra=False)
    c.caixa(x + .72, z + .05, .36, d - .1, .1, 'estofado', y=.26, cor=np.array(cor) * (.25, .42, .82), bloq=False, sombra=False)
    c.caixa(x + 1.04, z + .05, .07, d - .1, .36, 'estofado', y=.36, cor=np.array(cor) * (.25, .42, .82), bloq=False, sombra=False)
    c.caixa(x + .82, z + .1, .12, d - .2, .26, 'metal_escuro', bloq=False, sombra=False)
    c.bloq(x + .72, z, x + 1.1, z + d)
    c.somb(x + .75, z, x + 1.1, z + d, f=.3, b=.15)


def lousa(c, lado, p, w=3.4, y=1.1, h=1.4):
    """lousa com a materia do dia, canaleta e giz"""
    c.quadro(lado, 'lousa', p, y, w, h, .07, moldura='madeira')
    c.faixa(lado, 'madeira', y - .14, .05, p - w / 2, p + w / 2, prof=.2)
    for i, k in enumerate(((1, 1, 1), (1, .85, .4), (.95, .5, .5))):
        a = p - w * .3 + i * .16
        c.faixa(lado, None, y - .09, .025, a, a + .1, prof=.15, cor=k)


def armarios(c, x, z, n, dir_='z', cor=BR):
    """fileira de armarios de aco"""
    for i in range(n):
        if dir_ == 'z':
            c.caixa(x + i * .62, z, .6, .55, 1.9, 'metal', 'armario', uv='fit', cor=cor)
        else:
            c.caixa(x, z + i * .62, .55, .6, 1.9, 'metal', 'armario', uv='fit', cor=cor)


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


def vidros(c, x, z, y, n=5, w=.9):
    """frascos de alquimia: bojo, gargalo, rolha e um reflexo"""
    cores = [(1, .3, .28), (.3, .85, .45), (.3, .55, 1), (.98, .75, .2), (.75, .38, .95), (.3, .88, .92)]
    for i in range(n):
        k = np.array(cores[c.R.randrange(6)])
        a, b = x + (i + .5) * w / n, z + c.R.uniform(.12, .4)
        r = c.R.uniform(.06, .085)
        c.cil(a, b, r * .75, r * .9, None, None, y=y, n=8, r2=r, cor=k * .75, bloq=False, sombra=False, lum=True)
        c.cil(a, b, r, r, None, None, y=y + r * .9, n=8, r2=r * .4, cor=k, bloq=False, sombra=False, lum=True)
        c.cil(a, b, r * .4, .07, None, None, y=y + r * 1.9, n=6, cor=(.85, .95, 1), bloq=False, sombra=False, lum=True)
        c.cil(a, b, r * .45, .035, 'madeira', 'madeira', y=y + r * 1.9 + .07, n=6, bloq=False, sombra=False)
        c.placa('halo', a + .05, y + r, b + .05, .09, .09, (.8, .8, .8), 'h', pe=False)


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


def tanque(c, x, z, w, d, h, borda, cor=(.35, .75, .85), b=.32, corb=BR, vapor=0):
    """banheira ou piscina de borda alta com agua clara"""
    for a in ((x, z, w, b), (x, z + d - b, w, b), (x, z + b, b, d - 2 * b), (x + w - b, z + b, b, d - 2 * b)):
        c.caixa(*a, h, borda, cor=corb, bloq=False, sombra=False)
    for a in ((x - .05, z - .05, w + .1, b + .1), (x - .05, z + d - b - .05, w + .1, b + .1), (x - .05, z + b, b + .1, d - 2 * b), (x + w - b - .05, z + b, b + .1, d - 2 * b)):
        c.bloco(*a, .06, 'pedra_lisa', y=h, cor=(1, 1, 1))
    c.bloq(x, z, x + w, z + d)
    c.somb(x, z, x + w, z + d)
    A, B_, C, D = x + b, z + b, x + w - b, z + d - b
    y = h - .1
    k = np.array(cor, float) * 1.25
    c.quad('agua', (A, y, D), (C, y, D), (C, y, B_), (A, y, B_), (0, 1, 0), None, np.minimum(k, 1), lum=True)
    c.quad('caustica', (A, y + .02, D), (C, y + .02, D), (C, y + .02, B_), (A, y + .02, B_), (0, 1, 0), (0, 0, (C - A) / 1.6, (D - B_) / 1.6), tipo='a', corm=(80, 100, 100, 255))
    for i in range(vapor):
        c.vapor(x + c.R.uniform(.12, .88) * w, h + c.R.uniform(.25, .9), z + c.R.uniform(.12, .88) * d, c.R.uniform(.6, 1.1), forca=105)


def arena(c, x, z, r=3., cor=(.12, .75, .15), h=.4, campo=BR, lado='metal', topo=None, rampas=True):
    """palco redondo de duelo, com aro, luzes na borda e o campo marcado; da para subir pelas rampas"""
    cor = np.array(cor, float)
    n = 32
    c.cil(x, z, r + .16, h - .1, None, lado, n=n, bloq=False, cor=(.75, .8, .86))
    c.cil(x, z, r + .2, .1, None, 'metal', y=h - .1, n=n, bloq=False, sombra=False, cor=(1.1, 1.1, 1.1))
    P, C = [], []
    an = [(0, 1.), (r * .45, .95), (r * .88, .72), (r * .9, .3), (r * .97, .3), (r * .975, 2.2), (r + .2, 2.2)]
    for (r0, a0), (r1, a1) in zip(an, an[1:]):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            q = [(x + r0 * math.cos(a), h, z + r0 * math.sin(a)), (x + r1 * math.cos(a), h, z + r1 * math.sin(a)), (x + r1 * math.cos(b), h, z + r1 * math.sin(b)), (x + r0 * math.cos(b), h, z + r0 * math.sin(b))]
            k = [np.clip(cor * v, 0, 1) if v <= 1 else np.array((.85, .88, .92)) for v in (a0, a1, a1, a0)]
            if a0 == 2.2 or a1 == 2.2:
                k = [np.array((.85, .88, .92))] * 4
            for f in ((0, 3, 2), (0, 2, 1)):
                if r0 == 0 and f[1] == 3:
                    continue
                P.append([q[g] for g in f]); C.append([k[g] for g in f])
    U_ = [[(p[0] / 2, p[2] / 2) for p in t] for t in P]
    c.tris(topo or 'carpete', P, U_, np.array(C))
    w = r * .8
    c.campo(x - w / 2, z - r * .84, w, r * 1.68, campo, y=h + .02)
    for i in range(0, n, 2):
        a = 2 * math.pi * (i + .5) / n
        if math.cos(a) + math.sin(a) > -.3:
            c.placa('halo', x + (r + .2) * math.cos(a), h - .2, z + (r + .2) * math.sin(a), .34, .34, np.minimum(cor * .8 + .2, 1), 'h', pe=False)
    q = int(r * 2)
    for i in range(-q, q + 1):
        for j in range(-q, q + 1):
            a, b = x + i * .5, z + j * .5
            if (a - x) ** 2 + (b - z) ** 2 <= (r - .1) ** 2:
                c.anda(a - .2, b - .2, a + .2, b + .2, 1, h)
    if rampas:
        for s in (-1, 1):
            z0 = z + r - .15 if s > 0 else z - r - .85
            c.degraus(x - .7, z0, 1.4, 1., h, 3, 'z', 'piso_metal', sobe=-1 if s > 0 else 1)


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


def estatua(c, x, z, h=1.8, cor=(.8, .8, .78), tex='pedra_lisa'):
    """guardiao de pedra: pedestal, manto, bracos cruzados, ombreiras e toucado"""
    cor = np.array(cor, float)
    o = lambda *a, **k: c.cil(*a, bloq=False, sombra=False, **k)
    c.bloco(x - .5, z - .5, 1., 1., .16, tex, cor=cor * .9, bloq=True, sombra=True)
    c.bloco(x - .4, z - .4, .8, .8, .26, tex, y=.16, cor=cor)
    y = .42
    o(x, z, .34, h * .1, None, tex, y=y, r2=.3, n=10, cor=cor * .9)
    o(x, z, .3, h * .36, None, tex, y=y + h * .1, r2=.24, n=10, cor=cor)
    o(x, z, .25, h * .05, None, 'ouro', y=y + h * .44, r2=.26, n=10)
    o(x, z, .25, h * .2, None, tex, y=y + h * .49, r2=.36, n=10, cor=cor)
    o(x, z, .36, h * .07, tex, tex, y=y + h * .69, r2=.17, n=10, cor=cor * 1.05)
    c.caixa(x + .12, z - .2, .22, .42, .09, tex, y=y + h * .55, cor=cor * 1.08, bloq=False, sombra=False)
    c.caixa(x - .2, z + .12, .42, .22, .09, tex, y=y + h * .59, cor=cor * 1.08, bloq=False, sombra=False)
    o(x, z, .13, h * .16, None, tex, y=y + h * .76, r2=.15, n=10, cor=cor)
    o(x, z, .21, h * .13, None, 'ouro', y=y + h * .78, r2=.18, n=10, cor=(.9, .85, .8))
    o(x, z, .18, h * .1, tex, tex, y=y + h * .91, r2=.09, n=10, cor=cor * 1.05)
    for a, b in ((.17, .05), (.05, .17)):
        c.placa('halo', x + a, y + h * .86, z + b, .09, .06, (.3, .9, .8), 'h', pe=False)


def olho_wdjat(c, lado, p, y, t, cor=OURO, prof=.12, lum=True):
    """o Olho de Wdjat dourado na parede. t = largura; y = altura do centro"""
    c.quadro(lado, 'olho_wdjat', p, y - t * .28, t, t * .5, prof, np.minimum(np.array(cor) * (1, 1.25, 2.2), 1), tipo='c', lum=lum)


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


def vela(c, x, z, y=0, h=.22):
    c.cil(x, z, .04, h, None, None, y=y, n=6, cor=(.95, .92, .8), bloq=False, sombra=False)
    c.placa('chama', x, y + h - .02, z, .12, .22, (1, 1, 1), 'f')
    c.brilho(x, y + h + .08, z, .3, (255, 170, 70), 80)


def poste(c, x, z, h=2.4, cor=(255, 232, 180), y=0):
    """poste de jardim"""
    c.cil(x, z, .13, .2, None, 'metal_escuro', y=y, r2=.07, n=8)
    c.cil(x, z, .045, h - .2, None, 'metal_escuro', y=y + .2, n=6, bloq=False, sombra=False)
    c.cil(x, z, .1, .28, None, None, y=y + h, r2=.17, n=8, cor=(1, .96, .8), bloq=False, sombra=False, lum=True)
    c.cil(x, z, .21, .13, None, 'metal_escuro', y=y + h + .28, r2=.02, n=8, bloq=False, sombra=False)
    c.brilho(x, y + h + .15, z, .8, cor, 150)


# ================================================================ ACADEMIA (4)
def academia(ac, w, d, pz=None, h=3.4, piso='piso_tec', par='par_tec', cp=BR, cw=BR, **k):
    c = Cena(ac, w, d, pz, **k)
    c.sala(piso, par, h, 2., 2., cp, cw, rodape='metal')
    return c


VERM, AMAR, AZUL = (.85, .16, .16), (.95, .74, .16), (.18, .36, .85)      # Slifer, Ra e Obelisco


def estandarte(c, lado, p, y=1.5, w=.8, h=1.9, cor=AZUL, prof=.07):
    """estandarte de dormitorio: pano com ponta, galao e brasao"""
    c.faixa(lado, 'ouro', y + h, .07, p - w * .6, p + w * .6, prof=prof + .08)
    c.quadro(lado, 'tecido', p, y, w, h, prof, cor, uv=(0, 0, 1, 2))
    for q in (-1, 1):
        c.quadro(lado, 'ouro', p + q * (w / 2 - .035), y, .05, h, prof + .012)
    c.faixa(lado, 'ouro', y - .02, .07, p - w / 2, p + w / 2, prof=prof + .02)
    c.quadro(lado, 'brasao', p, y + h * .45, w * .72, w * .72, prof + .02, tipo='c')


def maquina(c, x, z, dir_='z'):
    """maquina de bebidas; dir_ = parede onde encosta"""
    w, d = (.95, .65) if dir_ == 'z' else (.65, .95)
    c.caixa(x, z, w, d, 1.8, 'metal', cor=(.55, .66, .85))
    if dir_ == 'z':
        c.quad('maquina', (x + .04, .08, z + d + .01), (x + w - .04, .08, z + d + .01), (x + w - .04, 1.74, z + d + .01), (x + .04, 1.74, z + d + .01), (0, 0, 1), 'fit', lum=True)
    else:
        c.quad('maquina', (x + w + .01, .08, z + d - .04), (x + w + .01, .08, z + .04), (x + w + .01, 1.74, z + .04), (x + w + .01, 1.74, z + d - .04), (1, 0, 0), 'fit', lum=True)
    c.brilho(x + w * .7, 1.1, z + d * .7 + .2, .9, (150, 200, 255), 60)


def lixeira(c, x, z, cor=(.5, .58, .66)):
    c.cil(x, z, .17, .5, None, 'metal', r2=.2, n=10, cor=cor)
    c.cil(x, z, .22, .06, 'metal_escuro', 'metal', y=.5, n=10, cor=cor, bloq=False, sombra=False)


def poltronas(c, x, z0, z1, cor=(.8, .16, .16), y=0, passo=.62, dir_=-1):
    """fileira de poltronas de plateia viradas para -x (dir_=-1)"""
    n = max(1, int((z1 - z0) / passo)); p = (z1 - z0) / n
    c.caixa(x + .06, z0 + .05, .34, z1 - z0 - .1, .2, 'metal_escuro', y=y, sombra=False)
    c.somb(x - .05, z0, x + .55, z1, y)
    for i in range(n):
        z = z0 + i * p
        c.caixa(x, z + .06, .44, p - .12, .13, 'couro', y=y + .2, cor=cor, bloq=False, sombra=False)
        b = x + .4 if dir_ < 0 else x - .06
        c.caixa(b, z + .05, .11, p - .1, .52, 'estofado', y=y + .22, cor=cor, uvt='fit', uv=(0, 0, 1, 1), bloq=False, sombra=False)
    for i in range(n + 1):
        c.caixa(x + .02, z0 + i * p - .03, .42, .06, .07, 'madeira_escura', y=y + .42, bloq=False, sombra=False)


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


def anel_chao(c, x, z, r0, r1, cor, y=.03, tex=None, n=28, lum=False):
    """anel pintado no chao"""
    P, U_ = [], []
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        q = [(x + r * math.cos(t), y, z + r * math.sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))]
        for f in ((0, 3, 2), (0, 2, 1)):
            P.append([q[g] for g in f]); U_.append([(q[g][0] / 2, q[g][2] / 2) for g in f])
    c.tris(tex, P, U_, cor, lum=lum)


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


def facho(c, x, y, z, w, h, cor=(1, .95, .8)):
    """feixe de luz vindo do teto"""
    c.placa('raio', x, y, z, w, h, cor, 'h', pe=True)


def corrente(c, x, z, y0, y1, cor=(.8, .8, .85)):
    """corrente pendurada, de elos alternados"""
    n = max(2, int((y1 - y0) / .2))
    for i in range(n):
        a, b = (.13, .04) if i % 2 else (.04, .13)
        c.caixa(x - a / 2, z - b / 2, a, b, .22, 'metal_escuro', y=y0 + i * (y1 - y0) / n, cor=cor, bloq=False, sombra=False)


def circulo(c, x, z, r, cor=(120, 90, 200), y=.03, tex='circulo_magico'):
    """circulo magico aceso no chao"""
    c.quad(tex, (x - r, y, z + r), (x + r, y, z + r), (x + r, y, z - r), (x - r, y, z - r), (0, 1, 0), 'fit', tipo='a', corm=(*cor, 255))


def barraca(c, x, z, w, cor, itens='cartas', luzes=True):
    """barraca de festival: balcao forrado, toldo listrado com franja, lanternas e mercadoria"""
    c.bloco(x, z, w, 1., .85, 'madeira', 'par_tabua', bloq=True, sombra=True)
    c.quad('tecido', (x + .1, .25, z + 1.02), (x + w - .1, .25, z + 1.02), (x + w - .1, .8, z + 1.02), (x + .1, .8, z + 1.02), (0, 0, 1), (0, 0, w, .5), cor)
    for a in (x, x + w - .1):
        c.caixa(a, z - .1, .1, .1, 2.6, 'madeira_escura', bloq=False, sombra=False); c.caixa(a, z + 1.05, .1, .1, 2.2, 'madeira_escura', bloq=False, sombra=False)
    k = np.array(cor)
    t = 'toldo_azul' if k[2] > .7 else 'toldo_ouro' if k[1] > .7 else 'toldo_verde' if k[1] > .5 else 'toldo'
    c.quad(t, (x - .25, 2.15, z + 1.7), (x + w + .25, 2.15, z + 1.7), (x + w + .25, 2.75, z - .3), (x - .25, 2.75, z - .3), (0, 1, .3), (0, 0, round(w / 1.6), 1))
    c.quad(t, (x - .25, 1.88, z + 1.71), (x + w + .25, 1.88, z + 1.71), (x + w + .25, 2.16, z + 1.71), (x - .25, 2.16, z + 1.71), (0, 0, 1), (0, .6, round(w / 1.6), .95), (.85, .85, .85))
    c.caixa(x - .02, z - .12, w, .06, 1.2, 'par_tabua', y=.85, bloq=False, sombra=False)
    if itens == 'cartas':
        for i in range(int(w / .8)):
            baralho(c, x + .12 + i * .8, z + .15, .86, 2); baralho(c, x + .2 + i * .8, z + .6, .86, 2)
    elif itens == 'comida':
        for i in range(int(w / .5)):
            c.cil(x + .3 + i * .5, z + .5, .14, .07, 'pedra_lisa', None, y=.86, n=10, bloq=False, sombra=False)
            c.cil(x + .3 + i * .5, z + .5, .1, .1, None, None, y=.9, n=8, r2=.04, cor=((.75, .45, .2), (.95, .8, .4), (.85, .3, .2))[i % 3], bloq=False, sombra=False)
    else:
        for i in range(int(w / .42)):
            bola(c, x + .25 + i * .42, z + .3 + (i % 2) * .35, .13, ((.95, .4, .4), (.4, .6, .95), (.98, .85, .35), (.5, .85, .5))[i % 4], .86)
    if luzes:
        for i in range(3):
            q = x + w * (i + .5) / 3
            c.cil(q, z + 1.6, .13, .26, None, None, y=1.6, n=8, r2=.13, cor=(1, .45, .25), bloq=False, sombra=False, lum=True)
            c.brilho(q, 1.73, z + 1.65, .4, (255, 170, 80), 130)


def varal(c, x0, x1, z, h=2.75, eixo='x', postes=True):
    """cordao de bandeirolas entre dois postes"""
    n = max(1, round(abs(x1 - x0) / 3.2)); m = 4
    f = (lambda q, y: (q, y, z)) if eixo == 'x' else (lambda q, y: (z, y, q))
    for i in range(n):
        a, L = x0 + (x1 - x0) * i / n, (x1 - x0) / n
        for k in range(m):
            t, u = k / m, (k + 1) / m
            y0, y1 = h - 1.6 * t * (1 - t), h - 1.6 * u * (1 - u)
            p, q = a + L * t, a + L * u
            P = (f(p, y0 - .4), f(q, y1 - .4), f(q, y1), f(p, y0))
            N = (0, 0, 1) if eixo == 'x' else (1, 0, 0)
            if eixo != 'x':
                P = (P[1], P[0], P[3], P[2])
            c.quad('bandeirola', *P, N, (t * abs(L) / 1.6, 0, u * abs(L) / 1.6, 1), tipo='c')
    if postes:
        for q in (x0, x1):
            a, b = (q, z) if eixo == 'x' else (z, q)
            c.cil(a, b, .07, h + .15, None, 'madeira_escura', n=6)
            bola(c, a, b, .1, (.95, .8, .3), h + .12)


def ilha(c, borda, y=0, fundo=-4.2, chao='grama', pedra='rocha', cor=(1.12, .92, .74), folga=.5, passo=.8, seed=3):
    """planalto recortado: borda = linha da frente, da direita para a esquerda; o que fica atras dela e chao.
    A encosta tem saliencias e a grama cai pela beira."""
    from kit import _suave2
    P = np.array(borda, float)
    L = [P[0]]
    for a, b in zip(P, P[1:]):                     # borda com ondulacao
        n = max(1, round(np.linalg.norm(b - a) / passo)); d = (b - a) / np.linalg.norm(b - a); m = np.array([-d[1], d[0]])
        for k in range(1, n + 1):
            t = k / n; w = .28 * math.sin((len(L)) * 1.9) * (1 if k < n else .4)
            q = a + (b - a) * t + m * w
            L.append(np.array([min(max(q[0], 0), c.w), min(max(q[1], 0), c.d)]))
    L[-1] = P[-1]
    T = [np.array([c.w, 0.])] + L + ([np.array([0., 0.])] if L[-1][0] < .01 and L[-1][1] > .01 else [])
    F, V, C = [], [], []
    k0 = c._t(chao, 2., True); tx, kc, esc = k0; esc = esc[0]; kc = np.array(kc, float)
    for i in range(1, len(T) - 1):
        a, b = T[i], T[i + 1]; n = 7
        for u in range(n):
            g = lambda w, s: T[0] + (a + (b - a) * s - T[0]) * w
            q = [g(u / n, 0), g((u + 1) / n, 0), g((u + 1) / n, 1), g(u / n, 1)]
            for f in ((0, 1, 2), (0, 2, 3)):
                t = [q[j] for j in f]
                vz = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])
                if abs(vz) < 1e-6:
                    continue
                if vz > 0:
                    t = t[::-1]
                F.append([(p[0], y, p[1]) for p in t]); V.append([(p[0] / esc, -p[1] / esc) for p in t])
                C.append([np.ones(3) * (.86 + .26 * float(_suave2(np.array(p[0] / 4.1), np.array(p[1] / 3.7), 5))) for p in t])
    c.tris(chao, F, V, np.array(C), suave=np.tile((0, 1., 0), (len(F), 3, 1)))
    c.pisos.append((0, 0, c.w, c.d, tx))
    dentro = [(float(p[0]), float(p[1])) for p in T]
    c.cel[:] = 0
    for i in range(int(c.w * 2)):
        for j in range(int(c.d * 2)):
            a, b = i / 2 + .25, j / 2 + .25
            if all(_dentro(a + q * folga, b + w * folga, dentro) for q, w in ((0, 0), (1, 0), (0, 1), (-1, 0), (.7, .7), (-.7, .7), (.7, -.7)) if 0 < a + q * folga < c.w and 0 < b + w * folga):
                c.anda(a - .23, b - .23, a + .23, b + .23, 1, y)
    c._ilha = dentro
    # encosta
    nl = max(3, round((y - fundo) / .95)); K = np.arange(nl + 1) / nl
    Lm = np.array(L); d = np.gradient(Lm, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nrm = np.c_[-d[:, 1], d[:, 0]]
    if (nrm * (Lm - np.array([c.w * .7, c.d * .2]))).sum() < 0:
        nrm = -nrm
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Lm, axis=0), axis=1))]
    G = np.zeros((nl + 1, len(L), 3)); D = np.zeros((nl + 1, len(L)))
    for j, k in enumerate(K):
        r = _suave2(s / 1.5, np.full(len(s), k * nl / 1.5), seed) - .5; r2 = _suave2(s / .8, np.full(len(s), k * nl / 2.6), seed + 1) - .5
        q = (.75 * k + (r * 1.3 + r2 * .7) * min(1, k * 4) + .12 * min(1, k * 9))
        G[j, :, 0], G[j, :, 2], G[j, :, 1] = Lm[:, 0] + nrm[:, 0] * q, Lm[:, 1] + nrm[:, 1] * q, y + (fundo - y) * k; D[j] = r + r2 * .6
    gu, gv = np.gradient(G, axis=1), np.gradient(G, axis=0); N = np.cross(gu, gv); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9
    if (N[..., 0] * nrm[:, 0] + N[..., 2] * nrm[:, 1]).mean() < 0:
        N = -N
    F, V, C, S = [], [], [], []
    for j in range(nl):
        for i in range(len(L) - 1):
            I = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
            for f in ((0, 1, 2), (0, 2, 3)):
                p = [G[I[k]] for k in f]
                if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), sum(N[I[k]] for k in f)) < 0:
                    f = f[::-1]
                F.append([G[I[k]] for k in f]); V.append([(s[I[k][1]] / 2.6, G[I[k]][1] / 2.6) for k in f]); S.append([N[I[k]] for k in f])
                C.append([np.array(cor) * np.clip(.92 + D[I[k]] * .7, .55, 1.2) * (1.05 - .4 * K[I[k][0]]) for k in f])
    c.tris(pedra, F, V, np.array(C), suave=np.array(S))
    if tx == 'grama':
        for i in range(len(L) - 1):
            a, b = Lm[i] + nrm[i] * .1, Lm[i + 1] + nrm[i + 1] * .1
            if nrm[i].sum() + nrm[i + 1].sum() > -.4:
                c.quad('beiral', (a[0], y - .4, a[1]), (b[0], y - .4, b[1]), (b[0], y + .012, b[1]), (a[0], y + .012, a[1]), (nrm[i][0], .7, nrm[i][1]), (s[i] / 1.5, 0, s[i + 1] / 1.5, 1), kc, 'c')
    return Lm, nrm


def escolho(c, x, z, r, h, y, cor=(1.1, .95, .8)):
    """rochedo no mar, com pedras menores encostadas e espuma em volta"""
    c.pedra(x, z, r, h, y=y - .15, bloq=False, cor=cor, musgo=.5)
    c.pedra(x + r * .8, z + r * .5, r * .5, h * .42, y=y - .12, bloq=False, cor=cor); c.pedra(x - r * .6, z + r * .85, r * .4, h * .28, y=y - .12, bloq=False, cor=cor)
    espuma(c, x, z, r * 1.7, y + .05)


def espuma(c, x, z, r, y, forca=150):
    """anel de espuma na agua em volta de uma pedra"""
    c.anel_uv = None
    n = 18; T, V = [], []
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        w = lambda t: 1 + .12 * math.sin(t * 5 + x) + .07 * math.sin(t * 9)
        p = lambda q, t: (x + r * q * w(t) * math.cos(t), y, z + r * q * w(t) * math.sin(t))
        q = [(p(.45, a), (i / 6, .95)), (p(1., a), (i / 6, .05)), (p(1., b), ((i + 1) / 6, .05)), (p(.45, b), ((i + 1) / 6, .95))]
        for f in ((0, 1, 2), (0, 2, 3)):
            f = f if np.cross(np.subtract(q[f[1]][0], q[f[0]][0]), np.subtract(q[f[2]][0], q[f[0]][0]))[1] > 0 else f[::-1]
            T.append([q[k][0] for k in f]); V.append([q[k][1] for k in f])
    c.tris('espuma', T, V, np.array((1., 1., 1.)) * forca / 150, 'f', lum=True)


def cerca(c, P, h=.85, cor=(1, .92, .8)):
    """cerca rustica: mourao e duas varas entre os pontos"""
    for x, z in P:
        c.cil(x, z, .085, h, 'anel_tronco', 'casca', n=7, r2=.075, uvt='fit', cor=cor, bloq=False, sombra=False); c.somb_oval(x, z, .2)
    for (a, b), (e, f) in zip(P, P[1:]):
        for y in (.32, .64):
            tubo(c, [(a, y, b), ((a + e) / 2, y - .02, (b + f) / 2), (e, y + .02, f)], (.045,) * 3, 'casca', cor, 6)
        n = max(2, int(math.hypot(e - a, f - b) * 3))
        for i in range(n + 1):
            u, v = a + (e - a) * i / n, b + (f - b) * i / n; c.bloq(u - .2, v - .2, u + .2, v + .2)


def cogumelo(c, x, z, e=1., cor=(.85, .2, .15), y=0):
    c.cil(x, z, .05 * e, .16 * e, None, None, y=y, n=7, r2=.04 * e, corl=(.95, .9, .8), bloq=False, sombra=False)
    c.disco(x, z, y + .12 * e, [(0, .15 * e, 1.15), (.1 * e, .12 * e, 1.05), (.17 * e, .03 * e, .8), (.15 * e, 0, .5)], None, 9, cor)
    for a in (.6, 2., 3.6, 5.):
        c.disco(x + .08 * e * math.cos(a), z + .08 * e * math.sin(a), y + .262 * e, [(0, .004, 1), (.02 * e, 0, 1)], None, 5, (1, .97, .9))


def tronco_caido(c, a, b, r=.32):
    """tronco derrubado com musgo e o corte aparecendo"""
    tora(c, a, b, r, (.95, .9, .8), 11)
    a, b = np.array(a, float), np.array(b, float)
    c.somb_oval(*((a + b) / 2)[[0, 2]], abs(b - a)[0] / 2 + r * 1.2, abs(b - a)[2] / 2 + r * 1.2, f=.5)
    for t in (.15, .32, .5, .68, .86):
        p = a + (b - a) * t
        c.moita(p[0], p[2], p[1] + r * .55, .34, (.8, 1, .7), 1, bloq=False)
    n = max(2, int(np.linalg.norm(b - a) * 2))
    for i in range(n + 1):
        p = a + (b - a) * i / n; c.bloq(p[0] - r, p[2] - r, p[0] + r, p[2] + r)


def sub_mata(c, n=12, cor=(1, 1, 1), x0=.8, z0=.8, x1=None, z1=None):
    """o que cresce embaixo das arvores: samambaias, flores do mato e pedras com musgo, so no gramado livre"""
    x1, z1, k, feitos = x1 or c.w - .8, z1 or c.d - .8, 0, []
    for _ in range(n * 14):
        if k >= n:
            break
        x, z = c.R.uniform(x0, x1), c.R.uniform(z0, z1)
        if not c.gramado(x, z) or any(abs(x - a) + abs(z - b) < 1.7 for a, b in feitos):
            continue
        feitos.append((x, z)); k += 1
        t = k % 5
        if t in (0, 2):
            c.samambaia(x, z, 0, c.R.uniform(.85, 1.25), cor)
        elif t in (1, 3):
            c.florada(x, z, 0, c.R.uniform(.5, .68), cor=cor)
        else:
            c.pedra(x, z, c.R.uniform(.22, .42), musgo=.9, cor=(.95, .97, .9))


def canteiro(c, x, z, w, d, cores, h=.3, borda='pedra_lisa'):
    """canteiro de borda larga cheio de flores"""
    c.bloco(x, z, w, d, h, borda, borda, bloq=True, sombra=True); c.quad('solo', (x + .12, h + .006, z + d - .12), (x + w - .12, h + .006, z + d - .12), (x + w - .12, h + .006, z + .12), (x + .12, h + .006, z + .12), (0, 1, 0))
    n, m = max(2, round((w - .3) / .5)), max(1, round((d - .2) / .46))
    for j in range(m):
        for i in range(n):
            c.florada(x + .15 + (w - .3) * (i + .5 + .18 * (-1) ** j) / n, z + .1 + (d - .2) * (j + .5) / m, h, .66, cores[(i // 2 + j) % len(cores)], sombra=False)


@area('Saguão principal da Academia', 4)
def _(ac):
    c = academia(ac, 17, 15, h=4.6, piso='piso_marmore')
    c.luz(8.5, 4, 7.5, (.8, .9, 1), 8, .25)
    c.tapete('11_01_carpet02', 5.2, 4.2, 11.8, 10.8)
    c.quad(None, (12, .02, 8.4), (17, .02, 8.4), (17, .02, 6.6), (12, .02, 6.6), (0, 1, 0), cor=(.2, .36, .8))
    for i in range(4):
        c.coluna(1.6, 2.2 + i * 3.5, .36, 4.6, '07_01_wall01')
        c.coluna(4.9 + i * 3.4, 1.4, .36, 4.6, '07_01_wall01')
    c.quadro('x', '08_01_monitor02', 7.5, 1.9, 3.8, 1.9, .1, lum=True, moldura='09_01_wall02')
    c.porta('z', 6.6, w=1.7, h=2.4, marco='metal')
    c.porta('z', 13.4, w=1.5, h=2.2, marco='09_01_wall02')
    c.janela('z', 10, 1.4, 2., 2.2, marco='09_01_wall02')
    c.bloco(3.2, 6., 1., 3., .95, 'marmore_branco', 'lambri_branco', sombra=True, bloq=True)
    c.quad('brasao', (4.23, .22, 7.85), (4.23, .22, 7.15), (4.23, .8, 7.15), (4.23, .8, 7.85), (1, 0, 0), 'fit', tipo='c')
    micro(c, 3.4, 7.2, .95)
    c.cadeira(2.5, 7.2, 0, '09_01_chair01')
    for x, z in ((7, 13), (10, 13)):
        c.banco(x, z, 2., .6, 'estofado', cor=(.3, .45, .85))
    for x, z in ((5.2, 13.3), (14.4, 13.3), (15.6, 3.), (15.6, 12.2)):
        vaso(c, x, z, 1.3)
    for z, k in ((3.9, VERM), (11.2, AZUL)):
        estandarte(c, 'x', z, 1.4, .95, 2.4, k)
    estandarte(c, 'z', 8.2, 1.4, .8, 2.4, AMAR)
    estandarte(c, 'z', 11.8, 1.4, .8, 2.4, AZUL)
    maquina(c, .1, 12.6, 'x'); lixeira(c, .5, 14.2)
    c.quadro('z', 'mural', 3.3, 1.1, 1.5, 1.1, .08, moldura='madeira')
    c.sofa(13.6, 9.6, 2.2, 3, 'estofado', (.3, .45, .85)); c.mesa(13.8, 10.9, 1.7, .8, .42)
    baralho(c, 14.2, 11.1, .43)
    relogio(c, 'x', 5., 2.9, .7)
    livrinhos(c, 3.4, 8.3, .95, 3)
    return c


@area('Corredores internos da Academia', 4)
def _(ac):
    c = academia(ac, 19, 6.4, 3.6, h=3.2, par='09_01_wall01', piso='08_01_wall01', cp=(.92, 1, .97))
    c.quad(None, (0, .02, 4.6), (19, .02, 4.6), (19, .02, 2.6), (0, .02, 2.6), (0, 1, 0), cor=(.33, .47, .52))
    for x in (2.2, 9.2, 16.2):
        c.porta('z', x, w=1.3, h=2.1, marco='09_01_wall02')
        c.quadro('z', '08_01_monitor01', x + 1.4, 1.5, .8, .4, .08, lum=True, moldura='f_008')
    for x in (4.3, 11.3):
        armarios(c, x, .05, 5)
    c.janela('x', 3.6, 1., 2.4, 1.6, marco='09_01_wall02')
    c.banco(3.4, 5.5, 2.4, .55, '09_01_chair01')
    c.banco(12, 5.5, 2.4, .55, '09_01_chair01')
    for x in (.7, 7.4, 14.6):
        vaso(c, x, 5.7, 1.1)
    maquina(c, 8.55, 5.45); lixeira(c, 10., 5.8); lixeira(c, .6, 1.)
    for x, k in ((6.75, VERM), (13.75, AMAR), (18.2, AZUL)):
        estandarte(c, 'z', x, 1.1, .7, 1.7, k)
    c.quadro('z', 'mural', 8., 1.1, .9, .8, .08, moldura='madeira')
    c.quadro('x', 'poster', 1.3, 1.05, .8, 1.2, .07, moldura='metal')
    c.sofa(16.2, 5.3, 1.9, 3, 'estofado', (.3, .45, .85))
    for x in (3.2, 9.6, 16.):
        c.caixa(x - .7, 2.9, 1.4, .3, .06, None, y=3.12, cor=(.96, 1, 1), bloq=False, sombra=False, lum=True)
    return c


@area('Escadarias internas da Academia', 4)
def _(ac):
    c = academia(ac, 13, 12, 9.4, h=6.2, par='11_01_wall01', piso='08_01_ground02')
    M, D = '08_01_wall01', '08_01_ground02'
    # patamar do meio e patamar de cima
    c.caixa(0, 0, 4.4, 4.2, 1.8, D, '09_01_wall01', topo_y=True, sombra=False)
    c.caixa(7.6, 0, 5.4, 3., 3.6, D, '09_01_wall01', topo_y=True, sombra=False)
    c.degraus(.4, 4.2, 3.2, 4.4, 1.8, 7, 'z', M, sobe=-1)
    c.degraus(4.4, .3, 3.2, 2.5, 1.8, 7, 'x', M, sobe=1, y=1.8)
    c.caixa(4.4, 0.3, 3.2, 2.5, 1.79, M, '09_01_wall01', bloq=False, sombra=False)
    c.grade(3.75, 4.3, 3.75, 8.4, 1.1, n=6)
    c.grade(4.45, 2.95, 4.45, 4.1, .9, y=1.8, bloq=False)
    c.grade(7.7, 3., 12.9, 3., .9, y=3.6, bloq=False)
    c.bloq(4.4, 2.8, 13, 3.4)
    c.janela('x', 2.1, 3.4, 2.4, 1.8, clarao=False, marco='09_01_wall02')
    c.porta('z', 10.4, w=1.4, h=2.1, marco='09_01_wall02')
    c.quad('08_01_door01', (9.7, 3.6, .1), (11.1, 3.6, .1), (11.1, 5.7, .1), (9.7, 5.7, .1), (0, 0, 1), 'fit')
    c.quadro('x', '08_01_monitor02', 10.3, 1.6, 2.4, 1.2, .1, lum=True, moldura='09_01_wall02')
    armarios(c, 6.4, 3.35, 6)
    c.banco(5.2, 10.9, 3.2, .6, '09_01_chair01')
    vaso(c, 4.6, 5.2, 1.4); vaso(c, 12.3, 11.2, 1.4); vaso(c, .7, 11.2, 1.3)
    for z, k in ((5.9, VERM), (7.2, AMAR), (8.5, AZUL)):
        estandarte(c, 'x', z, 2.6, .8, 2.1, k)
    maquina(c, 5.1, 3.1); lixeira(c, 9.7, 3.4)
    c.quad('mural', (10.6, 1.2, 3.02), (12.2, 1.2, 3.02), (12.2, 2.3, 3.02), (10.6, 2.3, 3.02), (0, 0, 1), 'fit')
    for i in range(3):
        c.quad(None, (8. + i * 1.6, 2.95, 3.03), (9.2 + i * 1.6, 2.95, 3.03), (9.2 + i * 1.6, 3.15, 3.03), (8. + i * 1.6, 3.15, 3.03), (0, 0, 1), cor=(VERM, AMAR, AZUL)[i])
    c.tapete('tapete_azul', 6.2, 5.8, 10.6, 9.4)
    relogio(c, 'x', 10.3, 3.1, .6); c.sofa(9.6, 10.7, 2., 3, 'estofado', (.3, .45, .85))
    return c


@area('Auditório principal', 4)
def _(ac):
    c = academia(ac, 18, 16, h=5., par='11_01_wall01', piso='02_06_floor_01', cp=(.75, .3, .3), cw=(.85, .7, .6))
    c.caixa(0, 1.5, 4., 13., .7, '03_01wood02', '03_01wood01', topo_y=True, sombra=False)
    c.degraus(4., 6.8, .9, 2.4, .7, 3, 'x', '03_01wood01', sobe=-1)
    cortina(c, 'x', .2, 3.4, .7, 4., (.8, .12, .16))
    cortina(c, 'x', 12.6, 15.8, .7, 4., (.8, .12, .16))
    c.faixa('x', '20_01_uminoyeah_yane', 4.2, .7, 0, 16, .3, cor=(.8, .12, .16))
    c.quadro('x', '08_01_monitor02', 8, 1.5, 5.4, 2.6, .1, lum=True, moldura='09_01_wall02')
    c.bloco(2.6, 7.4, .6, 1.2, .95, 'madeira_escura', y=.7, bloq=True)
    c.quad('brasao', (3.22, .9, 8.25), (3.22, .9, 7.75), (3.22, 1.45, 7.75), (3.22, 1.45, 8.25), (1, 0, 0), 'fit', tipo='c')
    c.cil(2.9, 8., .015, .35, None, '09_01_wall02', y=1.65, n=5, bloq=False, sombra=False)
    for i in range(6):
        for a, b in ((.8, 6.3), (9.7, 15.2)):
            x = 6.4 + i * 1.7
            poltronas(c, x, a, b, passo=.78)
    for z in (2.2, 8, 13.8):
        c.cil(5.2, z, .16, .2, 'f_008', 'f_008', y=0, n=8)
        c.brilho(5.2, .4, z, .5, (255, 220, 160), 160)
    for x in (4.6, 9.8, 15):
        c.faixa('z', '03_01wood01', 0, 5., x - .2, x + .2, .16)
        c.brilho(x, 3.2, .4, .5, (255, 220, 160), 200)
    c.quad('passadeira', (5.2, .02, 8.9), (18, .02, 8.9), (18, .02, 7.1), (5.2, .02, 7.1), (0, 1, 0), (0, 0, 13, 1), (.95, .72, .3), passo=2)
    for x, k in ((7.2, VERM), (12.4, AMAR), (17., AZUL)):
        estandarte(c, 'z', x, 1.5, .95, 2.5, k)
    for z in (3.9, 12.1):
        c.caixa(.3, z - .35, .6, .7, 1.3, 'metal_escuro', 'metal_escuro', y=.7, bloq=False, sombra=False)
        for y in (1.05, 1.6):
            c.cil(.92, z, .02, .02, None, None, y=y, n=6, bloq=False, sombra=False)
            c.quad('halo', (.92, y - .28, z + .28), (.92, y - .28, z - .28), (.92, y + .28, z - .28), (.92, y + .28, z + .28), (1, 0, 0), 'fit', (.5, .55, .6), tipo='h')
    facho(c, 2.9, .7, 8., 2.2, 4.2)
    return c


@area('Biblioteca', 4)
def _(ac):
    c = academia(ac, 17, 15, 11.6, h=4.2, par='02_06_wall_01', piso='03_01wood02')
    for i in range(7):
        c.estante(1.1 + i * 2.2, .03, 'z', 2.1, 2.9, .5)
    for i in range(3):
        c.estante(.03, 1.4 + i * 2.6, 'x', 2.4, 2.9, .5)
    for j in range(3):
        for i in range(2):
            c.estante(3. + i * 4.2, 2.6 + j * 1.9, 'z', 3.5, 1.9, .55)
    c.tapete('02_04_carpet01', 11.9, 3., 16.2, 8.6)
    for z in (3.6, 6.1):
        c.mesa(12.7, z, 2.6, 1.3, .66)
        for x in (12.9, 14.4):
            c.cadeira(x, z - .5, 1); c.cadeira(x, z + 1.4, 3)
        c.caixa(13.6, z + .3, .3, .42, .07, '02_06_book07', '02_06__bookside01', y=.66, bloq=False, sombra=False)
        c.caixa(14.5, z + .6, .34, .4, .05, '02_06_book06', '02_06__bookside01', y=.66, bloq=False, sombra=False)
    c.caixa(3., 12.2, 4.2, .8, .95, '01_01_wood01', '03_01wood01')
    c.caixa(3., 13., .8, 1.4, .95, '01_01_wood01', '03_01wood01')
    micro(c, 5.4, 12.3, .95, 1)
    c.cadeira(4.6, 13.3, 3)
    c.janela('x', 11.6, 1.1, 2.4, 2.)
    vaso(c, .8, 13.9, 1.4); vaso(c, 16.2, 1.2, 1.2)
    lustre(c, 14, 3.4, 5.8)
    globo(c, 3.4, 13.5, .95); livrinhos(c, 3.9, 12.45, .95, 4); livrinhos(c, 6.7, 12.45, .95, 3)
    for x, z in ((13.1, 4.1), (13.1, 6.6)):
        abajur(c, x, z, .66)
    c.quad('livro_aberto', (14.9, .67, 4.1), (15.25, .67, 4.1), (15.25, .67, 3.85), (14.9, .67, 3.85), (0, 1, 0), 'fit')
    comoda(c, 8.4, 13.6, 2.2, .7, 1.05, 5, 4); livrinhos(c, 8.7, 13.8, 1.06, 5); c.quad('papeis', (9.6, 1.06, 14.2), (9.9, 1.06, 14.2), (9.9, 1.06, 13.8), (9.6, 1.06, 13.8), (0, 1, 0), 'fit')
    for a in (0, .42):      # escada de correr
        c.caixa(5.6 + a, .62, .06, .06, 2.7, 'madeira_escura', bloq=False, sombra=False)
    for i in range(7):
        c.caixa(5.6, .62, .46, .06, .05, 'madeira_escura', y=.3 + i * .36, bloq=False, sombra=False)
    c.bloq(5.5, .5, 6.1, .8)
    for i in range(3):
        for k in range(2):
            c.quad('ouro', (4.4 + k * 4.2, 1.92, 3.16 + i * 1.9), (5. + k * 4.2, 1.92, 3.16 + i * 1.9), (5. + k * 4.2, 2.1, 3.16 + i * 1.9), (4.4 + k * 4.2, 2.1, 3.16 + i * 1.9), (0, 0, 1), 'fit')
    relogio(c, 'x', 13.4, 2.4, .6); c.quadro('x', 'poster', 9.9, 1.2, .8, 1.2, .06, moldura='madeira')
    return c


@area('Computadores da biblioteca', 4)
def _(ac):
    c = academia(ac, 14, 11, h=3.4, par='09_01_wall01', piso='11_01_carpet01', cp=(.6, .72, .95))
    for j in range(3):
        for i in range(2):
            x, z = 2.2 + i * 5.4, 2.2 + j * 2.7
            c.caixa(x, z, .8, 1.95, .64, '09_01_desk01', cor=BR, uv='fit')
            for k in range(2):
                micro(c, x + .1, z + .15 + k * .95, .64)
                c.cadeira(x + 1.05, z + .3 + k * .95, 2, '09_01_chair01')
            c.caixa(x + 2.1, z, .8, 1.95, .64, '09_01_desk01', uv='fit')
            for k in range(2):
                micro(c, x + 2.2, z + .15 + k * .95, .64, tela='08_01_monitor01')
                c.cadeira(x + 3.15, z + .3 + k * .95, 2, '09_01_chair01')
    for i in range(3):
        c.estante(.9 + i * 1.8, .03, 'z', 1.7, 2.3, .45)
    c.quadro('z', '08_01_monitor02', 9.8, 1.2, 3.2, 1.6, .1, lum=True, moldura='f_008')
    for z in (1.4, 9.4):
        c.caixa(.05, z, .7, 1.1, 1.8, 'f_008', '22_01_box3', uv='fit')
    c.janela('x', 5.4, 1., 2.6, 1.5, marco='09_01_wall02')
    for x in (1., 13.2):
        vaso(c, x, 10.2, 1.2)
    estandarte(c, 'x', 8.4, 1.1, .8, 1.8, AZUL); c.quadro('z', 'mural', 13., 1.1, 1.2, 1., .08, moldura='metal')
    comoda(c, 6.6, .08, 1.2, .55, .8, 2, 3, 'metal'); c.caixa(6.8, .12, .8, .42, .3, 'metal', y=.8, cor=(.92, .94, .97), bloq=False, sombra=False); c.quad('papeis', (6.95, 1.105, .5), (7.35, 1.105, .5), (7.35, 1.105, .2), (6.95, 1.105, .2), (0, 1, 0), 'fit')
    relogio(c, 'x', 3.2, 2.4, .5); lixeira(c, .5, 3.4)
    return c


@area('Enfermaria', 4)
def _(ac):
    c = academia(ac, 14, 10.5, h=3.4, par='05_01_wall02', piso='08_01_wall01', cw=(.92, 1, 1))
    for i in range(4):
        x = 1.6 + i * 2.35
        c.caixa(x, .06, 1.15, 2.3, .42, '09_01_wall02', '09_01_wall02')
        c.caixa(x + .05, .12, 1.05, 2.15, .16, 'lencol', y=.42, bloq=False, sombra=False)
        c.caixa(x + .05, 1.0, 1.08, 1.3, .1, 'lencol', y=.55, cor=(.6, .82, 1), bloq=False, sombra=False)
        c.caixa(x + .2, .2, .75, .45, .12, 'travesseiro', 'tecido', uvt='fit', y=.58, bloq=False, sombra=False)
        c.caixa(x + 1.4, .1, .5, .5, .55, '01_01_wood01')
        c.quad('20_01_uminoyeah_yane', (x + 2.12, .5, 2.5), (x + 2.12, .5, .1), (x + 2.12, 2.5, .1), (x + 2.12, 2.5, 2.5), (1, 0, 0), (0, 0, 3, 1), (.8, .95, 1))
        c.caixa(x + 2.09, .1, .05, 2.4, .05, 'metal', y=2.5, bloq=False, sombra=False)
        c.caixa(x + 2.09, 2.46, .05, .05, 2.5, 'metal', bloq=False, sombra=False)
        c.quadro('z', 'codigo', x + 1.65, 1.25, .5, .36, .1, moldura='metal', lum=True)
    c.janela('z', 12, 1.1, 1.7, 1.5, marco='09_01_wall02')
    c.caixa(.05, 4., .6, 2.8, 2., '03_01_freezer', '09_01_freezer01', uv='fit')
    c.quadro('x', None, 8.4, 1.5, .9, .9, .08, (.95, .95, .95), moldura='f_008')
    c.quadro('x', None, 8.4, 1.82, .7, .22, .1, (.85, .1, .1)); c.quadro('x', None, 8.4, 1.6, .22, .7, .1, (.85, .1, .1))
    c.caixa(3., 7.4, .9, 2.2, .7, '03_01_freezer', '09_01_desk01', uv='fit')
    micro(c, 3.1, 7.7, .7); c.cadeira(4.2, 7.9, 2, '09_01_chair01'); c.cadeira(5.6, 8.6, 2, '09_01_chair01')
    c.caixa(9.4, 9., 1., .55, .8, '09_01_wall02'); vidros(c, 9.45, 9., .8, 6, .9)
    c.cil(7.4, 3.1, .04, 1.7, None, '09_01_wall02', n=5); c.caixa(7.25, 3.0, .3, .16, .3, '09_01_freezer02', y=1.35, cor=(.7, 1, 1), bloq=False, sombra=False)
    vaso(c, 13.2, 1.2, 1.2); vaso(c, .7, 9.6, 1.2)
    c.caixa(.06, 1.2, .55, 1.9, 1.9, 'metal', cor=(.94, .97, 1))      # armario de remedios
    c.quad(None, (.62, .5, 3.), (.62, .5, 1.3), (.62, 1.8, 1.3), (.62, 1.8, 3.), (1, 0, 0), cor=(.2, .32, .38))
    for y in (.55, 1.0, 1.42):
        c.caixa(.55, 1.3, .12, 1.7, .03, 'metal', y=y - .03, bloq=False, sombra=False)
        for i in range(5):
            c.cil(.67, 1.5 + i * .32, .06, .2, None, None, y=y, n=6, cor=((.95, .95, .95), (.8, .4, .2), (.4, .7, .9), (.95, .85, .4), (.5, .8, .5))[(i * 2 + int(y * 3)) % 5], bloq=False, sombra=False)
    c.quadro('x', 'papeis', 6., 1.1, .7, 1.1, .06, moldura='metal')
    c.caixa(8.2, 6.6, 1.9, .9, .45, 'metal', cor=(.9, .95, 1)); c.bloco(8.2, 6.6, 1.9, .9, .12, 'couro', y=.45, cor=(.35, .72, .7))
    c.caixa(10.8, 6.8, .5, .5, .12, 'metal'); c.caixa(10.95, 6.85, .16, .12, 1.4, 'metal', bloq=False, sombra=False); c.caixa(10.85, 6.86, .36, .1, .22, None, y=1.4, cor=(.95, .97, 1), bloq=False, sombra=False)
    c.tapete('carpete', 2.4, 6.9, 6.2, 9.9, cor=(.45, .7, .75)); lixeira(c, 2.6, 9.95); relogio(c, 'x', 10., 2.2, .5)
    return c


@area('Ginásio esportivo', 4)
def _(ac):
    c = academia(ac, 20, 15, h=5.2, par='09_01_wall01', piso='03_01wood02', cp=(1.15, 1.05, .9))
    L = (.95, .95, .95)

    def faixa(x0, z0, x1, z1, k=L):
        c.quad(None, (x0, .02, z1), (x1, .02, z1), (x1, .02, z0), (x0, .02, z0), (0, 1, 0), cor=k)
    for z in (3.4, 13.2):
        faixa(2.4, z, 18, z + .1)
    for x in (2.4, 10.15, 17.9):
        faixa(x, 3.4, x + .1, 13.3)
    for x in (2.4, 14.8):
        faixa(x, 6.4, x + 3.1, 10.4, (.75, .25, .2))
    anel_chao(c, 10.2, 8.35, 0, 1.4, (.22, .4, .8), .025, 'piso_tabua'); anel_chao(c, 10.2, 8.35, 1.4, 1.5, L, .028)
    c.quad('brasao', (9.4, .034, 9.15), (11., .034, 9.15), (11., .034, 7.55), (9.4, .034, 7.55), (0, 1, 0), 'fit', tipo='c')
    for x in (5.5, 14.8):
        anel_chao(c, x, 8.4, 1.05, 1.13, L, .034)
    for x, s in ((1., 1), (19., -1)):
        z = 8.4
        c.cil(x, z, .09, 3., None, '09_01_wall02', n=6)
        c.caixa(x + (.1 if s > 0 else -.2), z - .8, .1, 1.6, 1.1, '05_01_wall02', y=2.6, bloq=False, sombra=False)
        c.cil(x + s * .5, z, .32, .06, None, None, y=2.75, n=10, cor=(.95, .4, .1), corl=(.95, .4, .1), bloq=False, sombra=False)
    for i in range(3):
        c.caixa(3., 1.95 - i * .65, 14, .65, .4 + i * .4, '01_01_wood01', '09_01_desk01', sombra=False)
    for x in (4, 8, 12, 16):
        c.janela('z', x, 2.6, 2.6, 1.6, clarao=False, marco='09_01_wall02')
    c.quadro('x', '08_01_monitor02', 8.4, 3.2, 2.8, 1.4, .1, lum=True, moldura='f_008')
    for x, z in ((4.2, 14.), (4.7, 14.3), (5.2, 14.)):
        c.cil(x, z, .17, .3, '02_06_book07', '02_06_book07', n=8, r2=.12, cor=(1.3, .7, .3))
    for i in range(3):
        c.caixa(13. + i * .06, 13.9, 1.8, .9, .16, '02_06_book06', y=i * .16, bloq=i == 0, sombra=i == 0)
    armarios(c, .05, 1.2, 3, 'x')
    for x, s_ in ((1.55, 1), (18.45, -1)):
        c.cil(x, 8.4, .2, .5, None, 'grade_ferro', y=2.3, r2=.3, n=10, bloq=False, sombra=False)
    c.caixa(16.2, 14., 1.6, .7, .12, 'metal'); c.caixa(16.2, 14., 1.6, .7, .06, 'metal', y=.62, bloq=False, sombra=False)
    for a in (16.2, 17.74):
        for b in (14., 14.64):
            c.caixa(a, b, .06, .06, .68, 'metal', bloq=False, sombra=False)
    for i in range(4):
        bola(c, 16.45 + i * .37, 14.3, .17, (.95, .45, .15), .12); bola(c, 16.45 + i * .37, 14.3, .17, ((.95, .95, .95), (.95, .45, .15), (.3, .55, .95), (.95, .8, .2))[i], .68)
    for i in range(4):      # plinto de saltos
        c.bloco(8.4 + i * .06, 13.9 + i * .03, 1.8 - i * .12, .8 - i * .06, .24, 'couro' if i == 3 else 'madeira', y=i * .24, cor=(.8, .6, .4) if i == 3 else BR, bloq=i == 0, sombra=i == 0)
    for z, k in ((4.7, VERM), (6., AMAR), (11.1, AZUL)):
        estandarte(c, 'x', z, 2.2, .85, 2.2, k)
    relogio(c, 'x', 8.4, 4.6, .5)
    return c


@area('Exposição do deck do Yugi', 4)
def _(ac):
    c = academia(ac, 15, 12, h=4.2, par='11_01_wall01', piso='piso_marmore', cp=(.62, .6, .85), cw=(.55, .5, .8), amb=.75)
    c.luz(6.6, 3.4, 6., (1, .85, .5), 6, .9)
    c.tapete('11_01_carpet02', 3.6, 3., 9.6, 9.)
    c.cil(6.6, 6, 1.5, .3, 'marmore_branco', 'marmore_branco', n=24)
    c.cil(6.6, 6, 1.54, .05, None, 'ouro', y=.25, n=24, bloq=False, sombra=False)
    c.cil(6.6, 6, .62, .8, '02_06_book07', 'ouro', y=.3, n=10, cor=(1.2, .7, .75), corl=BR, bloq=False, sombra=False)
    for i in range(5):
        c.caixa(6.42 + i * .015, 5.86 + i * .02, .3, .42, .03, 'verso_carta', y=1.1 + i * .03, uvt='fit', bloq=False, sombra=False, lum=True)
    v = (170, 220, 255, 60)
    a, b, y0, y1 = 5.98, 7.22, 1.1, 2.1
    e, f = 5.38, 6.62
    c.quad(None, (b, y0, f), (b, y0, e), (b, y1, e), (b, y1, f), (1, 0, 0), tipo='a', corm=v)
    c.quad(None, (a, y0, f), (b, y0, f), (b, y1, f), (a, y1, f), (0, 0, 1), tipo='a', corm=v)
    c.quad(None, (a, y1, f), (b, y1, f), (b, y1, e), (a, y1, e), (0, 1, 0), tipo='a', corm=v)
    c.brilho(6.6, 1.5, 6, 1.5, (255, 220, 130), 130)
    for i in range(8):
        t = i * math.pi / 4
        x, z = 6.6 + 2.5 * math.cos(t), 6 + 2.5 * math.sin(t)
        c.cil(x, z, .06, .9, 'ouro', 'ouro', n=6, cor=BR, corl=BR)
        t2 = t + math.pi / 4
        if i % 2 == 0:
            p, q = (x, z), (6.6 + 2.5 * math.cos(t2), 6 + 2.5 * math.sin(t2))
            c.quad(None, (p[0], .68, p[1]), (q[0], .68, q[1]), (q[0], .78, q[1]), (p[0], .78, p[1]), (1, 0, 1), cor=(.8, .1, .15))
            c.quad(None, (p[0], .68, p[1]), (q[0], .68, q[1]), (q[0], .78, q[1]), (p[0], .78, p[1]), (-1, 0, -1), cor=(.6, .08, .1))
    for z in (2.6, 9.4):
        c.quadro('x', '02_08_gx_poster', z, 1.2, 1.4, 1.8, .1, uv=(0, 0, .75, 1), moldura='09_01_wood01')
        c.luz(1.4, 3, z, (1, .9, .7), 3.5, .7)
    c.quadro('x', '08_01_monitor02', 6, 1.6, 3.2, 1.6, .1, lum=True, moldura='09_01_wood01')
    for x in (3., 7., 11.):
        c.quadro('z', '09_01_box04', x, 1.3, 1.5, 1.5, .1, moldura='09_01_wood01')
        c.luz(x, 3, 1.4, (1, .9, .7), 3.5, .7)
    for x, z in ((12.4, 3.2), (12.4, 9.6)):
        c.caixa(x, z, 1.4, .8, .8, 'couro', 'lambri_branco')
        for k in range(3):
            c.caixa(x + .15 + k * .4, z + .2, .28, .4, .03, ('09_01_box04', '09_01_package01', '09_01_box06')[k], y=.8, bloq=False, sombra=False, lum=True)
    vaso(c, .8, 11.2, 1.3); vaso(c, 14, .9, 1.3)
    facho(c, 6.6, 1.1, 6., 2.6, 3.8, (1, .92, .6))
    for x in (5., 9.):
        c.coluna(x, .7, .26, 4.2, 'marmore_branco', (.8, .78, 1))
    for z in (4., 8.1):
        c.coluna(.7, z, .26, 4.2, 'marmore_branco', (.8, .78, 1))
    c.quad('passadeira', (9.6, .02, 7.), (15, .02, 7.), (15, .02, 5.), (9.6, .02, 5.), (0, 1, 0), (0, 0, 5, 1), (.35, .4, .95), passo=2)
    for x, z in ((3., 10.2), (9., 10.6)):      # vitrines baixas
        c.bloco(x, z, 1.7, .8, .75, 'couro', 'lambri_branco', cor=(.3, .3, .7), corl=(.8, .78, 1), bloq=True, sombra=True)
        baralho(c, x + .25, z + .3, .76, 6)
        c.quad(None, (x, 1., z + .8), (x + 1.7, 1., z + .8), (x + 1.7, 1., z), (x, 1., z), (0, 1, 0), tipo='a', corm=(120, 160, 200, 70))
        c.quad(None, (x, .76, z + .8), (x + 1.7, .76, z + .8), (x + 1.7, 1., z + .8), (x, 1., z + .8), (0, 0, 1), tipo='a', corm=(120, 160, 200, 70))
    return c


@area('Terraço da Academia', 4, FORA)
def _(ac):
    c = Cena(ac, 18, 15)
    c.chao('15_01_hport1', esc=3.)
    for l, L in (('x', 15), ('z', 18)):
        c.parede(l, '07_01_wall01', 1.1, esc=2.)
        c.faixa(l, '07_01_wall01', 1.0, .16, prof=.4)
    c.moldura(1.15); c.saida('15_01_hport1')
    c.grade(.2, .3, .2, 14.8, .9, y=1.1, bloq=False); c.grade(.3, .2, 17.8, .2, .9, y=1.1, bloq=False)
    # casa das escadas e o domo colorido
    c.caixa(2., 2., 4.4, 3.4, 2.8, '15_01_hport1', '07_01_wall01')
    c.quad('08_01_door01', (6.42, 0, 4.3), (6.42, 0, 3.1), (6.42, 2.1, 3.1), (6.42, 2.1, 4.3), (1, 0, 0), 'fit')
    for i, k in enumerate(((1, .25, .2), (1, .85, .2), (.25, .45, 1))):
        x = 9. + i * 3.
        c.cil(x, 3.1, 1.15, .3, None, '07_01_wall01', n=16)
        for r, y, r2, h in ((1.05, .3, .85, .5), (.85, .8, .45, .4), (.45, 1.2, .02, .16)):
            c.cil(x, 3.1, r, h, None, '03_01_freezer', y=y, r2=r2, n=16, cor=k, bloq=False, sombra=False)
    for x in (3.4, 5.6):
        c.caixa(x - .7, 7.6, 1.2, 1.2, .9, 'metal', 'grelha', uvt='fit', uv=(0, 0, 1, 1))
        c.cil(x - .1, 8.2, .46, .1, 'grelha', 'metal', y=.9, n=14, bloq=False, sombra=False)
    c.campo(8.6, 6.6, 3.6, 6.2, (.95, .95, .95))
    c.banco(1.2, 11., .6, 2.6); c.banco(14.4, 13.9, 2.4, .6)
    vaso(c, 1.4, 14.2, 1.3); vaso(c, 16.9, 1.4, 1.3); vaso(c, 13.6, 14.2, 1.3)
    c.cil(16.4, 4.6, .05, 3.4, None, '09_01_wall02', n=5)
    c.quad('08_01_monitor02', (16.45, 2.4, 4.6), (18., 2.4, 4.6), (18., 3.3, 4.6), (16.45, 3.3, 4.6), (0, 0, 1), 'fit')
    c.caixa(1.9, 1.9, 4.6, 3.6, .14, 'metal', y=2.8, bloq=False, sombra=False)
    c.quad('janela_dia', (2.8, 1., 5.42), (4.6, 1., 5.42), (4.6, 2.1, 5.42), (2.8, 2.1, 5.42), (0, 0, 1), 'fit', lum=True)
    for i in range(4):
        c.cil(2.6 + i * .5, 2.8, .1, .4 + .1 * (i % 2), 'metal_escuro', 'metal', y=2.94, n=8, bloq=False, sombra=False)
    c.cil(5.4, 3., .04, 2.2, None, 'metal', y=2.9, n=5, bloq=False, sombra=False)
    for y in (3.8, 4.3, 4.8):
        c.caixa(4.9, 2.98, 1., .04, .04, 'metal', y=y, bloq=False, sombra=False)
    for z in (6.4, 6.9):
        c.caixa(.5, z, 6.2, .16, .16, 'metal', y=.15, cor=(.8, .85, .9), bloq=False, sombra=False)
    c.bloq(.5, 6.3, 6.7, 7.1)
    lixeira(c, 3., 14.3)
    return c


@area('Sala dos professores', 4)
def _(ac):
    c = academia(ac, 15, 12, h=3.4, par='02_06_wall_01', piso='11_01_carpet01', cp=(.62, .8, 1.))
    for j in range(3):
        for i in range(2):
            x, z = 2.4 + i * 4.8, 2.4 + j * 2.9
            c.caixa(x, z, 1.5, .8, .66, '01_01_wood01', '09_01_wood01'); c.caixa(x + 1.55, z, 1.5, .8, .66, '01_01_wood01', '09_01_wood01')
            c.cadeira(x + .5, z + .95, 3, '02_06_chair01'); c.cadeira(x + 2.1, z + .95, 3, '02_06_chair01')
            if (i + j) % 2:
                micro(c, x + .3, z + .06, .66, 1)
            else:
                c.caixa(x + .2, z + .2, .34, .44, .22, '02_06_book05', '02_06__bookside01', y=.66, bloq=False, sombra=False)
            c.caixa(x + 1.9, z + .2, .5, .4, .06, '05_01_wall02', '02_06__bookside01', y=.66, bloq=False, sombra=False)
            c.caixa(x + 2.6, z + .3, .3, .36, .16, '02_06_book07', '02_06__bookside01', y=.66, bloq=False, sombra=False)
    for i in range(3):
        c.estante(1. + i * 2, .03, 'z', 1.9, 2.2, .45)
    lousa(c, 'z', 9.8, 3.4)
    c.janela('x', 3.6, 1., 2.6, 1.5); c.janela('x', 8.2, 1., 2.6, 1.5)
    c.sofa(12.6, .4, 2., 1, '02_07_sofa01'); c.mesa(12.8, 1.6, 1.5, .8, .4)
    c.caixa(.1, 10.6, 1.2, .6, .8, '09_01_wall02'); c.cil(.6, 10.9, .16, .3, '09_01_wall03', '09_01_wall03', y=.8, n=8, bloq=False, sombra=False)
    vaso(c, .7, .7, 1.2); vaso(c, 14.3, 11.3, 1.2)
    estandarte(c, 'x', 6., 1.1, .8, 1.9, AZUL); relogio(c, 'x', 5.9 + 4.4, 2.3, .55); c.quadro('z', 'mural', 7.45, 1.1, 1.1, .9, .07, moldura='madeira')
    for j in range(3):
        for i in range(2):
            if (i + j) % 2 == 0:
                abajur(c, 2.7 + i * 4.8 + 1.1, 2.6 + j * 2.9, .66)
    for i in range(3):
        comoda(c, .08, 1.6 + i * .75 + (4.3 if i else 0), .6, .7, 1.2, 1, 4, 'metal')
    globo(c, 1., 10.9, .8); maquina(c, 12.4, 11.25); lixeira(c, 11.9, 11.6)
    return c


@area('Escritório do Crowler', 4)
def _(ac):
    c = academia(ac, 12, 10, h=3.8, par='02_07_ramp01', piso='11_01_carpet01', cp=(.95, .7, .95), cw=(1.5, 1.3, 1.9))
    c.faixa('x', '11_01_desk01', 0, 1., prof=.08, cor=(1.6, 1.2, 1.3)); c.faixa('z', '11_01_desk01', 0, 1., prof=.08, cor=(1.6, 1.2, 1.3))
    c.tapete('02_08_carpet', 3., 2.4, 8., 7.6)
    c.peca('mesa_diretor', 3.4, 5., 0, 0, .95); c.peca('cadeira_diretor', 2.5, 5., 0, 0, 1.2)
    micro(c, 3.5, 5.6, .62)
    for z in (1.6, 6.2):
        c.estante(.1, z, 'x', 1.8, 2.5, .45, mad='11_01_desk01', cor=(1.6, 1.3, 1.3))
    c.janela('x', 5., 1.3, 1.7, 1.7); cortina(c, 'x', 3.6, 4.2, 1.1, 2.1, (.7, .3, .8)); cortina(c, 'x', 5.8, 6.4, 1.1, 2.1, (.7, .3, .8))
    # retrato do dono da sala: casaco azul com gola
    c.quadro('z', '02_07_seihuku_blue', 3.2, 1.35, 1.5, 1.9, .1, tipo='c', moldura='09_01_wood01')
    c.quadro('z', '02_07_seihuku_blue', 3.2, 1.35, 1.5, 1.9, .09, (.9, .8, .5), uv=(.0, .0, .02, .02))
    c.quadro('z', '02_08_gx_poster', 5.6, 1.5, 1.2, 1.6, .1, uv=(0, 0, .75, 1), moldura='09_01_wood01')
    c.sofa(7.2, .3, 2.4, 1, '02_06_book07', (1.1, .8, 1)); c.peca('mesa_centro', 8.4, 2.4, 0, 0, .8)
    c.peca('aparador', 9., 9.2, 0, 0, 1.2); c.caixa(8.5, 9., .5, .3, .5, 'ouro', y=.75, cor=BR, bloq=False, sombra=False)
    c.cil(9.4, 9.2, .1, .35, 'ouro', 'ouro', y=.75, n=8, r2=.18, cor=BR, corl=BR, bloq=False, sombra=False)
    vaso(c, .8, 9.2, 1.4); vaso(c, 11.3, .8, 1.4); lustre(c, 6, 3.2, 5)
    estatua(c, 1.1, 1., 1.6, (.95, .9, .85))
    c.quad('passadeira', (8., .015, 6.), (12, .015, 6.), (12, .015, 4.4), (8., .015, 4.4), (0, 1, 0), (0, 0, 4, 1), (.75, .4, .85), passo=2)
    c.faixa('x', 'ouro', 1., .05, prof=.1); c.faixa('z', 'ouro', 1., .05, prof=.1)
    for p in (1.9, 7.1):
        lampada(c, 'z', p, 2.2)
    livrinhos(c, 3.2, 4.2, .7, 3); vela(c, 3.2, 5.9, .69); comoda(c, 9.6, .08, 1.3, .6, .9, 2, 3, 'madeira_escura')
    c.cil(10.2, .4, .13, .3, None, 'marmore_branco', y=.92, r2=.08, n=8, bloq=False, sombra=False); arranjo(c, 10.2, 1.15, .4, .6)
    return c


@area('Sala de aula adicional', 4)
def _(ac):
    c = academia(ac, 15, 13, 10.6, h=4.6, par='08_01_wall01', piso='08_01_ground02')
    lousa(c, 'x', 5.4, 5.4, 1.2, 1.7)
    c.quadro('x', '08_01_monitor02', 10.6, 1.8, 2.6, 1.3, .1, lum=True, moldura='f_008')
    c.bloco(1.6, 4.2, .9, 2.2, .85, 'madeira_clara', 'metal', corl=(.9, .94, 1), sombra=True, bloq=True)
    micro(c, 1.8, 5.5, .85); livrinhos(c, 1.9, 4.5, .85, 3)
    for i in range(4):
        y = .35 * i
        x = 4.6 + i * 2.2
        if i:
            c.caixa(x - .2, 0, 15 - x + .2, 8.8, y, '08_01_ground02', '08_01_wall01', topo_y=False, bloq=False, sombra=False)
            c.anda(x - .2, 0, 15, 8.8, 1, y)
        for z in (.5, 4.9):
            c.caixa(x + .34, z + .05, .4, 3.4, .56, 'metal', y=y, cor=(.9, .94, 1), bloq=True, sombra=False)
            c.bloco(x + .24, z, .62, 3.5, .06, 'madeira_clara', y=y + .56)
            c.somb(x + .2, z, x + .9, z + 3.5, y)
            poltronas(c, x + 1.1, z, z + 3.5, (VERM, AMAR, AZUL, AZUL)[i], y, .8)
            for k in range(3):
                c.caixa(x + .4, z + .4 + k * 1.1, .26, .36, .05, ('02_06_book06', '02_06_book07', '02_06_book08')[k], '02_06__bookside01', y=y + .62, bloq=False, sombra=False)
    c.anda(14.2, 8.8, 15, 9.2, 1, 0)
    c.janela('z', 7, 2.4, 3., 1.5, clarao=False, marco='09_01_wall02'); c.janela('z', 11.6, 2.4, 3., 1.5, clarao=False, marco='09_01_wall02')
    vaso(c, .8, 12.2, 1.3)
    relogio(c, 'x', 8.6, 3.4, .6)
    for x, k in ((1.6, VERM), (3.6, AMAR), (9.3, AZUL)):
        estandarte(c, 'z', x, 1.9, .8, 1.9, k)
    c.quad('passadeira', (3., .015, 10.9), (15, .015, 10.9), (15, .015, 9.4), (3., .015, 9.4), (0, 1, 0), (0, 0, 12, 1), (.3, .45, .9), passo=2)
    lixeira(c, .5, 1.); c.quadro('x', 'mural', 12.4, 1.1, .8, 1., .06, moldura='madeira')
    return c


@area('Sala de alquimia do Banner', 4)
def _(ac):
    c = academia(ac, 13, 11, h=3.6, par='16_01_wall_renga', piso='laje', cw=(1.3, 1.2, 1.1), cp=(.86, .78, .72), amb=.85, tom=(1, .95, .85))
    c.luz(3.4, 1.8, 5.4, (.4, 1, .5), 4.5, .8)
    for i in range(3):
        c.estante(.8 + i * 2.1, .03, 'z', 2., 2.4, .45, mad='02_06_wood_01', cor=(1.4, 1.3, 1.2), cheia=.75)
    lousa(c, 'x', 5.4, 4., 1.2, 1.5)
    # caldeirao
    c.cil(3.4, 5.4, .55, .55, None, '11_01_chair01', y=.25, n=12, r2=.75, corl=(.5, .5, .55))
    c.cil(3.4, 5.4, .66, .02, None, None, y=.74, n=12, cor=(.3, 1, .4), bloq=False, sombra=False)
    c.cil(3.4, 5.4, .3, .25, '11_01_cray01', '11_01_cray01', n=8, bloq=False, sombra=False)
    c.brilho(3.4, 1., 5.4, 1., (90, 255, 120), 140)
    for x, z in ((6.2, 3.4), (6.2, 6.8), (9.6, 3.4), (9.6, 6.8)):
        c.mesa(x, z, 2., 1., .7, '03_01wood01'); vidros(c, x + .2, z + .3, .7, 5, 1.6)
        c.cil(x + .5, z + 1.4, .2, .4, '03_01wood01', '03_01wood01', n=8); c.cil(x + 1.5, z + 1.4, .2, .4, '03_01wood01', '03_01wood01', n=8)
    c.caixa(.05, .9, .5, 2.2, 1.2, '03_01wood01'); vidros(c, .08, 1.1, 1.2, 4, .4); vidros(c, .08, 1.9, 1.2, 4, .4)
    c.caixa(.05, 8.6, .8, 1.6, .7, '03_01wood01', '16_01_wall_wood2'); c.peca('livros', 1.9, 9.6, 0, 0, .6)
    c.janela('z', 9.4, 1.4, 1.6, 1.4, clarao=False)
    c.tocha(11.6, 1.9, .3, luz=0)
    c.luz(11.6, 2.1, .5, (1, .6, .25), 4.5, .8)
    c.quad('circulo_magico', (2., .025, 6.8), (4.8, .025, 6.8), (4.8, .025, 4.), (2., .025, 4.), (0, 1, 0), 'fit', tipo='a', corm=(70, 190, 110, 255))
    for x, z in ((6.2, 3.4), (9.6, 6.8)):
        livrinhos(c, x + 1.5, z + .1, .7, 3); vela(c, x + .1, z + .8, .7)
    for x, z in ((9.6, 3.4), (6.2, 6.8)):
        c.quad('livro_aberto', (x + .2, .71, z + .95), (x + .6, .71, z + .95), (x + .6, .71, z + .68), (x + .2, .71, z + .68), (0, 1, 0), 'fit')
    for i, k in enumerate(((.4, .9, .5), (.9, .5, .3), (.5, .5, 1))):      # destiladores
        c.cil(.45, 7.2 + i * .45, .14, .2, None, None, y=0, n=8, bloq=False, cor=(.3, .3, .34)); c.cil(.45, 7.2 + i * .45, .13, .5, None, None, y=.2, n=8, r2=.05, cor=k, bloq=False, sombra=False, lum=True)
    c.bloq(.2, 7., .7, 8.3)
    bau(c, 10.9, 9.9); c.cil(1., 3.6, .34, .8, 'madeira', 'barril', n=12); globo(c, .4, 9.2, .7)
    c.quadro('z', 'papeis', 7.7, 1.3, .8, 1., .05); c.placa('teia', .5, 2.7, .3, .9, .9, pe=False)
    return c


@area('Arquibancadas da arena principal', 4)
def _(ac):
    c = academia(ac, 21, 17, 9.4, h=6., par='08_01_wall01', piso='08_01_wall01')
    AZ = (.1, .72, .95)
    n = 5
    for i in range(n):
        y = 2.6 - i * .5
    for i in range(n):
        x = 1.1 * i
        h = .5 * (n - i)
        c.caixa(x, 0, 1.1, 17, h, '08_01_wall01', '08_01_ground02', bloq=False, sombra=False)
        c.anda(x, 0, x + 1.1, 17, 1, h)
        for z0, z1 in ((1.2, 7.4), (9.4, 16.2)):
            poltronas(c, x + .18, z0, z1, (VERM, AMAR, AZUL, AZUL, AZUL)[4 - i], h, 1.05, 1)
            c.bloq(x + .1, z0, x + .7, z1)
    for i in range(3):
        z = 1.1 * i
        h = .5 * (3 - i)
        c.caixa(6.2, z, 14.8, 1.1, h, '08_01_wall01', '08_01_ground02', bloq=False, sombra=False)
        c.anda(6.2, z, 21, z + 1.1, 1, h)
        for k in range(14):
            q = 6.9 + k * .97
            c.caixa(q, z + .16, .82, .44, .13, 'couro', y=h + .2, cor=(VERM, AMAR, AZUL)[i], bloq=False, sombra=False)
            c.caixa(q, z + .08, .82, .1, .52, 'estofado', y=h + .22, uv=(0, 0, 1, 1), cor=(VERM, AMAR, AZUL)[i], bloq=False, sombra=False)
        c.caixa(6.9, z + .2, 13.5, .3, .2, 'metal_escuro', y=h, sombra=False)
        c.bloq(6.8, z, 20.4, z + .6)
    c.caixa(6.1, 3.5, .15, 4.2, .8, '09_01_wall02', '21_01_floor01', uv=(0, 0, 4, 1)); c.caixa(6.1, 9.6, .15, 7., .8, '09_01_wall02', '21_01_floor01', uv=(0, 0, 6, 1))
    arena(c, 13., 9.4, 3.9, (.2, .42, .85))
    anel_chao(c, 13., 9.4, 4.5, 4.7, (.9, .75, .3), .02)
    c.quadro('x', '08_01_monitor02', 8.4, 3.6, 4., 2., .1, lum=True, moldura='f_008')
    c.quadro('z', '08_01_monitor02', 13., 3., 3.6, 1.8, .1, lum=True, moldura='f_008')
    for a, b in ((8, 4), (18.4, 4), (8, 15), (18.4, 15)):
        c.brilho(a, 4.6, b, .8, (220, 240, 255), 150)
    for x, k in ((9.4, VERM), (16.6, AMAR), (19., AZUL)):
        estandarte(c, 'z', x, 3., .9, 2.3, k)
    for z, k in ((3.4, VERM), (13.6, AZUL)):
        estandarte(c, 'x', z, 3.5, .95, 2., k)
    for x, z in ((9.3, 5.6), (16.7, 5.6)):
        facho(c, x, .3, z, 2.6, 5., (.7, .85, 1))
    return c


@area('Passagem secreta do diretor', 4, ESCURO)
def _(ac):
    c = Cena(ac, 16, 9, 6.2, amb=.4, tom=(.85, .9, 1.1))
    for x in (3., 8., 13.):
        c.luz(x, 2., 1., (1, .62, .25), 5.5, 1.1)
    c.sala('16_01_wall_renga2', '16_01_wall_renga', 3.6, 1.5, 1.5, corp=(1.3, 1.3, 1.4), corw=(1.5, 1.4, 1.4))
    for x in (3., 8., 13.):
        c.tocha(x, 2., .35)
    for x in (.6, 5.5, 10.5, 15.4):
        c.pilar_quad(x - .3, 0, .6, 3.6)
    # a estante que gira
    c.estante(.05, 5.2, 'x', 2., 2.4, .5, mad='11_01_desk01', cor=(1.8, 1.4, 1.4))
    c.quad(None, (.06, .01, 7.9), (.06, .01, 7.3), (.06, 2.6, 7.3), (.06, 2.6, 7.9), (1, 0, 0), cor=(1, .85, .55), lum=True)
    c.quad(None, (.1, .02, 8.5), (3.6, .02, 9.), (3.6, .02, 6.6), (.1, .02, 7.3), (0, 1, 0), tipo='a', corm=(255, 200, 110, 70))
    c.caixa(3.4, 3., 5.4, 3., .02, '02_08_carpet', bloq=False, sombra=False, uvt='fit')
    for i, x in enumerate((4., 6.4)):
        bau(c, x, .15, 1.2, .7)
    c.caixote(10.8, 1.1, .8); c.caixote(11.7, 1., .7); c.caixote(11., 1.1, .6, y=.8); c.caixote(1., 1., .8)
    c.peca('livros', 13.6, 8.1, 0, 0, .5)
    estatua(c, 1.1, 4., 1.9, (.8, .8, .9)); c.placa('teia', 15., 2.6, .4, 1.1, 1.1, pe=False); c.placa('teia', .5, 2.7, .4, 1.1, 1.1, pe=False)
    for x in (4.6, 9.6):
        c.quadro('z', 'poster', x + 1.6, 1.3, .9, 1.3, .1, (.8, .75, .7), moldura='ouro')
    c.cil(14.4, 1., .32, .8, 'madeira', 'barril', n=12); c.cil(13.7, .8, .32, .8, 'madeira', 'barril', n=12)
    return c


@area('Quadras de tênis', 4, FORA)
def _(ac):
    c = Cena(ac, 21, 17)
    c.chao('01_01_sibaf01', esc=2., passo=3); c.moldura(0, '', fundo=1.); c.saida('01_01_ground01')
    for k in range(2):
        z = 2. + k * 7.4
        c.chao('01_01_ground01', 2.4, z, 18.6, z + 6.4, .015, 2., (.55, .95, .65) if k == 0 else (.95, .62, .5), passo=4)
        for a, b, p, q in ((3.6, z + .7, 17.4, z + .78), (3.6, z + 5.6, 17.4, z + 5.68), (3.6, z + 1.4, 17.4, z + 1.46), (3.6, z + 4.9, 17.4, z + 4.96), (3.6, z + .7, 3.68, z + 5.68), (17.32, z + .7, 17.4, z + 5.68), (7., z + 1.4, 7.07, z + 4.96), (13.9, z + 1.4, 13.97, z + 4.96), (7., z + 3.17, 13.97, z + 3.23)):
            c.quad(None, (a, .03, q), (p, .03, q), (p, .03, b), (a, .03, b), (0, 1, 0), cor=(1, 1, 1))
        c.quad('22_01_ami2', (10.5, .05, z + 6.), (10.5, .05, z + .4), (10.5, .85, z + .4), (10.5, .85, z + 6.), (1, 0, 0), (0, 0, 11, 1.6), (1, 1, 1), tipo='c')
        c.caixa(10.46, z + .4, .08, 5.6, .08, None, y=.82, cor=(1, 1, 1), bloq=False, sombra=False)
        for t in (z + .35, z + 6.):
            c.cil(10.5, t, .06, .95, '09_01_wall02', '09_01_wall02', n=6)
        c.bloq(10.3, z + .4, 10.7, z + 6.)
        c.caixa(10.1, z - .55, .8, .5, 1.3, '05_01_wall02', '09_01_wall02')
    for a, b, p, q in ((.6, .6, .6, 16.4), (.6, .6, 20.4, .6)):
        c.grade(a, b, p, q, 2.4, 'metal', (.25, .5, .38), n=8)
        if a == p:
            c.quad('22_01_ami2', (.6, .1, 16.4), (.6, .1, .6), (.6, 2.3, .6), (.6, 2.3, 16.4), (1, 0, 0), (0, 0, 16, 2.4), (.5, .85, .62), tipo='c')
        else:
            c.quad('22_01_ami2', (.6, .1, .6), (20.4, .1, .6), (20.4, 2.3, .6), (.6, 2.3, .6), (0, 0, 1), (0, 0, 20, 2.4), (.5, .85, .62), tipo='c')
    c.banco(1., 5.2, .5, 2.); c.banco(1., 11.4, .5, 2.); c.banco(19.4, 4., .5, 2.)
    c.cil(1.3, 9., .3, .5, '09_01_package01', 'f_008', n=8, r2=.36)
    c.peca('pinheiro', 20., 15.9, 0, 0, 1.4, bloq=True); c.peca('pinheiro', 1.4, 16., 0, 1, 1.3)
    c.semear(.9, .9, 20., 1.8, 16); c.semear(.9, 8.7, 2.2, 16.2, 14)
    for x, z in ((19.7, 9.), (1.3, 7.8)):      # cestos de bolas
        c.caixa(x - .3, z - .3, .6, .6, .5, 'metal', cor=(.4, .6, .85))
        for k in range(6):
            bola(c, x - .16 + (k % 3) * .16, z - .12 + k // 3 * .22, .1, (.82, .95, .25), .48)
    c.quad('raquete', (1.56, .42, 5.9), (1.56, .42, 5.5), (1.2, 1.05, 5.5), (1.2, 1.05, 5.9), (1, .4, 0), 'fit', tipo='c')
    poste(c, 1.1, 1.2, 3.2, (235, 245, 255)); poste(c, 19.6, 1.2, 3.2, (235, 245, 255))
    return c


@area('Clube de tênis', 4)
def _(ac):
    c = academia(ac, 12, 10, h=3.4, par='04_01_wall04', piso='03_01wood02', cw=(1.1, 1.1, 1.))
    armarios(c, 1.2, .05, 6); armarios(c, .05, 4.6, 3, 'x', (.8, 1.1, .8))
    for i in range(4):
        x = 6.1 + i * .9
        c.quadro('z', 'raquete', x, 1.15, .62, 1.24, .12, tipo='c')
        c.quadro('z', 'madeira_clara', x, 1.05, .8, 1.45, .06)
    c.banco(3.6, 3.4, 4.4, .7); c.banco(3.6, 6.2, 4.4, .7)
    c.caixa(9.4, 2.6, 1.6, .8, .7, '01_01_wood01')
    for i, k in enumerate((.9, 1.2, .7)):
        c.cil(9.7 + i * .5, 3., .1, .25 * k, 'ouro', 'ouro', y=.7, n=8, r2=.17, cor=BR, corl=BR, bloq=False, sombra=False)
    c.quadro('x', '02_08_gx_poster', 2.6, 1.2, 1.2, 1.6, .1, uv=(0, 0, .75, 1), moldura='09_01_wood01')
    c.janela('x', 8., 1.2, 1.9, 1.4)
    for x, z in ((8.8, 8.6), (9.5, 8.9)):
        c.caixa(x, z, .6, .6, .5, '20_01_uminoyeah_table', 'f_002')
        for k in range(5):
            c.cil(x + .15 + (k % 3) * .15, z + .15 + k * .08, .07, .1, None, None, y=.48, n=6, r2=.02, cor=(.8, .95, .2), corl=(.8, .95, .2), bloq=False, sombra=False)
    vaso(c, .8, 9.3, 1.2)
    estandarte(c, 'x', 1.4, 1., .8, 1.9, AZUL); c.quadro('z', 'mural', 10.7, 1.1, 1.4, 1.1, .07, moldura='madeira')
    c.tapete('tapete_azul', 3.2, 3., 8.4, 7.4); relogio(c, 'x', 5.6, 2.5, .5) ; lixeira(c, 11.4, .5)
    for x, z in ((4., 3.5), (6.6, 6.3)):
        c.caixa(x, z, .7, .5, .26, 'tecido', y=.4, cor=(.25, .45, .85), bloq=False, sombra=False)
    c.quad('lencol', (5.4, .4, 4.05), (6.2, .4, 4.05), (6.2, .4, 3.5), (5.4, .4, 3.5), (0, 1, 0), None)
    return c


@area('Campo de beisebol', 4, FORA)
def _(ac):
    c = Cena(ac, 22, 20, 14)
    c.chao('01_01_sibaf01', esc=2., passo=3); c.moldura(0, '', fundo=1.); c.saida('01_01_ground02')
    T = 'ground_under_02'
    # diamante: cantos em losango alinhado a tela
    hx, hz = 17., 15.
    c.chao(T, 8.4, 6.4, 18.6, 16.6, .015, 2., (1.1, .85, .65), passo=3)
    c.chao('01_01_sibaf01', 10., 8., 16., 14., .03, 2., passo=3)
    c.cil(13., 11., 1., .12, T, T, n=14, bloq=False, sombra=False, cor=(1.1, .85, .65))
    c.caixa(12.8, 10.9, .5, .16, .05, None, y=.12, bloq=False, sombra=False)
    for x, z in ((9.6, 7.6), (9.6, 14.6), (16.4, 7.6), (16.6, 14.8)):
        c.caixa(x, z, .5, .5, .06, '05_01_wall02', bloq=False, sombra=False)
    for a, b, p, q in ((2., 15.02, 17.2, 15.1), (17., 2., 17.08, 15.1)):
        c.quad(None, (a, .035, q), (p, .035, q), (p, .035, b), (a, .035, b), (0, 1, 0), cor=(1, 1, 1))
    # muro do fundo, placar e arquibancada
    c.caixa(.3, .3, .4, 19., 1.5, '04_01_yane01'); c.caixa(.3, .3, 21., .4, 1.5, '04_01_yane01')
    c.caixa(6., .1, 5., .5, 1.6, '02_06_wood_01', '02_06_wood_01', y=1.5, bloq=False, sombra=False)
    c.quad('tela', (6.2, 1.7, .62), (10.8, 1.7, .62), (10.8, 2.95, .62), (6.2, 2.95, .62), (0, 0, 1), 'fit', lum=True)
    c.quad('grade_ferro', (18.6, .0, 19.), (20.4, .0, 17.2), (20.4, 2.8, 17.2), (18.6, 2.8, 19.), (-1, 0, -1), (0, 0, 1, 1), (1.2, 1.2, 1.2), tipo='c')
    c.quad('grade_ferro', (18.6, .0, 19.), (20.4, .0, 17.2), (20.4, 2.8, 17.2), (18.6, 2.8, 19.), (1, 0, 1), (0, 0, 1, 1), (1.2, 1.2, 1.2), tipo='c')
    for x, z in ((18.6, 19.), (20.4, 17.2)):      # postes da rede atras do rebatedor
        c.cil(x, z, .06, 2.9, None, 'metal', n=6)
    c.bloq(18.4, 17., 20.6, 19.2)
    for i in range(3):
        c.caixa(1.2 + i * .7, 17.0, .7, 2.6, 1.2 - i * .4, 'madeira', 'metal', corl=(.6, .7, .85))
    c.caixa(18.9, 3., 1.2, 5., .4, '01_01_wood01', 'madeira')
    c.caixa(20.2, 2.8, .2, 5.4, 1.9, '04_01_yane01', '04_01_wall02'); c.caixa(18.6, 2.8, 1.8, 5.4, .1, '04_01_yane01', y=1.9, bloq=False, sombra=False)
    for a in (2.8, 8.):
        c.cil(18.7, a + .1, .06, 1.9, None, '09_01_wall02', n=5)
    for x, z in ((2., 2.), (3.6, 1.7), (14., 1.6), (16.4, 1.7), (1.8, 6.), (1.9, 10.)):
        c.peca('pinheiro', x, z, 0, 0, 1.7)
    for i in range(14):      # anuncios no muro
        if i < 5:
            c.caixa(.72, 3. + i * 3., .03, 2.4, 1., None, y=.25, cor=(VERM, (.95, .95, .95), AZUL, AMAR, (.2, .6, .35))[i], bloq=False, sombra=False)
        if 0 < i < 4 or i in (4, 5):
            c.caixa(11.6 + (i - 1) * 1.9, .72, 1.6, .03, 1., None, y=.25, cor=(AMAR, AZUL, VERM, (.95, .95, .95), (.2, .6, .35))[(i - 1) % 5], bloq=False, sombra=False)
    for x, z in ((1.4, 13.6), (13., 1.3), (21., 9.6)):
        c.cil(x, z, .08, 5., None, 'metal', n=6)
        c.caixa(x - .55, z - .1, 1.1, .3, .7, 'metal', y=5., bloq=False, sombra=False)
        for k in (-.3, .3):
            c.brilho(x + k, 5.35, z + .3, .6, (240, 248, 255), 200)
    for k in range(5):
        c.caixa(19.1, 3.4 + k * .95, .1, .06, .8, 'madeira_clara', y=.4, bloq=False, sombra=False)
    c.semear(1., 1., 21, 2.6, 24); c.semear(1., 2.6, 3., 16, 20)
    return c


@area('Túneis subterrâneos da Academia', 4, ESCURO)
def _(ac):
    c = Cena(ac, 20, 12, 8.4, amb=.66, tom=(.85, .95, 1.05))
    for x, z in ((3, 1), (9, 1), (15, 1), (1, 6)):
        c.luz(x, 2.6, z, (.75, .95, 1), 5.5, .8)
    c.sala('21_01_floor01', '21_01_wall02', 3.4, 2., 2., corw=(1.3, 1.3, 1.3), corp=(1.3, 1.3, 1.3))
    c.chao('21_01_floor04', 0, 4., 20, 6., .015, 2., passo=1.5)
    for y, r, k in ((2.7, .2, '22_01_pulp'), (2.2, .14, '21_01_pipe01'), (.5, .16, '21_01_pipe01')):
        c.caixa(0, .15, 20, r * 1.6, r * 1.6, k, y=y, cor=(1.3, 1.3, 1.2), bloq=False, sombra=False, esc=1.)
        c.caixa(.15, 0, r * 1.6, 12, r * 1.6, k, y=y, cor=(1.3, 1.3, 1.2), bloq=False, sombra=False, esc=1.)
    for x in (3, 9, 15):
        c.quadro('z', None, x, 2.95, 1.4, .16, .4, (.85, 1, 1), lum=True); c.brilho(x, 2.9, .6, 1., (170, 220, 255), 110)
    c.quadro('z', '22_01_wall_door2', 6., 0, 1.8, 2.2, .1, (1.6, 1.6, 1.6), moldura='f_008'); c.quadro('z', '22_01_wall_door2', 12., 0, 1.8, 2.2, .1, (1.6, 1.6, 1.6), moldura='f_008')
    # a grande porta para a camara
    c.quadro('x', '22_01_wall1_m', 5., 0, 3.2, 3.0, .14, (1.7, 1.7, 1.7), tipo='c', moldura='09_01_wall02'); c.quadro('x', None, 5., 0, 3.2, 3., .12, (.1, .13, .13))
    c.caixa(3.4, 7.4, 6., 3.6, .5, '21_01_floor02', '21_01_wall03')
    for x in (4., 5.4, 6.8, 8.2):
        c.peca('maquina', x + .3, 8.4, .5, 0, 1.6, bloq=False, sombra=False, cor=(1.8, 1.8, 1.8))
    c.grade(3.3, 7.2, 9.5, 7.2, .9); c.grade(9.6, 7.3, 9.6, 11., .9)
    c.caixote(17.6, 1.2, .8); c.caixote(18.5, 1.2, .7); c.caixote(17.9, 1.2, .6, y=.8)
    c.peca('canos', 12.4, 10.6, 0, 1, 1.8, cor=(1.8, 1.8, 1.8))
    for x, z in ((17., 9.6), (17.8, 9.9), (17.3, 10.5)):
        c.cil(x, z, .33, .85, 'metal_escuro', 'metal', n=12, cor=(.3, .5, .75) if x < 17.5 else (.8, .55, .2))
    for x in (1.6, 10.6, 18.6):
        c.cil(x, .5, .22, .05, None, 'metal', y=1.35, n=12, cor=(.9, .2, .18), bloq=False, sombra=False); c.caixa(x - .04, .3, .08, .3, 1.4, 'metal_escuro', bloq=False, sombra=False)
    for x in (4.1, 7.5, 13.6):
        c.quadro('z', 'monitor', x, 1.2, .7, .5, .1, moldura='metal', lum=True); c.luz(x, 1.4, .8, (.3, .6, 1), 2., .5)
    c.vapor(10.6, 1.6, .8, .8, forca=60); c.vapor(18.6, 1.7, .8, .8, forca=60)
    return c


SELO = [(.95, .85, .25), (.3, .8, .95), (.9, .3, .3), (.35, .85, .4), (.75, .45, .95), (.95, .55, .2), (.9, .9, .95)]


def porta_espirito(c, lado, p, i, w=1.5, h=2.6):
    """um dos Sete Portoes: pilares, verga entalhada, monolito e a fechadura acesa"""
    k = SELO[i % 7]
    c.quadro(lado, 'pedra_lisa', p, 0, w, h, .3, (.62, .58, .55), uv=None)
    c.quadro(lado, 'selo', p, h * .5 - .42, .84, .84, .32, (1.2, 1.2, 1.2))
    for q in (-.75, .75):
        c.faixa(lado, 'pedra_lisa', 0, h + .1, p + q * w * .8 - .15, p + q * w * .8 + .15, prof=.42, cor=(.95, .9, .85))
        c.faixa(lado, 'ouro', h * .8, .08, p + q * w * .8 - .17, p + q * w * .8 + .17, prof=.45)
        c.faixa(lado, 'ouro', .3, .08, p + q * w * .8 - .17, p + q * w * .8 + .17, prof=.45)
    c.faixa(lado, 'pedra_lisa', h + .1, .32, p - w * .8, p + w * .8, prof=.5, cor=(1.05, 1, .95))
    c.quadro(lado, 'halo', p, h * .5 - .75, 1.5, 1.5, .36, BR, tipo='a', corm=(*[int(v * 255) for v in k], 255))
    c.quadro(lado, None, p, h * .5 - .13, .1, .26, .37, k, lum=True)


@area('Câmara dos Sete Portões', 4, ESCURO)
def _(ac):
    c = Cena(ac, 18, 14, amb=.5, tom=(1, .95, .9))
    for i in range(4):
        c.luz(3. + i * 4, 1.6, 1.2, SELO[i], 4., 1.)
    for i in range(3):
        c.luz(1.2, 1.6, 3. + i * 4, SELO[4 + i], 4., 1.)
    c.luz(9, 3, 7, (1, .7, .35), 7, .6)
    c.sala('16_01_wall_renga2', '16_01_wall_renga', 4.4, 1.5, 1.5, corp=(1.4, 1.35, 1.3), corw=(1.4, 1.3, 1.2))
    for i in range(4):
        porta_espirito(c, 'z', 3. + i * 4, i)
    for i in range(3):
        porta_espirito(c, 'x', 3. + i * 4, 4 + i)
    c.cil(9, 7.4, 3., .2, '16_01_jimen', '16_01_danro1', n=24, bloq=False, sombra=False, cor=(1.2, 1.2, 1.2))
    c.anda(6.8, 5.2, 11.2, 9.6, 1, .2)
    olho = [(9 + 2.2 * math.cos(a), 7.4 + 2.2 * math.sin(a)) for a in [k * 2 * math.pi / 7 for k in range(7)]]
    for i, (x, z) in enumerate(olho):
        c.brilho(x, .35, z, .5, tuple(int(v * 255) for v in SELO[i]), 200)
        c.cil(x, z, .2, .03, None, None, y=.2, n=8, cor=SELO[i], corl=SELO[i], bloq=False, sombra=False, lum=True)
    for x, z in ((5.2, 12.4), (12.6, 12.4)):
        estatua(c, x, z)
        c.luz(x, 2.6, z + 1, (1, .6, .3), 3, .5)
    for x, z in ((4.4, 4.), (13.6, 4.), (4.4, 10.4)):
        c.cil(x, z, .25, .8, '11_01_cray01', '16_01_danro1', n=8, r2=.4); c.brilho(x, 1.2, z, .8, (255, 150, 50)); c.luz(x, 1.5, z, (1, .6, .2), 4, .8)
    circulo(c, 9, 7.4, 2.75, (230, 170, 80), .225)
    for i in range(4):
        x = 5. + i * 4 if i < 3 else 1.
        c.pilar_quad(x - .3, 0, .6, 4.4, '16_01_wall_renga', (1.3, 1.25, 1.2))
    for x, z in ((2.2, 12.6), (15.6, 3.2), (16.2, 12.8)):
        for i in range(4):
            vela(c, x + (i % 2) * .26, z + i // 2 * .24, 0, .2 + .08 * i)
    for x, z in ((.7, 5.), (.7, 9.), (7.4, .6), (15.4, .6)):
        corrente(c, x, z, 2.6, 4.3)
    for z, a in ((9.2, 1.), (13.4, .8)):
        c.placa('teia', .5, 3.4, z, a, a, pe=False)
    c.pedra(16.8, 6.2, .45, tex='rocha', cor=(1.1, 1., .95)); c.pedra(17.2, 7., .28, tex='rocha', cor=(1.1, 1., .95)); c.pedra(1.2, 13.2, .35, tex='rocha', cor=(1.1, 1., .95))
    return c


@area('Área dos sete selos', 4, ESCURO)
def _(ac):
    c = Cena(ac, 20, 9, 6., amb=.52, tom=(.95, .95, 1.1))
    for i in range(7):
        c.luz(1.8 + i * 2.7, 1.8, 1., SELO[i], 3.6, 1.1)
    c.sala('16_01_jimen2', '16_01_wall_renga', 4., 2., 1.5, corp=(1.1, 1.1, 1.2), corw=(1.4, 1.35, 1.4))
    for i in range(7):
        porta_espirito(c, 'z', 1.8 + i * 2.7, i, 1.2, 2.4)
        x = 1.8 + i * 2.7
        c.caixa(x - .35, 1.4, .7, .7, .75, '16_01_danro1', cor=(1.1, 1.1, 1.1)); c.caixa(x - .14, 1.6, .06, .3, .3, 'ouro', y=.75, cor=BR, bloq=False, sombra=False, lum=True)
        c.quad(None, (x - .5, .02, 4.4), (x + .5, .02, 4.4), (x + .5, .02, 2.4), (x - .5, .02, 2.4), (0, 1, 0), 'fit', tipo='a', corm=(*[int(v * 200) for v in SELO[i]], 90))
    c.quadro('x', '22_01_wall_door2', 5.4, 0, 2.6, 3., .12, (1.5, 1.5, 1.6), moldura='16_01_danro1')
    c.tapete('11_01_carpet02', 3., 5.2, 17., 7.4, uv=(0, 0, 5, 1), cor=(1.4, 1.4, 1.4))
    for x in (2., 7.2, 12.4, 17.6):
        c.coluna(x, 8.2, .3, 1.6, '16_01_danro1', (1.1, 1.1, 1.1))
    for i in range(6):
        x = 3.15 + i * 2.7
        c.faixa('z', 'pedra_lisa', 0, 4., x - .16, x + .16, prof=.2, cor=(.85, .82, .9)); corrente(c, x, .45, 2.5, 3.9)
    for i in range(7):
        circulo(c, 1.8 + i * 2.7, 3.5, .8, tuple(int(v * 170) for v in SELO[i]), .035)
    for x in (2., 7.2, 12.4, 17.6):
        for k in range(3):
            vela(c, x - .12 + k * .12, 8.15 + (k % 2) * .1, 1.72, .14 + .05 * k)
    c.placa('teia', .4, 3., .5, 1.1, 1.1, pe=False)
    return c


@area('Selamento das Bestas Sagradas', 4, ESCURO)
def _(ac):
    c = Cena(ac, 19, 17, amb=.5, tom=(1, .9, 1.05))
    c.luz(6, 2, 8.5, (1, .75, .3), 7.5, 1.)
    for x, z, k in ((2, 3, (1, .25, .2)), (2, 8.5, (1, .85, .25)), (2, 14, (.3, .45, 1))):
        c.luz(x + 1, 2.4, z, k, 5, 1.2)
    c.sala('16_01_wall_renga2', '19_01_wall_b', 5.4, 1.5, 2.5, corp=(1.4, 1.3, 1.3), corw=(1.1, 1., 1.1))
    for z, k, n in ((3, (1, .25, .2), 0), (8.5, (1, .85, .25), 1), (14, (.3, .45, 1), 2)):
        # um monolito para cada Besta
        c.caixa(.2, z - 1.4, .8, 2.8, 4.2, '16_01_danro1', '16_01_danro2', cor=(1.2, 1.2, 1.2), uv='fit')
        c.quad('22_01_energy', (1.02, 1.1, z + 1.), (1.02, 1.1, z - 1.), (1.02, 3.1, z - 1.), (1.02, 3.1, z + 1.), (1, 0, 0), 'fit', tipo='a', corm=(*[int(v * 255) for v in k], 255))
        c.quad('19_01_nami02', (1.04, 1.1, z + 1.), (1.04, 1.1, z - 1.), (1.04, 3.1, z - 1.), (1.04, 3.1, z + 1.), (1, 0, 0), 'fit', tipo='a', corm=(*[int(v * 255) for v in k], 160))
        olho_wdjat(c, 'x', z, 3.5, .8, k, 1.06)
    for i in range(3):
        c.cil(7.6, 8.5, 3.9 - i * .8, .22, '16_01_jimen', '16_01_danro1', y=i * .22, n=24, bloq=False, sombra=i == 0, cor=(1.2, 1.15, 1.1))
        e = (3.9 - i * .8) * .7
        c.anda(7.6 - e, 8.5 - e, 7.6 + e, 8.5 + e, 1, (i + 1) * .22)
    c.cil(7.6, 8.5, .6, .9, 'ouro', '16_01_danro1', y=.66, n=10, r2=.45, cor=BR, bloq=True, sombra=False)
    for i, k in enumerate(((1, .3, .25), (1, .85, .25), (.35, .5, 1))):
        c.caixa(7.3 + i * .22, 8.2 + i * .12, .2, .3, .03, None, y=1.57 + i * .01, cor=k, bloq=False, sombra=False, lum=True)
    c.brilho(7.6, 1.9, 8.5, 1.6, (255, 200, 90), 170)
    for i in range(6):
        a = i * math.pi / 3 + .5
        x, z = 7.6 + 5.2 * math.cos(a), 8.5 + 5.2 * math.sin(a)
        if x > 2.4 and z > 1:
            c.coluna(x, z, .36, 4.2 if i > 2 else 1.4 + i * .5, '16_01_danro1', (1.2, 1.15, 1.1))
    for x in (5, 10, 15):
        c.tocha(x, 2.4, .5); c.luz(x, 2.6, 1., (1, .55, .2), 4.5, .8)
    circulo(c, 7.6, 8.5, 2.2, (240, 180, 70), .69); circulo(c, 7.6, 8.5, 5.6, (110, 60, 130), .03)
    for x in (3.4, 8., 12.6):
        c.quadro('z', 'hieroglifos', x, .6, 1.8, 3., .08, (.6, .7, .98)); corrente(c, x + 1.3, .4, 2.6, 5.2)
    for z in (5.7, 11.2):
        estatua(c, 1.2, z, 2.2, (.85, .75, .8))
    for x, z in ((12.8, 13.6), (13.4, 4.4), (17., 15.6)):
        c.pedra(x, z, .5, tex='rocha', cor=(1.1, 1., 1.1)); c.pedra(x + .8, z + .3, .28, tex='rocha', cor=(1.1, 1., 1.1), bloq=False)
    for x, z in ((4.4, 12.8), (11.6, 12.8), (11.4, 4.)):
        for i in range(3):
            vela(c, x + i * .2, z + (i % 2) * .2, 0, .2 + .1 * i)
    return c


@area('Confronto contra Kagemaru', 4, ESCURO)
def _(ac):
    c = Cena(ac, 20, 18, amb=.55, tom=(.8, .8, 1.15))
    c.luz(6, 3, 8, (.4, .5, 1), 8, .9); c.luz(3, 2, 9, (.35, 1, .8), 6, 1.)
    c.chao('19_01_imen', esc=3., cor=(1.1, 1.05, 1.2), passo=1.5)
    c.rocha('x', 4.4, tex='19_01_wall_k', cor=(1.8, 1.6, 2.1)); c.rocha('z', 4.4, tex='19_01_wall_k', cor=(1.8, 1.6, 2.1))
    c.moldura(4.4, ''); c.saida('19_01_imen', cor=(1.1, 1.05, 1.2))
    c.cil(10.4, 9, 4.2, .12, '16_01_jimen2', '16_01_danro1', n=26, bloq=False, sombra=False, cor=(1.2, 1.1, 1.3)); c.campo(8.7, 5.6, 3.4, 6.8, (1.5, 1.4, 1.8), .14)
    # a capsula de vida
    c.caixa(1.4, 7.4, 2.6, 3.2, .5, 'metal', '21_01_wall03', cor=(1.5, 1.5, 1.5))
    c.cil(2.6, 9, .95, .3, 'f_008', 'f_008', y=.5, n=14, cor=(1.4, 1.4, 1.5), corl=(1.4, 1.4, 1.5), bloq=False, sombra=False)
    c.cil(2.6, 9, .8, 2.2, None, '22_02_wall1', y=.8, n=14, corl=(.35, 1, .85), bloq=False, sombra=False, lum=True)
    c.cil(2.6, 9, .98, .4, '09_01_wall02', '09_01_wall02', y=3., n=14, r2=.5, cor=(1.4, 1.4, 1.5), corl=(1.4, 1.4, 1.5), bloq=False, sombra=False)
    c.brilho(2.8, 1.9, 9, 2., (90, 255, 210), 160)
    for z in (6.4, 11.4):
        c.peca('maquina', 1.8, z, 0, 0, 2.6, cor=(1.8, 1.8, 2)); tubo_vidro(c, 2., z + (-2.4 if z < 9 else 2.6), (.35, 1, .8), 1.7, .5)
    for i, (x, k) in enumerate(((6., (255, 60, 40)), (10.4, (255, 220, 60)), (14.8, (70, 90, 255)))):
        c.pilar_quad(x - .5, 1.2, 1., 3.4, '16_01_danro1', (1.1, 1.1, 1.3)); c.brilho(x, 4.1, 1.8, 1.3, k, 220)
        c.luz(x, 4, 2.6, tuple(v / 255 for v in k), 5, .9)
    for x, z in ((15.4, 4.), (16.6, 15.8), (6.4, 16.2), (13.4, 15.9)):
        c.pedra(x, z, .8, tex='19_01_wall', cor=(1.1, 1., 1.3))
    circulo(c, 10.4, 9, 4., (90, 70, 200), .13)
    for z in (7.9, 10.1):      # cabos da capsula
        c.caixa(3.9, z - .08, 2.1, .16, .1, 'metal_escuro', cor=(1.3, 1.3, 1.4), bloq=False, sombra=False)
    c.quad('monitor', (4.02, .62, 10.3), (4.02, .62, 9.7), (4.02, 1.0, 9.7), (4.02, 1., 10.3), (1, 0, 0), 'fit', lum=True)
    for i in range(5):
        cristal(c, 3. + i * 3.4, 1.2 + (i % 2) * .5, .9 + .3 * (i % 3), .22, cor=(.55, .4, 1.1))
    return c


@area('Esconderijo dos Escorpiões Negros', 4, ESCURO)
def _(ac):
    c = Cena(ac, 14, 12, 8., amb=.62, tom=(1, .9, .8))
    c.luz(6.4, 2.4, 5, (1, .7, .35), 6.5, 1.); c.luz(1.2, 2.2, 9.6, (1, .55, .2), 4.5, .9); c.luz(11, 2.2, 1, (1, .55, .2), 4.5, .9)
    c.sala('16_01_jimen_wood', '19_01_wall', 3.4, 1., 2.5, corp=(1.2, 1.1, 1.), corw=(1.1, .95, .8), teto='02_06_wood_01')
    c.tapete('02_04_carpet01', 4., 2.8, 8.8, 7.2)
    c.mesa(5.2, 4., 2.4, 1.6, .68, '02_06_wood_02')
    c.quad('mural', (5.7, .69, 5.2), (7., .69, 5.2), (7., .69, 4.4), (5.7, .69, 4.4), (0, 1, 0), 'fit', (1, .9, .7)); vela(c, 5.45, 4.3, .68); baralho(c, 6.1, 5.25, .69, 4)
    for x, z, d in ((4.6, 4.5, 0), (7.8, 4.5, 2), (5.8, 3.4, 1), (6.4, 5.8, 3), (5.2, 5.8, 3)):
        c.caixote(x, z, .45)
    # o emblema: escorpiao
    c.quadro('x', None, 5., .9, 2.8, 2.1, .08, (.45, .05, .08), moldura='09_01_wood01')
    K = (.04, .03, .03)
    for i, (z, y, r) in enumerate(((5., 1.75, .24), (5., 2.02, .2), (4.95, 2.26, .15), (4.8, 2.46, .12), (4.6, 2.56, .1), (4.42, 2.46, .08))):
        c.quadro('x', None, z, y - r, r * 2, r * 1.7, .1 + i * .003, K)
    for s in (-1, 1):
        for k in range(3):
            c.quadro('x', None, 5 + s * (.45 + k * .02), 1.4 + k * .22, .5, .07, .1, K)
        c.quadro('x', None, 5 + s * .55, 1.2, .34, .22, .11, K)
    c.tocha(.35, 2.2, 9.4); c.tocha(11, 2.2, .4)
    for i in range(3):
        bau(c, .15, .5 + i * 1.15, .95, .6, 'x')
    for x, z, y in ((2., .3, 0), (2.9, .3, 0), (2.4, .3, .7), (12.4, .8, 0), (12.5, 1.6, 0), (12.5, 1.2, .75), (1.2, 10.8, 0)):
        c.caixote(x, z, .72, y)
    for i in range(3):
        c.cama(4.4 + i * 2., .1, 2., 1.1, 'z', (.8, .5, .5))
    c.peca('armario_velho', .45, 7.2, 0, 0, 1.3, cor=(1.8, 1.6, 1.4))
    for x, z in ((1.7, 1.), (2.1, 1.6), (1.6, 2.6)):      # ouro espalhado
        c.cil(x, z, .34, .16, None, 'ouro', r2=.05, n=9, bloq=False); c.brilho(x, .25, z, .3, (255, 220, 120), 120)
    for x in (9.6, 10.2):
        c.cil(x + .6, 10.9, .3, .8, 'madeira', 'barril', n=12)
    c.quadro('z', 'papeis', 10.6, 1.2, .7, .9, .06); c.quadro('z', 'poster', 3.6, 1.4, .8, 1.2, .06, (.85, .75, .65))
    for i in range(3):      # armas penduradas
        c.caixa(.1, 8. + i * .3, .06, .07, 1., 'metal', y=1.4, bloq=False, sombra=False); c.caixa(.08, 7.94 + i * .3, .1, .2, .06, 'ouro', y=1.45, bloq=False, sombra=False)
    c.placa('teia', .5, 2.7, .4, 1., 1., pe=False)
    return c


# ================================================================ SLIFER (0)
def slifer(ac, w, d, pz=None, h=3.2, **k):
    """quarto de madeira do Slifer: tabuas em pe, vigas a mostra e assoalho gasto"""
    c = Cena(ac, w, d, pz, **k)
    c.sala('piso_tabua', 'par_tabua', h, corp=(.92, .84, .76), corw=(1, .97, .92), rodape='madeira_escura', teto='madeira_escura')
    for l, L in (('x', d), ('z', w)):
        c.faixa(l, 'madeira_escura', h * .62, .12, prof=.09)
        n = max(2, round(L / 3.2))
        for i in range(n + 1):
            q = min(max(0, L * i / n - .08), L - .16)
            c.faixa(l, 'madeira_escura', .2, h - .4, q, q + .16, prof=.1)
    return c


def casa(c, x, z, w, d, h, par='par_tabua', telha='telhado', viga='madeira_escura', corp=BR, andares=2, cort=(.62, .3, .24), jan='janela_dia', acesa=True):
    """casa vista por tras: paredes com vigas, janelas salientes e telhado de duas aguas com beiral"""
    x1, z1 = x + w, z + d
    if telha in ('telhado', '07_01_wall02'):
        telha, ct = 'telhado', cort
    else:
        ct = BR
    c.caixa(x, z, w, d, h, None, par, cor=(.1, .1, .1), corl=corp, passo=2.)
    c.caixa(x - .08, z - .08, w + .16, d + .16, .28, 'pedra_lisa', 'cascalho', bloq=False, sombra=False)
    for a in range(1, andares + 1):
        y = a * h / andares - .18
        c.caixa(x - .06, z - .06, w + .12, d + .12, .18, viga, y=y, bloq=False, sombra=False)
    n = max(2, round(w / 2.4))
    for i in range(n + 1):
        c.caixa(x + (w - .16) * i / n, z1 - .1, .16, .16, h, viga, bloq=False, sombra=False)
    m = max(2, round(d / 2.6))
    for i in range(m + 1):
        c.caixa(x1 - .1, z + (d - .16) * i / m, .16, .16, h, viga, bloq=False, sombra=False)
    for a in range(andares):
        y = a * h / andares + h / andares * .36
        q = h / andares * .44
        for i in range(n):
            u = x + w * (i + .5) / n
            c.quad(jan, (u - .52, y, z1 + .03), (u + .52, y, z1 + .03), (u + .52, y + q, z1 + .03), (u - .52, y + q, z1 + .03), (0, 0, 1), 'fit', (1, 1, 1), lum=acesa)
            c.caixa(u - .64, z1, 1.28, .14, .08, viga, y=y - .08, bloq=False, sombra=False)
            c.caixa(u - .6, z1, 1.2, .09, .08, viga, y=y + q, bloq=False, sombra=False)
        for i in range(m):
            u = z + d * (i + .5) / m
            c.quad(jan, (x1 + .03, y, u + .52), (x1 + .03, y, u - .52), (x1 + .03, y + q, u - .52), (x1 + .03, y + q, u + .52), (1, 0, 0), 'fit', lum=acesa)
            c.caixa(x1, u - .64, .14, 1.28, .08, viga, y=y - .08, bloq=False, sombra=False)
            c.caixa(x1, u - .6, .09, 1.2, .08, viga, y=y + q, bloq=False, sombra=False)
    zm, t, b = (z + z1) / 2, h + d * .32, .7
    c.quad(telha, (x - b, h - .3, z1 + b), (x1 + b, h - .3, z1 + b), (x1 + b, t, zm), (x - b, t, zm), (0, 1, .7), None, ct, passo=2.4)
    c.quad(telha, (x1 + b, h - .3, z - b), (x - b, h - .3, z - b), (x - b, t, zm), (x1 + b, t, zm), (0, 1, -.7), None, ct)
    c.caixa(x - b, z1 + b - .1, w + 2 * b, .12, .16, viga, y=h - .42, bloq=False, sombra=False)
    for q in (z1 + b, z - b):      # tabuas da empena
        s = 1 if q > zm else -1
        A, B_ = (x1 + b + .02, h - .42, q), (x1 + b + .02, t - .12, zm)
        c.quad(viga, A, B_, (B_[0], B_[1] + .22, B_[2]), (A[0], A[1] + .22, A[2]), (1, 0, 0))
    c.tris(par, [[(x1, h, z1), (x1, h, z), (x1, t - .15, zm)]], [[(0, 0), (d / 2, 0), (d / 4, 1)]], corp)
    c.caixa(x - b, zm - .14, w + 2 * b, .28, .2, viga, y=t - .08, bloq=False, sombra=False)


@area('Quarto reformado do Chazz', 0)
def _(ac):
    c = Cena(ac, 12.5, 10)
    c.sala('carpete', 'par_papel', 3.8, corp=(.3, .3, .5), corw=(.78, .76, .92), teto='marmore_branco')
    c.lambri(1., 'lambri_branco', (.92, .92, 1), capa='ouro')
    for l in 'xz':
        c.faixa(l, 'ouro', 3.5, .06, prof=.12)
    c.tapete('tapete_ouro', 4., 2.7, 9., 7.4)
    dossel(c, .1, .6, 3.4, 2.5, (.28, .28, .42), (200, 200, 255, 70))
    criado(c, .1, 3.3, .6, .55, .52)
    c.sofa(5.9, .15, 2.6, 1, 'couro', (.2, .2, .24)); c.mesa(6.2, 1.6, 2., .85, .4, 'marmore_branco'); baralho(c, 6.5, 1.8, .41, 5)
    c.peca('tv_grande', .5, 6.4, 0, 1, 1.15)
    c.janela('x', 8.4, 1.3, 1.5, 1.6, cort=(.3, .3, .5), marco='ouro')
    c.quadro('z', '02_07_seihuku_blue', 10.2, 1.2, 1.4, 1.6, .1, tipo='c'); c.faixa('z', 'ouro', 2.76, .07, 9.4, 11.)
    c.quadro('z', '02_08_gx_poster', 4.9, 1.45, 1., 1.4, .1, uv=(0, 0, .75, 1), moldura='ouro')
    c.mesa(9.6, 4., 1.9, 1.2, .66, 'marmore_branco'); c.cadeira(9.1, 4.3, 0, 'madeira_escura'); c.cadeira(11.7, 4.3, 2, 'madeira_escura'); c.cadeira(10.3, 3.4, 1, 'madeira_escura')
    baralho(c, 10., 4.5, .67, 6); livrinhos(c, 11., 4.2, .67, 3)
    c.caixa(3.6, 8.9, 2.6, .75, .85, 'madeira_escura', 'lambri', corl=(.5, .42, .5)); c.filete(3.6, 8.9, 2.6, .75, .853, 'ouro')
    for i in range(3):
        c.cil(4. + i * .8, 9.25, .1, .2, None, 'ouro', y=.86, n=8, r2=.17, bloq=False, sombra=False)
    c.coluna(11.9, .5, .24, 3.8, 'marmore_branco'); c.cil(11.6, 7., .22, .9, 'ouro', 'marmore_branco', n=12); arranjo(c, 11.6, .9, 7., .7)
    lustre(c, 6.6, 2.9, 5.); lampada(c, 'z', 8.95, 2.1); lampada(c, 'x', 5., 2.1)
    vaso(c, 12., 9.3, 1.3); vaso(c, .7, 9.3, 1.3)
    return c


@area('Quarto do professor Banner', 0)
def _(ac):
    c = slifer(ac, 10.5, 9)
    c.tapete('02_04_carpet01', 3., 3., 7.4, 6.6)
    c.cama(.1, .3, 2.6, 1.4, 'x', (.7, .85, .75)); c.estante(3.2, .03, 'z', 1.9, 2.3, .45); c.estante(5.2, .03, 'z', 1.9, 2.3, .45, cheia=.8)
    c.caixa(.1, 3., .8, 2.4, .68, '01_01_wood01'); vidros(c, .15, 3.1, .68, 3, .6); c.caixa(.3, 4.3, .4, .5, .08, '02_06_book04', '02_06__bookside01', y=.68, bloq=False, sombra=False)
    c.cadeira(1.2, 3.9, 2); c.janela('x', 4.2, 1.2, 1.7, 1.2)
    c.peca('kotatsu', 5.2, 4.8, 0, 0, 1.1); c.peca('livros', 1.6, 7.8, 0, 0, .85)
    # a almofada e o pratinho do Farao
    c.cil(8.6, 1.6, .5, .14, '02_08__zabuton', '02_08__zabuton', n=12); c.caixa(8.3, 1.4, .55, .3, .22, '02_06_book02', y=.14, cor=(1.2, .8, .5), bloq=False, sombra=False)
    c.cil(8.85, 1.55, .13, .2, '02_06_book02', '02_06_book02', y=.26, n=8, r2=.09, cor=(1.2, .8, .5), corl=(1.2, .8, .5), bloq=False, sombra=False)
    c.cil(9.6, 1.4, .18, .08, '02_06_floor_01', '03_01_freezer', n=8)
    c.caixa(8., .1, 2., .5, .9, '02_06_wood_02'); vidros(c, 8.1, .1, .9, 6, 1.8)
    c.quadro('x', '02_07_seihuku_white', 7., 1.0, 1.4, 1.6, .1, tipo='c')
    c.caixote(9.2, 7.9, .7); vaso(c, 7.6, 8.3, 1.)
    for x, z in ((3.2, 7.5), (8.8, 5.8)):
        livrinhos(c, x, z, 0, 5); livrinhos(c, x + .4, z + .25, 0, 3)
    c.cil(9.5, 4.2, .3, .7, 'metal_escuro', 'metal_escuro', n=10, r2=.2); c.cil(9.5, 4.2, .09, 2.5, None, 'metal_escuro', y=.7, n=8, bloq=False, sombra=False)
    c.quadro('z', 'papeis', 7.55, 1.5, .8, 1., .06, moldura='madeira_escura'); c.quadro('x', 'poster', 2.6, 1.5, .7, 1., .06, moldura='madeira_escura')
    abajur(c, .4, 5.1, .68); lampada(c, 'z', 2.9, 1.9); c.caixa(9.9, 8., .5, .4, .02, None, cor=(.9, .9, .95), bloq=False, sombra=False) 
    for a, b in ((8.32, 1.33), (8.44, 1.52)):      # orelhas do Farao
        c.cil(8.85 + (a - 8.38), 1.5 + (b - 1.42), .035, .08, None, None, y=.45, n=4, r2=.0, cor=(.62, .42, .2), bloq=False, sombra=False)
    c.caixa(8.0, 1.62, .4, .09, .09, None, y=.16, cor=(.5, .33, .18), bloq=False, sombra=False)
    return c


@area('Banheiros coletivos do Slifer', 0)
def _(ac):
    c = Cena(ac, 13, 10.5)
    c.sala('piso_azulejo', 'azulejo_parede', 3.2, 1.2, 1.5, corw=(.95, 1.02, 1.05), teto='02_06_wood_01')
    # ofuro
    tanque(c, .6, .6, 5.6, 3.6, .6, 'azulejo_parede', vapor=5)
    for i in range(4):
        x = 7.6 + i * 1.3
        c.cil(x, .25, .03, .9, None, '09_01_wall02', y=1.1, n=5, bloq=False, sombra=False); c.caixa(x - .1, .1, .2, .3, .08, '09_01_wall02', y=2., bloq=False, sombra=False)
        c.quadro('z', '09_01_freezer02', x, .7, .8, .9, .08, (.8, 1, 1.05), moldura='09_01_wall02')
        c.cil(x, .9, .2, .28, '03_01wood01', '03_01wood01', n=8)
        c.cil(x + .45, .7, .16, .2, 'madeira_clara', '02_06_wood_02', n=8, r2=.18)
    c.caixa(4.6, 7.2, 5., .55, .7, '05_01_wall02', 'azulejo_parede')
    for i in range(3):
        c.cil(5.4 + i * 1.7, 7.45, .26, .03, '09_01_wall02', '09_01_wall02', y=.7, n=10, bloq=False, sombra=False)
    armarios(c, .05, 5.4, 6, 'x', (1.1, .8, .7)); c.banco(2., 6.4, .7, 2.6)
    for i in range(3):
        c.cil(3.6 + i * .7, 9.6, .24, .3, '02_06_wood_02', '02_06_wood_02', n=8, r2=.28)
    c.quadro('x', 'cortina', 9.5, 1.3, 1.5, 1.1, .1, (.75, .2, .2), uv=(0, 0, 2, .7))
    c.quad('janela_dia', (2., 1.6, .06), (4.8, 1.6, .06), (4.8, 2.7, .06), (2., 2.7, .06), (0, 0, 1), (0, 0, 2, 1), lum=True)
    for y in (1.52, 2.7):
        c.faixa('z', 'madeira_escura', y, .1, 1.9, 4.9, prof=.12)
    c.faixa('x', 'azulejo_parede', 1.35, .14, 0, 10.5, prof=.02, cor=(.3, .55, .9)); c.faixa('z', 'azulejo_parede', 1.35, .14, 0, 13, prof=.02, cor=(.3, .55, .9))
    for i in range(4):
        c.caixa(6.6 + i * .5, 4.6, .4, .3, .09, 'lencol', y=.38, cor=((.95, .5, .5), (.6, .8, 1), (1, .95, .7), (.7, .95, .75))[i], bloq=False, sombra=False)
    c.banco(6.5, 4.5, 2.2, .5, 'madeira_clara'); lixeira(c, 12.4, 9.7); relogio(c, 'x', 8.3, 2.4, .5)
    for i in range(3):
        c.cil(6. + i * 1.7, 7.6, .03, .22, None, 'metal', y=.7, n=5, bloq=False, sombra=False)
    return c


@area('Fundos do dormitório Slifer', 0, FORA)
def _(ac):
    c = Cena(ac, 21, 16, 12)
    c.chao('01_01_sibaf01', esc=2., passo=3); c.moldura(0, '', fundo=1.); c.saida('01_01_ground02')
    c.trilha([(21, 12.), (16., 11.8), (12.9, 10.8), (12.6, 9.4)], 1.7); c.trilha([(13.4, 11.2), (9., 11.6), (4., 11.2), (0, 11.8)], 1.4, y=.016); c.clareira(17.9, 7.2, 2.2, 1.8)
    casa(c, 3.2, 1.6, 10.6, 6.2, 5.2)
    for x, z in ((14.8, 9.), (16.4, 9.)):
        c.cil(x, z, .05, 1.7, None, '02_06_wood_02', n=5)
    c.caixa(14.8, 8.98, 1.6, .03, .03, None, y=1.6, cor=(.9, .9, .9), bloq=False, sombra=False)
    for i, k in enumerate(((.9, .25, .2), (.95, .95, .95), (.35, .5, .9))):
        c.quad('09_01_freezer02', (14.95 + i * .5, .95, 9.02), (15.35 + i * .5, .95, 9.02), (15.35 + i * .5, 1.6, 9.02), (14.95 + i * .5, 1.6, 9.02), (0, 0, 1), 'fit', k)
        c.quad('09_01_freezer02', (14.95 + i * .5, .95, 9.), (15.35 + i * .5, .95, 9.), (15.35 + i * .5, 1.6, 9.), (14.95 + i * .5, 1.6, 9.), (0, 0, -1), 'fit', k)
    for i in range(3):
        for j in range(3 - i):
            c.cil(17.4 + j * .5 + i * .25, 5.6, .24, .4, '03_01wood02', '02_06_wood_01', y=i * .4, n=8, bloq=True, sombra=i == 0)
    c.cil(18.6, 8.2, .4, .4, '03_01wood02', '02_06_wood_01', n=10); c.caixa(18.5, 8.15, .5, .06, .06, '09_01_wall02', y=.4, bloq=False, sombra=False)
    c.bosque(.8, 13.8, 13., 15.6, 9, esc=(1.1, 1.5)); c.bosque(15.5, .8, 20.4, 4.6, 8, esc=(1.2, 1.6))
    c.peca('pinheiro', 1.3, 9., 0, 0, 1.8); c.pedra(12.8, 9.4, .45); c.pedra(2.6, 14.6, .5)
    for i in range(7):      # cerca de madeira
        c.caixa(.5, 1. + i * 1.3, .12, .12, 1., 'madeira_velha', cor=(1.3, 1.2, 1.1)); 
    for y in (.35, .75):
        c.caixa(.53, 1., .06, 8., .1, 'madeira_velha', y=y, cor=(1.3, 1.2, 1.1), bloq=False, sombra=False)
    c.cil(4.2, 8.6, .32, .9, 'madeira', 'barril', n=12); c.cil(5., 8.7, .32, .9, 'agua', 'barril', n=12); c.caixote(6.2, 8.2, .7); c.caixote(6.3, 8.3, .5, .7)
    c.cil(17., 7.2, .22, .3, None, 'barril', n=10, r2=.26); c.banco(9., 8.7, 2.2, .5)
    c.quad('porta_madeira', (12.05, .28, 7.95), (13.1, .28, 7.95), (13.1, 2.2, 7.95), (12.05, 2.2, 7.95), (0, 0, 1), 'fit'); c.degraus(12., 7.95, 1.2, .6, .28, 2, 'z', 'pedra_lisa')
    sub_mata(c, 11); c.semear(.8, 8., 20.5, 10.4, 26); c.semear(.8, 13.5, 20, 15.8, 22); c.semear(14.6, 1., 20.4, 5., 12, tipo='flores')
    for x, z in ((14.4, 6.4), (14.4, 3.2)):
        c.moita(x, z, 0, 1.1)
    return c


@area('Arena do Festival dos Espíritos', 0, FORA)
def _(ac):
    c = Cena(ac, 20, 17)
    c.chao('01_01_sibaf01', esc=2., passo=3); c.moldura(0, '', fundo=1.); c.saida('01_01_ground02')
    c.trilha([(20, 8.5), (16.5, 8.4), (15.2, 6.), (14.8, 3.6), (10., 3.3), (5.4, 3.5)], 1.6); c.clareira(11.1, 8.8, 4.6, 5.2, cor=(1.05, 1.02, .95))
    c.campo(8.6, 4.6, 5., 8.4, (1, 1, 1), .035)
    # palco com o painel e as cortinas
    c.caixa(.5, 4., 2.6, 9., .6, 'madeira', 'madeira', cor=(1.1, 1, .95)); c.quad('02_08_gx_poster', (.75, 1.1, 9.9), (.75, 1.1, 7.3), (.75, 3.6, 7.3), (.75, 3.6, 9.9), (1, 0, 0), (0, 0, .75, 1))
    for z in (4.3, 12.4):
        c.caixa(.6, z, .3, .3, 3.6, '02_06_wood_01', y=.6, bloq=False, sombra=False)
    c.caixa(.5, 4., .4, 9., .5, '20_01_uminoyeah_yane', y=3.9, cor=(.95, .2, .2), bloq=False, sombra=False)
    for a, b in ((4.6, 7.), (10.2, 12.4)):
        c.quad('20_01_uminoyeah_yane', (.72, .6, b), (.72, .6, a), (.72, 3.9, a), (.72, 3.9, b), (1, 0, 0), (0, 0, 3, 1), (.95, .2, .2))
    for z in (3.4, 14.2):
        varal(c, 4.6, 17.6, z, 2.9)
    barraca(c, 5., .9, 2.8, (.95, .3, .25)); barraca(c, 9.4, .9, 2.8, (.98, .85, .3), 'comida'); barraca(c, 13.8, .9, 2.8, (.35, .55, .98), 'brinquedo')
    for x in (6., 9., 12., 15.):
        c.banco(x, 15.2, 2., .5)
    c.peca('pinheiro', 1.4, 1.6, 0, 0, 1.8); c.peca('pinheiro', 1.4, 15.6, 0, 0, 1.7); c.peca('pinheiro', 19., 1.5, 0, 0, 1.6)
    c.quad('02_08_gx_poster', (.76, 1.1, 9.9), (.76, 1.1, 7.3), (.76, 3.6, 7.3), (.76, 3.6, 9.9), (1, 0, 0), (0, 0, .75, 1))
    c.caixa(.5, 3.9, 2.75, 9.2, .1, 'ouro', y=.55, bloq=False, sombra=False); c.caixa(.55, 4., 2.62, 9., .06, 'madeira', y=.62, bloq=False, sombra=False)
    for z in (4.6, 11.7):
        c.caixa(2.3, z, .6, .7, 1.1, 'metal_escuro', y=.66, bloq=False, sombra=False)
        for y in (.95, 1.4):
            c.quad('halo', (2.92, y - .26, z + .61), (2.92, y - .26, z + .09), (2.92, y + .26, z + .09), (2.92, y + .26, z + .61), (1, 0, 0), 'fit', (.55, .6, .65), tipo='h')
    for z in (5.6, 8.6, 11.4):
        facho(c, 1.7, .68, z, 1.7, 3.6, (1, .8, .6))
    for z, k in ((3.7, VERM), (13.6, VERM)):
        c.cil(.8, z, .06, 3.6, None, 'madeira_escura', n=6); c.quad('tecido', (.88, 1.4, z + .4), (.88, 1.4, z - .4), (.88, 3.4, z - .4), (.88, 3.4, z + .4), (1, 0, 0), (0, 0, 1, 2), k); c.quad('brasao', (.9, 2.2, z + .28), (.9, 2.2, z - .28), (.9, 2.8, z - .28), (.9, 2.8, z + .28), (1, 0, 0), 'fit', tipo='c')
    sub_mata(c, 8, z0=12.6); c.semear(.6, .6, 4., 3., 10); c.semear(4., 15.2, 19.4, 16.6, 20); c.semear(16.5, 3.5, 19.6, 13, 16); lixeira(c, 17.6, 2.6)
    return c


@area('Área de festividades do Slifer', 0, FORA)
def _(ac):
    c = Cena(ac, 20, 15, 10)
    c.chao('01_01_sibaf01', esc=2., passo=1.5, cor=(.9, .92, .82)); c.moldura(0, '', fundo=1.); c.saida('01_01_sibaf01', cor=(.9, .92, .82))
    # terreiro gasto pela festa e as trilhas que chegam nele
    c.clareira(9.4, 8.4, 5.4, 4.7); c.trilha([(20, 10), (16.4, 10.1), (13., 9.)], 1.9); c.trilha([(4.4, 3.4), (9.6, 3.3), (15.4, 3.5)], 1.7); c.trilha([(9.8, 3.4), (9.4, 5.4)], 1.5)
    c.luz(9.4, 1.4, 8.4, (1, .55, .2), 7.5, .32)
    fogueira(c, 9.4, 8.4, 1.25)
    for a, r in ((0, 2.75), (1.57, 2.7), (3.14, 2.75), (4.71, 2.75)):      # troncos para sentar
        x, z = 9.4 + r * math.cos(a), 8.4 + r * math.sin(a); u, v = -math.sin(a) * .95, math.cos(a) * .95
        p, q = (x - u, .22, z - v), (x + u, .22, z + v)
        if q[0] + q[2] < p[0] + p[2]:
            p, q = q, p
        c.somb_oval(x, z, .3 + abs(u), .3 + abs(v), f=.42); tora(c, p, q, .22, (1.05, .92, .8), 9); c.bloq(x - abs(u) - .15, z - abs(v) - .15, x + abs(u) + .15, z + abs(v) + .15)
    barraca(c, 4., 1.2, 3., (.95, .3, .25), 'comida'); barraca(c, 8.6, 1.2, 3., (.35, .55, .98), 'brinquedo'); barraca(c, 13.2, 1.2, 3., (.98, .85, .3))
    for z in (5.6, 12.2):
        c.mesa(15.4, z, 2.2, 1.1, .62, 'madeira_clara'); c.banco(15.6, z - .6, 1.8, .36, 'madeira_clara'); c.banco(15.6, z + 1.35, 1.8, .36, 'madeira_clara')
        for i in range(3):
            c.disco(15.8 + i * .7, z + .5, .625, [(0, 0, .95), (.13, 0, 1), (.17, .025, 1.05), (.18, .02, .8)], None, 12)
            c.disco(15.8 + i * .7, z + .5, .63, [(0, .05, 1.1), (.05, .045, 1.), (.1, .005, .8)], None, 9, ((.8, .5, .2), (.95, .75, .35), (.55, .72, .3))[i])
            c.cil(16.06 + i * .7, z + .25, .035, .1, None, None, y=.62, n=8, r2=.045, corl=((.95, .4, .35), (.45, .65, .95), (.98, .85, .4))[i], bloq=False, sombra=False)
    for x, z, e in ((1.2, 1.4, 1.25), (1.1, 4., 1.05), (1.5, 6.8, 1.2), (1.1, 10.2, 1.1), (1.8, 13.4, 1.25), (18.9, 1.3, 1.2)):
        c.arvore(x, z, 0, e, 'pinho')
    c.arvore(3., 1.2, 0, 1.05, 'folha'); c.arvore(18.6, 7.6, 0, 1.1, 'folha'); c.arvore(4.2, 13.8, 0, .95, 'folha')
    for x, z in ((3.5, 11.8), (16.4, 14.3), (7.2, 14.), (13.4, 4.7)):      # lanternas de papel nos mastros
        c.cil(x, z, .055, 2.35, None, 'madeira_escura', n=7); c.caixa(x - .03, z - .03, .5, .06, .06, 'madeira_escura', y=2.25, bloq=False, sombra=False); c.somb_oval(x, z, .25)
        for y0, r0, r1 in ((1.72, .1, .19), (1.84, .19, .19), (1.98, .19, .1)):
            c.cil(x + .4, z, r0, .14, None, None, y=y0, n=10, r2=r1, corl=(1, .42, .26), bloq=False, sombra=False, lum=True)
        c.cil(x + .4, z, .1, .04, 'madeira_escura', 'madeira_escura', y=2.12, n=8, bloq=False, sombra=False); c.brilho(x + .4, 1.9, z, .55, (255, 150, 80), 80); c.clarao(x + .3, z, 1.1, (255, 140, 70), forca=34)
    varal(c, 3.2, 17.6, 3.9, 3.1); varal(c, 3.4, 16., 14.4, 2.8)
    c.caixote(18.1, 3.4, .7); c.caixote(18.2, 4.3, .6); c.cil(17.5, 3.8, .3, .8, 'madeira', 'barril', n=12)
    for x, z, e in ((18.6, 14., 1.1), (2.6, 9.2, .95), (18.9, 11.6, 1.)):
        c.moita(x, z, 0, e)
    for x, z in ((2.7, 5.6), (6.4, 13.4), (12.4, 13.8), (17.9, 9.)):
        c.florada(x, z, 0, .62)
    c.semear(.6, .6, 19.4, 14.4, 60); c.semear(1., 4., 19., 14, 16, tipo='flores')
    return c


# ================================================================ RA (1)
AM = (1.15, 1.02, .6)


def ra(ac, w, d, pz=None, h=3.4, **k):
    """salas do Ra: papel amarelo, lambri de madeira e assoalho encerado"""
    c = Cena(ac, w, d, pz, **k)
    c.sala('piso_taco', 'par_papel', h, corp=(1, .95, .86), corw=(1.02, .87, .5), teto='madeira')
    c.lambri(.95)
    return c


@area('Hall de entrada do Ra', 1)
def _(ac):
    c = ra(ac, 14, 12, h=4.4)
    c.tapete('02_08_carpet', 4.4, 3.4, 9.6, 8.6); c.quad(None, (9.6, .02, 6.9), (14, .02, 6.9), (14, .02, 5.1), (9.6, .02, 5.1), (0, 1, 0), cor=(.85, .65, .15))
    c.caixa(0, 0, 3.4, 5., 1.6, '03_01wood02', '03_01wood01', topo_y=True, sombra=False); c.degraus(3.4, 1.2, 2.6, 2.4, 1.6, 6, 'x', '03_01wood01', sobe=-1)
    c.grade(3.4, 3.7, 3.4, 4.9, .8, '01_01_wood01', y=1.6, bloq=False); c.grade(.1, 5., 3.4, 5., .8, '01_01_wood01', y=1.6, bloq=False); c.bloq(0, 4.7, 3.6, 5.3); c.bloq(3.2, 3.6, 3.7, 5.2)
    c.quad('porta_madeira', (.06, 1.6, 3.), (.06, 1.6, 1.9), (.06, 3.6, 1.9), (.06, 3.6, 3.), (1, 0, 0), 'fit')
    c.quadro('x', '08_01_monitor02', 8.4, 1.5, 2.6, 1.3, .1, lum=True, moldura='09_01_wood01')
    for x in (7., 10., 13.):
        c.janela('z', x, 1.4, 1.5, 1.9)
    c.caixa(.3, 7., .9, 2.8, .9, '01_01_wood01', '03_01wood01'); c.cil(.7, 7.5, .1, .3, None, '06_01_wall01', y=.9, n=8, bloq=False, sombra=False); c.peca('pinheiro', .7, 7.5, 1.15, 0, .4, bloq=False, sombra=False)
    c.sofa(6.2, 10., 2.4, 1, '02_06_book08'); c.mesa(9., 10.2, 1.4, .8, .42); vaso(c, 13.3, 11.2, 1.4); vaso(c, .7, 11.2, 1.4); vaso(c, 13.2, 1., 1.4)
    lustre(c, 7, 3.6, 6)
    for z in (6.6, 10.4):
        estandarte(c, 'x', z, 1.4, .85, 2.2, AMAR)
    estandarte(c, 'x', .9, 2.2, .7, 1.6, AMAR); lampada(c, 'z', 8.5, 2.3); lampada(c, 'z', 11.5, 2.3)
    c.quad('mural', (3.42, .3, 4.6), (3.42, .3, 3.8), (3.42, 1.3, 3.8), (3.42, 1.3, 4.6), (1, 0, 0), 'fit')
    livrinhos(c, .6, 9.2, .9, 3); abajur(c, .75, 8.3, .9); baralho(c, 9.3, 10.4, .43, 4)
    c.sofa(11.4, 8.7, 2.2, 3, 'estofado', (.9, .7, .2)); relogio(c, 'z', 5.4, 2.9, .6); lixeira(c, 5.6, 11.4)
    return c


def corredor(c, w, portas, tapete, corp, marco='madeira_escura', z=(2.2, 4.2), porta='porta_madeira'):
    """passadeira, portas numeradas e arandelas"""
    c.quad('passadeira', (0, .02, z[1]), (w, .02, z[1]), (w, .02, z[0]), (0, .02, z[0]), (0, 1, 0), (0, 0, round(w), 1), np.minimum(np.array(tapete) * 1.25, 1), passo=2)
    for q in (z[0] - .06, z[1] - .02):
        c.quad('ouro', (0, .026, q + .08), (w, .026, q + .08), (w, .026, q), (0, .026, q), (0, 1, 0))
    for i, x in enumerate(portas):
        c.porta('z', x, porta, w=1.15, h=2.05, marco=marco, cor=corp)
        c.quadro('z', 'ouro', x + .92, 1.42, .3, .17, .06, moldura='madeira_escura')
        lampada(c, 'z', x - .98, 1.95)


@area('Corredores internos do Ra', 1)
def _(ac):
    c = ra(ac, 19, 6, 3.2)
    corredor(c, 19, (2., 6., 10., 14., 17.6), (.85, .62, .16), BR)
    for x in (4., 8., 12., 16.):
        c.quadro('z', ('09_01_box04', '02_08_gx_poster', '09_01_box06', '08_01_monitor02')[int(x / 4) - 1], x, 1.4, .9, .9, .1, moldura='09_01_wood01'); c.brilho(x, 2.8, .4, .5, (255, 225, 160), 180)
    c.janela('x', 3.2, 1., 1.8, 1.7)
    for x in (.7, 7.9, 12.9):
        vaso(c, x, 5.3, 1.2)
    c.banco(3.6, 5.1, 2.4, .6, '02_06_book08'); c.banco(9.4, 5.1, 2.4, .6, '02_06_book08'); c.peca('aparador', 15.6, 5.2, 0, 0, 1.2)
    c.sofa(1.4, 5.05, 1.9, 3, 'estofado', (.9, .7, .2)); lixeira(c, 14.2, 5.5); abajur(c, 15., 5.2, .68); livrinhos(c, 15.9, 5.1, .68, 3)
    c.quadro('x', 'mural', 5.2, 1.1, 1., .9, .06, moldura='madeira')
    return c


@area('Quartos dos estudantes do Ra', 1)
def _(ac):
    c = ra(ac, 13.5, 9.5)
    c.tapete('02_04_carpet01', 3.8, 3.2, 8.4, 7.4)
    for z in (.3, 6.9):
        c.cama(.1, z, 2.4, 1.3, 'x', (1.1, .95, .5))
    c.caixa(.1, 2.2, .7, 1., .66, '01_01_wood01'); c.peca('abajur', .4, 2.7, .66, 0, 1.2, bloq=False, sombra=False)
    c.peca('computador', 5.2, .7, 0, 3, 1.) ; c.estante(7., .03, 'z', 1.8, 2.2, .45); c.estante(8.9, .03, 'z', 1.8, 2.2, .45, cheia=.8)
    c.quadro('z', '02_08_gx_poster', 3., 1.4, 1.1, 1.5, .1, uv=(0, 0, .75, 1), moldura='09_01_wood01')
    c.janela('x', 4.9, 1.2, 1.9, 1.4); c.peca('kotatsu', 6., 5.2, 0, 0, 1.1); c.peca('tv', 12., .5, 0, 0, 1.2)
    c.caixa(9.8, 8.5, 1.9, .7, 1.7, 'madeira', 'gaveta', uv=(0, 0, 2, 3))
    vaso(c, 12.8, 8.8, 1.1)
    estandarte(c, 'x', 2.7, 1.3, .7, 1.7, AMAR); relogio(c, 'x', 7.6, 2.3, .5)
    c.quadro('z', 'mural', 11.5, 1.5, 1.4, .9, .07, moldura='madeira'); livrinhos(c, .45, 2.35, .66, 3)
    criado(c, .12, 8.3, .6, .55, .55)
    c.caixa(3., 8.4, .7, .5, .4, 'couro', cor=(.8, .62, .2)); livrinhos(c, 9.4, 6.4, 0, 4); lampada(c, 'z', 1.6, 2.1)
    return c


def formulas(c, lado, a, b, y0, y1, cor=BR):
    """as contas que o Bastion escreve nas paredes"""
    c.quadro(lado, 'formulas', (a + b) / 2, y0, b - a, y1 - y0, .055, cor, uv=(0, 0, (b - a) / 2, (y1 - y0) / 2), tipo='c')


@area('Quarto do Bastion Misawa', 1)
def _(ac):
    c = ra(ac, 11, 9)
    formulas(c, 'x', .4, 3., 1.3, 3.); formulas(c, 'x', 5.2, 8.6, .6, 3.); formulas(c, 'z', 4.4, 10.4, 1.3, 3.)
    c.cama(.1, .3, 2.4, 1.3, 'x', (.95, .9, .75)); c.janela('x', 4.1, 1.2, 1.6, 1.4)
    c.estante(2.7, .03, 'z', 1.6, 2.6, .45)
    c.caixa(4.8, .1, 3., .8, .68, '01_01_wood01'); micro(c, 5.2, .2, .68, 1); c.caixa(6.6, .2, .6, .5, .26, '02_06_book05', '02_06__bookside01', y=.68, bloq=False, sombra=False); c.cadeira(5.4, 1.1, 3, '02_06_chair01')
    c.tapete('02_08_carpet', 3.6, 3., 7.6, 6.6)
    # os seis decks de atributo
    c.mesa(4.6, 4.2, 2., 1.2, .6)
    for i, k in enumerate(((.95, .3, .2), (.3, .5, .95), (.35, .8, .35), (.7, .5, .25), (.95, .9, .5), (.5, .25, .6))):
        c.caixa(4.8 + (i % 3) * .55, 4.4 + (i // 3) * .5, .26, .36, .14, None, y=.6, cor=k, bloq=False, sombra=False)
    c.peca('livros', 1.9, 7.9, 0, 0, .9); lousa(c, 'z', 9.2, 1.9, 1.1, 1.3); c.mesa(8.8, 6.6, 1.4, 1., .66); vidros(c, 8.9, 6.7, .66, 5, 1.2); vaso(c, 10.3, 1., 1.)
    c.quad('formulas', (3.3, .025, 8.4), (7.3, .025, 8.4), (7.3, .025, 6.9), (3.3, .025, 6.9), (0, 1, 0), (0, 0, 2, .75), (.3, .2, .14), tipo='c')
    for a, b in ((8.4, 5.), (2.2, 6.2), (8., 8.2), (4., 2.2)):      # folhas de calculo no chao
        c.quad('papeis', (a, .02, b + .5), (a + .4, .02, b + .5), (a + .4, .02, b), (a, .02, b), (0, 1, 0), 'fit')
    globo(c, 7.5, .4, .68); abajur(c, 4.95, .7, .68); criado(c, .12, 1.75, .55, .5, .52)
    comoda(c, .1, 5.6, .6, 1.5, 1., 2, 4)
    c.caixa(.2, 5.8, .3, .4, .35, 'metal', y=1., cor=(.3, .35, .4), bloq=False, sombra=False); livrinhos(c, .25, 6.5, 1., 5)
    bau(c, 4.2, 8.2, .9, .55); estandarte(c, 'x', 8.7, 1.4, .5, 1.4, AMAR)
    return c


@area('Refeitório do Ra', 1)
def _(ac):
    c = ra(ac, 17, 13)
    for j in range(3):
        for i in range(3):
            x, z = 3.6 + i * 4.3, 3.4 + j * 3.1
            c.mesa(x, z, 2.8, 1.2, .66, '01_01_wood01')
            c.quad('tecido', (x + .3, .675, z + 1.2), (x + 2.5, .675, z + 1.2), (x + 2.5, .675, z), (x + .3, .675, z), (0, 1, 0), None, (1, .93, .72))
            for k in range(3):
                c.cadeira(x + .25 + k * .9, z - .5, 1); c.cadeira(x + .25 + k * .9, z + 1.3, 3)
                c.disco(x + .5 + k * .9, z + .35 + .5 * (k % 2), .682, [(0, 0, .93), (.11, 0, .9), (.18, .022, 1.02)], None, 8, (1, 1, .99))
    c.caixa(1., .1, 8., .8, .95, '09_01_wall02', '01_01_wood01')
    for i in range(6):
        c.caixa(1.3 + i * 1.25, .2, .95, .55, .1, '09_01_wall03', y=.95, bloq=False, sombra=False)
        c.caixa(1.36 + i * 1.25, .26, .83, .43, .06, '09_01_toast01', y=1.02, cor=((1, .6, .3), (.7, 1, .4), (1, .9, .5))[i % 3], bloq=False, sombra=False)
    c.quadro('z', 'cortina', 5., 2.35, 7.6, .55, .5, (1, .8, .3), uv=(0, 0, 8, .6)); c.caixa(9.8, .1, 1.5, .9, 2., 'metal', 'armario', uv=(0, 0, 2, 1))
    c.janela('x', 3.4, 1.1, 2.2, 1.7); c.janela('x', 7.6, 1.1, 2.2, 1.7); c.janela('z', 14., 1.1, 2.2, 1.7); c.quadro('x', '08_01_monitor01', 11., 1.6, 1.8, .9, .1, lum=True, moldura='09_01_wood01')
    vaso(c, 12., .7, 1.2); vaso(c, .8, 12.2, 1.3); vaso(c, 16.2, .9, 1.3)
    for z in (1.6, 5.5, 9.4):
        estandarte(c, 'x', z, 1.3, .8, 1.9, AMAR)
    for j in range(3):
        for i in range(3):
            x, z = 3.6 + i * 4.3, 3.4 + j * 3.1
            c.cil(x + 1.4, z + .6, .06, .14, None, 'pedra_lisa', y=.68, n=8, r2=.08, bloq=False, sombra=False); arranjo(c, x + 1.4, .78, z + .6, .34)
            for k in range(3):
                c.disco(x + .5 + k * .9, z + .35 + .5 * (k % 2), .684, [(0, .035, 1.1), (.085, .006, .8)], None, 6, ((.85, .55, .25), (.95, .85, .5), (.8, .3, .2))[(k + i) % 3])
    for i in range(4):
        c.vapor(1.8 + i * 1.8, 1.4, .6, .5, forca=60)
    c.caixa(1., 1.6, 8., .3, .05, 'metal', y=.72, bloq=False, sombra=False); c.bloq(1., 1.4, 9., 2.)
    lustre(c, 5., 2.9, 8.) ; lustre(c, 11., 2.9, 6.); relogio(c, 'z', 11.9, 2.4, .6); lixeira(c, 15.2, .6)
    return c


@area('Jardins do Ra', 1, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 12)
    c.chao('01_01_sibaf01', esc=2., passo=1.5); c.moldura(0, '', fundo=1.); c.saida('pedra_irregular')
    casa(c, 1.2, 1.4, 9., 6.2, 5.6, 'par_reboco', 'telhado', 'madeira', (1, .84, .42), cort=(.78, .42, .22))
    casa(c, 1.2, 7.6, 4.4, 4.6, 3., 'par_reboco', 'telhado', 'madeira', (1, .84, .42), 1, (.78, .42, .22))
    # caminhos de pedra com as bordas soltas
    c.trilha([(21, 12.), (15., 12.), (10.6, 12.), (8., 11.), (7.8, 8.6)], 1.9, 'trilha_pedra'); c.trilha([(13.6, 12.), (13.7, 8.), (13.7, 3.2)], 1.6, 'trilha_pedra', y=.016)
    # entrada
    c.caixa(6.7, 7.66, 2.2, .16, 2.5, 'madeira', 'madeira_escura', bloq=False, sombra=False); c.quad('porta_madeira', (7.1, .28, 7.84), (8.5, .28, 7.84), (8.5, 2.35, 7.84), (7.1, 2.35, 7.84), (0, 0, 1), 'fit')
    c.degraus(6.8, 7.8, 2., .9, .28, 2, 'z', 'pedra_lisa'); c.quad('brasao', (7.4, 2.6, 7.84), (8.2, 2.6, 7.84), (8.2, 3.35, 7.84), (7.4, 3.35, 7.84), (0, 0, 1), 'fit', tipo='c')
    for x in (6.4, 9.3):
        vaso(c, x, 8.5, 1.15, cor=(.95, .72, .5), planta='amarela')
    # fonte de tres andares
    c.cil(16.8, 7., 1.75, .36, None, 'pedra_lisa', n=24); c.disco(16.8, 7., .36, [(1.42, 0, .8), (1.42, .03, 1.05), (1.78, .03, 1.08), (1.8, 0, .8)], 'pedra_lisa', 24)
    c.cil(16.8, 7., 1.44, .01, 'agua', None, y=.27, n=24, cor=(.55, .9, 1), bloq=False, sombra=False)
    for y0, r, h in ((.27, .3, .55), (.95, .18, .5)):
        c.cil(16.8, 7., r, h, None, 'pedra_lisa', y=y0, n=12, r2=r * .7, bloq=False, sombra=False); c.cil(16.8, 7., r * .7, .16, None, 'pedra_lisa', y=y0 + h - .04, n=16, r2=r * 2.5, bloq=False, sombra=False); c.cil(16.8, 7., r * 2.35, .01, 'agua', None, y=y0 + h + .1, n=16, cor=(.6, .95, 1), bloq=False, sombra=False)
    for i in range(10):
        a = 2 * math.pi * i / 10; c.placa('fumaca', 16.8 + .62 * math.cos(a), .3, 7. + .62 * math.sin(a), .24, .7, (.4, .5, .55), 'h')
    c.brilho(16.8, 1.7, 7., .5, (190, 225, 255), 90)
    # canteiros de tijolo cheios de flores
    for x, z, k in ((14.6, 14.1, 'amarela'), (17.6, 14.1, 'vermelha'), (15.2, 3.2, 'azul'), (18.4, 3.2, 'rosa')):
        c.bloco(x, z, 2.2, 1., .3, 'tijolo', 'tijolo', bloq=True, sombra=True); c.quad('solo', (x + .1, .306, z + .9), (x + 2.1, .306, z + .9), (x + 2.1, .306, z + .1), (x + .1, .306, z + .1), (0, 1, 0))
        for j in range(2):
            for i in range(4):
                c.florada(x + .3 + i * .54, z + .3 + j * .4, .3, .62, k if (i + j) % 3 else 'amarela', sombra=False)
    c.banco(14.8, 10.1, 1.8, .5); c.banco(18.2, 10.1, 1.8, .5)
    for x, z, e, t in ((12., 1.4, 1.2, 'folha'), (15.6, 1.3, 1.25, 'pinho'), (17.6, 1.1, 1.05, 'pinho'), (19.8, 1.5, 1.25, 'folha'), (20., 5.6, 1.1, 'pinho'), (1.4, 16.4, 1.2, 'folha'), (4.6, 16.9, 1.1, 'pinho'), (6.4, 16.2, 1.2, 'pinho'), (10.4, 15.6, 1.25, 'folha'), (20., 16.6, 1.2, 'folha')):
        c.arvore(x, z, 0, e, t)
    for x, z, e in ((1.8, 12.9, .85), (3., 12.9, .85), (4.4, 12.9, .85), (10.9, 7.9, .85), (10.9, 5.6, .85), (10.9, 3.4, .85)):      # sebe encostada na casa
        c.moita(x, z, 0, e, bloq=True)
    for x, z, e in ((13., 16.9, 1.1), (16.4, 16.8, 1.), (8.4, 14.6, .95)):
        c.moita(x, z, 0, e)
    for x, z in ((2.4, 13.6), (3.8, 13.6), (5.9, 11.4), (11.5, 9.6), (12.4, 6.2), (7.4, 13.2), (12.2, 14.)):
        c.florada(x, z, 0, .6)
    for x, z in ((9.8, 10.6), (12.2, 13.5), (12.4, 4.), (19.6, 10.7)):
        poste(c, x, z)
    c.semear(.6, 13., 20., 17.4, 46); c.semear(14.4, 1., 20.4, 10., 26); c.semear(1., 13., 20., 17., 14, tipo='flores')
    return c


# ================================================================ OBELISCO MASCULINO (2)
def obelisco(ac, w, d, pz=None, h=4., piso='piso_marmore', cp=(1, 1, 1), **k):
    """salas do Obelisco masculino: marmore, papel azul-claro, lambri branco e frisos de ouro"""
    c = Cena(ac, w, d, pz, **k)
    c.sala(piso, 'par_papel', h, corp=cp, corw=(.78, .87, 1.04), teto='marmore_branco')
    c.lambri(1., 'lambri_branco', (.96, .97, 1), capa='ouro')
    for l in 'xz':
        c.faixa(l, 'ouro', h - .32, .06, prof=.12)
    return c


@area('Saguão do Obelisco masculino', 2)
def _(ac):
    c = obelisco(ac, 19, 16, h=5.4)
    c.caixa(0, 4.6, 3.6, 6.8, 1.6, 'piso_marmore', 'marmore_branco', topo_y=True, sombra=False); c.degraus(3.6, 6., 3.2, 4., 1.6, 7, 'x', 'marmore_branco', sobe=-1)
    c.quad(None, (6.8, .02, 9.2), (19, .02, 9.2), (19, .02, 6.8), (6.8, .02, 6.8), (0, 1, 0), cor=(.12, .25, .68)); c.quad(None, (0, 1.62, 9.2), (3.6, 1.62, 9.2), (3.6, 1.62, 6.8), (0, 1.62, 6.8), (0, 1, 0), cor=(.12, .25, .68))
    c.quad('porta_nobre', (.06, 1.6, 9.), (.06, 1.6, 7.), (.06, 4.2, 7.), (.06, 4.2, 9.), (1, 0, 0), 'fit')
    for z in (4.8, 11.2):
        c.grade(3.6, min(z, 6.) if z < 8 else 10., 3.6, max(z, 6.) if z > 8 else 6., .8, 'ouro', cor=BR, y=1.6, bloq=False)
    c.bloq(0, 4.3, 3.8, 4.9); c.bloq(0, 11.1, 3.8, 11.7); c.bloq(3.4, 4.6, 3.9, 6.); c.bloq(3.4, 10., 3.9, 11.4)
    for z in (2.2, 13.8):
        c.coluna(1.6, z, .42, 5.4, 'marmore_branco', (1.1, 1.1, 1.15)); cortina(c, 'x', z + .7 if z > 5 else z - 1.6, z + 1.7 if z > 5 else z - .7, 1.1, 3.8, (.2, .35, .9))
    for x in (4.6, 9., 13.4, 17.8):
        c.coluna(x, 1.4, .42, 5.4, 'marmore_branco', (1.1, 1.1, 1.15))
    for x in (6.8, 11.2, 15.6):
        c.janela('z', x, 1.4, 1.8, 2.8, marco='09_01_wood01')
    c.tapete('11_01_carpet02', 9.4, 5., 15.4, 11., y=.03); lustre(c, 12.4, 4.4, 8)
    for x in (9., 13.6):
        c.sofa(x, 13., 2.6, 1, '02_06_book06'); 
    c.peca('mesa_centro', 12.6, 13.6, 0, 0, .7); estatua(c, 5.2, 13.6, 2., (1.1, 1.1, 1.2)); vaso(c, 18.2, 14.8, 1.6); vaso(c, 18.2, 3.2, 1.6); vaso(c, 7.4, 14.6, 1.5)
    for x in (5.7, 10.1, 14.5):
        estandarte(c, 'z', x, 2.1, .8, 2.4, AZUL)
    for z in (6.6, 9.4):
        c.faixa('x', 'ouro', 1.6, 2.7, z - .07, z + .07, prof=.12)
    estandarte(c, 'x', 8., 4.35, 1.1, .8, AZUL); estatua(c, 5.2, 2.9, 2., (1.1, 1.1, 1.2))
    for x in (6.8, 11.2, 15.6):
        cortina(c, 'z', x - 1.5, x - 1.02, 1.1, 3.3, (.2, .35, .9)); cortina(c, 'z', x + 1.02, x + 1.5, 1.1, 3.3, (.2, .35, .9))
    for z in (4.9, 11.):
        c.cil(3.3, z, .1, .5, None, 'ouro', y=2.4, r2=.16, n=8, bloq=False, sombra=False); c.brilho(3.3, 3.1, z, .5, (255, 215, 140), 180)
    for x, z in ((8.4, 4.), (16.4, 4.), (16.4, 12.)):
        c.cil(x, z, .28, .9, 'ouro', 'marmore_branco', n=14); c.cil(x, z, .14, .3, None, 'marmore_branco', y=.9, r2=.2, n=10, bloq=False, sombra=False, cor=(.4, .55, 1)); arranjo(c, x, 1.15, z, .8)
    return c


@area('Corredores do Obelisco masculino', 2)
def _(ac):
    c = obelisco(ac, 20, 6.4, 3.4)
    corredor(c, 20, (2.4, 7.4, 12.4, 17.4), (.14, .27, .66), (.62, .76, 1.15), 'ouro', (2.4, 4.4), 'porta_branca')
    for x in (4.9, 9.9, 14.9):
        c.quadro('z', ('08_01_monitor02', '09_01_box04', '08_01_monitor02')[int(x // 5)], x, 1.5, 1.3, 1., .1, moldura='09_01_wood01'); 
    for x in (.7, 4., 5.8, 9., 10.8, 14., 15.8, 19.3):
        c.brilho(x, 2.6, .4, .45, (255, 225, 170), 200); c.cil(x, .2, .06, .3, None, 'ouro', y=2.1, r2=.12, n=6, cor=BR, corl=BR, bloq=False, sombra=False)
    c.janela('x', 3.4, 1.2, 1.9, 2.1, marco='09_01_wood01'); cortina(c, 'x', 1.7, 2.3, 1.1, 2.6, (.2, .35, .9)); cortina(c, 'x', 4.5, 5.1, 1.1, 2.6, (.2, .35, .9))
    for x in (3., 9.4, 14.8):
        estatua(c, x, 5.7, 1.5, (1.1, 1.1, 1.2))
    for x in (5.4, 11.8, 17.2):
        vaso(c, x, 5.7, 1.3)
    c.banco(6.6, 5.4, 2., .6, '02_06_book06'); c.banco(12.4, 5.4, 2., .6, '02_06_book06')
    for x in (.9, 18.9):
        estandarte(c, 'z', x, 1.1, .6, 1.8, AZUL)
    c.quadro('x', 'brasao', 5.6, 1.5, .7, .7, .06, tipo='c')
    for x in (1.6, 18.4):
        c.cil(x, 5.6, .24, .85, 'ouro', 'marmore_branco', n=12); arranjo(c, x, .85, 5.6, .7)
    return c


def suite(ac, w, d, col, tap='tapete_ouro', **k):
    """quarto de luxo do Obelisco: cama de casal com cabeceira estofada, criados-mudos e tapete"""
    c = obelisco(ac, w, d, h=3.8, piso='carpete', cp=(.42, .52, .84), **k)
    c.cama(.1, 1.2, 3.4, 2.8, 'x', col, 'madeira_escura')
    c.caixa(.2, 1.45, .06, 2.3, .62, 'estofado', y=.42, cor=np.minimum(np.array(col) * .8, 1), bloq=False, sombra=False)
    c.caixa(.1, 1.1, .16, 3., .1, 'ouro', y=1.08, bloq=False, sombra=False)
    for z in (.35, 4.25):
        criado(c, .12, z, .62, .62, .56)
    c.tapete(tap, 4.1, 2.4, 8.9, 7.2)
    return c


@area('Quartos do Obelisco masculino', 2)
def _(ac):
    c = suite(ac, 14, 11, (.6, .75, 1.15))
    c.janela('x', 7.2, 1.2, 2.2, 2., marco='09_01_wood01'); cortina(c, 'x', 5.3, 6., 1.1, 2.4, (.2, .35, .9)); cortina(c, 'x', 8.4, 9.1, 1.1, 2.4, (.2, .35, .9))
    c.sofa(4.6, .3, 2.8, 1, '02_06_book06'); c.peca('mesa_centro', 6.2, 2.8, 0, 0, .8); c.estante(8., .03, 'z', 2., 2.5, .5, mad='11_01_desk01', cor=(1.6, 1.3, 1.3)); c.estante(10.1, .03, 'z', 2., 2.5, .5, mad='11_01_desk01', cor=(1.6, 1.3, 1.3))
    c.caixa(9.6, 3.6, 1.8, 1., .7, '11_01_desk01', cor=(1.5, 1.2, 1.2)); micro(c, 10.2, 3.7, .7, 1); c.peca('cadeira_diretor', 10.4, 5., 0, 1, 1.1)
    c.caixa(3.2, 9.6, 3., .8, .7, '11_01_desk01', cor=(1.5, 1.2, 1.2)); c.peca('tv_grande', 4.6, 10., .7, 0, 1.2, bloq=False, sombra=False)
    c.quadro('z', '02_07_seihuku_blue', 13.1, 1.1, 1.4, 1.7, .1, tipo='c'); vaso(c, .8, 10.2, 1.5); vaso(c, 13.2, 10.2, 1.5); lustre(c, 7, 3.2, 5.5)
    estandarte(c, 'z', 3.4, 1.3, .8, 2., AZUL); c.quadro('z', '02_08_gx_poster', 1.7, 1.6, 1., 1.3, .08, uv=(0, 0, .75, 1), moldura='ouro')
    c.mesa(9.4, 7.8, 2., 1.2, .62, 'marmore_branco'); baralho(c, 9.7, 8.2, .63, 6); c.cadeira(8.9, 8.2, 0, 'madeira_escura', almofada=(.25, .4, .9)); c.cadeira(11.5, 8.2, 2, 'madeira_escura', almofada=(.25, .4, .9))
    c.coluna(13.4, .6, .26, 3.8, 'marmore_branco'); lampada(c, 'x', 9.7, 2.2); livrinhos(c, 11., 3.9, .7, 3); c.cil(.6, 5.8, .2, .8, 'ouro', 'marmore_branco', n=12); arranjo(c, .6, .8, 5.8, .6)
    return c


@area('Quarto do Zane Truesdale', 2)
def _(ac):
    c = suite(ac, 13, 10.5, (.85, .9, 1.), '11_01_carpet02')
    c.janela('x', 7.2, 1., 2.6, 2.3, marco='09_01_wall02'); c.quadro('z', '02_07_seihuku_white', 5., 1.1, 1.5, 1.8, .1, tipo='c', moldura=None)
    c.quadro('z', '08_01_monitor02', 8., 1.4, 2.6, 1.3, .1, lum=True, moldura='09_01_wall02')
    # vitrine com as cartas dele
    c.caixa(6.8, .15, 2.4, .7, .8, '02_06_book06', '11_01_desk01', corl=(1.5, 1.2, 1.2))
    for i in range(5):
        c.caixa(7. + i * .42, .3, .28, .4, .03, ('09_01_box06', '09_01_package01')[i % 2], y=.8, bloq=False, sombra=False, lum=True)
    c.caixa(10., 2.6, 1., 2.4, .7, '11_01_desk01', cor=(1.5, 1.2, 1.2)); micro(c, 10.1, 3.4, .7); c.peca('cadeira_diretor', 11.6, 3.8, 0, 2, 1.1); c.estante(10., .03, 'z', 2.2, 2.6, .5, mad='02_06_wood_01', cor=(1.4, 1.4, 1.4))
    c.sofa(3.6, 8.6, 2.6, 1, '11_01_chair01'); c.mesa(7., 8.8, 1.2, .8, .42, '02_06_wood_01'); c.mesa(5.6, 4.4, 1.8, 1.2, .5, '02_06_wood_01'); vaso(c, .8, 9.7, 1.4); vaso(c, 12.3, 9.7, 1.4)
    estandarte(c, 'z', 2.6, 1.3, .8, 2., AZUL); c.coluna(12.4, .6, .26, 3.8, 'marmore_branco')
    cortina(c, 'x', 5.1, 5.8, 1.1, 2.4, (.8, .86, 1.)); cortina(c, 'x', 8.6, 9.3, 1.1, 2.4, (.8, .86, 1.))
    baralho(c, 6., 4.8, .51, 5); c.cil(10., 7.8, .3, .9, 'ouro', 'marmore_branco', n=14)      # trofeu do Cyber Dragon
    for r, y, h, q in ((.16, .92, .06, .16), (.05, .98, .2, .05), (.08, 1.18, .25, .24)):
        c.cil(10., 7.8, r, h, None, 'metal', y=y, r2=q, n=10, bloq=False, sombra=False)
    lustre(c, 6.6, 3., 5.); livrinhos(c, 7.2, 9., .42, 3); lampada(c, 'z', 6.2, 2.2); lampada(c, 'z', 9.6, 2.2)
    c.quad(None, (6.8, 1.12, .85), (9.2, 1.12, .85), (9.2, 1.12, .15), (6.8, 1.12, .15), (0, 1, 0), tipo='a', corm=(110, 150, 190, 60)); c.quad(None, (6.8, .8, .85), (9.2, .8, .85), (9.2, 1.12, .85), (6.8, 1.12, .85), (0, 0, 1), tipo='a', corm=(110, 150, 190, 60))
    return c


@area('Antigo quarto do Chazz', 2)
def _(ac):
    c = suite(ac, 13.5, 11, (.35, .35, .45), '02_04_carpet01')
    c.janela('x', 7.4, 1.2, 2., 2., marco='09_01_wood01'); cortina(c, 'x', 5.6, 6.3, 1.1, 2.4, (.15, .15, .2)); cortina(c, 'x', 8.5, 9.2, 1.1, 2.4, (.15, .15, .2))
    c.quadro('z', '02_07_seihuku_blue', 5., 1.2, 1.5, 1.8, .11, tipo='c', moldura='09_01_wood01'); c.quadro('z', None, 5., 1.2, 1.5, 1.8, .1, (.3, .28, .35))
    # caixas da mudanca
    for x, z, y, l in ((10.6, 1.2, 0, .9), (11.6, 1.1, 0, .8), (11., 1.2, .9, .7), (12.4, 2.2, 0, .8), (4.2, 8.6, 0, .8), (5.2, 8.9, 0, .7), (4.4, 8.7, .8, .6)):
        c.caixa(x, z, l, l * .8, l * .8, '02_03_box01', '02_03_box01', y=y, bloq=y == 0, sombra=y == 0); c.caixa(x + l * .42, z - .01, l * .14, l * .8 + .02, l * .8 + .01, '02_03_box02', y=y, bloq=False, sombra=False)
    c.caixa(7., .15, 2.8, .9, .72, '11_01_desk01', cor=(1.5, 1.2, 1.2)); c.peca('livros', 8.4, 9.4, 0, 0, .8); livrinhos(c, 10.8, 1.5, 1.64, 3); c.sofa(9.4, 4.8, 2.4, 0, '02_06_book04'); c.peca('mesa_centro', 7.4, 5.6, 0, 0, .8); lustre(c, 6.6, 3.2, 5)
    vaso(c, .8, 10.2, 1.4)
    c.quadro('z', None, 9.6, 1.5, 1.1, 1.4, .05, (.66, .75, .92)); c.quadro('z', None, 11.4, 1.6, .8, 1.1, .05, (.66, .75, .92))      # marcas dos quadros retirados
    c.coluna(12.9, .6, .26, 3.8, 'marmore_branco'); bau(c, 5.4, .2, 1.1, .65)
    abajur(c, 7.4, .6, .72); c.quad('papeis', (9., .73, .8), (9.4, .73, .8), (9.4, .73, .4), (9., .73, .4), (0, 1, 0), 'fit'); lampada(c, 'x', 9.8, 2.2)
    c.quad('cartas', (6.4, .03, 8.6), (7.4, .03, 8.6), (7.4, .03, 8.2), (6.4, .03, 8.2), (0, 1, 0), 'fit')
    return c


@area('Restaurante do Obelisco', 2)
def _(ac):
    c = obelisco(ac, 18, 14.5, h=4.8, piso='piso_marmore')
    c.chao('carpete', 2.4, 2.6, 18, 12.6, .02, 2., (.62, .2, .24), passo=2)
    for a, b, l, p in ((2.4, 2.6, 15.6, .1), (2.4, 12.5, 15.6, .1), (2.4, 2.6, .1, 10.)):
        c.quad('ouro', (a, .026, b + p), (a + l, .026, b + p), (a + l, .026, b), (a, .026, b), (0, 1, 0))
    for x, z, g in ((4.9, 4.7, (0, 1, 2, 3)), (9., 4.7, (0, 2)), (13.1, 4.7, (0, 1, 2, 3)), (6.9, 8.3, (0, 1, 2, 3)), (11., 8.3, (0, 1, 2, 3)), (4.9, 11.2, (0, 2, 3)), (9., 11.2, (0, 2, 3))):
        mesa_posta(c, x, z, .86, (.2, .32, .7), 4, g)
        for t in g:
            a, b, d = ((1.02, -.21, 2), (-.21, 1.02, 3), (-1.44, -.21, 0), (-.21, -1.44, 1))[t]
            c.cadeira(x + a, z + b, d, 'estofado', (.34, .46, .95))
    for x in (3., 7.4, 11.8, 16.2):
        c.janela('z', x, 1.3, 2., 2.6, marco='ouro'); cortina(c, 'z', x - 1.6, x - 1.02, .5, 3.6, (.75, .15, .2)); cortina(c, 'z', x + 1.02, x + 1.6, .5, 3.6, (.75, .15, .2)); c.faixa('z', 'ouro', 4.08, .07, x - 1.7, x + 1.7, prof=.22)
    # bufe: balcao com toalha, rechauds e pilhas de pratos
    c.caixa(.25, 2.4, 1., 5.2, .86, 'madeira_escura', 'lambri', corl=(.62, .5, .46)); c.filete(.25, 2.4, 1., 5.2, .863, 'ouro'); c.quad('tecido', (.4, .87, 7.5), (1.1, .87, 7.5), (1.1, .87, 2.5), (.4, .87, 2.5), (0, 1, 0), None, (1, .98, .95))
    for i in range(4):
        z = 3. + i * 1.05
        c.bloco(.5, z - .34, .5, .68, .1, 'metal', y=.87); c.cil(.75, z, .3, .02, None, None, y=.97, n=12, cor=((.8, .5, .22), (.5, .68, .3), (.9, .72, .35), (.8, .3, .2))[i], bloq=False, sombra=False)
        c.cil(.75, z, .3, .17, None, 'metal', y=.99, n=14, r2=.12, bloq=False, sombra=False, corl=(1.1, 1.12, 1.18)) if i % 2 else c.vapor(.8, 1.2, z, .3, forca=50)
    for i in range(6):
        c.disco(.75, 7.2, .875 + i * .022, [(0, 0, .95), (.17, .01, 1.03), (.19, .015, .8)], None, 12)
    c.estante(.05, 8.4, 'x', 2.4, 2.6, .4, mad='11_01_desk01', cor=(1.6, 1.3, 1.3)); c.porta('x', 12.4, 'porta_nobre', w=1.8, h=2.5, marco='ouro')
    lustre(c, 8, 4., 7.6); lustre(c, 13.4, 4., 7.6); vaso(c, .9, .9, 1.5); vaso(c, 17.2, 1.2, 1.5); vaso(c, .9, 13.8, 1.4); vaso(c, 17.2, 13.6, 1.4); vaso(c, 2.9, 8.2, 1.2)
    for x in (5.2, 9.6, 14.):
        lampada(c, 'z', x, 2.4)
    for z in (1.5, 8., 11.1):
        estandarte(c, 'x', z, 2., .55, 2., AZUL)
    c.cil(14.6, 8., .42, .8, 'ouro', 'marmore_branco', n=16); c.cil(14.6, 8., .2, .3, None, 'marmore_branco', y=.8, r2=.3, n=10, bloq=False, sombra=False); arranjo(c, 14.6, 1.05, 8., 1.5)
    # estante do maitre na entrada
    c.caixa(15.6, 10.2, .7, .55, .95, 'madeira_escura', 'lambri', corl=(.62, .5, .46)); c.caixa(15.7, 10.3, .5, .36, .03, 'livro_aberto', 'paginas', y=.96, uvt='fit', bloq=False, sombra=False)
    return c


# ================================================================ OBELISCO FEMININO (3)
def feminino(ac, w, d, pz=None, h=4., piso='piso_marmore', cp=(1, .97, .97), **k):
    """salas do Obelisco feminino: a mesma nobreza em rosa e creme"""
    c = Cena(ac, w, d, pz, **k)
    c.sala(piso, 'par_papel', h, corp=cp, corw=(1.06, .84, .88), teto='marmore_branco')
    c.lambri(1., 'lambri_branco', (1, .96, .96), capa='ouro')
    for l in 'xz':
        c.faixa(l, 'ouro', h - .32, .06, prof=.12)
    return c


@area('Hall do Obelisco feminino', 3)
def _(ac):
    c = feminino(ac, 17, 14, h=5.2)
    # duas escadas que sobem para o mezanino
    c.caixa(0, 0, 3.4, 14, 1.8, 'piso_marmore', 'marmore_branco', topo_y=True, sombra=False)
    for z in (1., 10.):
        c.degraus(3.4, z, 3.6, 2.8, 1.8, 8, 'x', 'marmore_branco', sobe=-1)
        c.quad(None, (0, 1.82, z + 2.), (3.4, 1.82, z + 2.), (3.4, 1.82, z + .8), (0, 1.82, z + .8), (0, 1, 0), cor=(.8, .35, .5))
    c.grade(3.35, 3.9, 3.35, 9.9, .8, 'ouro', cor=BR, y=1.8, bloq=False); c.bloq(3.1, 3.8, 3.7, 10.)
    c.caixa(3.42, 5., .1, 4., 1.8, None, 'porta_branca', bloq=False, sombra=False, uv=(0, 0, 3, 1), corl=(1, .95, .96))
    c.tapete('02_08_carpet', 7.6, 3.8, 14., 10.2); c.quad(None, (14, .02, 8.), (17, .02, 8.), (17, .02, 6.), (14, .02, 6.), (0, 1, 0), cor=(.8, .35, .5))
    c.cil(10.8, 7., 1.3, .45, 'marmore_branco', 'marmore_branco', n=16, cor=(1.2, 1.15, 1.15)); c.cil(10.8, 7., 1.08, .02, 'wave_001', None, y=.45, n=16, cor=(.45, .8, .9), bloq=False, sombra=False); c.cil(10.8, 7., .2, .9, None, 'marmore_branco', y=.45, r2=.12, bloq=False, sombra=False); c.cil(10.8, 7., .1, .16, 'marmore_branco', 'marmore_branco', y=1.3, r2=.5, bloq=False, sombra=False); c.brilho(10.8, 1.8, 7., .7, (190, 225, 255), 140)
    for x in (5., 9., 13.):
        c.janela('z', x + 1., 1.5, 1.8, 2.6, marco='09_01_wood01'); cortina(c, 'z', x - .5, x, 1.1, 3.2, (1., .55, .7)); cortina(c, 'z', x + 2., x + 2.5, 1.1, 3.2, (1., .55, .7))
    for z in (3., 7., 11.):
        c.quadro('x', ('02_08_gx_poster', '08_01_monitor02', '09_01_box04')[int(z // 4)], z, 2.7, 1.8, 1.3, .1, moldura='09_01_wood01')
    lustre(c, 10.8, 4.4, 7); c.sofa(8.6, 12.2, 2.4, 1, '02_06_book07', (1.2, .9, 1)); vaso(c, 12., 12.8, 1.5); vaso(c, 16.2, 13.2, 1.5); vaso(c, 16.2, 1., 1.5); vaso(c, 7.8, 12.8, 1.4)
    for x in (4.4, 7.95, 11.95, 16.):
        c.faixa('z', 'marmore_branco', 0, 5.2, x - .16, x + .16, prof=.16); c.faixa('z', 'ouro', 4.4, .1, x - .2, x + .2, prof=.2)
    for z in (5., 9.):
        lampada(c, 'x', z, 3.7)
    c.quad('brasao', (3.55, 1.9, 7.5), (3.55, 1.9, 6.5), (3.55, 2.6, 6.5), (3.55, 2.6, 7.5), (1, 0, 0), 'fit', tipo='c')
    c.placa('jorro', 10.8, .5, 7., .9, 1.2, (.9, .95, 1), 'h'); c.quad('caustica', (9.9, .49, 7.9), (11.7, .49, 7.9), (11.7, .49, 6.1), (9.9, .49, 6.1), (0, 1, 0), (0, 0, 1, 1), tipo='a', corm=(90, 110, 110, 255))
    for x, z in ((8.2, 1.2), (15., 1.2)):
        c.cil(x, z, .26, .9, 'ouro', 'marmore_branco', n=14); arranjo(c, x, .9, z, .9)
    return c


@area('Corredores do Obelisco feminino', 3)
def _(ac):
    c = feminino(ac, 20, 6.4, 3.4)
    corredor(c, 20, (2.4, 7.4, 12.4, 17.4), (.8, .35, .5), (1, .94, .95), 'ouro', (2.4, 4.4), 'porta_branca')
    for x in (4.9, 9.9, 14.9):
        c.janela('z', x, 1.3, 1.4, 1.8, marco='09_01_wood01')
        for q in (x - 1.15, x + .75):
            cortina(c, 'z', q, q + .4, 1.1, 2.3, (1., .55, .7))
    c.janela('x', 3.4, 1.2, 1.9, 2., marco='09_01_wood01')
    for x in (1., 6.2, 11.4, 16.8):
        vaso(c, x, 5.7, 1.4)
    for x in (2.6, 8., 13.4):
        c.banco(x, 5.4, 2.2, .6, '02_06_book07', cor=(1.2, .9, 1.))
    for x in (.9, 3.8, 6., 8.8, 11., 13.8, 16., 18.9):
        c.brilho(x, 2.7, .3, .4, (255, 215, 200), 190)
    for x in (1., 19.):
        c.cil(x, .5, .22, .85, 'ouro', 'marmore_branco', n=12); arranjo(c, x, .85, .5, .75)
    for x in (5.4, 10.6, 15.8):
        c.cil(x, 5.6, .24, .85, 'ouro', 'marmore_branco', n=12); arranjo(c, x, .85, 5.6, .75)
    c.quadro('x', 'brasao', 5.4, 1.5, .7, .7, .06, tipo='c')
    return c


def suite_f(ac, w, d, col, **k):
    c = feminino(ac, w, d, h=3.8, piso='11_01_carpet01', cp=(1.15, .92, 1.0), **k)
    return c


def dossel(c, x, z, w, d, col, veu=(255, 190, 215, 70)):
    """cama com dossel: colunas torneadas, sanefa e veus presos"""
    col = np.minimum(np.array(col, float), 1)
    c.cama(x, z, w, d, 'x', col, 'madeira')
    t = 2.25
    for a, b in ((x, z), (x + w - .1, z), (x, z + d - .1), (x + w - .1, z + d - .1)):
        c.cil(a + .05, b + .05, .05, t, None, 'madeira', n=8, bloq=False, sombra=False)
        c.cil(a + .05, b + .05, .06, .12, None, 'ouro', y=t, r2=.0, n=6, bloq=False, sombra=False)
    pano = np.minimum(col * .5 + .52, 1)
    for a, b, l, m in ((x, z, w, .08), (x, z, .08, d), (x + w - .08, z, .08, d), (x, z + d - .08, w, .08)):
        c.caixa(a, b, l, m, .22, 'tecido', y=t - .24, cor=pano, bloq=False, sombra=False)
        c.caixa(a - .012, b - .012, l + .024, m + .024, .045, 'ouro', y=t - .26, bloq=False, sombra=False)
    for a, b in ((x + .02, z + .04), (x + .02, z + d - .3)):      # panos presos na cabeceira
        c.quad('cortina', (a, .3, b + .26), (a, .3, b), (a, t - .2, b), (a, t - .2, b + .26), (1, 0, 0), (0, 0, .5, 1), pano)
    c.quad('cortina', (x + w - .34, .3, z + .06), (x + w - .1, .3, z + .06), (x + w - .1, t - .2, z + .06), (x + w - .34, t - .2, z + .06), (0, 0, 1), (0, 0, .5, 1), pano)


@area('Quartos do Obelisco feminino', 3)
def _(ac):
    c = suite_f(ac, 14, 11, 0)
    dossel(c, .2, .4, 3., 2., (1.1, .85, .95)); dossel(c, .2, 6.6, 3., 2., (1.1, .85, .95))
    c.tapete('02_08_carpet', 4.2, 3., 9.4, 7.8); c.janela('x', 4.6, 1.2, 1.9, 1.9, marco='09_01_wood01'); cortina(c, 'x', 3., 3.5, 1.1, 2.4, (1., .55, .7)); cortina(c, 'x', 5.7, 6.2, 1.1, 2.4, (1., .55, .7))
    c.sofa(4.4, .3, 2.6, 1, '02_06_book07', (1.2, .9, 1.)); c.caixa(7.8, .15, 1.6, .7, .75, '09_01_wood01', cor=(1.1, 1, .9)); c.quadro('z', '03_01_freezer', 8.6, 1.1, 1.1, 1.4, .1, (.75, .9, 1.05), moldura='09_01_wood01'); vidros(c, 7.9, .2, .75, 6, 1.4); c.cil(8.6, 1.4, .26, .42, '02_06_book07', '09_01_wood01', n=10)
    c.caixa(10., .1, 3., .7, 2.4, '09_01_wood01', '09_01_wood01', cor=(1.1, .95, .8)); c.mesa(5.8, 4.6, 1.8, 1.2, .5); c.cil(6.7, 5.2, .1, .2, '05_01_wall02', '05_01_wall02', y=.5, n=8, bloq=False, sombra=False)
    for x, z in ((5.1, 5.), (7.9, 5.), (6.4, 3.9), (6.4, 6.1)):
        c.cil(x, z, .3, .14, '02_08__zabuton', '02_08__zabuton', n=10)
    c.caixa(10., 4.2, 1.8, .8, .7, '09_01_wood01'); micro(c, 10.5, 4.3, .7, 1); c.cadeira(10.7, 5.2, 3, '02_06_book07', (1.2, .9, 1)); vaso(c, .7, 10.2, 1.4); vaso(c, 13.2, 10.3, 1.4); lustre(c, 7, 3.3, 5.4)
    lampada(c, 'z', 9.6, 2.2); lampada(c, 'x', 6.35, 2.3); criado(c, .12, 2.7, .62, .6, .55); criado(c, .12, 8.9, .62, .6, .55)
    c.cil(6.7, 5.2, .07, .16, None, 'marmore_branco', y=.5, n=8, r2=.1, bloq=False, sombra=False); arranjo(c, 6.7, .62, 5.2, .5)
    baralho(c, 6., 4.8, .51, 3); livrinhos(c, 11.3, 4.4, .7, 3); c.coluna(13.4, .6, .24, 3.8, 'marmore_branco', (1, .95, .95))
    c.quadro('x', 'mural', 9.6, 1.4, 1.3, .9, .07, (1, .92, .92), moldura='ouro'); c.quadro('z', 'poster', 5.7, 1.7, .8, 1.1, .07, moldura='ouro')
    for i, k in enumerate(((.95, .75, .5), (.95, .7, .8))):      # bichinhos de pelucia
        bola(c, 2.6, 1. + i * 6.6, .2, k, .62); bola(c, 2.62, 1. + i * 6.6, .13, k, .98)
    return c


@area('Quarto da Alexis, Jasmine e Mindy', 3)
def _(ac):
    c = suite_f(ac, 16.5, 12, 0)
    for z, k in ((.4, (.75, .85, 1.2)), (3.9, (1.15, .8, .9)), (7.4, (1.15, 1.05, .7))):
        dossel(c, .2, z, 3., 2.1, k, tuple(int(min(1, v) * 255) for v in k) + (60,)); c.caixa(.2, z + 2.3, .7, .7, .6, '09_01_wood01'); c.peca('abajur', .55, z + 2.65, .6, 0, 1.1, bloq=False, sombra=False); c.brilho(.55, 1., z + 2.65, .6, (255, 210, 160), 110)
    c.tapete('02_04_carpet01', 5., 3.4, 11., 8.8); c.peca('kotatsu', 8., 6., 0, 0, 1.3)
    c.quadro('z', '02_07_seihuku_blue', 5.2, 1., 1.4, 1.7, .1, (.9, 1, 1.3), tipo='c'); c.quadro('z', '02_07_seihuku_white', 6.5, 1., 1.4, 1.7, .1, tipo='c'); c.faixa('z', '09_01_wood01', 2.6, .1, 4.5, 7.2)
    c.caixa(8.2, .15, 3., .7, .75, '09_01_wood01', cor=(1.1, 1, .9)); vidros(c, 8.3, .2, .75, 10, 2.8)
    for i in range(3):
        c.quadro('z', '03_01_freezer', 8.7 + i, 1.1, .75, 1.3, .1, (.75, .9, 1.05), moldura='09_01_wood01'); c.cil(8.7 + i, 1.4, .24, .4, '02_06_book07', '09_01_wood01', n=10)
    c.caixa(12., .1, 3.6, .75, 2.4, '09_01_wood01', cor=(1.1, .95, .8)); c.sofa(12.4, 3.2, 2.6, 1, '02_06_book07', (1.2, .9, 1.)); c.peca('mesa_centro', 13.8, 5.4, 0, 0, .8)
    c.estante(5., 11.4, 'z', 2.2, 1.3, .45, mad='09_01_wood01') ; c.janela('x', 11.2 - .2, 1.2, 1.3, 1.8, clarao=False, marco='09_01_wood01'); vaso(c, 15.6, 11.2, 1.5); vaso(c, 4.2, 11.2, 1.4); lustre(c, 8, 3.3, 6)
    lampada(c, 'z', 7.6, 2.2); lampada(c, 'z', 11.6, 2.2)
    estandarte(c, 'z', 4., 1.4, .7, 1.9, (.9, .5, .65)); baralho(c, 13.3, 5.2, .41, 4); livrinhos(c, 14.2, 5.5, .41, 3)
    c.mesa(12.2, 8., 2., 1.2, .62, 'marmore_branco'); baralho(c, 12.4, 8.3, .63, 6)
    for x, d in ((11.7, 0), (14.3, 2)):
        c.cadeira(x, 8.4, d, almofada=(.95, .6, .7))
    for i, k in enumerate(((.7, .85, 1), (.98, .75, .85), (.98, .9, .6))):
        z = 1. + i * 3.5
        bola(c, 2.5, z, .2, k, .62); bola(c, 2.52, z, .13, k, .98)
    c.quadro('z', '02_08_gx_poster', 2.2, 1.6, .9, 1.2, .08, uv=(0, 0, .75, 1), moldura='ouro')
    return c


def muro_pedra(c, l, h=1.4, a=0, b=None, tex='06_01_wall03'):
    c.faixa(l, tex, 0, h, a, b, prof=.4)


@area('Banho ao ar livre do Obelisco', 3, FORA)
def _(ac):
    c = Cena(ac, 17, 14)
    c.chao('06_01_ground01', esc=1.6, passo=3)
    for l in 'xz':
        c.parede(l, 'par_tabua', 2.6, esc=2., cor=(1.25, 1.1, .85)); c.faixa(l, '02_06_wood_01', 2.5, .16, prof=.25); 
    for i in range(8):
        c.faixa('z', '02_06_wood_01', 0, 2.5, .4 + i * 2.3, .56 + i * 2.3, .1); c.faixa('x', '02_06_wood_01', 0, 2.5, .2 + i * 1.9, .36 + i * 1.9, .1) if i < 7 else None
    c.moldura(2.65); c.saida('06_01_ground01')
    # a piscina natural
    cx, cz = 6.6, 6.4
    c.cil(cx, cz, 3.7, .34, 'pedra_lisa', 'pedra_lisa', n=20, cor=(1.02, 1., .96)); c.cil(cx, cz, 3.4, .02, 'agua_p', None, y=.34, n=20, cor=(.45, .85, .95), bloq=False, sombra=False, esc=3.)
    c.quad('06_01_water01', (cx - 2.4, .4, cz + 2.4), (cx + 2.4, .4, cz + 2.4), (cx + 2.4, .4, cz - 2.4), (cx - 2.4, .4, cz - 2.4), (0, 1, 0), None, esc=2., tipo='a', corm=(110, 200, 210, 90))
    for i in range(18):
        a = i * 2 * math.pi / 18
        c.pedra(cx + 3.7 * math.cos(a), cz + 3.7 * math.sin(a), c.R.uniform(.32, .6), c.R.uniform(.45, .8), '06_01_ground01', (1.05, 1.05, 1.05), bloq=False)
    c.bloq(cx - 3.6, cz - 3.6, cx + 3.6, cz + 3.6)
    for i in range(9):
        c.brilho(cx + c.R.uniform(-2.6, 2.6), .8 + c.R.random() * .8, cz + c.R.uniform(-2.6, 2.6), c.R.uniform(.7, 1.3), (200, 212, 220), 55)
    c.pedra(3.1, 2.9, 1.35, 2.3, '19_01_wall', (1.12, 1.05, .98), musgo=.5); c.pedra(4.6, 2.2, .8, 1.3, musgo=.5); c.pedra(2.2, 4.4, .75, 1.1, musgo=.5)
    c.caixa(11.6, .4, 4.2, 2., .3, '03_01wood02', '03_01wood01', topo_y=True); c.caixa(12., .5, 1.8, .6, .9, '03_01wood01', y=.3, bloq=True, sombra=False)
    for i in range(4):
        c.caixa(12.1 + i * .42, .55, .34, .45, .2, '03_01_freezer', y=1.2, bloq=False, sombra=False)
    c.quad('20_01_uminoyeah_yane', (11.4, 2.4, 2.7), (16., 2.4, 2.7), (16., 3., .3), (11.4, 3., .3), (0, 1, .3), (0, 0, 7, 1), (.8, .45, .55))
    for x in (11.6, 15.6):
        c.caixa(x, 2.3, .14, .14, 2.4, '02_06_wood_01', bloq=False, sombra=False)
    for x, z in ((12.6, 4.6), (13.4, 4.8), (12.4, 9.4)):
        c.cil(x, z, .24, .3, '02_06_wood_02', '02_06_wood_02', n=8, r2=.28)
    for x, z in ((1.3, 1.4), (1.3, 11.6), (10.4, 1.3), (15.6, 12.4)):
        c.peca('pinheiro', x, z, 0, 0, 1.5)
    for x, z in ((11.4, 12.2), (2.4, 12.8)):
        c.cil(x, z, .16, .8, None, '16_01_danro1', n=6); c.caixa(x - .24, z - .24, .48, .48, .4, '16_01_danro1', y=.8, bloq=False, sombra=False); c.cil(x, z, .5, .3, None, '16_01_danro1', y=1.2, n=6, r2=.05, bloq=False, sombra=False); c.brilho(x + .25, 1., z + .25, .5, (255, 190, 90), 190)
    # a agua sai da rocha por uma calha de bambu
    tubo(c, [(3.2, 1.75, 3.), (4.1, 1.6, 3.9), (4.5, 1.5, 4.3)], (.13, .13, .12), 'madeira_clara', (.8, .95, .5), 8)
    c.placa('queda', 4.62, .36, 4.42, .42, 1.14, (.9, .97, 1), 'c'); c.vapor(4.8, .6, 4.6, .55, (215, 225, 230), 90)
    # jardim em volta, com o piso de pedra em caminho
    for x, z, a, b in ((2., 1.6, 3.4, 2.6), (1.6, 10.8, 2.6, 3.6), (10., 1.9, 2., 1.8), (13., 12.2, 4.4, 2.), (6.4, 12.6, 3.4, 1.5)):
        c.clareira(x, z, a, b, 'mancha_grama')
    for x, z in ((1.2, 9.2), (2.6, 11.4), (5.4, 12.6), (7.4, 12.8), (12.6, 12.4), (14.4, 12.2), (10.6, 2.6), (1.2, 2.8)):
        c.florada(x, z, 0, .64, c.R.choice(('rosa', 'azul', 'rosa')))
    for x, z in ((1.4, 6.4), (4.2, 12.2), (13.6, 13.2), (9.6, 1.2)):
        c.samambaia(x, z, 0, 1.)
    for x, z in ((2.2, 2.6), (2.4, 9.6), (9.8, 9.8), (10.2, 3.4), (5.4, 2.2)):
        c.moita(x, z, 0, .9)
    c.semear(.7, .7, 16, 1.6, 12); c.semear(.7, 1., 1.8, 13, 12); c.semear(9., 11.6, 15., 13.4, 10)
    for i in range(3):
        c.caixa(13.9 + i * .5, .7, .36, .36, .3, 'madeira_clara', y=.3, bloq=False, sombra=False); c.caixa(13.92 + i * .5, .72, .32, .32, .1, 'lencol', y=.6, cor=((1, .7, .8), (.8, .9, 1), (1, .95, .75))[i], bloq=False, sombra=False)
    c.quad('cortina', (11.75, 1.5, 2.45), (15.6, 1.5, 2.45), (15.6, 2.35, 2.45), (11.75, 2.35, 2.45), (0, 0, 1), (0, 0, 4, .6), (.95, .5, .65))
    for x in (5.6, 8., 10.4):
        lampada(c, 'z', x, 1.8)
    return c


@area('Jardins do Obelisco feminino', 3, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 12)
    c.chao('01_01_sibaf01', esc=2., passo=3); c.moldura(0, '', fundo=1.); c.saida('06_01_ground01')
    G = '06_01_ground01'
    c.chao(G, 3., 11., 21, 13., .02, 1.6, passo=3); c.chao(G, 9.4, 2., 11.4, 11., .02, 1.6, passo=3); c.cil(10.4, 7., 3.2, .03, G, None, n=20, esc=1.6, bloq=False, sombra=False)
    # chafariz de tres andares
    c.cil(10.4, 7., 2., .5, '16_01_danro1', '06_01_wall03', n=20, cor=(1.2, 1.2, 1.2)); c.cil(10.4, 7., 1.75, .02, 'wave_001', None, y=.5, n=20, cor=(.45, .85, .95), bloq=False, sombra=False)
    for r, y, h, q in ((.35, .5, .7, .25), (.4, 1.2, .16, 1.), (.2, 1.36, .6, .14), (.2, 1.96, .12, .6)):
        c.cil(10.4, 7., r, h, '16_01_danro1', '16_01_danro1', y=y, r2=q, n=12, cor=(1.2, 1.2, 1.2), bloq=False, sombra=False)
    c.brilho(10.4, 2.4, 7., .9, (190, 225, 255), 130)
    # canteiros de roseiras
    for i, (x, z) in enumerate(((3., 3.), (3., 7.4), (14., 3.), (14., 7.4), (5., 14.4), (12., 14.4))):
        canteiro(c, x, z, 3.6, 1.5, (('rosa',), ('rosa', 'azul'), ('vermelha',), ('vermelha', 'amarela'), ('azul', 'rosa'), ('amarela', 'vermelha'))[i])
    # caramanchao
    for a, b in ((16.6, 14.6), (19.2, 14.6), (16.6, 16.8), (19.2, 16.8)):
        c.coluna(a, b, .16, 2.4, '16_01_danro1', (1.2, 1.2, 1.2))
    for q in range(6):
        c.caixa(16.2 + q * .62, 14.2, .12, 3., .12, '05_01_wall02', y=2.4, bloq=False, sombra=False)
    c.banco(17.2, 15.4, 1.4, .5, '05_01_wall02')
    for x, z in ((1.3, 1.4), (6.6, 1.2), (12.6, 1.2), (19.4, 1.6), (1.3, 5.6), (1.3, 9.6), (1.4, 15.4), (9.6, 16.4)):
        c.peca('pinheiro', x, z, 0, 0, 1.9)
    c.banco(6.6, 10.2, 1.8, .5, '05_01_wall02'); c.banco(13., 10.2, 1.8, .5, '05_01_wall02')
    c.placa('jorro', 10.4, 1.4, 7., 1.3, .7, (.95, .98, 1), 'h'); c.placa('jorro', 10.4, .5, 7., 1.9, .9, (.8, .9, 1), 'h')
    c.quad('caustica', (9., .53, 8.4), (11.8, .53, 8.4), (11.8, .53, 5.6), (9., .53, 5.6), (0, 1, 0), (0, 0, 2, 2), tipo='a', corm=(80, 100, 100, 255))
    for x, z in ((3.4, 10.4), (17.4, 10.4), (8.6, 13.6), (8.7, 1.4), (12.2, 1.4)):
        poste(c, x, z, 2.2)
    for q in range(3):
        c.quad('hera', (16.5 + q * .9, 2.54, 17.1), (17.6 + q * .9, 2.54, 17.1), (17.6 + q * .9, 2.54, 14.3), (16.5 + q * .9, 2.54, 14.3), (0, 1, 0), (0, 0, 1, 2), tipo='c')
    for x in (4.6, 6.2, 14.6, 16.2):
        c.moita(x, 10.5, 0, .8)
    sub_mata(c, 9); c.semear(.7, .7, 20.4, 2.4, 22); c.semear(.7, 13.4, 16., 17.4, 20)
    return c


def np_min(k):
    return tuple(min(1., v) for v in k)


@area('Atrás do Obelisco feminino', 3, FORA)
def _(ac):
    c = Cena(ac, 21, 14, 9.6)
    c.chao('01_01_sibaf01', esc=2., passo=3); c.moldura(0, '', fundo=1.); c.saida('06_01_ground01')
    casa(c, .6, .5, 14., 4.4, 5.4, 'marmore_branco', 'telhado', 'pedra_lisa', (1, .97, .95), cort=(.22, .42, .85))
    for x in (4., 11.):
        c.cil(x, 5., 1., 6., None, 'marmore_branco', n=18); c.cil(x, 5., 1.1, .2, None, 'ouro', y=5.85, n=18, bloq=False, sombra=False); c.cil(x, 5., .05, .9, None, 'ouro', y=7.5, n=6, bloq=False, sombra=False); c.cil(x, 5., 1.25, 1.6, None, '05_01_yane01', y=6., r2=.05, n=14, bloq=False, sombra=False)
    c.chao('06_01_ground01', 0, 8.4, 21, 10.8, .02, 1.6, passo=3)
    muro = '06_01_wall04'
    c.caixa(0, 12.9, 18., .4, .8, muro, cor=(1.2, 1.2, 1.2))
    c.bosque(1., 11.4, 12., 12.4, 7, esc=(.9, 1.2)); c.bosque(16.4, 1., 20.4, 6.8, 10, esc=(1.3, 1.8))
    c.caixa(7.6, 6., 1.2, .8, .9, 'metal', 'metal'); c.caixa(6.2, 6., 1.2, .8, .9, 'metal', 'metal')
    for x in (3., 9., 15.):
        c.cil(x, 7.8, .06, 2., None, '07_01_wall01', n=6); c.cil(x, 7.8, .2, .36, 'ouro', None, y=2., n=6, cor=BR, corl=(1, .9, .6), bloq=False, sombra=False, lum=True); c.brilho(x, 2.2, 7.8, .6, (255, 225, 150), 120)
    for x in (4., 11.):
        for y in (1.2, 3.8):
            c.quad('janela_gotica', (x + .4, y, 6.05), (x + 1., y, 5.57), (x + 1., y + 1.5, 5.57), (x + .4, y + 1.5, 6.05), (.6, 0, .8), 'fit', lum=True)
    c.quad('porta_branca', (7., .28, 5.05), (8.2, .28, 5.05), (8.2, 2.5, 5.05), (7., 2.5, 5.05), (0, 0, 1), 'fit')
    for x in (1.6, 6.2, 9., 13.4):
        c.quad('hera', (x - .6, 0, 5.1), (x + .6, 0, 5.1), (x + .6, 2.4, 5.1), (x - .6, 2.4, 5.1), (0, 0, 1), (0, 0, 1, 2), tipo='c'); c.moita(x, 5.8, 0, .9)
    c.semear(.6, 6., 16., 8.2, 26); c.semear(.6, 11., 20, 12.7, 26); c.semear(15., 7., 20.4, 8.2, 8, tipo='flores')
    return c


def lago(c, z0, y=-.35, cor=(.14, .45, .62)):
    c.agua(0, z0, c.w, c.d, y, cor)


@area('Margens do lago do Obelisco', 3, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 6.6)
    c.chao('01_01_sibaf01', 0, 0, 21, 10., esc=2., passo=3); c.moldura(0, '', fundo=1.); c.saida('06_01_ground01')
    c.agua(0, 10., 21, 18, -.35, (.14, .45, .62)); c.quad('06_01_wall03', (0, -.4, 10.), (21, -.4, 10.), (21, 0, 10.), (0, 0, 10.), (0, 0, 1), esc=1.5)
    c.chao('06_01_ground01', 0, 5.6, 21, 7.6, .02, 1.6, passo=3)
    for i in range(20):
        c.pedra(.4 + i * 1.08, 10. + c.R.uniform(-.1, .25), c.R.uniform(.25, .5), .45, '06_01_ground01', y=-.15)
    # trapiche com barquinho
    c.chao('deque', 9., 9.6, 11., 15.6, .06, 1.6, passo=3)
    c.quad('deque', (9., -.3, 15.6), (11., -.3, 15.6), (11., .06, 15.6), (9., .06, 15.6), (0, 0, 1), esc=1.); c.quad('deque', (11., -.3, 15.6), (11., -.3, 9.6), (11., .06, 9.6), (11., .06, 15.6), (1, 0, 0), esc=1.)
    for x, z in ((9.05, 11.), (10.85, 11.), (9.05, 13.2), (10.85, 13.2), (9.05, 15.4), (10.85, 15.4)):
        c.cil(x, z, .1, .9, '02_06_wood_01', '02_06_wood_01', y=-.4, n=6, sombra=False, bloq=False)
    barco(c, 12.6, 12.2)
    for x, z in ((13., 16.), (3.4, 13.), (5., 15.4), (17.6, 13.4)):
        c.cil(x, z, .4, .02, None, None, y=-.3, n=10, cor=(.3, .7, .3), bloq=False, sombra=False); c.cil(x + .1, z, .12, .14, None, None, y=-.28, r2=.2, n=6, corl=(1, .7, .85), bloq=False, sombra=False)
    c.bosque(.8, .8, 20., 4.6, 22, esc=(1.2, 1.9)); c.banco(4., 8.4, 2., .5, '05_01_wall02'); c.banco(14.6, 8.4, 2., .5, '05_01_wall02')
    for x in (2.4, 8., 18.):
        c.cil(x, 8.6, .06, 2., None, '07_01_wall01', n=6); c.cil(x, 8.6, .2, .36, 'ouro', None, y=2., n=6, cor=BR, corl=(1, .9, .6), bloq=False, sombra=False, lum=True); c.brilho(x, 2.2, 8.6, .6, (255, 225, 150), 120)
    c.semear(.5, .5, 20.6, 5.4, 34); c.semear(.5, 7.8, 20.6, 9.7, 30); c.semear(.5, 7.9, 20., 9.4, 12, tipo='flores')
    for x in (3., 6.6, 13.4, 17.6):      # juncos e vitorias-regias
        for k in range(4):
            c.tufo(x + k * .3, 10.7 + (k % 2) * .3, -.3, 1.3)
        c.cil(x + .7, 11.8, .34, .02, None, None, y=-.31, n=9, cor=(.3, .62, .28), bloq=False, sombra=False); c.cil(x + 1.3, 12.3, .26, .02, None, None, y=-.31, n=9, cor=(.36, .68, .3), bloq=False, sombra=False)
    c.cil(10.8, 14.9, .16, .3, 'madeira_escura', 'madeira_escura', y=.06, n=8, bloq=False, sombra=False)
    return c


def barco(c, x, z, y=-.32, cor=(1, .85, .7)):
    """barco a remo"""
    T = '03_01wood01'
    n = 6
    P = [(-1.5, 0), (-.9, .5), (.6, .55), (1.5, 0), (.6, -.55), (-.9, -.5)]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        o = (x + a[0], y + .5, z + a[1]), (x + b[0], y + .5, z + b[1]), (x + b[0] * .8, y, z + b[1] * .7), (x + a[0] * .8, y, z + a[1] * .7)
        nx, nz = a[0] + b[0], a[1] + b[1]
        c.quad(T, o[3], o[2], o[1], o[0], (nx, .1, nz + .001), (0, 0, 1, .5), cor); c.quad(T, o[3], o[2], o[1], o[0], (-nx, .1, -nz - .001), (0, 0, 1, .5), tuple(v * .7 for v in cor))
    c.tris(T, [[(x, y + .08, z), (x + P[(i + 1) % n][0] * .85, y + .08, z + P[(i + 1) % n][1] * .8), (x + P[i][0] * .85, y + .08, z + P[i][1] * .8)][::-1] for i in range(n)], [[(0, 0), (1, 0), (1, 1)]] * n, cor)
    for q in (-.6, .4):
        c.caixa(x + q, z - .42, .26, .84, .06, T, y=y + .34, bloq=False, sombra=False)
    c.bloq(x - 1.5, z - .6, x + 1.5, z + .6)


@area('Duelo sobre o lago', 3, FORA)
def _(ac):
    c = Cena(ac, 20, 17, 8.5)
    c.agua(0, 0, 20, 17, -.4, (.12, .36, .58)); c.moldura(0, '', fundo=1.)
    c.chao('01_01_sibaf01', 16., 0, 20, 17, esc=2., passo=3); c.quad('06_01_wall03', (16., -.5, 0), (16., -.5, 17), (16., 0, 17), (16., 0, 0), (-1, 0, 0), esc=1.5); c.saida('06_01_ground01')
    for i in range(14):
        c.pedra(15.9 + c.R.uniform(-.2, .2), .5 + i * 1.22, c.R.uniform(.3, .55), .5, '06_01_ground01', y=-.2, bloq=False)
    # plataforma: dois barcos ligados, como no duelo contra a Alexis
    c.chao('deque', 10.6, 7.6, 16.2, 9.4, .05, 1.6, passo=3); c.quad('deque', (10.6, -.35, 9.4), (16., -.35, 9.4), (16., .05, 9.4), (10.6, .05, 9.4), (0, 0, 1), esc=1.)
    c.cil(6.6, 8.5, 4.2, .5, 'deque', '04_01_wall02', y=-.4, n=20, bloq=False, sombra=False, esc=1.6)
    c.anda(3.6, 5.5, 10.8, 11.5, 1, .1); c.anda(4.6, 4.8, 8.6, 12.2, 1, .1); c.campo(5., 5.4, 3.2, 6.2, BR, .13)
    for i in range(12):
        a = i * 2 * math.pi / 12
        if abs(a) > .3 and abs(a - 2 * math.pi) > .3:
            c.cil(6.6 + 4. * math.cos(a), 8.5 + 4. * math.sin(a), .08, .7, '02_06_wood_01', '02_06_wood_01', y=.1, n=6, bloq=False, sombra=False)
    barco(c, 5., 2.4); barco(c, 9., 15.2); barco(c, 13.4, 5.2)
    c.quad('22_01_energy', (1., -.33, 5.), (4., -.33, 5.), (4., -.33, 2.), (1., -.33, 2.), (0, 1, 0), 'fit', tipo='a', corm=(200, 215, 255, 90))
    c.bosque(17., .8, 19.4, 6., 7, esc=(1.2, 1.7)); c.bosque(17., 11.4, 19.4, 16.2, 7, esc=(1.2, 1.7))
    return c


VERM = (.7, .08, .12)


@area('Entrada do castelo da Camula', 3, ESCURO)
def _(ac):
    c = Cena(ac, 21, 16, 8, amb=.62, tom=(.82, .82, 1.15))
    c.luz(5., 2.5, 8, (1, .35, .3), 6, .9); c.luz(12, 3, 5, (.6, .7, 1), 9, .5)
    c.agua(0, 0, 21, 16, -.4, (.12, .1, .3)); c.moldura(0, '', fundo=1.)
    c.chao('01_01_sibaf01', 17., 0, 21, 16, esc=2., passo=2, cor=(.7, .8, .9)); c.quad('06_01_wall03', (17., -.5, 0), (17., -.5, 16), (17., 0, 16), (17., 0, 0), (-1, 0, 0), esc=1.5); c.saida('06_01_wall04')
    # o tapete vermelho que atravessa o lago
    c.chao('06_01_wall04', 4., 6.6, 17.2, 9.4, .1, 1.4, passo=1.5); c.quad('06_01_wall04', (4., -.4, 9.4), (17., -.4, 9.4), (17., .1, 9.4), (4., .1, 9.4), (0, 0, 1), esc=1.2, passo=2)
    c.quad(None, (4., .12, 8.8), (17., .12, 8.8), (17., .12, 7.2), (4., .12, 7.2), (0, 1, 0), cor=(1., .1, .15), passo=1.5)
    # a fachada
    T = '16_01_wall_renga'
    c.caixa(0, 2.4, 3.2, 11.2, 5.4, T, T, cor=(1.2, 1.1, 1.3), passo=1.4, esc=1.5); c.caixa(3.2, 5.8, .8, 4.4, 4., T, T, cor=(1.3, 1.2, 1.4), passo=1.4, esc=1.5)
    c.quad('porta_castelo', (4.03, .1, 9.2), (4.03, .1, 6.8), (4.03, 3.1, 6.8), (4.03, 3.1, 9.2), (1, 0, 0), 'fit', (1.5, 1.2, 1.2))
    for z in (2.6, 13.4):
        c.cil(2.4, z, 1.5, 7.2, None, T, n=18, cor=(1.2, 1.1, 1.3), esc=1.5); c.cil(2.4, z, 1.9, 3., None, '05_01_yane01', y=7.2, r2=.03, n=14, corl=(.75, .4, .8), bloq=False, sombra=False)
        for y in (3., 5.):
            c.quad('janela_gotica', (3.95, y, z + .4), (3.95, y, z - .4), (3.95, y + 1.5, z - .4), (3.95, y + 1.5, z + .4), (1, 0, 0), 'fit', lum=True); c.brilho(4.1, y + .5, z, .7, (255, 140, 60), 90)
    for z in range(9):
        c.caixa(2.7, 3.4 + z * 1.15, .5, .6, .5, T, y=5.4, cor=(1.2, 1.1, 1.3), bloq=False, sombra=False)
    for z in (5., 11.):
        c.quad('janela_gotica', (3.23, 2.6, z + .5), (3.23, 2.6, z - .5), (3.23, 4.6, z - .5), (3.23, 4.6, z + .5), (1, 0, 0), 'fit', lum=True)
    for x in (6.4, 9.6, 12.8, 16.):
        for z in (6.6, 9.4):
            c.caixa(x - .15, z - .15, .3, .3, 1.1, T, y=.1, cor=(1.3, 1.2, 1.4), bloq=False, sombra=False); c.brilho(x, 1.45, z, .5, (255, 90, 60), 220)
    c.bosque(17.8, .8, 20.4, 5.6, 7, esc=(1.2, 1.7)); c.bosque(17.8, 10.6, 20.4, 15.2, 7, esc=(1.2, 1.7))
    for z in (2.6, 13.4):
        for y in (2.2, 6.9):
            c.cil(2.4, z, 1.58, .22, None, 'pedra_lisa', y=y, n=18, cor=(1, .9, 1.1), bloq=False, sombra=False)
        c.cil(2.4, z, .04, 1.2, None, 'metal_escuro', y=10., n=5, bloq=False, sombra=False); c.quad('tecido', (2.44, 10.5, z), (3.4, 10.5, z), (3.4, 11.1, z), (2.44, 11.1, z), (0, 0, 1), 'fit', (.75, .08, .14), lum=True)
    c.quad('brasao', (4.05, 3.25, 8.4), (4.05, 3.25, 7.6), (4.05, 4., 7.6), (4.05, 4., 8.4), (1, 0, 0), 'fit', (1, .6, .6), tipo='c')
    for z in (6.2, 9.8):
        c.brilho(4.3, 2.4, z, .9, (255, 120, 60), 220); c.quad('tecido', (4.05, 1., z + .3), (4.05, 1., z - .3), (4.05, 3.4, z - .3), (4.05, 3.4, z + .3), (1, 0, 0), (0, 0, 1, 3), (.75, .08, .14))
    for q in (7.2, 8.72):
        c.quad('ouro', (4., .13, q + .08), (17., .13, q + .08), (17., .13, q), (4., .13, q), (0, 1, 0))
    for i in range(9):      # neblina sobre a agua
        c.vapor(5.5 + (i % 5) * 2.6, .1, 3. if i % 2 else 12.6, 1.8, (120, 110, 170), 50)
    c.quad('halo', (9., -.35, 5.4), (13., -.35, 5.4), (13., -.35, 1.8), (9., -.35, 1.8), (0, 1, 0), 'fit', tipo='a', corm=(110, 120, 170, 255))      # reflexo da lua
    c.semear(17.3, .4, 20.7, 15.6, 26, cor=(.7, .8, .8))
    return c


def castelo(ac, w, d, pz=None, h=5., piso='06_01_wall04', amb=.58, **k):
    c = Cena(ac, w, d, pz, amb=amb, tom=(1, .88, 1.05), **k)
    return c


def fecha_castelo(c, h, piso='16_01_jimen2', cp=(.8, .7, .85)):
    """paredes de pedra com contrafortes, frisos e correntes"""
    c.sala(piso, 'bloco_castelo', h, 2., 1.5, cp, (1.3, 1.12, 1.35), rodape='pedra_lisa', teto='pedra_lisa')
    for l in 'xz':
        c.faixa(l, 'pedra_lisa', h * .7, .16, prof=.12, cor=(.95, .85, 1)); c.faixa(l, 'pedra_lisa', 0, .5, prof=.1, cor=(.8, .7, .85))


def vitral(c, lado, p, y=1.5, w=1.3, h=2.8, cor=(160, 110, 230)):
    """vitral gotico aceso, com a luz colorida no chao"""
    c.quadro(lado, 'janela_gotica', p, y, w, h, .08, lum=True)
    c.faixa(lado, 'pedra_lisa', y - .16, .16, p - w * .65, p + w * .65, prof=.24)
    k = tuple(int(v * .5) for v in cor) + (255,)
    if lado == 'x':
        c.quad('facho', (.6, .035, p + w * .6), (.6, .035, p - w * .6), (4.4, .035, p + .2), (4.4, .035, p + w * 1.2 + .2), (0, 1, 0), 'fit', tipo='a', corm=k)
    else:
        c.quad('facho', (p - w * .6, .035, .6), (p + w * .6, .035, .6), (p + w * 1.2 + .2, .035, 4.4), (p + .2, .035, 4.4), (0, 1, 0), 'fit', tipo='a', corm=k)


def candelabro(c, x, z, h=1.5):
    """candelabro de pe com tres velas"""
    c.cil(x, z, .2, .08, 'ouro', 'ouro', n=10); c.cil(x, z, .035, h, None, 'ouro', y=.08, n=6, bloq=False, sombra=False)
    c.caixa(x - .3, z - .02, .6, .04, .04, 'ouro', y=h, bloq=False, sombra=False)
    for q in (-.28, 0, .28):
        c.cil(x + q, z, .05, .05, None, 'ouro', y=h + .04, r2=.07, n=6, bloq=False, sombra=False); vela(c, x + q, z, h + .08, .2)


def caixao(c, x, z, w=2.6, d=1.15, y=0, tampa=True, forro=(.7, .1, .18)):
    """caixao de madeira escura com cantos de ouro, forro e cruz"""
    c.bloco(x, z, w, d, .5, 'madeira_escura', y=y, cor=(.75, .62, .7), bloq=True, sombra=True)
    c.quad('estofado', (x + .1, y + .507, z + d - .1), (x + w - .1, y + .507, z + d - .1), (x + w - .1, y + .507, z + .1), (x + .1, y + .507, z + .1), (0, 1, 0), None, forro)
    c.caixa(x + .15, z + .2, .5, d - .4, .1, 'travesseiro', 'tecido', y=y + .5, uvt='fit', cor=(1, .92, .95), bloq=False, sombra=False)
    for a in (x - .02, x + w - .1):
        for b in (z - .02, z + d - .1):
            c.caixa(a, b, .12, .12, .54, 'ouro', y=y, bloq=False, sombra=False)
    c.caixa(x, z + d, w, .02, .05, 'ouro', y=y + .4, bloq=False, sombra=False)
    if tampa:
        c.caixa(x + .1, z + d + .08, w, .12, d * .95, 'madeira_escura', y=0, cor=(.75, .62, .7), sombra=True); c.caixa(x + .5, z + d + .2, w * .55, .02, .08, 'ouro', y=.55, bloq=False, sombra=False); c.caixa(x + .95, z + d + .2, .08, .02, .7, 'ouro', y=.22, bloq=False, sombra=False)


@area('Castelo da Camula', 3, ESCURO)
def _(ac):
    c = castelo(ac, 18, 15, 7.5)
    for x, z in ((3, 1), (9, 1), (15, 1), (1, 3), (1, 12)):
        c.luz(x, 2.8, z, (1, .5, .25), 5.5, 1.)
    c.luz(9, 4, 7.5, (1, .65, .4), 7, .6); fecha_castelo(c, 5.4)
    c.caixa(0, 4., 3.6, 7., 1.8, '16_01_jimen2', '16_01_wall_renga', topo_y=True, sombra=False, passo=1.5, cor=(1.2, 1, 1.2)); c.degraus(3.6, 5.6, 3.6, 3.8, 1.8, 8, 'x', '16_01_wall_renga', (1.3, 1.1, 1.3), sobe=-1)
    c.quad(None, (7.2, .02, 8.6), (18, .02, 8.6), (18, .02, 6.4), (7.2, .02, 6.4), (0, 1, 0), cor=(.95, .1, .15), passo=1.5)
    c.quad('porta_castelo', (.06, 1.8, 8.8), (.06, 1.8, 6.2), (.06, 4.8, 6.2), (.06, 4.8, 8.8), (1, 0, 0), 'fit', (1.5, 1.2, 1.2)); c.bloq(0, 3.7, 3.8, 4.4); c.bloq(0, 10.7, 3.8, 11.3); c.bloq(3.4, 4., 3.9, 5.6); c.bloq(3.4, 9.4, 3.9, 11.)
    c.grade(3.5, 4.1, 3.5, 5.5, .8, 'ouro', cor=BR, y=1.8, bloq=False); c.grade(3.5, 9.5, 3.5, 10.9, .8, 'ouro', cor=BR, y=1.8, bloq=False)
    for x in (3, 9, 15):
        c.tocha(x, 2.6, .35); estandarte(c, 'z', x + 3, 1.4, 1.2, 3., (.75, .08, .14)) if x < 15 else None
    for z in (3, 12):
        c.tocha(.35, 2.6, z)
    for x, z in ((9.4, 4.), (9.4, 11.), (14.4, 4.), (14.4, 11.)):
        c.coluna(x, z, .4, 5.4, '16_01_danro1', (1.1, .95, 1.1))
    lustre(c, 11.8, 4., 7.5, (255, 150, 90)); estatua(c, 5.4, 2., 2., (1, .9, 1.1)); estatua(c, 5.4, 13.2, 2., (1, .9, 1.1))
    vitral(c, 'x', 2., 1.8, 1.2, 2.8); vitral(c, 'x', 13., 1.8, 1.2, 2.8); vitral(c, 'z', 7.6, 2., 1.1, 2.6)
    for x, z in ((7.6, 5.6), (7.6, 9.4), (13., 5.6), (13., 9.4)):
        candelabro(c, x, z)
    for z in (6.3, 8.6):
        c.quad('ouro', (7.2, .026, z + .1), (18, .026, z + .1), (18, .026, z), (7.2, .026, z), (0, 1, 0))
    c.quad('passadeira', (0, 1.82, 8.6), (3.6, 1.82, 8.6), (3.6, 1.82, 6.4), (0, 1.82, 6.4), (0, 1, 0), (0, 0, 4, 1), (1., .12, .16))
    estatua(c, 16.9, 1.2, 2.2, (1, .9, 1.1)); c.placa('teia', .5, 4.4, .5, 1.6, 1.6, pe=False)
    return c


@area('Salão de duelos da Camula', 3, ESCURO)
def _(ac):
    c = castelo(ac, 19, 16, 8)
    c.luz(9, 4, 8, (1, .6, .5), 8, .8)
    for x in (2.6, 7.4, 12.2, 17):
        c.luz(x, 3, 1, (1, .5, .25), 5, .9)
    c.luz(1, 3, 3, (1, .5, .25), 5, .9); c.luz(1, 3, 13, (1, .5, .25), 5, .9)
    fecha_castelo(c, 6.); c.caixa(3.6, 2.8, 11.6, 10.4, .3, '16_01_jimen2', '16_01_wall_renga', cor=(1.2, 1, 1.2), topo_y=True, passo=1.5)
    c.quad(None, (4.2, .32, 9.2), (15.2, .32, 9.2), (15.2, .32, 6.8), (4.2, .32, 6.8), (0, 1, 0), cor=(.9, .1, .15), passo=1.5); c.campo(7.4, 4.4, 4., 7.2, (1.6, 1.4, 1.5), .34)
    # galeria e o trono
    c.caixa(.2, 6.4, 1.6, 3.2, .6, '11_01_desk01', cor=(1.6, 1.3, 1.4)); c.caixa(.5, 7.2, .9, 1.6, .5, '02_06_book07', y=.6, bloq=False, sombra=False); c.caixa(.3, 7.1, .25, 1.8, 2.4, 'ouro', '02_06_book07', y=.6, cor=BR, bloq=False, sombra=False)
    for x in (2.6, 7.4, 12.2, 17):
        c.tocha(x, 2.8, .35)
    for z in (3, 13):
        c.tocha(.35, 2.8, z)
    for x in (5., 9.8, 14.6):
        # vitrais
        for i, k in enumerate(((.7, .15, .3), (.35, .2, .75), (.8, .5, .15))):
            vitral(c, 'z', x, 1.6, 1.7, 3.4) if i == 0 else None
        c.luz(x, 2.6, 1.6, (.6, .3, .9), 3.5, .6)
    for x, z in ((3., 2.2), (16., 2.2), (3., 14.), (16., 14.)):
        c.coluna(x, z, .4, 6. if z < 5 else 2.2, '16_01_danro1', (1.1, .95, 1.1))
    lustre(c, 9.4, 4.8, 8, (255, 150, 90))
    circulo(c, 9.4, 8., 3.6, (150, 40, 70), .325)
    for x, z in ((3.2, 4.2), (3.2, 11.8), (15.8, 4.2), (15.8, 11.8)):
        candelabro(c, x, z, 1.7)
    for z in (4.6, 11.4):
        estandarte(c, 'x', z, 1.4, 1.2, 3.2, (.75, .08, .14)); 
    vitral(c, 'x', 8., 3.2, 1.3, 2.4)
    for z in (6.5, 9.2):      # gargulas do trono
        c.bloco(.5, z, .5, .5, .9, 'pedra_lisa', cor=(.9, .8, .95), bloq=True); c.cil(.75, z + .25, .2, .45, None, 'pedra_lisa', y=.9, r2=.08, n=6, cor=(.8, .7, .9), bloq=False, sombra=False)
    for x in (3.7, 15.1):
        corrente(c, x, .5, 3.4, 5.8)
    return c


@area('Interior do castelo da Camula', 3, ESCURO)
def _(ac):
    c = castelo(ac, 15, 12, 7.4)
    c.luz(3.4, 2.4, 1.4, (1, .5, .2), 6, 1.2); c.luz(1, 2.4, 8, (1, .5, .25), 5, .9); c.luz(11.4, 2.6, 1, (1, .5, .25), 5, .9)
    fecha_castelo(c, 4.6, '16_01_jimen_wood', (1., .75, .8)); c.tapete('11_01_carpet02', 4., 3.6, 11., 9.4, cor=(1.3, .8, .9))
    c.peca('lareira', 3.4, .6, 0, 0, 1.15, cor=(2.2, 2, 2)); c.brilho(3.4, .5, 1.1, .8, (255, 140, 40), 230)
    # o caixao da vampira
    c.bloco(5.6, 5., 3.8, 2.1, .3, 'marmore_branco', cor=(.8, .7, .85), bloq=True, sombra=True)
    caixao(c, 6.2, 5.4, 2.6, 1.2, .3, False)
    c.caixa(6.1, 6.9, 2.8, .14, 1.15, 'madeira_escura', cor=(.75, .62, .7), y=.1); c.caixa(6.9, 7.045, 1.2, .02, .08, 'ouro', y=.8, bloq=False, sombra=False); c.caixa(7.45, 7.045, .08, .02, .8, 'ouro', y=.3, bloq=False, sombra=False)
    for i in range(3):
        c.estante(5.8 + i * 2.3, .03, 'z', 2.2, 3., .5, mad='11_01_desk01', cor=(1.6, 1.2, 1.3), cheia=.8) if i != 2 else None
    c.tocha(11.4, 2.4, .35); c.tocha(.35, 2.4, 8); c.quadro('x', None, 4.4, 1.2, 1.6, 2.2, .1, (.12, .06, .1), moldura='09_01_wood01'); c.quadro('x', '02_07_seihuku_white', 4.4, 1.3, 1.4, 1.9, .11, (1., .5, .6), tipo='c')
    c.sofa(12.4, .4, 2.2, 1, '02_06_book03', (1.2, .8, .8)); c.peca('mesa_centro', 13.4, 2.2, 0, 0, .7); c.cil(1.2, 10.8, .3, .9, 'ouro', 'ouro', n=8, r2=.2, cor=BR, corl=BR); lustre(c, 7.5, 3.6, 6, (255, 150, 90))
    for x, z in ((13.6, 10.6), (4.2, 11.)):
        estatua(c, x, z, 1.6, (1, .9, 1.1))
    for x, z in ((5., 4.4), (10., 4.4), (5., 8.2), (10., 8.2)):
        candelabro(c, x, z)
    vitral(c, 'x', 10., 1.4, 1.2, 2.6); estandarte(c, 'x', 6.4, 1.3, 1., 2.6, (.75, .08, .14)); estandarte(c, 'z', 11.4 + 1.2, 1.5, .9, 2.4, (.75, .08, .14))
    for i in range(4):
        arranjo(c, 1.2, .85 + i * .02, 10.8 + i * .03, .8) if i < 1 else None
    c.caixa(1.6, .2, .9, .6, .8, 'madeira_escura', 'gaveta', uv=(0, 0, 2, 2)); vela(c, 1.9, .45, .8); vidros(c, 1.7, .2, .8, 2, .8)
    c.placa('teia', .5, 3.6, .5, 1.4, 1.4, pe=False); livrinhos(c, 13.2, 2., .42, 2)
    return c


# ================================================================ DORMITORIO ABANDONADO (7)
def ruina(ac, w, d, pz=None, amb=.6, tom=(.92, .95, 1.08), **k):
    return Cena(ac, w, d, pz, amb=amb, tom=tom, **k)


def fecha_ruina(c, h, piso='16_01_jimen2', par='16_01_wall1_damage', cp=(.95, .95, 1), cw=(1.15, 1.12, 1.1)):
    """papel rasgado, vigas de madeira velha, teias nos cantos e rodape alto"""
    c.sala(piso, par, h, 2., 2., cp, cw, rodape='madeira_velha', teto='madeira_velha')
    c.lambri(.95, 'par_tabua_velha', (.95, .85, .78), capa='madeira_velha')
    for l, L in (('x', c.d), ('z', c.w)):
        n = round(L / 3.4)
        for i in range(n + 1):
            q = (L - .2) * i / n
            c.faixa(l, 'madeira_velha', 0, h, q, q + .2, .13, cor=(1.15, 1.02, .92))
    c.placa('teia', .5, h - 1., .5, 1.6, 1.6, pe=False)
    for a, b in ((c.w - 1.2, .4), (.4, c.d - 1.4)):
        c.placa('teia', a, h - 1., b, 1., 1., pe=False)


def entulho(c, *p):
    """cacos, tabuas quebradas, pedras e poeira"""
    for x, z in p:
        r = c.R.uniform(.7, 1.)
        c.quad('16_01_ishikoro', (x - r, .02, z + r), (x + r, .02, z + r), (x + r, .02, z - r), (x - r, .02, z - r), (0, 1, 0), 'fit', (1.2, 1.2, 1.2), tipo='c')
        for i in range(3):
            a, b = x + c.R.uniform(-.6, .3), z + c.R.uniform(-.6, .5)
            w, d = (c.R.uniform(.6, 1.2), .15) if i % 2 else (.15, c.R.uniform(.6, 1.2))
            c.caixa(a, b, w, d, .06, 'madeira_velha', y=.03 * i, cor=(1.3, 1.2, 1.1), bloq=False, sombra=i == 0)
        for i in range(2):
            c.pedra(x + c.R.uniform(-.6, .6), z + c.R.uniform(-.6, .6), c.R.uniform(.12, .24), tex='pedra_lisa', cor=(1, .97, .92), bloq=False)


def janela_velha(c, lado, p, y=1.6, luz=True):
    """janela de vidro partido, com tabuas pregadas; a lua entra e desenha o caixilho no chao"""
    c.quadro(lado, 'janela_quebrada', p, y, 1.3, 1.5, .13, (1.3, 1.35, 1.6) if luz else (.6, .6, .7), lum=luz, moldura='madeira_velha')
    for q, g in ((.35, .0), (.95, .1)):
        c.faixa(lado, 'madeira_velha', y + q, .13, p - .8 + g, p + .7 + g, prof=.2, cor=(1.2, 1.1, 1))
    if luz:
        k = (100, 112, 150, 255)
        if lado == 'x':
            c.quad('facho', (.5, .03, p + 1.), (.5, .03, p - .4), (4., .03, p + .1), (4., .03, p + 1.5), (0, 1, 0), 'fit', tipo='a', corm=k)
        else:
            c.quad('facho', (p - .4, .03, .5), (p + 1., .03, .5), (p + 1.5, .03, 4.), (p + .1, .03, 4.), (0, 1, 0), 'fit', tipo='a', corm=k)


@area('Entrada do dormitório abandonado', 7, FORA)
def _(ac):
    c = Cena(ac, 20, 17, 9.4, amb=.72, tom=(.8, .9, 1.))
    c.chao('grass_003', esc=3., passo=3); c.moldura(0, '', fundo=1.); c.saida('grass_003')
    c.chao('ground_03', 6., 8.2, 20, 10.6, .015, 2., passo=3)
    casa(c, 1., 2.6, 5.6, 12.6, 5.6, 'par_ruina', 'telhado', 'madeira_velha', (.95, .92, .88), cort=(.4, .4, .48), jan='janela_quebrada', acesa=False)
    # portico com a porta
    c.caixa(6.6, 7.4, 1.8, 4.2, .3, 'madeira_velha', '16_01_wall_wood2', topo_y=True); c.quad('porta_castelo', (6.78, .3, 10.6), (6.78, .3, 8.2), (6.78, 2.9, 8.2), (6.78, 2.9, 10.6), (1, 0, 0), 'fit', (.95, .9, .88)); c.quad('telhado', (8.6, 2.9, 11.9), (8.6, 2.9, 7.1), (6.6, 3.7, 7.1), (6.6, 3.7, 11.9), (.4, 1, 0), None, (.4, .4, .48), esc=2.)
    for z in (7.5, 11.3):
        c.caixa(8.1, z, .2, .2, 2.7, '16_01_wall_wood', y=.3, bloq=False, sombra=False)
    # cerca quebrada com a placa
    for z in (1.6, 3., 4.4, 5.8, 7.2, 12.2, 13.6, 15.):
        c.caixa(13.4, z, .16, .16, 1.1, '16_01_wood_damage')
        if z not in (7.2, 15.):
            c.caixa(13.42, z, .1, 1.4, .12, '16_01_wood_damage', y=.75, bloq=False, sombra=False); c.caixa(13.42, z, .1, 1.4, .12, '16_01_wood_damage', y=.35, bloq=False, sombra=False)
    c.bloq(13.3, 1.6, 13.7, 7.3); c.bloq(13.3, 12.2, 13.7, 15.1); c.caixa(13.6, 12., .08, 1.4, .7, '16_01_wood_damage', y=.8, bloq=False, sombra=False); c.quadro('x', None, 12.7, 1., .9, .1, 13.7, (.5, .08, .08)); c.quadro('x', None, 12.7, 1.25, 1.1, .08, 13.7, (.5, .08, .08))
    for x, z in ((10., 2.4), (11.6, 4.6), (10.2, 14.8), (17., 2.8), (18.6, 5.4), (16.6, 14.4), (18.8, 13.), (18.9, 15.8)):
        c.peca('pinheiro', x, z, 0, 0, c.R.uniform(1.7, 2.4), cor=(.7, .75, .7))
    entulho(c, (9.4, 6.), (10.4, 12.6)); c.pedra(15., 6., .5, tex='cascalho'); c.pedra(9.6, 13., .4, tex='cascalho')
    for z in (3.6, 6.2, 13.4, 14.6):
        c.quad('hera', (6.75, 0, z + .7), (6.75, 0, z - .7), (6.75, 3.4, z - .7), (6.75, 3.4, z + .7), (1, 0, 0), (0, 0, 1.4, 3.4), (.75, .85, .75), tipo='c')
    for x in (2.2, 5.):
        c.quad('hera', (x - .8, 0, 15.35), (x + .8, 0, 15.35), (x + .8, 2.8, 15.35), (x - .8, 2.8, 15.35), (0, 0, 1), (0, 0, 1.6, 2.8), (.75, .85, .75), tipo='c')
    for i in range(7):
        c.vapor(8. + i * 1.7, .3, 5. + (i * 3 % 7), 1.8, (120, 130, 150), 40)
    c.semear(7.2, .6, 13., 7.6, 34, cor=(.75, .85, .75), e=(.7, 1.2)); c.semear(7.2, 11.4, 19.6, 16.6, 40, cor=(.75, .85, .75), e=(.7, 1.2)); c.semear(14., .6, 19.6, 7.6, 24, cor=(.75, .85, .75), e=(.7, 1.2))
    for z in (3.2, 14.2):
        c.moita(7.6, z, 0, 1.2, (.7, .8, .7))
    c.quad('teia', (6.8, 2.2, 8.2), (7.6, 2.2, 7.6), (7.6, 3., 7.6), (6.8, 3., 8.2), (1, 0, 1), 'fit', tipo='c')
    return c


@area('Saguão do dormitório abandonado', 7, ESCURO)
def _(ac):
    c = ruina(ac, 17, 15); c.luz(3, 2.5, 4, (.8, .8, .6), 5, .7); c.luz(8, 2.5, 3, (.8, .8, .6), 5, .7); c.luz(8.4, 3, 9, (.6, .65, .8), 8, .4)
    fecha_ruina(c, 5.2)
    c.caixa(0, 8., 3.4, 7., 2., '16_01_jimen_wood', '16_01_wall_wood2', topo_y=True, sombra=False, passo=1.5); c.degraus(3.4, 9.6, 4., 2.4, 2., 9, 'x', '16_01_jimen_wood', (1.3, 1.2, 1.1), sobe=-1); c.bloq(0, 7.7, 3.7, 8.3); c.bloq(3.2, 8., 3.8, 9.6); c.bloq(3.2, 12., 3.8, 15)
    c.quad('16_01_wood_tesuri', (3.42, 2., 9.6), (3.42, 2., 8.), (3.42, 2.8, 8.), (3.42, 2.8, 9.6), (1, 0, 0), (0, 0, 2, 1), (1.4, 1.3, 1.2), tipo='c'); c.quad('16_01_wood_tesuri', (3.42, 2., 15), (3.42, 2., 12.), (3.42, 2.8, 12.), (3.42, 2.8, 15), (1, 0, 0), (0, 0, 4, 1), (1.4, 1.3, 1.2), tipo='c')
    c.peca('lareira', 11.6, .6, 0, 0, 1.2, cor=(2, 2, 2)); janela_velha(c, 'z', 4.6); janela_velha(c, 'z', 7.8); janela_velha(c, 'x', 3.4); janela_velha(c, 'z', 15., luz=False)
    c.tapete('02_08_carpet', 8., 4.4, 13., 8.6, cor=(.65, .55, .55)); c.sofa(8.6, 3., 2.6, 1, '02_06_book04', (.8, .8, .8)); c.caixa(9.4, 5.6, 1.8, 1., .08, '16_01_wood_damage', y=.3, bloq=True); c.caixa(9.5, 5.7, .3, .8, .3, '16_01_wall_wood', bloq=False)
    entulho(c, (6., 6.4), (13.8, 3.4), (10.6, 12.6), (14.6, 11.4), (1.4, 6.6)); c.peca('armario_velho', .5, 1.4, 0, 0, 1.2, cor=(1.7, 1.6, 1.5)); c.peca('comoda', .5, 5.4, 0, 0, 1.4, cor=(1.7, 1.6, 1.5)); c.peca('comoda', 16.2, 13.6, 0, 1, 1.4, cor=(1.7, 1.6, 1.5))
    # retratos dos alunos desaparecidos
    for i, x in enumerate((13.4, 16.2)):
        c.quadro('z', None, x, 2.8, 1., 1.3, .14, (.3, .27, .24), moldura='ouro'); c.quadro('z', '02_07_seihuku_blue', x, 2.85, .9, 1.2, .16, (.75, .75, .75), tipo='c')
    c.cil(12.6, 9.8, .7, .06, None, '09_01_wood01', y=.12, n=10, corl=(.5, .4, .25)); entulho(c, (12.6, 9.8))
    c.quad('tapete_ouro', (7.4, .025, 11.9), (13.4, .025, 11.9), (13.4, .025, 9.8), (7.4, .025, 9.8), (0, 1, 0), (0, 0, 6, 1), (.5, .16, .18))
    for x, z in ((9.2, 11.4), (5., 3.2)):
        c.quad('papeis', (x, .035, z + .4), (x + .3, .035, z + .4), (x + .3, .035, z), (x, .035, z), (0, 1, 0), 'fit', (.8, .76, .66))
    candelabro(c, 14.4, 1.)
    for i in range(5):
        c.vapor(4. + i * 2.4, .4, 5. + (i % 3) * 2.6, 1.6, (90, 100, 120), 40)
    return c


@area('Corredores do dormitório abandonado', 7, ESCURO)
def _(ac):
    c = ruina(ac, 20, 6.4, 3.4)
    for x in (4.4, 10.6, 16.8):
        c.luz(x, 2.4, 1.6, (.75, .78, .6), 4.5, .8)
    fecha_ruina(c, 3.8, '16_01_jimen_wood_damage', cp=(1.2, 1.1, 1.05))
    for x in (2., 7.6, 13.8, 19.):
        c.quadro('z', 'porta_madeira', x, 0, 1.2, 2.4, .14, (.66, .6, .56))
    for x in (4.4, 10.6, 16.8):
        janela_velha(c, 'z', x, 1.5)
    c.quad('passadeira', (0, .025, 4.2), (13., .025, 4.2), (13., .025, 2.4), (0, .025, 2.4), (0, 1, 0), (0, 0, 13, 1), (.55, .16, .18), passo=2); c.quad('passadeira', (14.6, .025, 4.), (18., .025, 4.), (18., .025, 2.6), (14.6, .025, 2.6), (0, 1, 0), (0, 0, 3, 1), (.5, .15, .17))
    entulho(c, (5.6, 5.), (11.8, 3.6), (15.4, 5.2), (1.4, 5.4)); c.peca('comoda', 9.4, .5, 0, 1, 1.4, cor=(1.7, 1.6, 1.5)); c.peca('armario_velho', 8.6, 5.8, 0, 1, 1.1, cor=(1.7, 1.6, 1.5)); c.caixa(16.4, 5., 2., .14, .1, '16_01_wood_damage'); c.cil(.9, .9, .12, .5, '11_01_cray01', '06_01_wall01', n=8, r2=.2)
    c.brilho(.5, 1.6, 3.3, .5, (200, 60, 60), 90); c.quadro('x', None, 3.3, 1.2, 1.6, 1., .13, (.04, .04, .05), moldura='16_01_wall_wood')
    for x in (3.3, 9.1, 15.2):
        c.quadro('z', None, x, 1.5, .7, .9, .12, (.25, .22, .2), moldura='ouro'); lampada(c, 'z', x, 2.7, (120, 100, 80), .2)
    for i, x in enumerate((3.4, 7.2, 13.2, 17.4)):
        c.quad('papeis', (x, .035, 3.4 + i % 2), (x + .3, .035, 3.4 + i % 2), (x + .3, .035, 3. + i % 2), (x, .035, 3. + i % 2), (0, 1, 0), 'fit', (.8, .76, .66)); c.vapor(x, .3, 4.6, 1.5, (90, 100, 120), 40)
    for x in (6., 12.4):
        c.placa('teia', x, 2.9, .4, .9, .9, pe=False)
    c.cil(3., 5.7, .2, .5, None, 'marmore_branco', r2=.28, n=10, cor=(.7, .68, .66)); c.placa('capim', 3., .45, 5.7, .6, .5, (.7, .55, .35))
    return c


@area('Quartos do dormitório abandonado', 7, ESCURO)
def _(ac):
    c = ruina(ac, 14, 11); c.luz(2.4, 2.4, 5., (.8, .8, .62), 5.5, .9); c.luz(8.4, 2.4, 2, (.8, .8, .62), 4.5, .8); fecha_ruina(c, 3.8, '16_01_jimen_wood_damage', cp=(1.2, 1.1, 1.05))
    for z in (.5, 7.6):
        c.cama(.25, z, 2.5, 1.4, 'x', (.52, .5, .48), 'madeira_velha')
    janela_velha(c, 'x', 5., 1.4); janela_velha(c, 'z', 8.2, 1.4); c.peca('armario_velho', 4.4, .6, 0, 3, 1.4, cor=(1.8, 1.7, 1.6)); c.peca('comoda', 6., .5, 0, 3, 1.3, cor=(1.8, 1.7, 1.6))
    c.estante(10.4, .13, 'z', 2.4, 2.4, .45, mad='16_01_wall_wood', cheia=.4); c.peca('livros', 11.6, 1.9, 0, 0, .7, cor=(.7, .7, .7))
    c.tapete('02_04_carpet01', 4.4, 3.6, 9., 7.4, cor=(.6, .55, .55)); c.mesa(5.8, 4.8, 1.8, 1., .6, '16_01_wall_wood'); c.cadeira(5.2, 5., 0, '16_01_wall_wood'); c.caixa(8.4, 5.4, .8, .4, .1, '16_01_wall_wood')
    entulho(c, (3.8, 9.), (9.8, 6.6), (12.2, 8.8), (7.2, 9.4)); c.quadro('x', '02_07_seihuku_blue', 9.6, 1.2, 1.3, 1.6, .14, (.6, .6, .65), tipo='c'); c.caixa(6.4, 5., .3, .3, .1, '02_06_book04', y=.6, bloq=False, sombra=False)
    criado(c, .3, 2.1, .6, .6, .55, 'madeira_velha', False, (.85, .8, .75)); vela(c, .6, 2.4, .55); c.placa('teia', 2.4, .9, .6, .8, .8, pe=False)
    candelabro(c, 9.6, 1.); c.quadro('z', 'poster', 2.4, 1.5, .8, 1.1, .1, (.7, .66, .6)); c.quad('papeis', (6.9, .605, 5.4), (7.2, .605, 5.4), (7.2, .605, 5.), (6.9, .605, 5.), (0, 1, 0), 'fit', (.85, .8, .7))
    c.cil(12.8, 5.6, .3, .7, 'madeira', 'barril', n=12, cor=(.8, .75, .7))
    for i in range(4):
        c.vapor(4. + i * 2.2, .3, 6. + (i % 2) * 2.4, 1.5, (90, 100, 120), 40)
    return c


@area('Escadaria subterrânea', 7, ESCURO)
def _(ac):
    c = Cena(ac, 16, 14, 10.4, amb=0.52, tom=(.9, .95, 1.15))
    for x, z in ((1, 4), (6, 1), (12, 1), (1, 11)):
        c.luz(x, 3.2, z, (1, .6, .25), 5.5, 1.1)
    T = '16_01_wall_renga'
    c.sala('16_01_wall_renga2', T, 6.4, 1.5, 1.5, corp=(1.3, 1.3, 1.4), corw=(1.4, 1.35, 1.4))
    c.caixa(0, 0, 3.6, 3.2, 3.6, '16_01_wall_renga2', T, topo_y=True, sombra=False, passo=1.4, cor=(1.3, 1.3, 1.4)); c.degraus(3.6, .2, 5., 2.6, 1.8, 9, 'x', T, (1.4, 1.35, 1.4), sobe=-1, y=1.8); c.caixa(3.6, .2, 5., 2.6, 1.8, None, T, sombra=False, passo=1.4, corl=(1.4, 1.35, 1.4), bloq=False)
    c.caixa(8.6, 0, 3.2, 3.2, 1.8, '16_01_wall_renga2', T, topo_y=True, sombra=False, passo=1.4, cor=(1.3, 1.3, 1.4)); c.degraus(8.8, 3.2, 2.8, 4.4, 1.8, 8, 'z', T, (1.4, 1.35, 1.4), sobe=-1)
    c.rampa(3.6, .2, 8.6, 2.8, 3.6, 1.8, 'x'); c.bloq(0, 2.9, 8.7, 3.5); c.bloq(11.6, 0, 12.1, 3.4); c.bloq(8.3, 2.8, 8.8, 7.6); c.bloq(11.6, 3.2, 12., 7.6)
    c.quad('porta_castelo', (.06, 3.6, 2.4), (.06, 3.6, .8), (.06, 5.8, .8), (.06, 5.8, 2.4), (1, 0, 0), 'fit', (1.4, 1.2, 1.1))
    c.tocha(6, 5.2, .3); c.tocha(12.6, 3., .3); c.tocha(.3, 3., 4.6); c.tocha(.3, 3., 11)
    c.arco('x', 8., 2., 2.8, '16_01_danro1', (1.2, 1.2, 1.2)); c.pilar_quad(4., 6., .8, 4.6, T, (1.4, 1.35, 1.4)); c.pilar_quad(4., 11.4, .8, 3., T, (1.4, 1.35, 1.4)); entulho(c, (6.4, 9.6), (2.4, 12.4), (13.4, 5.4)); c.caixote(13.6, 1., .8); c.caixote(14.5, 1., .7); estatua(c, 14.6, 12.8, 1.6)
    for x, z in ((2.2, .5), (10.2, .4), (14.6, .4)):
        corrente(c, x, z, 4., 6.2)
    for x, z in ((8.4, 3.6), (11.9, 7.9), (5.2, 13.), (1., 13.2)):
        for i in range(3):
            vela(c, x + i * .2, z + (i % 2) * .18, 0, .16 + .08 * i)
    c.placa('teia', .5, 4.6, 5.6, 1.4, 1.4, pe=False); c.quadro('x', 'hieroglifos', 11.6, .8, 2., 2.4, .08, (.6, .7, .98)); bau(c, 13.2, 1., 1.2, .7)
    c.cil(14.8, 3.2, .34, .85, 'madeira', 'barril', n=12); c.cil(14.9, 4., .34, .85, 'madeira', 'barril', n=12)
    return c


@area('Porão do duelo contra Titan', 7, ESCURO)
def _(ac):
    c = Cena(ac, 18, 15, amb=0.48, tom=(.95, .85, 1.1)); c.luz(8, 2, 7.5, (.7, .3, .9), 7, .9)
    for x in (3, 8, 13):
        c.luz(x, 2.6, 1, (1, .55, .25), 5, 1.)
    c.luz(1, 2.6, 4, (1, .55, .25), 5, 1.); c.luz(1, 2.6, 11, (1, .55, .25), 5, 1.)
    T = '16_01_wall_renga'
    c.sala('16_01_wall_renga2', T, 4.6, 1.5, 1.5, corp=(1.3, 1.2, 1.3), corw=(1.4, 1.3, 1.4))
    c.cil(8, 7.5, 4.4, .1, '16_01_jimen2', '16_01_danro1', n=26, cor=(1.2, 1.05, 1.25), bloq=False, sombra=False); c.campo(6., 3.8, 4., 7.4, (1.8, 1.5, 1.9), .13)
    c.anda(4.8, 4.4, 11.2, 10.6, 1, .1); olho_wdjat(c, 'x', 7.5, 2.7, 3.6, (1, .8, .3), .1); c.luz(1.4, 2.6, 7.5, (1, .8, .3), 4, .9)
    # a nevoa do Jogo das Sombras
    for i in range(12):
        a = i * math.pi / 6
        c.brilho(8 + 5.4 * math.cos(a), .4 + .3 * (i % 2), 7.5 + 5. * math.sin(a), 1.3, (90, 40, 120), 90)
    for x in (3, 8, 13):
        c.tocha(x, 2.4, .35); 
    for z in (4, 11):
        c.tocha(.35, 2.4, z)
    for x in (5.5, 10.5, 15.5):
        c.pilar_quad(x - .35, 0, .7, 4.6, T, (1.5, 1.4, 1.5))
    # caixao onde a Alexis ficou
    caixao(c, 2.2, 12., 2.6, 1.2, 0)
    entulho(c, (14.4, 3.4), (13.8, 12.4), (15.6, 9.6)); c.caixote(16.6, .8, .8); estatua(c, 15.6, 13.8, 1.7)
    circulo(c, 8, 7.5, 4.3, (150, 70, 210), .12)
    c.quad('olho_wdjat', (6.4, .15, 8.3), (9.6, .15, 8.3), (9.6, .15, 6.7), (6.4, .15, 6.7), (0, 1, 0), 'fit', (1, .85, .5), tipo='c', lum=True)
    for x, z in ((3., 2.2), (13., 2.2), (13.2, 9.), (4., 11.)):
        candelabro(c, x, z)
    for x in (4.2, 9.2, 14.2):
        corrente(c, x, .5, 2.6, 4.6)
    for z in (2.2, 12.8):
        estandarte(c, 'x', z, 1.1, 1., 2.6, (.35, .12, .5))
    return c


@area('Passagens secretas do dormitório', 7, ESCURO)
def _(ac):
    c = Cena(ac, 19, 16, 11, amb=0.52, tom=(.9, .95, 1.1)); T = '16_01_wall_renga'
    for x, z in ((3, 1), (9.6, 1), (16, 1), (1, 7), (1, 13), (8.2, 8)):
        c.luz(x, 2.2, z, (1, .6, .28), 5, 1.1)
    c.sala('16_01_wall_renga2', T, 3.4, 1.5, 1.5, corp=(1.3, 1.3, 1.35), corw=(1.4, 1.35, 1.35))
    # labirinto baixo, para enxergar quem anda por dentro
    for a in ((4., 3.4, 8., .7), (4., 3.4, .7, 4.4), (4., 10.2, .7, 3.4), (4., 10.2, 5.6, .7), (8.9, 6.6, .7, 3.8), (8.9, 6.6, 5., .7), (13.2, 3.4, .7, 3.8), (13.2, 9.6, .7, 3.4), (8.6, 13., 5.3, .7)):
        c.caixa(*a, 1.5, '16_01_wall_renga2', T, cor=(1.3, 1.25, 1.3), passo=1.4, esc=1.5)
    for x in (3, 9.6, 16):
        c.tocha(x, 2., .32)
    for z in (7, 13):
        c.tocha(.32, 2., z)
    c.arco('z', 6.2, 1.5, 2.3, '16_01_danro1', (1.2, 1.2, 1.2)); c.arco('x', 3.4, 1.5, 2.3, '16_01_danro1', (1.2, 1.2, 1.2)); c.arco('z', 12.8, 1.5, 2.3, '16_01_danro1', (1.2, 1.2, 1.2)); olho_wdjat(c, 'x', 10, 1.7, 1.1, prof=.1)
    c.caixa(8.2, 7.6, .3, .8, .02, None, cor=(.1, .1, .1), bloq=False, sombra=False); entulho(c, (6.2, 8.6), (11.4, 11.2), (16., 5.4), (2.2, 14.8), (6.6, 5.6)); c.caixote(17.6, 1., .8); c.caixote(10.4, 4.7, .7); c.caixote(5.4, 14.4, .8); c.peca('armario_velho', 17.4, 14.8, 0, 1, 1.2, cor=(1.8, 1.7, 1.6))
    for x, z in ((6., 4.2), (9.8, 8.), (12.4, 12.4), (15.2, 8.6), (2., 9.)):
        for i in range(3):
            vela(c, x + i * .2, z + (i % 2) * .18, 0, .16 + .08 * i)
    for x, z in ((4.3, .4), (11.2, .4), (17.6, .4)):
        corrente(c, x, z, 1.8, 3.3)
    c.quadro('z', 'hieroglifos', 8., .5, 1.8, 2.4, .08, (.6, .7, .98)); c.quadro('x', 'hieroglifos', 12., .5, 1.6, 2.4, .08, (.6, .7, .98))
    for x, z in ((4.3, 5.6), (13.5, 4.6), (9.2, 7.6)):
        c.caixa(x - .25, z, .5, .5, .12, 'pedra_lisa', y=1.5, bloq=False, sombra=False); c.brilho(x, 1.9, z + .25, .5, (255, 150, 60), 200)
    estatua(c, 16.8, 14.6, 1.8, (.9, .9, 1)); bau(c, 2., 13.2, 1.1, .65)
    return c


@area('Laboratório secreto do Banner', 7, ESCURO)
def _(ac):
    c = Cena(ac, 16, 13, 7.4, amb=0.56, tom=(.88, 1, .95)); c.luz(4, 2, 6, (.35, 1, .55), 6.5, 1.); c.luz(3, 2.4, 1, (1, .65, .3), 5, .9); c.luz(11, 2.4, 1, (1, .65, .3), 5, .9)
    c.sala('16_01_wall_renga2', '16_01_wall_renga', 4., 1.5, 1.5, corp=(1.3, 1.3, 1.3), corw=(1.4, 1.35, 1.3))
    # circulo de transmutacao
    circulo(c, 4.6, 6.4, 3.2, (90, 230, 130), .03)
    c.cil(4.6, 6.4, .55, .5, None, '11_01_chair01', y=.2, n=12, r2=.75, corl=(.6, .6, .65)); c.cil(4.6, 6.4, .66, .02, None, None, y=.66, n=12, cor=(.3, 1, .4), bloq=False, sombra=False, lum=True); c.brilho(4.6, 1., 6.4, 1.2, (90, 255, 130), 150)
    for i in range(3):
        c.estante(4.6 + i * 2.1, .03, 'z', 2., 2.6, .45, mad='02_06_wood_01', cor=(1.5, 1.4, 1.3), cheia=.8)
    for z in (1.4, 9.8):
        c.caixa(.1, z, .9, 2.4, .8, '16_01_wall_wood', '16_01_wall_wood2', cor=(1.4, 1.3, 1.2)); vidros(c, .2, z + .2, .8, 4, .7); vidros(c, .2, z + 1., .8, 4, .7); vidros(c, .2, z + 1.7, .8, 4, .7)
    # tubos de vidro com homunculos
    for x in (12., 14.):
        c.cil(x, 2.2, .75, .3, 'f_008', 'f_008', n=12); c.cil(x, 2.2, .6, 2., None, '22_02_wall1', y=.3, n=12, corl=(.3, .9, .6), bloq=False, sombra=False, lum=True); c.cil(x, 2.2, .75, .3, '09_01_wall02', '09_01_wall02', y=2.3, n=12, bloq=False, sombra=False); c.brilho(x + .5, 1.3, 2.7, 1.1, (90, 255, 170), 110)
    c.mesa(9.6, 5.6, 2.6, 1.3, .7, '16_01_wall_wood'); vidros(c, 9.8, 5.9, .7, 6, 2.2); c.caixa(10., 9.6, 1.6, .9, .6, '16_01_wall_wood', '16_01_desk1', cor=(1.4, 1.3, 1.2)); c.peca('livros', 8., 11.6, 0, 0, .8); c.tocha(3, 2.4, .3); c.tocha(11, 3.3, .3)
    for x in (12., 14.):
        c.placa('fumaca', x, .5, 2.4, .9, 1.7, (.25, .55, .4), 'h'); c.cil(x, 2.2, .77, .1, None, 'ouro', y=.3, n=12, bloq=False, sombra=False)
        for q in (-.3, .3):
            c.caixa(x + q - .05, .1, .1, 1.6, .1, 'metal_escuro', y=2.7, bloq=False, sombra=False)
    c.quadro('x', 'circulo_magico', 6., 1.1, 1.8, 1.8, .06, (.5, .8, .6), tipo='o', moldura='madeira_velha')
    for x, z in ((9.7, 6.5), (11.4, 6.4)):
        c.quad('livro_aberto', (x, .71, z + .3), (x + .4, .71, z + .3), (x + .4, .71, z), (x, .71, z), (0, 1, 0), 'fit')
    vela(c, 12., 5.8, .7); vela(c, 9.75, 5.75, .7); globo(c, .5, 3.4, .8); c.cil(14.6, 6., .34, .85, 'madeira', 'barril', n=12); c.cil(14.8, 6.8, .34, .85, 'madeira', 'barril', n=12)
    for i, k in enumerate(((.4, .9, .5), (.9, .5, .3), (.5, .5, 1))):
        c.cil(13.4 + i * .6, 11.8, .2, .3, None, None, n=8, bloq=False, cor=(.3, .3, .34)); c.cil(13.4 + i * .6, 11.8, .18, .7, None, None, y=.3, n=8, r2=.05, cor=k, bloq=False, sombra=False, lum=True)
    c.bloq(13.1, 11.5, 14.9, 12.1); c.placa('teia', .5, 3., .5, 1.4, 1.4, pe=False)
    return c


@area('Câmara do caixão do Banner', 7, ESCURO)
def _(ac):
    c = Cena(ac, 14, 12, 7, amb=0.5, tom=(.9, .92, 1.1)); c.luz(5.6, 2.6, 5.6, (.5, .9, .8), 6, .9); T = '16_01_wall_renga'
    for x, z in ((3, 1), (9, 1), (1, 9.4)):
        c.luz(x, 2.4, z, (1, .6, .28), 4.6, 1.)
    c.sala('16_01_wall_renga2', T, 4., 1.5, 1.5, corp=(1.3, 1.3, 1.4), corw=(1.4, 1.35, 1.4))
    c.cil(5.6, 5.6, 3., .25, '16_01_jimen2', '16_01_danro1', n=22, cor=(1.2, 1.2, 1.25), bloq=False); c.anda(3.6, 3.6, 7.6, 7.6, 1, .25)
    c.caixa(4.2, 4.8, 2.9, 1.6, .5, '16_01_danro1', '16_01_danro2', y=.25, cor=(1.2, 1.2, 1.2), sombra=False); c.caixa(4.4, 4.95, 2.5, 1.3, .55, '16_01_danro2', 'ouro', y=.75, corl=BR, bloq=False, sombra=False); c.caixa(4.6, 5.1, 2.1, 1., .02, None, y=1.3, cor=(.1, .08, .1), bloq=False, sombra=False)
    c.quad('02_07_seihuku_white', (4.65, 1.33, 6.), (6.65, 1.33, 6.), (6.65, 1.33, 5.2), (4.65, 1.33, 5.2), (0, 1, 0), (0, .1, 1, .9), (1, 1, .9), tipo='c'); c.brilho(5.6, 1.7, 5.6, 1.4, (120, 255, 220), 110)
    c.caixa(7.6, 6.6, 2.7, .3, 1.2, '16_01_danro2', cor=(1.1, 1.1, 1.1))
    for x, z in ((2.6, 2.6), (8.6, 2.6), (2.6, 8.8), (8.8, 9.2)):
        c.cil(x, z, .18, 1., 'ouro', 'ouro', n=8, r2=.26, cor=BR, corl=BR); c.brilho(x, 1.3, z, .6, (255, 170, 80), 220)
    c.tocha(3, 2.4, .3); c.tocha(9, 2.4, .3); c.tocha(.3, 2.4, 9.4); olho_wdjat(c, 'z', 6, 2.6, 1.4); c.estante(.05, 4., 'x', 2.4, 2.6, .5, mad='02_06_wood_01', cor=(1.5, 1.4, 1.3), cheia=.7); c.caixa(11.4, 1., 1.4, .8, .7, '16_01_wall_wood', '16_01_desk1', cor=(1.4, 1.2, 1.1)); vidros(c, 11.5, 1.1, .7, 6, 1.2); c.peca('livros', 11.6, 10.6, 0, 0, .7)
    circulo(c, 5.6, 5.6, 2.9, (90, 210, 180), .27)
    for x in (4., 8.):
        c.quadro('z', 'hieroglifos', x, .5, 1.7, 2.8, .08, (.6, .7, .98))
    c.quadro('x', 'hieroglifos', 8.2, .5, 1.7, 2.6, .08, (.6, .7, .98)); estatua(c, 1.2, 1.4, 2., (.9, .9, 1)); estatua(c, 11.8, 5., 2., (.9, .9, 1))
    for x, z in ((3.4, 9.6), (9.4, 7.4), (10.8, 3.4)):
        for i in range(4):
            vela(c, x + (i % 2) * .24, z + i // 2 * .22, 0, .14 + .07 * i)
    corrente(c, 1.4, .4, 2.4, 3.9); corrente(c, 11., .4, 2.4, 3.9); bau(c, 11.8, 9.6, 1.1, .65); c.placa('teia', .5, 3., .5, 1.4, 1.4, pe=False)
    return c


@area('Duelo contra Amnael', 7, ESCURO)
def _(ac):
    c = Cena(ac, 19, 17, amb=0.5, tom=(1.05, .9, .85)); c.luz(9, 3, 8.5, (1, .45, .2), 8, .9); c.luz(2, 3, 8.5, (1, .75, .3), 6, 1.); T = '16_01_wall_renga'
    for x in (3.6, 9.5, 15.4):
        c.luz(x, 3, 1.2, (1, .5, .2), 5, 1.)
    c.sala('16_01_jimen2', T, 5.2, 2., 1.5, corp=(1.1, .95, .9), corw=(1.5, 1.3, 1.2))
    n = 32
    for r, w in ((5.6, .16), (5.2, .07), (2., .1)):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            c.quad(None, (9 + r * math.cos(a), .03, 8.5 + r * math.sin(a)), (9 + r * math.cos(b), .03, 8.5 + r * math.sin(b)), (9 + (r - w) * math.cos(b), .03, 8.5 + (r - w) * math.sin(b)), (9 + (r - w) * math.cos(a), .03, 8.5 + (r - w) * math.sin(a)), (0, 1, 0), cor=(1, .35, .15), lum=True)
    for i in range(5):
        a, b = 2 * math.pi / 5 * i, 2 * math.pi / 5 * (i + 2)
        p, q = (9 + 5.2 * math.cos(a), 8.5 + 5.2 * math.sin(a)), (9 + 5.2 * math.cos(b), 8.5 + 5.2 * math.sin(b)); dx, dz = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dz); ex, ez = -dz / L * .05, dx / L * .05
        c.quad(None, (p[0] - ex, .03, p[1] - ez), (q[0] - ex, .03, q[1] - ez), (q[0] + ex, .03, q[1] + ez), (p[0] + ex, .03, p[1] + ez), (0, 1, 0), cor=(1, .35, .15), lum=True); c.brilho(p[0], .3, p[1], .7, (255, 110, 40), 200)
    c.campo(7.4, 5.4, 3.2, 6.2, (1.8, 1.6, 1.4), .05)
    # o altar do Sol e as estatuas
    c.caixa(.2, 6.4, 1.6, 4.2, .9, '16_01_danro1', '16_01_danro2', cor=(1.2, 1.1, 1)); c.cil(.9, 8.5, .5, .5, 'ouro', 'ouro', y=.9, n=12, r2=.7, cor=BR, corl=BR, bloq=False, sombra=False); c.brilho(1.2, 1.9, 8.5, 1.6, (255, 200, 80), 220)
    olho_wdjat(c, 'x', 8.5, 3.5, 2.); 
    for x in (3.6, 9.5, 15.4):
        c.tocha(x, 2.8, .32)
    for x, z in ((3., 3.), (15.4, 3.), (3., 14.2), (15.4, 14.2)):
        estatua(c, x, z, 2.4, (1.1, .95, .85))
    for x in (6.5, 12.5):
        c.pilar_quad(x - .4, 0, .8, 5.2, T, (1.5, 1.3, 1.2))
    c.estante(17.4 - 1.2, .03, 'z', 2.2, 2.8, .45, mad='02_06_wood_01', cor=(1.5, 1.4, 1.3), cheia=.8); vidros(c, .3, 6.7, .9, 4, .9)
    circulo(c, 9, 8.5, 5.1, (190, 70, 40), .025)
    for x in (1.6, 8., 11., 14.):
        c.quadro('z', 'hieroglifos', x, .5, 1.4, 3.4, .08, (.72, .66, .72))
    for z in (4.4, 12.6):
        c.quadro('x', 'hieroglifos', z, .5, 1.8, 3.4, .08, (.72, .66, .72)); candelabro(c, 1.2, z + (1.4 if z < 8 else -1.6))
    for x, z in ((5.8, 2.4), (13.2, 2.6), (5.4, 14.8), (13., 14.6)):
        c.cil(x, z, .28, .85, 'metal_escuro', 'pedra_lisa', n=8, r2=.42, cor=(1, .85, .75)); c.chama(x, .85, z, .8); c.brilho(x, 1.3, z, .9, (255, 140, 50), 150)
    for x in (4.9, 14.):
        corrente(c, x, .4, 3., 5.1)
    return c


# ================================================================ FLORESTA (8)
def mata(ac, w, d, pz=None, piso='grass_003', trilha='ground_03', **k):
    c = Cena(ac, w, d, pz, **k)
    c.chao(piso, esc=3., passo=3 if not k else 1.5)
    c.saida(piso)
    return c


def caminho(c, pts, larg=1.7, tex='trilha', y=.012):
    """trilha de terra que liga os pontos, com pedrinhas na beira"""
    c.trilha(pts, larg, tex, y)
    P = c.trilhas[-1][0]
    for _ in range(int(len(P) * .5)):
        i = c.R.randrange(1, len(P))
        d = P[i] - P[i - 1]
        d = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6) * c.R.choice((-1, 1)) * larg * c.R.uniform(.56, .7)
        x, z = P[i] + d
        if .4 < x < c.w - .4 and .4 < z < c.d - .4:
            c.pedra(x, z, c.R.uniform(.07, .14), .1, 'rocha', (1.1, 1.08, 1.02), bloq=False)


def queda(c, lado, p, w, h, prof=.2, cor=(215, 240, 255, 190)):
    """queda d'agua em tres lencois, com espuma e nevoa na base"""
    if cor[2] < 100:      # queda de lava
        c.quad('lava', (prof, -.05, p + w / 2), (prof, -.05, p - w / 2), (prof - .5, h, p - w / 2), (prof - .5, h, p + w / 2), (1, 0, 0), (0, 0, w / 2, h / 2), lum=True)
        for i in range(5):
            c.brilho(prof + .4, h * i / 5 + .3, p, w * .8, (255, 110, 30), 120)
        return
    for q, k, l in ((0, 255, 1.), (.14, 200, .8), (.26, 150, .5)):
        a, b = p + w / 2 * l, p - w / 2 * l
        u = 1
        if lado == 'x':
            c.quad('queda', (prof + q, -.05, a), (prof + q, -.05, b), (prof + q - .5, h, b), (prof + q - .5, h, a), (1, 0, 0), (0, q, 1, h / 3.2 + q), tipo='c', cor=(1, 1, 1), corm=(255, 255, 255, k), lum=True)
        else:
            c.quad('queda', (b, -.05, prof + q), (a, -.05, prof + q), (a, h, prof + q - .5), (b, h, prof + q - .5), (0, 0, 1), (0, q, 1, h / 3.2 + q), tipo='c', cor=(1, 1, 1), corm=(255, 255, 255, k), lum=True)
    n = max(3, round(w * 1.8))
    for i in range(n):
        t = p + (i - (n - 1) / 2) * w / n
        a = (prof + .75, .14, t) if lado == 'x' else (t, .14, prof + .75)
        c.brilho(*a, .75, (190, 220, 235), 105); c.vapor(a[0], .7, a[2], 1.1, (170, 195, 210), 60)


def lagoa(c, x, z, r, rz=None, cor=(.2, .6, .75), margem='19_01_wall', n=24, y=.05, pedras=True):
    """lago redondo cercado de pedras"""
    rz = rz or r
    q = max(r, rz) - min(r, rz)
    c.trilhas.append((np.array([[x - q * (r > rz), z - q * (rz > r)], [x + q * (r > rz), z + q * (rz > r)]]), min(r, rz) + .75))      # nada nasce na agua
    P = [(x + r * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
    T, V = [], []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        T.append([(x, y, z), (b[0], y, b[1]), (a[0], y, a[1])]); V.append([(x / 3, z / 3), (b[0] / 3, b[1] / 3), (a[0] / 3, a[1] / 3)])
    c.tris('agua_p', T, V, cor)
    c.tris('06_01_water01', [[(p[0], y + .02, p[2]) for p in t] for t in T], V, tipo='a', corm=(120, 210, 210, 100))
    for i in range(-20, 21):
        for j in range(-20, 21):
            a, b = x + i * .5, z + j * .5
            if ((a - x) / r) ** 2 + ((b - z) / rz) ** 2 < .9 and 0 < a < c.w - .5 and 0 < b < c.d - .5:
                c.anda(a - .24, b - .24, a + .24, b + .24, 0)
    if pedras:
        m = max(9, round(math.pi * (r + rz) / .74))
        for i in range(m):
            t = 2 * math.pi * (i + c.R.uniform(-.2, .2)) / m
            e = c.R.uniform(.36, .52) if i % 3 else c.R.uniform(.24, .31)
            a, b = x + (r + e * .3) * math.cos(t), z + (rz + e * .3) * math.sin(t)
            if .3 < a < c.w - .3 and .3 < b < c.d - .3:
                c.pedra(a, b, e, e * c.R.uniform(.75, 1.15), margem, (1.12, 1.08, 1.), musgo=.3)


@area('Floresta profunda', 8, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 9.4, amb=.86, tom=(.9, 1., .9))
    c.chao('grass_003', esc=3., passo=1.5, cor=(.8, .88, .78)); c.saida('grass_003', cor=(.8, .88, .78)); c.moldura(0, '', fundo=1.)
    c.trilha([(21, 9.4), (16.5, 9.6), (12.6, 7.4), (8.4, 8.), (5., 11.6), (0, 12.8)], 1.8, cor=(.84, .86, .8)); c.clareira(9.2, 8., 3., 2.4, cor=(.84, .86, .8))
    A = [(1.2, 1., 1.6, 'folha'), (3.2, .8, 1.4, 'pinho'), (5.2, 1.6, 1.65, 'folha'), (7.4, .8, 1.5, 'pinho'), (9.6, 1.4, 1.7, 'folha'), (11.8, .8, 1.45, 'pinho'), (13.8, 1.6, 1.6, 'folha'), (16., .9, 1.5, 'pinho'), (18.2, 1.6, 1.65, 'folha'), (20.2, 1., 1.4, 'pinho'),
         (.9, 3.6, 1.45, 'pinho'), (3.4, 3.9, 1.55, 'folha'), (1.4, 6.4, 1.6, 'folha'), (.9, 9.2, 1.35, 'pinho'), (6.6, 3.8, 1.25, 'pinho'), (12., 3.6, 1.35, 'pinho'), (16.2, 4., 1.4, 'folha'), (19.8, 4.2, 1.45, 'pinho'), (19.4, 6.8, 1.2, 'folha'),
         (2.2, 15.4, 1.3, 'folha'), (4.8, 16.8, 1.25, 'pinho'), (7.8, 15.4, 1.35, 'folha'), (10.6, 16.9, 1.3, 'pinho'), (13., 15.6, 1.35, 'folha'), (15.8, 16.7, 1.25, 'pinho'), (18., 15.4, 1.35, 'folha'), (20.1, 13., 1.25, 'pinho'), (16.2, 12.6, 1.2, 'folha')]
    for x, z, e, t in A:
        c.arvore(x, z, 0, e, t, (.92, .97, .9))
    tronco_caido(c, (6.4, .3, 10.2), (9.6, .34, 11.4), .36)
    for x, z, e in ((6.1, 10.9, 1.2), (6.5, 11.2, .85), (9.9, 10.7, 1.1), (13.6, 6., 1.2), (13.9, 6.4, .8), (4.2, 8.6, 1.), (14.6, 11.4, 1.2), (14.2, 11.6, .8)):
        cogumelo(c, x, z, e, (.85, .2, .15) if e > 1 else (.8, .55, .25))
    for x, z, r in ((5.4, 5.8, .85), (6.2, 6.4, .4), (14.6, 5.4, .7), (18.2, 11.8, .75), (17.5, 12.3, .35), (3.2, 9.8, .5)):
        c.pedra(x, z, r, r * .95, cor=(.9, .95, .85), musgo=1.)
    for x, z, e in ((2.6, 7.6, 1.1), (4.8, 4.8, 1.), (8.2, 4.8, 1.05), (10.2, 4.6, .9), (15.4, 6.6, 1.05), (17.8, 7.8, .95), (13.2, 12.2, 1.05), (9., 13.6, 1.1), (3.4, 13.8, 1.05), (17.4, 10.9, .95), (6., 14., .95), (18.8, 9., .85), (11.4, 10.6, .9)):
        c.samambaia(x, z, 0, e)
    for x, z, e in ((14.2, 3.4, 1.2), (9.4, 3.6, 1.15), (2.4, 11.2, 1.1), (18., 5.4, 1.1), (10.2, 14.8, 1.2), (14.8, 14.2, 1.15), (19., 14.2, 1.1)):
        c.moita(x, z, 0, e, (.9, .97, .88))
    for x, z in ((7.4, 6.2), (11.2, 9.8), (12.8, 9.2), (15.8, 8.2), (4., 6.9)):
        c.florada(x, z, 0, .6, c.R.choice(('azul', 'rosa')))
    for x, z, w in ((8.4, 7.2, 1.9), (11.2, 8.6, 1.5), (5.4, 9.4, 1.4)):      # sol entre as copas
        facho(c, x, 0, z, w, 5., (.34, .36, .24))
    c.semear(.6, .6, 20.4, 17.4, 60)
    for x, z, e in ((5.8, 5.4, 1.3), (3., 6.4, 1.35), (13.8, 11., 1.3), (17.4, 9., 1.25), (15., 7.4, 1.2), (7., 13.2, 1.3), (12.4, 13.6, 1.2), (1.2, 13.8, 1.3), (16.8, 14.6, 1.3), (20., 10.8, 1.1)):
        c.samambaia(x, z, 0, e)
    for x, z, e, t in ((3.4, 13.4, 1.15, 'pinho'), (14.2, 17.2, 1.1, 'folha'), (18.2, 17., 1.15, 'pinho'), (1., 17., 1.2, 'pinho'), (14.2, 9.9, .0, ''), (6.4, 17.2, 1.1, 'folha')):
        if e:
            c.arvore(x, z, 0, e, t, (.92, .97, .9))
    return c


@area('Cachoeira do Damon', 8, FORA)
def _(ac):
    c = mata(ac, 20, 17, 10.6)
    c.rocha('x', 6.4, topo='grass_003', cor=(1.1, 1.1, 1.05)); c.rocha('z', 5.2, topo='grass_003', cor=(1.1, 1.1, 1.05), a=0); c.moldura(0, '')
    c.saida('grass_003')
    lagoa(c, 3.4, 6.6, 4., 4.); queda(c, 'x', 6.6, 3.4, 6., .35)
    c.pedra(1.2, 4.2, 1.1, 1.9, bloq=False); c.pedra(1.2, 9., 1.2, 2.1, bloq=False)
    # a pedra onde o Damon treina
    c.pedra(4.2, 6.6, 1.15, .75, cor=(1.12, 1.08, 1.), musgo=.25); c.cil(4.2, 6.6, .62, .06, 'rocha', 'rocha', y=.7, n=12, bloq=False, sombra=False); 
    caminho(c, [(20, 10.6), (14, 10.6), (9., 8.4)])
    casa(c, 13., 1.9, 3., 2.2, 2., 'madeira', 'telhado', 'madeira_escura', andares=1, cort=(.62, .5, .34))
    c.quad('madeira_escura', (13.7, .28, 4.16), (14.5, .28, 4.16), (14.5, 1.75, 4.16), (13.7, 1.75, 4.16), (0, 0, 1), 'fit'); c.caixa(13.5, 4.1, 1.2, .5, .2, 'pedra_lisa', bloq=False)
    for i in range(3):      # lenha empilhada
        c.cil(16.5, 3. + i * .34, .16, .9, 'anel_tronco', 'casca', n=8, uvt='fit', bloq=i == 1)
    c.clareira(10.8, 5.4, 2.3); fogueira(c, 10.6, 5.2, .72); tora(c, (9.4, .22, 6.7), (11.4, .22, 7.), .22); tora(c, (12.2, .2, 4.4), (12.4, .2, 5.9), .2)
    c.bosque(8., 13., 19., 16.4, 16, esc=(1.2, 1.9)); c.bosque(16., 1.4, 19.4, 7., 10, esc=(1.3, 2.)); c.bosque(.8, 12.4, 6., 16.4, 9, esc=(1.2, 1.8)); c.pedra(7.6, 12., .7); c.pedra(12.8, 7.8, .5)
    for a, b, t in ((6.8, 3.2, 1.), (7.6, 8.6, .9), (6.4, 10.4, 1.), (12., 1.2, 1.1)):
        c.moita(a, b, 0, t)
    for z in (2.4, 11.2):
        c.quad('hera', (.75, 1., z + 1.2), (.75, 1., z - 1.2), (.35, 5., z - 1.2), (.35, 5., z + 1.2), (1, 0, 0), (0, 0, 2.2, 4), tipo='c')
    for x in (6., 16.4):
        c.quad('hera', (x - 1.2, 1., .75), (x + 1.2, 1., .75), (x + 1.2, 4.4, .35), (x - 1.2, 4.4, .35), (0, 0, 1), (0, 0, 2.2, 3.4), tipo='c')
    c.semear(.6, .6, c.w - .6, c.d - .6, 44, e=(.6, 1.1))
    sub_mata(c, 10)
    return c


@area('Lago da cachoeira do Damon', 8, FORA)
def _(ac):
    c = mata(ac, 21, 18, 13)
    c.rocha('z', 4.4, topo='grass_003', cor=(1.1, 1.1, 1.05)); c.moldura(0, ''); c.saida('grass_003')
    lagoa(c, 8.6, 5.8, 6.4, 5., n=30); queda(c, 'z', 6., 2.4, 4.1, .35); queda(c, 'z', 9.6, 1.4, 4.1, .35)
    c.pedra(8., 1.3, 1., 1.5, bloq=False); c.pedra(3.6, 1.3, 1.1, 1.8, bloq=False); c.pedra(11.6, 1.2, 1.1, 1.6, bloq=False)
    barco(c, 11.6, 6.8, .06)
    for x, z in ((6.4, 7.8), (7.6, 9.), (5., 4.8)):
        c.cil(x, z, .42, .02, None, None, y=.08, n=10, cor=(.3, .7, .3), bloq=False, sombra=False); c.cil(x + .1, z, .12, .14, None, None, y=.1, r2=.2, n=6, corl=(1, .7, .85), bloq=False, sombra=False)
    caminho(c, [(21, 13), (14., 13.), (6, 13.6), (1.6, 11.6)])
    c.chao('deque', 8.6, 8.6, 10., 11.8, .16, 1.4)
    for x, z in ((8.7, 8.7), (9.9, 8.7), (8.7, 10.8), (9.9, 10.8)):
        c.cil(x, z, .1, .5, '02_06_wood_01', '02_06_wood_01', n=6, sombra=False, bloq=False)
    c.bosque(16., 1.6, 20.4, 10.8, 16, esc=(1.3, 2.)); c.bosque(1., 15., 20., 17.4, 18, esc=(1.2, 1.8)); c.bosque(.6, 1.6, 1.9, 9., 6, esc=(1.3, 1.9)); c.caixa(12., 14.2, 2.2, .5, .4, '02_06_wood_02', '02_06_wood_02')
    for x in (2., 15.):
        c.quad('hera', (x - 1.2, .8, .7), (x + 1.2, .8, .7), (x + 1.2, 3.6, .35), (x - 1.2, 3.6, .35), (0, 0, 1), (0, 0, 2.2, 3), tipo='c')
    for x, z in ((2.4, 9.6), (3.4, 11.), (12.6, 11.2), (14.6, 9.)):
        for k in range(3):
            c.tufo(x + k * .3, z + (k % 2) * .3, 0, 1.4)
    c.semear(.6, .6, c.w - .6, c.d - .6, 44, e=(.6, 1.1))
    c.semear(.8, .8, c.w - .8, c.d - .8, 12, tipo='flores', e=(.5, .8))
    sub_mata(c, 10)
    return c


@area('Montanha de treino do Damon', 8, FORA)
def _(ac):
    c = mata(ac, 19, 17, 11.4)
    R = dict(cor=(1.15, 1.1, 1.))
    c.rocha('x', 7.2, topo='grass_003', **R); c.rocha('z', 6., topo='grass_003', **R); c.moldura(0, ''); c.saida('grass_003')
    # patamares de pedra ligados por rampas
    c.caixa(0, 0, 9.4, 7., 1.6, 'grass_003', '19_01_wall', topo_y=True, sombra=False, passo=1.5, corl=(1.1, 1.05, 1.), esc=2.5); c.caixa(0, 0, 4.4, 4., 1.5, 'ground_03', '19_01_wall', y=1.6, sombra=False, passo=1.5, corl=(1.1, 1.05, 1.), esc=2.5)
    c.degraus(9.4, 3., 3.4, 2.2, 1.6, 7, 'x', '19_01_wall', (1.2, 1.15, 1.05), sobe=-1); c.bloq(9.1, 0, 9.7, 3.); c.bloq(9.1, 5.2, 9.7, 7.3); c.bloq(0, 6.7, 9.5, 7.3); c.bloq(0, 0, 4.7, 4.3)
    for i, z in enumerate((.6, 2., 3.4, 4.8, 6.2)):
        c.pedra(9.5, z, .5, .6, y=1.3, bloq=False) if not 2.8 < z < 5.4 else None
    # bonecos de treino e troncos pendurados
    for x, z in ((5.8, 2.), (7.4, 1.6)):
        c.cil(x, z, .12, 1.3, '02_06_wood_02', '02_06_wood_02', y=1.6, n=7, bloq=True); c.caixa(x - .5, z - .06, 1., .12, .12, '02_06_wood_01', y=2.5, bloq=False, sombra=False); c.cil(x, z, .2, .28, '20_01_jimen', '20_01_jimen', y=2.9, n=8, bloq=False, sombra=False); c.cil(x, z, .26, .5, '20_01_jimen', '20_01_jimen', y=2., n=8, bloq=False, sombra=False)
    for x, z in ((12., 6.4), (14.6, 6.4)):
        c.caixa(x, z, .2, .2, 2.6, '02_06_wood_01'); 
    c.caixa(12., 6.4, 2.8, .2, .2, '02_06_wood_01', y=2.5, bloq=False, sombra=False); c.caixa(12.9, 6.2, 1., .6, .6, '02_06_wood_02', y=1., bloq=False, sombra=False)
    for x in (13., 13.8):
        c.caixa(x, 6.48, .04, .04, 1., None, y=1.6, cor=(.6, .5, .35), bloq=False, sombra=False)
    caminho(c, [(19, 11.4), (14.6, 10.8), (12.4, 4.2)]); caminho(c, [(14, 11), (6, 11.4), (3., 9.4)])
    c.cil(4.4, 10.6, 1.5, .06, '19_01_wall', '19_01_wall', n=12, bloq=False, cor=(1.2, 1.15, 1.05))
    for x, z, r in ((1.4, 8.8, .9), (8.6, 9., .6), (16.4, 8.6, .8), (2., 14.6, .8), (11.4, 14.8, .6)):
        c.pedra(x, z, r, **R)
    c.bosque(13., 1.4, 18.4, 4.6, 8, esc=(1.2, 1.9)); c.bosque(3., 13.6, 18., 16.4, 13, esc=(1.1, 1.7)); c.bosque(1., .8, 3.8, 3.4, 4, esc=(1., 1.5), y=3.1, bloq=False)
    for z in (9., 13.6):
        c.quad('hera', (.75, 1., z + 1.2), (.75, 1., z - 1.2), (.35, 5.6, z - 1.2), (.35, 5.6, z + 1.2), (1, 0, 0), (0, 0, 2.2, 4.4), tipo='c')
    for i in range(4):      # pesos e troncos de treino
        c.cil(7.2 + i * .62, 5.6, .26, .5 + .12 * i, 'anel_tronco', 'casca', y=1.6, n=9, uvt='fit', bloq=False)
    c.pedra(6.2, 9., .5); c.caixote(4., 8.2, .6); c.semear(5., .6, 9., 6.4, 12, 1.6)
    c.semear(.6, .6, c.w - .6, c.d - .6, 40, e=(.6, 1.1))
    c.semear(.8, .8, c.w - .8, c.d - .8, 8, tipo='flores', e=(.5, .8))
    sub_mata(c, 9)
    return c


RUI = '16_01_danro1'


def tronco_coluna(c, x, z, h, r=.42, cor=(1.15, 1.12, 1.)):
    """coluna antiga: inteira com capitel, ou quebrada no alto"""
    cor = np.array(cor, float)
    if h > 2.6:
        c.coluna(x, z, r * .85, h + .45, 'pedra_lisa', cor)
        c.quad('hera', (x - r, .2, z + r * 1.05), (x + r, .2, z + r * 1.05), (x + r, h * .7, z + r * 1.05), (x - r, h * .7, z + r * 1.05), (0, 0, 1), (0, 0, 1, 2), tipo='c') if c.R.random() < .5 and cor[0] < 1.28 and cor[2] > .85 else None
        return
    c.bloco(x - r * 1.4, z - r * 1.4, r * 2.8, r * 2.8, .22, 'pedra_lisa', cor=cor, bloq=True, sombra=True)
    c.cil(x, z, r, h - .15, None, 'marmore_branco', y=.22, n=12, cor=cor * .95, bloq=False, sombra=False)
    c.cil(x, z, r, .22, 'pedra_lisa', 'pedra_lisa', y=.07 + h, n=12, r2=r * .55, cor=cor * .9, bloq=False, sombra=False)
    c.pedra(x + r * 1.8, z + r * 1.3, r * .5, tex='pedra_lisa', cor=cor, bloq=False)


@area('Ruínas antigas da Academia', 8, FORA)
def _(ac):
    c = mata(ac, 21, 18, 10)
    c.moldura(0, '', fundo=1.)
    c.chao('16_01_jimen2', 4., 3.6, 15., 14., .02, 2., (1.1, 1.1, 1.), passo=3); caminho(c, [(21, 10), (14, 10)])
    for i, (x, h) in enumerate(((5., 3.2), (7.6, 3.2), (10.2, 1.5), (12.8, 3.2))):
        tronco_coluna(c, x, 4.6, h)
    for x, h in ((5., 1.1), (7.6, 2.), (12.8, 1.6)):
        tronco_coluna(c, x, 13., h)
    c.caixa(4.5, 4.1, 3.7, 1., .45, RUI, y=3.67, cor=(1.15, 1.12, 1), bloq=False, sombra=False)
    # coluna tombada
    for i in range(3):
        c.cil(10.4 + i * .05, 12.4, .01, .01, None, None, bloq=False, sombra=False)
    c.caixa(9., 11.8, 3., .8, .75, RUI, cor=(1.1, 1.08, 1)); c.caixa(9., 12.7, .7, .7, .6, RUI, cor=(1.1, 1.08, 1))
    # altar com a estatua
    c.caixa(5.2, 7., 2.8, 3.4, .35, RUI, cor=(1.15, 1.12, 1)); c.caixa(5.6, 7.6, 1.8, 2.2, .35, RUI, y=.35, cor=(1.15, 1.12, 1), bloq=False); estatua(c, 6.5, 8.7, 2.6, (1.1, 1.1, 1.)) 
    for a in ((3., 2.4, 5., .5, 1.1), (3., 2.4, .5, 6., .9), (3., 11., .5, 4., 1.3), (14., 2.6, 3., .5, .7)):
        c.caixa(*a, '16_01_wall_renga2', '16_01_wall_renga', cor=(1.4, 1.4, 1.2))
    c.campo(9.4, 6.4, 2.6, 4.8, (1.4, 1.4, 1.3), .04)
    c.bosque(.8, .6, 20., 2., 14, esc=(1.4, 2.1)); c.bosque(.6, 2.6, 2.4, 17., 14, esc=(1.3, 2.)); c.bosque(5., 15., 20.4, 17.4, 14, esc=(1.1, 1.7)); c.bosque(16., 3., 20.4, 7.6, 8, esc=(1.2, 1.8))
    for x, z, r in ((13.6, 7., .4), (8.6, 14.8, .6), (15.6, 12.4, .6), (14.2, 11.6, .35)):
        c.pedra(x, z, r, tex=RUI, cor=(1.1, 1.1, 1))
    c.quad('circulo_magico', (4.6, .72, 10.6), (8.4, .72, 10.6), (8.4, .72, 6.8), (4.6, .72, 6.8), (0, 1, 0), 'fit', tipo='a', corm=(70, 60, 30, 255))
    for a, b, q in ((3.5, 3.2, 'x'), (3.5, 5.4, 'x'), (3.5, 12.6, 'x')):
        c.quad('hera', (a + .03, 0, b + 1.), (a + .03, 0, b - 1.), (a + .03, 1., b - 1.), (a + .03, 1., b + 1.), (1, 0, 0), (0, 0, 2, 1), tipo='c')
    for x, z in ((4.6, 6.), (10., 9.4), (13.4, 9.6), (8.8, 5.8), (12.2, 13.4)):
        c.tufo(x, z, .02, 1.); c.tufo(x + .3, z + .2, .02, .8)
    c.semear(.6, .6, c.w - .6, c.d - .6, 46, e=(.6, 1.1))
    c.semear(.8, .8, c.w - .8, c.d - .8, 14, tipo='flores', e=(.5, .8))
    sub_mata(c, 9)
    return c


AREIA = (1.15, 1.02, .82)


@area('Entrada das ruínas dos Guardiões', 8, FORA)
def _(ac):
    c = mata(ac, 20, 17, 9)
    T = 'bloco_areia'
    c.rocha('x', 6., topo='grass_003', cor=(1.15, 1.08, .95)); c.moldura(0, ''); c.saida('grass_003')
    c.chao('laje', 5., 6.6, 20, 11.4, .02, 2., (1.2, 1.1, .92), passo=3)
    # fachada de templo escavada na pedra
    c.caixa(0, 3.6, 2.2, 10.8, 4.6, RUI, T, cor=(1.05, .98, .86), esc=1.5); c.caixa(0, 3.2, 2.6, 11.6, .5, RUI, y=4.6, cor=(1.3, 1.18, .95), bloq=False, sombra=False)
    c.quad(None, (2.23, 0, 10.3), (2.23, 0, 7.7), (2.23, 3.3, 7.7), (2.23, 3.3, 10.3), (1, 0, 0), cor=(.03, .025, .02)); 
    for z in (7.2, 10.3):
        c.caixa(2.2, z, .35, .5, 3.6, RUI, cor=(1.3, 1.18, .95), bloq=False, sombra=False)
    c.caixa(2.2, 7.2, .4, 3.6, .4, RUI, y=3.3, cor=(1.3, 1.18, .95), bloq=False, sombra=False); olho_wdjat(c, 'x', 9., 4.05, .8, prof=2.7)
    c.degraus(2.6, 7.4, 1.8, 3.2, .5, 3, 'x', RUI, (1.3, 1.18, .95), sobe=-1)
    for z in (4.6, 13.4):
        c.caixa(2.8, z - 1., 2.2, 2., .7, RUI, cor=(1.3, 1.18, .95)); estatua(c, 3.9, z, 3.4, (1.3, 1.15, .9))
    for x in (7., 10.4, 13.8):
        for z in (6., 12.):
            tronco_coluna(c, x, z, 3.2 if (x, z) not in ((10.4, 12.), (13.8, 6.)) else 1.3, .38, (1.3, 1.18, .95))
    c.bosque(6., .8, 19.4, 4.2, 18, esc=(1.3, 2.)); c.bosque(6., 14., 19.4, 16.4, 13, esc=(1.1, 1.7)); c.pedra(12.4, 13., .5); c.pedra(6., 4.6, .6)
    for z in (5., 13.):
        c.quad('hieroglifos', (2.24, .4, z + .9), (2.24, .4, z - .9), (2.24, 3.9, z - .9), (2.24, 3.9, z + .9), (1, 0, 0), 'fit', (1.05, 1, .92))
    for z in (7., 11.):
        c.cil(3., z, .28, .9, 'metal_escuro', 'pedra_lisa', n=8, r2=.42, cor=(1.2, 1.1, .9)); c.chama(3., .9, z, .8); c.brilho(3., 1.4, z, .9, (255, 150, 60), 170)
    for x, z in ((8.6, 8.), (12.4, 10.8), (16.4, 7.)):
        c.tufo(x, z, .02, .9)
    c.semear(.6, .6, c.w - .6, c.d - .6, 40, e=(.6, 1.1))
    sub_mata(c, 9)
    return c


@area('Pedra com o Olho de Wdjat', 8, FORA)
def _(ac):
    c = mata(ac, 18, 16, 9.6, amb=.86, tom=(.95, 1, .95)); c.luz(5.4, 2.6, 7., (1, .8, .3), 5, .7); c.moldura(0, '', fundo=1.); caminho(c, [(18, 9.6), (12., 9.4), (8.4, 7.4)])
    c.cil(5.6, 6.8, 3.4, .12, '16_01_jimen2', RUI, n=20, cor=(1.1, 1.1, 1), bloq=False, sombra=False)
    c.caixa(3.4, 5., 1.3, 3.8, .4, RUI, cor=(1.15, 1.12, 1)); 
    # o monolito
    P = [(4.55, .4, 8.5), (4.55, .4, 5.3), (4.5, 3.6, 5.5), (4.5, 4.4, 6.6), (4.5, 4.2, 7.6), (4.5, 3.4, 8.4)]
    B = [(3.5, y, z) for _, y, z in P]
    c.tris('19_01_wall', [[P[0], P[i], P[i + 1]] for i in range(1, 5)], [[(q[2] / 2, q[1] / 2) for q in (P[0], P[i], P[i + 1])] for i in range(1, 5)], (1.3, 1.25, 1.1))
    for i in range(6):
        a, b = P[i], P[(i + 1) % 6]
        c.quad('19_01_wall', a, B[i], B[(i + 1) % 6], b, (0, (a[1] + b[1]) / 2 - 2.2, (a[2] + b[2]) / 2 - 6.9), None, (1.1, 1.05, .95), esc=2.)
    olho_wdjat(c, 'x', 6.9, 2.5, 2.6, prof=4.6); c.brilho(4.9, 2.5, 6.9, 1.7, (255, 205, 90), 90)
    for i in range(7):
        a = -1.6 + i * .53
        x, z = 5.6 + 4.3 * math.cos(a), 6.8 + 4.3 * math.sin(a)
        if abs(a) > .3:
            c.caixa(x - .3, z - .3, .6, .6, c.R.uniform(.7, 1.6), RUI, cor=(1.1, 1.08, 1))
    c.bosque(.8, .6, 17., 1.8, 13, esc=(1.4, 2.1)); c.bosque(.6, 2.6, 2.4, 15., 12, esc=(1.4, 2.)); c.bosque(4., 12.6, 17.4, 15.4, 14, esc=(1.1, 1.7)); c.bosque(12.6, 2., 17.4, 7., 10, esc=(1.2, 1.8))
    circulo(c, 5.6, 6.8, 3.2, (150, 115, 40), .14)
    c.quad('hera', (4.6, .4, 8.45), (4.6, .4, 7.6), (4.55, 2.4, 7.6), (4.55, 2.4, 8.45), (1, 0, 0), (0, 0, .8, 2), tipo='c')
    for i in range(4):
        vela(c, 5.2 + (i % 2) * .3, 5.4 + i * .9, .12, .16 + .05 * i)
    c.semear(.6, .6, c.w - .6, c.d - .6, 46, e=(.6, 1.1))
    c.semear(.8, .8, c.w - .8, c.d - .8, 14, tipo='flores', e=(.5, .8))
    sub_mata(c, 10)
    return c


def carta(c, x, y, z, a, cor=(.75, .45, .2), t=.3):
    """carta largada no chao: frente ou verso"""
    ux, uz = math.cos(a) * t, math.sin(a) * t
    vx, vz = -uz * 1.45, ux * 1.45
    q = [(x + i * ux + j * vx, y, z + i * uz + j * vz) for i, j in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))]
    k = c.R.randrange(6)
    if k < 4:
        c.quad('cartas', *q, (0, 1, 0), (k / 4, 0, k / 4 + .25, 1))
    else:
        c.quad('verso_carta', *q, (0, 1, 0), 'fit')


CARTAS = ((.8, .5, .2), (.55, .35, .2), (.2, .55, .4), (.6, .2, .45), (.75, .65, .35), (.35, .4, .7))


@area('Poço das cartas rejeitadas', 8, FORA)
def _(ac):
    c = mata(ac, 18, 16, 9, amb=.84, tom=(.9, .98, 1.)); c.moldura(0, '', fundo=1.); caminho(c, [(18, 9), (12, 9), (7.4, 7.2)])
    T = '16_01_wall_renga'
    c.cil(6.4, 7., 1.75, .95, RUI, T, n=20, cor=(1.2, 1.18, 1.1), corl=(1.4, 1.35, 1.25), esc=1.4); c.cil(6.4, 7., 1.4, .02, None, None, y=.95, n=20, cor=(.03, .035, .05), bloq=False, sombra=False); c.brilho(6.4, 1.1, 7., 1.2, (120, 90, 200), 70)
    for x in (4.55, 8.05):
        c.caixa(x, 6.9, .2, .2, 2.7, '02_06_wood_01', bloq=False, sombra=False)
    c.caixa(4.4, 6.92, 4., .16, .16, '02_06_wood_01', y=2.2, bloq=False, sombra=False)
    c.quad('telhado', (4., 2.6, 8.4), (8.8, 2.6, 8.4), (8.8, 3.5, 7.), (4., 3.5, 7.), (0, 1, .7), None, (.62, .36, .26), esc=1.6); c.quad('telhado', (8.8, 2.6, 5.6), (4., 2.6, 5.6), (4., 3.5, 7.), (8.8, 3.5, 7.), (0, 1, -.7), None, (.62, .36, .26), esc=1.6); c.caixa(6.38, 6.95, .04, .04, 1.2, None, y=1., cor=(.7, .6, .4), bloq=False, sombra=False)
    for i in range(16):
        a = c.R.uniform(0, 6.28); r = c.R.uniform(2.2, 4.2)
        carta(c, 6.4 + r * math.cos(a), .04 + i * .002, 7 + r * math.sin(a), c.R.uniform(0, 6), CARTAS[i % 6])
    for x, z, r in ((3.6, 9.4, .6), (9.6, 5., .5), (4., 4., .7)):
        c.pedra(x, z, r, cor=(1, 1.05, .95))
    c.bosque(.8, .6, 17., 2.6, 17, esc=(1.4, 2.1)); c.bosque(.6, 2.6, 2.2, 15., 11, esc=(1.4, 2.)); c.bosque(4., 12., 17.4, 15.4, 16, esc=(1.1, 1.7)); c.bosque(12.6, 3., 17.4, 6.8, 8, esc=(1.2, 1.8))
    c.cil(6.4, 7., 1.82, .14, None, 'pedra_lisa', y=.86, n=20, cor=(1.05, 1.02, .98), bloq=False, sombra=False)
    c.cil(6.4, 7., .16, .22, None, 'barril', y=1.5, r2=.2, n=10, bloq=False, sombra=False); c.caixa(6.385, 6.985, .03, .03, .7, None, y=1.7, cor=(.7, .58, .4), bloq=False, sombra=False)
    for i in range(14):
        a = c.R.uniform(0, 6.28); carta(c, 6.4 + 2.6 * math.cos(a), .08 + i * .002, 7 + 2.6 * math.sin(a), c.R.uniform(0, 6), t=.36)
    c.semear(.6, .6, c.w - .6, c.d - .6, 46, e=(.6, 1.1))
    c.semear(.8, .8, c.w - .8, c.d - .8, 8, tipo='flores', e=(.5, .8))
    sub_mata(c, 10)
    return c


@area('Interior do poço das cartas', 8, ESCURO)
def _(ac):
    c = Cena(ac, 15, 13, 7.6, amb=.58, tom=(.88, .92, 1.15)); c.luz(6, 5, 6, (.75, .85, 1), 7.5, 1.); c.luz(2, 1, 3, (.5, .35, 1), 4.5, .8)
    c.sala('19_01_imen', '16_01_wall_renga', 5.6, 2.5, 1.5, corp=(1.2, 1.2, 1.3), corw=(1.4, 1.4, 1.5))
    # a luz que desce da boca do poco
    c.cil(6., 6., 2.4, .02, None, None, n=20, cor=(.4, .45, .6), bloq=False, sombra=False)
    facho(c, 6., .1, 6., 4.6, 6.4, (.75, .85, 1)); facho(c, 6.2, .1, 6.2, 2.6, 6., (.6, .7, .9))
    # montes de cartas
    for mx, mz, mr, h in ((2.2, 2.4, 1.7, 1.), (5.6, 1.8, 1.3, .7), (10.6, 2.2, 1.8, 1.1), (2., 9.8, 1.7, .9), (12.8, 10.8, 1.2, .6)):
        c.cil(mx, mz, mr, h, None, '19_01_imen', n=12, r2=.15, corl=(1.1, .9, .7), esc=1.)
        for i in range(26):
            a = c.R.uniform(0, 6.28); t = c.R.uniform(.05, 1.)
            carta(c, mx + mr * t * math.cos(a), h * (1 - t) + .06 + i * .002, mz + mr * t * math.sin(a), c.R.uniform(0, 6), CARTAS[i % 6], .36)
    for i in range(30):
        carta(c, c.R.uniform(3.4, 13.), .03 + i * .0015, c.R.uniform(3.4, 11.4), c.R.uniform(0, 6), CARTAS[i % 6])
    for x, z, k in ((3.4, 4.6, (150, 120, 255)), (8.4, 3.4, (120, 200, 255)), (3.6, 7.8, (190, 140, 255)), (10.4, 7.6, (140, 220, 255))):
        c.brilho(x, 1.4, z, .8, k, 170); c.brilho(x, 1.4, z, .3, (255, 255, 255), 200)
    c.caixa(8.4, .1, .1, .1, 5.4, '02_06_wood_01', bloq=False, sombra=False); c.caixa(9.1, .1, .1, .1, 5.4, '02_06_wood_01', bloq=False, sombra=False)
    for i in range(11):
        c.caixa(8.4, .12, .8, .08, .08, '02_06_wood_01', y=.4 + i * .48, bloq=False, sombra=False)
    for l, L in (('x', c.d), ('z', c.w)):
        for y in (1.9, 3.8):
            c.faixa(l, 'pedra_lisa', y, .14, prof=.1, cor=(.7, .72, .85))
        c.quadro(l, 'hera', L * .72, 1.2, 2.2, 4., .12, (.7, .8, .85), uv=(0, 0, 2, 4), tipo='c')
    for i in range(60):
        carta(c, c.R.uniform(1., 14.), .06 + i * .0012, c.R.uniform(1., 12.4), c.R.uniform(0, 6), t=.36)
    for x, z in ((12.6, 5.), (13.4, 8.4), (4.6, 11.4)):
        c.pedra(x, z, .4, tex='rocha', cor=(1, 1, 1.1))
    return c


@area('Usina elétrica', 8, FORA)
def _(ac):
    c = mata(ac, 21, 18, 11)
    c.moldura(0, '', fundo=1.); c.chao('15_01_jimen', 2., 2., 17., 14.4, .02, 3., passo=3); caminho(c, [(21, 11), (16.4, 11)])
    c.caixa(2.6, 2.6, 6.6, 5., 3.4, '15_01_jimen', '21_01_wall02', cor=(1.1, 1.1, 1.1), corl=(1.5, 1.5, 1.5)); c.caixa(2.4, 2.4, 7., 5.4, .25, '15_01_jimen', y=3.4, cor=(.9, .9, .95), bloq=False, sombra=False)
    c.quad('22_01_wall_door2', (9.23, 0, 6.), (9.23, 0, 4.4), (9.23, 2.2, 4.4), (9.23, 2.2, 6.), (1, 0, 0), 'fit', (1.6, 1.6, 1.6)); c.quad('21_01_pipe01', (3., .9, 7.63), (8.8, .9, 7.63), (8.8, 1.3, 7.63), (3., 1.3, 7.63), (0, 0, 1), (0, 0, 4, .4), (1.4, 1.4, 1.4))
    for x in (4., 7.):
        c.cil(x, 5., .55, 2.6, None, 'gaveta_aco', y=3.4, n=12, r2=.45, corl=(1.4, 1.4, 1.4), bloq=False, sombra=False); c.cil(x, 5., .5, .4, None, None, y=5.4, n=12, corl=(.75, .12, .1), bloq=False, sombra=False)
    c.peca('ruinas', 12.4, 5.2, 0, 0, .75)
    # torres de transmissao
    for x, z in ((4., 11.6), (11.6, 12.4)):
        for a, b in ((-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)):
            c.quad('01_01_rokata00', (x + a - .06, 0, z + b), (x + a + .06, 0, z + b), (x + a * .2 + .06, 5.6, z + b * .2), (x + a * .2 - .06, 5.6, z + b * .2), (0, 0, 1), None, (1.2, 1.2, 1.2), esc=1.); c.quad('01_01_rokata00', (x + a, 0, z + b + .06), (x + a, 0, z + b - .06), (x + a * .2, 5.6, z + b * .2 - .06), (x + a * .2, 5.6, z + b * .2 + .06), (1, 0, 0), None, (1.2, 1.2, 1.2), esc=1.)
        for y, w in ((3.6, 1.7), (4.6, 1.3)):
            c.caixa(x - w, z - .06, 2 * w, .12, .12, '01_01_rokata00', y=y, cor=(1.2, 1.2, 1.2), bloq=False, sombra=False)
        for y, w in ((1.2, .62), (2.4, .5)):
            c.caixa(x - w, z - w, 2 * w, 2 * w, .06, None, y=y, cor=(.45, .47, .5), bloq=False, sombra=False)
        c.bloq(x - .9, z - .9, x + .9, z + .9)
    for q in (-1.6, 1.6):
        c.quad(None, (4. + q, 3.56, 11.6), (11.6 + q, 3.56, 12.4), (11.6 + q, 3.6, 12.4), (4. + q, 3.6, 11.6), (0, .3, 1), 'fit', (.12, .12, .14))
    c.grade(2., 14.4, 16.8, 14.4, 1.1); c.grade(17., 2., 17., 9.4, 1.1); c.grade(17., 12.6, 17., 14.4, 1.1)
    c.bosque(.8, .5, 20., 1.4, 12, esc=(1.4, 2.)); c.bosque(.5, 2., 1.5, 17., 10, esc=(1.4, 2.)); c.bosque(3., 15.4, 20.4, 17.4, 12, esc=(1.1, 1.6)); c.bosque(18., 2., 20.4, 9., 8, esc=(1.2, 1.7)); c.caixote(13.6, 9.6, .8); c.caixote(14.6, 9.6, .7)
    for x, z in ((2.8, 8.2), (5.4, 8.2)):
        c.caixa(x, z, 1.6, .9, 1.1, 'metal', 'gaveta_aco', uv=(0, 0, 2, 1), cor=(.8, .9, .85))
    c.quad('selo', (9.24, 2.4, 5.6), (9.24, 2.4, 4.8), (9.24, 3.1, 4.8), (9.24, 3.1, 5.6), (1, 0, 0), 'fit', (1, .85, .3))
    c.semear(.6, .6, c.w - .6, c.d - .6, 26, e=(.6, 1.1))
    c.semear(.8, .8, c.w - .8, c.d - .8, 4, tipo='flores', e=(.5, .8))
    return c


@area('Interior da usina elétrica', 8)
def _(ac):
    c = Cena(ac, 19, 16, 9, amb=.62, tom=(.95, 1, 1.05)); c.luz(6, 3, 7, (.4, .8, 1), 8, .7); c.luz(13, 3, 3, (1, .85, .5), 6, .5)
    c.sala('21_01_floor01', '21_01_wall02', 5., 2., 2., (1.3, 1.3, 1.3), (1.3, 1.3, 1.3)); c.chao('21_01_floor04', 9., 7.8, 19, 10.2, .015, 2., passo=1.5)
    c.peca('reator', 5., 6.6, 0, 0, 1.); c.brilho(5.2, 3., 7., 2.4, (90, 190, 255), 80)
    for i in range(3):
        x = 11. + i * 2.6
        c.cil(x, 2.2, .9, 1.7, '21_01_floor02', 'gaveta_aco', n=14, cor=(1.3, 1.3, 1.3), corl=(1.4, 1.4, 1.4)); c.cil(x, 2.2, .55, .5, '09_01_wall02', None, y=1.7, n=12, corl=(.9, .65, .1), bloq=False, sombra=False); c.brilho(x + .4, 1.9, 2.6, .6, (255, 210, 90), 120)
        for k in range(3):
            c.cil(x - .35 + k * .35, 2.2, .07, .7, None, None, y=2.2, n=6, corl=(.75, .3, .2), bloq=False, sombra=False)
    for y, r in ((3.6, .3), (4.1, .2)):
        c.caixa(0, .2, 19, r, r, '21_01_pipe01', y=y, cor=(1.3, 1.3, 1.2), bloq=False, sombra=False, esc=1.); c.caixa(.2, 0, r, 16, r, '21_01_pipe01', y=y, cor=(1.3, 1.3, 1.2), bloq=False, sombra=False, esc=1.)
    for z in (11., 13.):
        c.caixa(.2, z, 1., 1.8, 1.9, '21_01_floor02', '22_01_wall1_m', cor=(1.4, 1.4, 1.4)); 
        for k in range(4):
            c.quad(None, (1.23, 1.3, z + .3 + k * .36), (1.23, 1.3, z + .16 + k * .36), (1.23, 1.45, z + .16 + k * .36), (1.23, 1.45, z + .3 + k * .36), (1, 0, 0), cor=((.2, 1, .4), (1, .3, .2), (1, .8, .2), (.3, .7, 1))[k], lum=True)
    c.caixa(9., 12.4, 4.6, 1., .8, '21_01_floor02', 'gaveta_aco', cor=(1.4, 1.4, 1.4)); micro(c, 9.6, 12.5, .8, 1); micro(c, 11., 12.5, .8, 1); micro(c, 12.4, 12.5, .8, 1); c.cadeira(11., 13.7, 3, 'f_008'); c.grade(2.4, 10.4, 8., 10.4, .9); c.grade(8.4, 3., 8.4, 7.2, .9); c.caixote(17.2, 13.8, .8); c.caixote(16.2, 14.2, .7); c.quadro('z', '22_01_wall_door2', 8.4, 0, 1.6, 2.2, .1, (1.6, 1.6, 1.6), moldura='f_008')
    for z, k in ((2.4, (.3, .75, .7)), (13.6, (.3, .75, .7))):
        c.quadro('x', 'tela', z, 1.4, 2., 1.1, .1, moldura='metal', lum=True)
    for x in (4.6, 8.2):
        c.quadro('z', 'monitor', x, 1.3, .8, .6, .1, moldura='metal', lum=True); c.quadro('z', 'gaveta_aco', x + 1.1, .2, .8, 1.8, .16)
    for i in range(3):
        c.caixa(1.4, 12. - i * .02, 3., .14, .1, 'metal_escuro', y=0, bloq=False, sombra=False) if i < 1 else None
    circulo(c, 5., 6.6, 3., (40, 90, 130), .03)
    for x in (3., 9.5, 16.):
        c.caixa(x - 1., .3, 2., .3, .1, None, y=4.7, cor=(.96, 1, 1), bloq=False, sombra=False, lum=True)
    return c


def anel(c, x, z, r0, r1, y0, y1, tex, lado, a0, a1, n=20, cor=(1.2, 1.15, 1.)):
    """arquibancada curva: topo entre r0 e r1 na altura y1 e a face interna de y0 a y1"""
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        p = lambda r, y, t: (x + r * math.cos(t), y, z + r * math.sin(t))
        m = (a + b) / 2
        u0, u1 = a * r0 / 1.5, b * r0 / 1.5
        c.quad(tex, p(r0, y1, a), p(r0, y1, b), p(r1, y1, b), p(r1, y1, a), (0, 1, 0), (u0, 0, u1, (r1 - r0) / 1.5), cor)
        c.quad(lado, p(r0, y0, a), p(r0, y0, b), p(r0, y1, b), p(r0, y1, a), (-math.cos(m), 0.01, -math.sin(m)), (u0, 0, u1, (y1 - y0) / 1.5), cor, ao=(.75, 1))
        for t in np.arange(r0, r1 + .4, .4):
            q = p(t, 0, m)
            if 0 < q[0] < c.w and 0 < q[2] < c.d:
                c.anda(max(0, q[0] - .4), max(0, q[2] - .4), min(c.w, q[0] + .4), min(c.d, q[2] + .4), 0)




@area('Coliseu da Tania', 8, FORA)
def _(ac):
    c = mata(ac, 21, 18, 9)
    c.moldura(0, '', fundo=1.); T = '16_01_wall_renga'
    x, z, k = 7.6, 9., (1.45, 1.35, 1.15)
    # muralha externa com arcos, dois andares
    n = 28
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for nivel, (y0, y1, r) in enumerate(((0, 2.5, 6.4), (2.5, 4.6, 6.2))):
            m = (a + b) / 2
            if i in (0, n - 1) and nivel == 0:
                pass
            if nivel == 1 and i in (3, 4, 5, 9):
                y1 = 3.3
            p = lambda t, y, q=0.: (x + (r + q) * math.cos(t), y, z + (r + q) * math.sin(t))
            c.quad(T, p(b, y0), p(a, y0), p(a, y1), p(b, y1), (math.cos(m), 0, math.sin(m)), (i, 0, i + 1, (y1 - y0) / 1.5), k)
            w = (b - a) * .3
            c.quad(None, p(m + w, y0 + .1, .03), p(m - w, y0 + .1, .03), p(m - w, y1 - .7 if y1 - y0 > 1 else y0 + .2, .03), p(m + w, y1 - .7 if y1 - y0 > 1 else y0 + .2, .03), (math.cos(m), 0, math.sin(m)), 'fit', (.08, .07, .07))
            c.quad(RUI, p(a, y1, .15), p(b, y1, .15), p(b, y1, -1.), p(a, y1, -1.), (0, 1, 0), (0, 0, 1, .6), (1.25, 1.18, 1.)); c.quad(RUI, p(b, y1 - .2, .15), p(a, y1 - .2, .15), p(a, y1, .15), p(b, y1, .15), (math.cos(m), 0, math.sin(m)), (0, 0, 1, .15), (1.25, 1.18, 1.))
            c.quad(T, p(a, y0, -1.), p(b, y0, -1.), p(b, y1, -1.), p(a, y1, -1.), (-math.cos(m), 0, -math.sin(m)), (i, 0, i + 1, (y1 - y0) / 1.5), (1.1, 1.02, .88))
    for i, (r, y) in enumerate(((5., 3.4), (4.3, 2.8), (3.6, 2.2))):
        anel(c, x, z, r, r + .75, y - .6, y, RUI, T, 0, 2 * math.pi, 24, (1.2, 1.13, .98))
    c.cil(x, z, 3.7, .02, '20_01_jimen', None, y=1.6, n=20, bloq=False, sombra=False); c.bloq(1.4, 2.8, 13.8, 15.2)
    # portao
    c.caixa(13.6, 7.4, .9, 3.2, 3.2, RUI, T, cor=(1.5, 1.4, 1.2)); c.quad(None, (14.53, 0, 9.9), (14.53, 0, 8.1), (14.53, 2.4, 8.1), (14.53, 2.4, 9.9), (1, 0, 0), 'fit', (.04, .035, .03))
    for q in np.arange(8.2, 9.9, .3):
        c.caixa(14.5, q, .06, .06, 2.4, None, cor=(.35, .33, .3), bloq=False, sombra=False)
    c.quad(None, (14.56, 2.5, 9.4), (14.56, 2.5, 8.6), (14.56, 3.1, 8.6), (14.56, 3.1, 9.4), (1, 0, 0), 'fit', (.75, .15, .1)); caminho(c, [(21, 9), (14.6, 9)], 2.2)
    for q in (7.2, 10.8):
        c.cil(15.4, q, .14, 1.6, '02_06_wood_01', '02_06_wood_01', n=6); c.brilho(15.4, 1.8, q, .55, (255, 150, 60), 230)
    c.bosque(14., .7, 20.4, 5., 14, esc=(1.2, 1.9)); c.bosque(14., 13., 20.4, 17.4, 14, esc=(1.1, 1.7)); c.bosque(.6, 15.8, 13., 17.4, 9, esc=(1., 1.5)); c.bosque(.5, .5, 5., 2., 6, esc=(1.3, 2.))
    for q in (7.5, 10.5):
        c.quad('tecido', (14.55, 1.4, q + .35), (14.55, 1.4, q - .35), (14.55, 3., q - .35), (14.55, 3., q + .35), (1, 0, 0), (0, 0, 1, 2), (.78, .14, .12)); c.quad('brasao', (14.57, 2., q + .25), (14.57, 2., q - .25), (14.57, 2.5, q - .25), (14.57, 2.5, q + .25), (1, 0, 0), 'fit', tipo='c')
    for q in (7.2, 10.8):
        c.chama(15.4, 1.55, q, .5)
    c.semear(.6, .6, c.w - .6, c.d - .6, 34, e=(.6, 1.1))
    c.semear(.8, .8, c.w - .8, c.d - .8, 8, tipo='flores', e=(.5, .8))
    sub_mata(c, 9)
    return c


@area('Arena central do coliseu', 8, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 9); T = '16_01_wall_renga'
    c.chao('20_01_jimen', esc=2.5, passo=3, cor=(1., .95, .85)); c.moldura(0, '', fundo=1.); c.saida('20_01_jimen')
    k = (1.4, 1.3, 1.1)
    for i in range(5):
        anel(c, 11.4, 9.6, 7.2 + i * .85, 8.05 + i * .85, i * .7, 1.3 + i * .7, RUI, T, math.pi * .93, math.pi * 1.62, 22, (1.25, 1.18, 1.))
    for t, sg in ((math.pi * .93, -1), (math.pi * 1.62, 1)):      # pontas fechadas da arquibancada
        n = (-math.sin(t) * sg, 0, math.cos(t) * sg)
        for i in range(6):
            r0, r1, y = 7.2 + i * .85, (8.05 + i * .85 if i < 5 else 11.9), (1.3 + i * .7 if i < 5 else 5.)
            p = lambda r, h: (11.4 + r * math.cos(t), h, 9.6 + r * math.sin(t))
            c.quad(T, p(r0, 0), p(r1, 0), p(r1, y), p(r0, y), n, (r0 / 1.5, 0, r1 / 1.5, y / 1.5), k)
    # muro alto do fundo da arquibancada
    anel(c, 11.4, 9.6, 11.45, 11.9, 4.1, 5., RUI, T, math.pi * .93, math.pi * 1.62, 22, k)
    c.caixa(2.8, 8., 1.6, 3.4, 2.7, RUI, T, cor=k); c.quad(None, (4.43, 0, 10.6), (4.43, 0, 8.8), (4.43, 2., 8.8), (4.43, 2., 10.6), (1, 0, 0), 'fit', (.04, .035, .03))
    for q in np.arange(8.9, 10.6, .3):
        c.caixa(4.42, q, .06, .06, 2., None, cor=(.35, .33, .3), bloq=False, sombra=False)
    c.campo(9.4, 5.6, 4.4, 8.4, (1.5, 1.4, 1.3), .04); c.cil(11.6, 9.8, 5.6, .02, '20_01_jimen', None, n=26, cor=(1.15, 1.08, .95), bloq=False, sombra=False)
    c.campo(9.4, 5.6, 4.4, 8.4, (1.5, 1.4, 1.3), .05)
    for x, z in ((6.4, 14.6), (9.6, 15.8), (13.6, 16.), (17., 14.6), (17.6, 4.2), (14.6, 3.4)):
        tronco_coluna(c, x, z, 2.7 if x not in (9.6, 17.6) else 1.4, .36, (1.25, 1.18, 1.))
    for x, z, q in ((5.4, 12.6, 0), (13.2, 2.6, 0)):
        c.cil(x, z, .16, 1.5, '02_06_wood_01', '02_06_wood_01', n=6); c.brilho(x, 1.7, z, .6, (255, 150, 60), 230)
    # estandartes das amazonas
    for x, z in ((6.2, 3.8), (4.2, 6.2), (9.4, 2.4)):
        c.caixa(x, z, .1, .1, 3.6, '02_06_wood_01', bloq=False, sombra=False); c.quad(None, (x + .1, 1.9, z + .12), (x + 1., 1.9, z + .12), (x + 1., 3.5, z + .12), (x + .1, 3.5, z + .12), (.2, 0, 1), 'fit', (.8, .14, .1)); c.quad(None, (x + .35, 2.4, z + .14), (x + .75, 2.4, z + .14), (x + .75, 2.9, z + .14), (x + .35, 2.9, z + .14), (.2, 0, 1), 'fit', OURO)
    c.pedra(17.4, 11.8, .4); c.pedra(6.8, 6.6, .35)
    for x, z in ((6.2, 3.8), (4.2, 6.2), (9.4, 2.4)):
        c.quad('brasao', (x + .25, 2.4, z + .14), (x + .85, 2.4, z + .14), (x + .85, 3., z + .14), (x + .25, 3., z + .14), (.2, 0, 1), 'fit', tipo='c'); c.quad('ouro', (x + .1, 1.88, z + .14), (x + 1., 1.88, z + .14), (x + 1., 1.98, z + .14), (x + .1, 1.98, z + .14), (0, 0, 1))
    anel_chao(c, 11.6, 9.8, 5.4, 5.6, (.72, .5, .3), .045)
    for x, z in ((5.4, 12.6), (13.2, 2.6)):
        c.chama(x, 1.4, z, .55)
    for x, z in ((18.8, 15.6), (19.4, 6.), (2.4, 15.)):
        c.pedra(x, z, .5, tex='pedra_lisa', cor=(1.15, 1.05, .9)); c.tufo(x + .6, z + .3, 0, .9, cor=(1, .9, .6))
    c.quad('hera', (4.44, .0, 11.35), (4.44, .0, 10.7), (4.44, 2.4, 10.7), (4.44, 2.4, 11.35), (1, 0, 0), (0, 0, .6, 2.4), tipo='c')
    return c


@area('Alojamento do Bastion no coliseu', 8, ESCURO)
def _(ac):
    c = Cena(ac, 13, 11, 7., amb=.62, tom=(1.05, .95, .85)); c.luz(4, 2.2, 1.2, (1, .6, .25), 5.5, 1.); c.luz(1., 2.8, 6, (.8, .85, 1), 4.5, .7); T = '16_01_wall_renga'
    c.sala('20_01_jimen', T, 3.8, 2., 1.5, (.95, .85, .75), (1.5, 1.35, 1.15))
    c.quadro('x', None, 6., 2., 1.1, .9, .08, (.7, .8, 1), lum=True)
    for i in range(5):
        c.caixa(.05, 5.5 + i * .24, .1, .06, .95, None, y=1.98, cor=(.12, .12, .12), bloq=False, sombra=False)
    c.caixa(.3, 1., 2.6, 1.4, .35, '02_06_wood_01'); c.caixa(.35, 1.05, 2.5, 1.3, .14, '20_01_jimen', y=.35, cor=(1.2, 1.05, .7), bloq=False, sombra=False); c.caixa(.4, 1.1, .5, 1.2, .14, '03_01_freezer', y=.49, bloq=False, sombra=False)
    # as grades da cela
    for q in np.arange(.2, 4.4, .34):
        c.caixa(8.6, q, .1, .1, 2.8, None, cor=(.3, .29, .28), bloq=False, sombra=False)
    for q in np.arange(7., 11., .34):
        c.caixa(8.6, q, .1, .1, 2.8, None, cor=(.3, .29, .28), bloq=False, sombra=False)
    for a, b in ((0, 4.4), (7., 11.)):
        c.caixa(8.55, a, .2, b - a, .14, None, y=2.7, cor=(.3, .29, .28), bloq=False, sombra=False); c.caixa(8.55, a, .2, b - a, .1, None, cor=(.3, .29, .28), bloq=False, sombra=False)
    c.bloq(8.3, 0, 9., 4.5); c.bloq(8.3, 6.9, 9., 11.)
    c.mesa(3.4, 6.4, 1.8, 1.2, .6, '02_06_wood_02'); c.caixote(2.6, 6.8, .5); c.peca('livros', 5.8, 9.2, 0, 0, .7, cor=(.9, .8, .7)); formulas(c, 'z', 5., 8., 1.2, 2.6, (.95, .92, .85)); formulas(c, 'x', 7.4, 10.2, 1.2, 2.4, (.95, .92, .85))
    c.tocha(3.8, 2.1, .3); c.cil(1., 9.8, .32, .6, None, '02_06_wood_02', n=8, r2=.38, cor=(.1, .2, .3)); c.caixote(11.4, .8, .8); c.caixote(11.6, .9, .6, .8); c.cil(10.2, 9.8, .14, 1.4, '02_06_wood_01', '02_06_wood_01', n=6); c.brilho(10.2, 1.6, 9.8, .5, (255, 150, 60), 220); c.quadro('z', None, 10.4, 1., 1., 1.8, .08, (.75, .14, .1))
    for a, b in ((4.6, 6.7), (5., 7.2)):
        c.quad('papeis', (a, .605, b + .4), (a + .3, .605, b + .4), (a + .3, .605, b), (a, .605, b), (0, 1, 0), 'fit')
    c.quad('formulas', (3.4, .025, 5.6), (7.4, .025, 5.6), (7.4, .025, 3.6), (3.4, .025, 3.6), (0, 1, 0), (0, 0, 2, 1), (.3, .2, .14), tipo='c')      # contas riscadas na areia
    vela(c, 3.7, 7.2, .6); corrente(c, 5.8, .3, 2., 3.6); corrente(c, 7.8, .3, 2.2, 3.6); c.placa('teia', .5, 2.8, .4, 1.2, 1.2, pe=False)
    c.cil(.9, 3.6, .3, .7, 'madeira', 'barril', n=12); estandarte(c, 'z', 10.8, 1.2, .9, 2., (.78, .14, .12)); c.chama(10.2, 1.3, 9.8, .5)
    return c


def deserto(ac, w, d, pz, **k):
    c = Cena(ac, w, d, pz, **k)
    c.chao('20_01_jimen', esc=2.5, passo=3 if not k else 1.5, cor=(1., .97, .88)); c.saida('20_01_jimen', cor=(1., .97, .88))
    return c


def piramide(c, x, z, l, h, cor=(1.5, 1.3, .95), tex='bloco_areia', deg=0):
    """piramide de degraus de arenito, com o topo dourado"""
    n = deg or 7
    for i in range(n):
        r = l * (1 - i / n) / 2; k = (1.08, 1.0, .9) if i % 2 else (1., .93, .84)
        c.caixa(x - r, z - r, 2 * r, 2 * r, h / n, tex, tex, y=h * i / n, cor=k, bloq=i == 0, sombra=i == 0, esc=2.)
        c.caixa(x - r - .03, z - r - .03, 2 * r + .06, 2 * r + .06, .06, 'pedra_lisa', y=h * (i + 1) / n - .06, cor=(1.15, 1., .8), bloq=False, sombra=False)
    c.cil(x, z, l / n * .5, h / n, None, 'ouro', y=h, r2=.02, n=4, bloq=False, sombra=False); c.brilho(x, h + .2, z, .8, (255, 220, 120), 120)


@area('Dimensão dos Guardiões do Túmulo', 8, FORA)
def _(ac):
    c = deserto(ac, 21, 18, 11, amb=.8, tom=(1.12, .92, .82))
    c.moldura(0, '', fundo=1.)
    piramide(c, 4.6, 4.6, 8., 5.4, (1.45, 1.22, .9), deg=9); c.caixa(3.6, 8.3, 2., 1., 1.6, RUI, cor=(1.35, 1.2, .95)); c.quad(None, (4., 0, 9.33), (5.2, 0, 9.33), (5.2, 1.2, 9.33), (4., 1.2, 9.33), (0, 0, 1), 'fit', (.04, .03, .02)); c.brilho(4.6, 5.7, 4.6, .8, (255, 210, 90), 200)
    piramide(c, 14., 3., 4.6, 3., (1.3, 1.1, .85)); piramide(c, 18.6, 2.6, 3., 2., (1.3, 1.1, .85), deg=5)
    c.chao('laje', 9., 9.8, 21, 12.2, .02, 2., (1.3, 1.1, .82), passo=2)
    c.chao('laje', 3.6, 9.4, 9., 12.2, .02, 2., (1.3, 1.1, .82), passo=2)
    for x in (8., 11.4, 14.8, 18.2):
        tronco_coluna(c, x, 9., 3. if x != 14.8 else 1.4, .34, (1.4, 1.2, .9)); tronco_coluna(c, x, 13., 3. if x != 11.4 else 1.1, .34, (1.4, 1.2, .9))
    # tumulos e estatuas dos guardioes
    for x, z in ((3., 14.6), (6.6, 15.4)):
        c.caixa(x, z, 2.4, 1.2, .6, RUI, cor=(1.35, 1.2, .95)); c.caixa(x + .15, z + .15, 2.1, .9, .25, 'ouro', y=.6, cor=BR, bloq=False, sombra=False)
    estatua(c, 2., 11., 2.8, (1.35, 1.15, .85)); estatua(c, 11., 7., 2.4, (1.35, 1.15, .85)); olho_wdjat(c, 'z', 4.6, 1.45, .7, prof=9.36)
    for x, z, r in ((12.6, 15.6, .6), (17., 15.8, .8), (9., 5.8, .5)):
        c.pedra(x, z, r, tex='20_01_jimen', cor=(1., .85, .65))
    for x, z in ((3., 14.6), (6.6, 15.4)):
        c.quad('hieroglifos', (x + .05, .05, z + 1.22), (x + 2.35, .05, z + 1.22), (x + 2.35, .55, z + 1.22), (x + .05, .55, z + 1.22), (0, 0, 1), (0, 0, 2.3, .5)); c.cil(x + .5, z + .6, .22, .16, None, 'ouro', y=.85, r2=.16, n=8, bloq=False, sombra=False)
    for x, z, h in ((12.4, 7.4, 1.6), (19.4, 14.8, 1.8), (10., 16., 1.3)):
        cacto(c, x, z, h)
    for x, z in ((15.4, 7.2), (18., 6.6)):      # obeliscos
        c.bloco(x - .45, z - .45, .9, .9, .3, 'pedra_lisa', cor=(1.2, 1.05, .82), bloq=True, sombra=True); c.cil(x, z, .42, 3.4, None, 'hieroglifos', y=.3, r2=.26, n=4, cor=(1.1, 1, .85), bloq=False, sombra=False); c.cil(x, z, .28, .45, None, 'ouro', y=3.7, r2=.01, n=4, bloq=False, sombra=False)
    for i in range(14):
        c.pedra(c.R.uniform(9., 20.), c.R.uniform(13.8, 17.4), c.R.uniform(.08, .2), tex='rocha', cor=(1.2, 1., .75), bloq=False, n=5)
    for i in range(5):
        c.vapor(3. + i * 4., .4, 13. + (i % 2) * 2., 1.8, (150, 120, 80), 40)
    return c


@area('Templo dos Guardiões do Túmulo', 8, ESCURO)
def _(ac):
    c = Cena(ac, 20, 17, amb=.56, tom=(1.15, .98, .75)); T = 'bloco_areia'; k = (1.1, .98, .82)
    for x in (4., 9.4, 14.8):
        c.luz(x, 2.8, 1.4, (1, .62, .25), 5.6, 1.1)
    c.luz(2, 2.6, 8.5, (1, .8, .35), 6.5, 1.2); c.luz(1.2, 2.8, 14, (1, .62, .25), 5, .9); c.luz(11, 3., 9, (1, .7, .35), 7, .5)
    c.sala('laje', T, 5.4, 2., 1.5, (1.3, 1.15, .9), k)
    c.caixa(0, 5.2, 3.2, 6.6, .6, 'laje', RUI, topo_y=True, cor=(1.35, 1.2, .95), passo=1.4); c.degraus(3.2, 6.6, 1.6, 3.8, .6, 3, 'x', RUI, (1.35, 1.2, .95), sobe=-1); c.bloq(2.9, 5.1, 3.5, 6.6); c.bloq(2.9, 10.4, 3.5, 11.9); c.bloq(0, 4.9, 3.4, 5.5); c.bloq(0, 11.5, 3.4, 12.1)
    c.caixa(.3, 7.2, 1.3, 2.6, .8, RUI, y=.6, cor=(1.35, 1.2, .95), sombra=False); c.bloq(.2, 7.1, 1.8, 9.9); c.caixa(.45, 7.6, 1., 1.8, .5, 'ouro', y=1.4, cor=BR, bloq=False, sombra=False); c.brilho(1.3, 2.2, 8.5, 1.4, (255, 210, 100), 170)
    olho_wdjat(c, 'x', 8.5, 3.8, 2.2)
    c.quad(None, (4.8, .02, 9.4), (20, .02, 9.4), (20, .02, 7.6), (4.8, .02, 7.6), (0, 1, 0), cor=(.55, .12, .1), passo=1.6); 
    for q in (7.5, 9.4):
        c.quad(None, (4.8, .025, q + .1), (20, .025, q + .1), (20, .025, q), (4.8, .025, q), (0, 1, 0), cor=(.95, .75, .3), passo=2)
    for x in (4., 9.4, 14.8):
        c.tocha(x, 2.6, .32)
    c.tocha(.32, 2.6, 14); c.tocha(.32, 2.6, 3)
    for x in (6.8, 11.2, 15.6):
        tronco_coluna(c, x, 5.4, 4.8, .42, k); tronco_coluna(c, x, 11.8, 1.8, .42, k)
    for x in (6.7, 12.1, 17.4):
        c.caixa(x - .7, .1, 1.4, .8, .5, RUI, cor=k); estatua(c, x, .55, 3., (1.35, 1.15, .85))
    for x, z in ((5.6, 14.6), (10., 14.8), (14.6, 14.6)):
        c.caixa(x, z, 2.4, 1.2, .5, RUI, cor=k); c.caixa(x + .15, z + .15, 2.1, .9, .3, 'ouro', y=.5, cor=BR, bloq=False, sombra=False)
    for x in (2.2, 9.4, 14.8, 19.):
        c.quadro('z', 'hieroglifos', x if x != 9.4 and x != 14.8 else x, .5, 1.5, 1.9, .07, (1.05, .95, .8))
    for z in (2.6, 14.):
        c.quadro('x', 'hieroglifos', z, .5, 1.8, 1.9, .07, (1.05, .95, .8))
    for x, z in ((5.6, 14.6), (10., 14.8), (14.6, 14.6)):
        c.quad('hieroglifos', (x + .05, .02, z + 1.22), (x + 2.35, .02, z + 1.22), (x + 2.35, .48, z + 1.22), (x + .05, .48, z + 1.22), (0, 0, 1), (0, 0, 2.3, .5)); c.cil(x + .5, z + .6, .22, .16, None, 'ouro', y=.8, r2=.16, n=8, bloq=False, sombra=False)
    for l in 'xz':
        c.faixa(l, 'ouro', 4.5, .1, prof=.1); c.faixa(l, 'ouro', 2.55, .06, prof=.09)
    for x, z in ((5.2, 6.4), (5.2, 10.8), (18.6, 6.6), (18.6, 10.4)):
        c.cil(x, z, .28, .9, 'metal_escuro', 'pedra_lisa', n=8, r2=.42, cor=(1.2, 1.05, .8)); c.chama(x, .9, z, .8); c.brilho(x, 1.4, z, .9, (255, 160, 60), 170)
    circulo(c, 11.6, 8.5, 1.7, (170, 120, 40), .035)
    return c


# ================================================================ PORTO (6)
CONC = '15_01_jimen'


def porto(ac, w, d, pz, agua=None, **k):
    """cais de concreto; agua = (x0, z0, x1, z1) onde fica o mar"""
    c = Cena(ac, w, d, pz, **k)
    c.moldura(0, '', fundo=1.4)
    if agua:
        x0, z0, x1, z1 = agua
        c.agua(x0, z0, x1, z1, -.7)
        for a, b, e, f in ((0, 0, w, z0), (0, z1, w, d), (0, z0, x0, z1), (x1, z0, w, z1)):
            if e - a > .1 and f - b > .1:
                c.chao(CONC, a, b, e, f, esc=3., passo=3)
        for p, q, n in (((x0, z0), (x1, z0), (0, 0, 1)), ((x0, z0), (x0, z1), (1, 0, 0))):
            c.quad('15_01_wall', (p[0], -.7, p[1]), (q[0], -.7, q[1]), (q[0], 0, q[1]), (p[0], 0, p[1]), n, None, esc=2.)
        if z0 > .1:
            for i in range(int((x1 - x0) / 2)):
                c.caixa(x0 + .4 + i * 2, z0 - .5, .4, .4, .28, None, cor=(.85, .7, .15), bloq=False)
            c.bloq(x0, z0 - .5, x1, z0 + .1)
    else:
        c.chao(CONC, esc=3., passo=3)
    c.saida(CONC)
    return c


def conteiner(c, x, z, cor, dir_='x', y=0):
    """conteiner de chapa ondulada, com cantoneiras e portas"""
    w, d = (3.4, 1.5) if dir_ == 'x' else (1.5, 3.4)
    k = np.array(cor)
    c.caixa(x, z, w, d, 1.6, 'metal', 'conteiner', y=y, cor=k * .95, corl=np.minimum(k * 1.25, 1.2), bloq=y < .1, sombra=y < .1)
    for q in (0, 1.5):
        c.caixa(x - .03, z - .03, w + .06, d + .06, .11, 'metal', y=y + q, cor=k * .7, bloq=False, sombra=False)
    for a in (x - .03, x + w - .08):
        for b in (z - .03, z + d - .08):
            c.caixa(a, b, .11, .11, 1.6, 'metal', y=y, cor=k * .7, bloq=False, sombra=False)
    for q in (.35, .62):
        if dir_ == 'x':
            c.caixa(x + w, z + d * q, .05, .05, 1.35, 'metal', y=y + .13, bloq=False, sombra=False)


CONT = ((.75, .22, .16), (.16, .38, .7), (.2, .55, .3), (.85, .62, .15), (.7, .7, .72))


def navio(c, x, z, w=9., d=3.4, cor=(.95, .95, .98), faixa=(.12, .25, .55), y=-.7):
    """barco de passageiros, casco e cabine"""
    N = [(0, 0), (w * .8, 0), (w, d / 2), (w * .8, d), (0, d)]
    h = 1.5
    for i in range(5):
        a, b = N[i], N[(i + 1) % 5]
        e = lambda p, k: (x + w * .45 + (p[0] - w * .45) * k, z + d / 2 + (p[1] - d / 2) * k)
        a0, b0, a1, b1 = e(a, .9), e(b, .9), e(a, 1), e(b, 1)
        n = (b[1] - a[1], .1, -(b[0] - a[0]))
        c.quad(None, (a0[0], y, a0[1]), (b0[0], y, b0[1]), (b1[0], y + h * .55, b1[1]), (a1[0], y + h * .55, a1[1]), n, 'fit', faixa); c.quad(None, (a1[0], y + h * .55, a1[1]), (b1[0], y + h * .55, b1[1]), (b1[0], y + h, b1[1]), (a1[0], y + h, a1[1]), n, 'fit', cor)
    T = [[(x, y + h, z), (x + N[i + 1][0], y + h, z + N[i + 1][1]), (x + N[i][0], y + h, z + N[i][1])] for i in range(1, 4)]
    c.tris('deque', T, [[(p[0] / 1.5, p[2] / 1.5) for p in t] for t in T], (1, 1, 1))
    c.caixa(x + w * .12, z + d * .2, w * .5, d * .6, 1.2, None, y=y + h, cor=cor, bloq=False, sombra=False); c.caixa(x + w * .3, z + d * .25, w * .26, d * .5, .9, None, y=y + h + 1.2, cor=cor, bloq=False, sombra=False)
    zf = z + d * .8 + .02
    for i in range(5):
        c.quad('20_01_uminoyeah_window', (x + w * .15 + i * w * .09, y + h + .4, zf), (x + w * .15 + i * w * .09 + .5, y + h + .4, zf), (x + w * .15 + i * w * .09 + .5, y + h + .85, zf), (x + w * .15 + i * w * .09, y + h + .85, zf), (0, 0, 1))
    c.quad('20_01_uminoyeah_window', (x + w * .56 + .02, y + h + 1.5, z + d * .7), (x + w * .56 + .02, y + h + 1.5, z + d * .3), (x + w * .56 + .02, y + h + 1.95, z + d * .3), (x + w * .56 + .02, y + h + 1.95, z + d * .7), (1, 0, 0)); c.quad('20_01_uminoyeah_window', (x + w * .33, y + h + 1.5, z + d * .75 + .02), (x + w * .53, y + h + 1.5, z + d * .75 + .02), (x + w * .53, y + h + 1.95, z + d * .75 + .02), (x + w * .33, y + h + 1.95, z + d * .75 + .02), (0, 0, 1))
    c.cil(x + w * .2, z + d / 2, .42, 1., None, None, y=y + h + 1.2, n=12, corl=(.8, .15, .12), bloq=False, sombra=False); c.cil(x + w * .2, z + d / 2, .43, .25, None, None, y=y + h + 2.2, n=12, cor=(.08,) * 3, corl=(.1,) * 3, bloq=False, sombra=False)
    c.bloq(max(0, x), max(0, z), min(c.w, x + w), min(c.d, z + d))


@area('Base do farol', 6, FORA)
def _(ac):
    c = Cena(ac, 19, 17, 9.4)
    c.agua(0, 0, 19, 17, -.8); c.moldura(0, '', fundo=1.4)
    c.cil(6.6, 8., 6., .8, CONC, '15_01_wall', y=-.8, n=26, esc=3., bloq=False, sombra=False)
    c.cel[:] = 0
    for i in range(-12, 13):
        for j in range(-12, 13):
            if i * i + j * j < 120:
                c.anda(6.6 + i * .5 - .2, 8 + j * .5 - .2, 6.6 + i * .5 + .2, 8 + j * .5 + .2, 1, 0)
    c.chao(CONC, 11.8, 8., 19, 10.8, .01, 3.); c.saida(CONC); c.quad('15_01_wall', (11.8, -.8, 10.8), (19, -.8, 10.8), (19, 0, 10.8), (11.8, 0, 10.8), (0, 0, 1), esc=2.)
    c.peca('farol', 5., 6.6, 0, 0, 1.); c.brilho(5.2, 6., 6.8, 1.5, (255, 245, 190), 160)
    for i in range(22):
        a = 2 * math.pi * i / 22
        x, z = 6.6 + 6.2 * math.cos(a), 8 + 6.2 * math.sin(a)
        if .5 < x and not (x > 11.4 and 7.6 < z < 11.4):
            c.pedra(x, z, c.R.uniform(.45, .8), .8, 'rocha', y=-.6, bloq=False)
    c.grade(12.6, 8.1, 19, 8.1, .7); c.grade(12.6, 10.7, 19, 10.7, .7); c.caixote(8.8, 4., .8); c.caixote(8., 3.6, .7); c.banco(8.6, 11.6, 2., .5, '15_01_wall'); c.cil(3., 11.6, .3, .8, None, '22_01_wall1_m', n=10, cor=(.7, .2, .15), corl=(1.4, .4, .3)); c.cil(3.8, 12., .3, .8, None, '22_01_wall1_m', n=10, cor=(.2, .3, .6), corl=(.4, .6, 1.2)); barco(c, 15.2, 13.6, -.75)
    for i in range(20):
        a = 2 * math.pi * i / 20; x, z = 6.6 + 6.7 * math.cos(a), 8 + 6.7 * math.sin(a)
        if x > .4 and not (x > 11.6 and 7.4 < z < 11.6):
            c.vapor(x, -.6, z, .8, (200, 220, 230), 80)
    c.cil(9.4, 6., .5, .12, 'anel_tronco', 'tecido', n=12, uvt='fit', cor=(1.1, 1., .8), bloq=False)
    for x, z in ((3.4, 5.), (9.6, 9.8)):
        poste(c, x, z, 2.4)
    for i in range(3):
        c.cil(3.6 + i * .7, 12.2, .12, .5, 'metal', 'metal_escuro', n=8)
    # escada de pedra e porta do farol, cabo enrolado, boias e a placa do lugar
    c.cil(9.4, 6., .16, .13, 'metal_escuro', 'tecido', y=.0, n=10, bloq=False, sombra=False)
    for i in range(4):
        anel_chao(c, 9.4, 6., .2 + i * .08, .27 + i * .08, (.86, .74, .5), .13 - i * .02)
    for x, z, k in ((10.6, 6.6, (.92, .3, .22)), (10.9, 7.2, (.95, .95, .95))):
        bola(c, x, z, .24, k, .02); c.cil(x, z, .05, .16, None, 'metal_escuro', y=.46, n=6, bloq=False, sombra=False)
    for a in range(5):
        q = 2.2 + a * .62
        c.cil(6.6 + 5.55 * math.cos(q), 8 + 5.55 * math.sin(q), .13, .34, 'metal', 'metal_escuro', n=10, r2=.17); c.cil(6.6 + 5.55 * math.cos(q), 8 + 5.55 * math.sin(q), .19, .06, 'metal', 'metal_escuro', y=.34, n=10, bloq=False, sombra=False)
    c.clarao(5.2, 6.8, 5.2, (255, 240, 190), forca=26)
    return c


@area('Armazém do porto', 6)
def _(ac):
    c = Cena(ac, 20, 16, 8, amb=.78, tom=(1, .98, .94)); c.luz(6, 4, 5, (1, .9, .65), 6, .4); c.luz(14, 4, 5, (1, .9, .65), 6, .4)
    c.sala(CONC, 'par_metal', 5.2, 3., 2., (.95, .95, .95), (1.02, 1.04, 1.08)); 
    for x in np.arange(0, 20, 3.9):
        c.faixa('z', '21_01_pipe01', 0, 5.2, x, x + .24, .25, esc=1., cor=(1.4, 1.2, .9))
    for z in np.arange(0, 16, 3.9):
        c.faixa('x', '21_01_pipe01', 0, 5.2, z, z + .24, .25, esc=1., cor=(1.4, 1.2, .9))
    c.quadro('x', None, 8., 0, 4., 3.6, .12, (.42, .45, .5), moldura='21_01_pipe01')
    for i in range(9):
        c.faixa('x', None, .3 + i * .38, .05, 6.1, 9.9, .14, cor=(.28, .3, .34))
    conteiner(c, 2.6, .5, CONT[0]); conteiner(c, 2.6, .5, CONT[1], y=1.62); conteiner(c, 6.6, .5, CONT[2]); conteiner(c, 14.4, .5, CONT[3]); conteiner(c, 14.4, .5, CONT[4], y=1.62)
    for x, z, y in ((11., .8, 0), (12., .8, 0), (11.5, .9, .8), (1., 11.4, 0), (1., 12.4, 0), (1.1, 11.9, .8), (2., 12., 0), (12.4, 11.6, 0), (13.4, 11.6, 0), (12.9, 11.7, .8), (13.2, 12.6, 0)):
        c.caixote(x, z, .8, y)
    # empilhadeira
    c.caixa(8.6, 5.6, 1.9, 1.2, .75, None, y=.2, cor=(.95, .65, .1), sombra=True); c.caixa(8.7, 5.7, .8, 1., .4, None, y=.95, cor=(.2, .2, .22), bloq=False, sombra=False); c.bloq(8.5, 5.5, 11.6, 6.9)
    for x, z in ((8.6, 5.7), (10.2, 5.7), (8.6, 6.75), (10.2, 6.75)):
        c.caixa(x, z - .05, .45, .16, .42, None, cor=(.08,) * 3, bloq=False, sombra=False)
    for z in (5.75, 6.55):
        c.caixa(10.45, z, .1, .1, 2., None, y=.1, cor=(.25, .25, .27), bloq=False, sombra=False); c.caixa(9.2, z, .08, .08, 1., None, y=.95, cor=(.25, .25, .27), bloq=False, sombra=False); c.caixa(10.5, z, 1., .12, .06, None, y=.1, cor=(.25, .25, .27), bloq=False, sombra=False)
    c.caixa(9.1, 5.7, 1.4, 1., .06, None, y=1.95, cor=(.95, .65, .1), bloq=False, sombra=False)
    for x in (4., 10., 16.):
        c.quad(None, (x, .02, 14.2), (x + .14, .02, 14.2), (x + .14, .02, 4.), (x, .02, 4.), (0, 1, 0), 'fit', (.95, .8, .15))
    for i in range(3):
        c.cil(17.4 + i * .8, 13.6, .34, .95, None, 'metal', n=10, cor=CONT[i], corl=tuple(v * 1.8 for v in CONT[i]))
    c.estante(17.9 - 1.6, 4.6 - .4, 'z', 2.4, 2.2, .7, mad='21_01_pipe01', cheia=.0); c.caixote(16.5, 4.3, .5, .5)
    for x in (5.8, 13.6):
        c.quad('janela_dia', (x - 1.4, 3.5, .06), (x + 1.4, 3.5, .06), (x + 1.4, 4.6, .06), (x - 1.4, 4.6, .06), (0, 0, 1), (0, 0, 2, 1), lum=True)
    for x in (4., 10., 16.):
        c.caixa(x - .5, 6.6, 1., .4, .14, 'metal', y=4.6, bloq=False, sombra=False); c.brilho(x, 4.5, 6.8, .8, (255, 240, 200), 130)
    for x, z in ((5.4, 10.2), (15.6, 8.6)):      # paletes com sacos
        for k in range(3):
            c.caixa(x, z + k * .5, 1.5, .3, .12, 'madeira_velha', cor=(1.3, 1.2, 1.1), sombra=False)
        c.caixa(x, z, 1.5, 1.3, .06, 'madeira_velha', y=.12, cor=(1.3, 1.2, 1.1), bloq=False)
        for k in range(6):
            c.caixa(x + .08 + (k % 3) * .46, z + .1 + k // 3 * .58, .42, .5, .24, 'travesseiro', 'tecido', y=.18, uvt='fit', cor=(.85, .74, .55), bloq=False, sombra=False)
    c.quadro('z', 'mural', 12.4, 1.2, 1.2, 1., .3, moldura='metal'); relogio(c, 'x', 12.4, 2.6, .6); c.quadro('x', 'gaveta_aco', 14.2, .1, .9, 1.7, .3)
    return c


@area('Heliporto', 6, FORA)
def _(ac):
    c = porto(ac, 20, 17, 9.4, (0, 13.6, 20, 17))
    c.cil(7.4, 6.8, 5.2, .5, CONC, '15_01_wall', n=28, esc=3., bloq=False); c.anda(3.4, 2.8, 11.4, 10.8, 1, .5)
    def aro(r0, r1, cor, y=.52, n=36):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p = lambda r, t: (7.4 + r * math.cos(t), y, 6.8 + r * math.sin(t))
            c.quad(None, p(r1, a), p(r1, b), p(r0, b), p(r0, a), (0, 1, 0), 'fit', cor)
    aro(4.5, 4.75, (.95, .8, .15)); aro(3.2, 3.35, BR)
    for a in ((6., 5.2, .5, 3.2), (8.4, 5.2, .5, 3.2), (6.5, 6.5, 1.9, .5)):
        c.quad(None, (a[0], .525, a[1] + a[3]), (a[0] + a[2], .525, a[1] + a[3]), (a[0] + a[2], .525, a[1]), (a[0], .525, a[1]), (0, 1, 0), 'fit', BR)
    for i in range(12):
        a = 2 * math.pi * i / 12
        x, z = 7.4 + 5 * math.cos(a), 6.8 + 5 * math.sin(a)
        c.cil(x, z, .1, .16, None, None, y=.5, n=6, cor=(1, .3, .2), corl=(1, .3, .2), bloq=False, sombra=False, lum=True); c.brilho(x, .7, z, .3, (255, 90, 60), 190)
    helicoptero(c, 7.9, 6.8, .5)
    c.caixa(14.6, 1., 4., 3., 2.6, CONC, '15_01_wall', cor=(1.2, 1.2, 1.2)); c.quad('20_01_uminoyeah_window', (18.62, 1.1, 3.4), (18.62, 1.1, 1.8), (18.62, 2., 1.8), (18.62, 2., 3.4), (1, 0, 0)); c.quad('08_01_door01', (15.2, 0, 4.03), (16.4, 0, 4.03), (16.4, 2., 4.03), (15.2, 2., 4.03), (0, 0, 1)); c.quad('20_01_uminoyeah_window', (16.8, 1.1, 4.03), (18.2, 1.1, 4.03), (18.2, 2., 4.03), (16.8, 2., 4.03), (0, 0, 1))
    c.cil(14., 5., .06, 3.2, None, '21_01_pipe01', n=6); c.quad(None, (14., 2.8, 5.1), (15.3, 2.7, 5.1), (15.3, 2.95, 5.1), (14., 3.2, 5.1), (0, 0, 1), 'fit', (1, .45, .1)); c.caixote(17.4, 5., .8); c.caixote(16.4, 5., .7); c.grade(0, 13.4, 20, 13.4, .7)
    c.caixa(14.5, .9, 4.2, 3.2, .14, 'metal', y=2.6, bloq=False, sombra=False); c.cil(17.6, 2., .05, 1.8, None, 'metal', y=2.7, n=5, bloq=False, sombra=False)
    c.cil(15.6, 2.2, .5, .2, None, 'metal', y=3.1, r2=.75, n=14, bloq=False, sombra=False); c.cil(15.6, 2.2, .1, .4, None, 'metal', y=2.7, n=6, bloq=False, sombra=False)
    for i in range(3):
        c.cil(16. + i * .8, 11., .3, .85, 'metal', 'metal', n=12, cor=((.85, .25, .2), (.85, .25, .2), (.95, .75, .2))[i])
    c.caixa(13.4, 11.4, 1.7, .9, .5, 'metal', y=.25, cor=(.95, .8, .3)); c.caixa(13.5, 11.5, .5, .7, .4, 'metal_escuro', y=.75, bloq=False, sombra=False)
    for x in (13.5, 14.6):
        c.caixa(x, 12.2, .34, .16, .34, None, cor=(.1, .1, .1), bloq=False, sombra=False)
    for x in (3., 13., 19.4):
        poste(c, x, 12.6, 2.6, (235, 245, 255))
    for i in range(24):      # rede de seguranca em volta do circulo
        a = 2 * math.pi * i / 24
        c.caixa(7.4 + 5.32 * math.cos(a) - .03, 6.8 + 5.32 * math.sin(a) - .03, .06, .06, .32, 'metal', y=.26, bloq=False, sombra=False)
    tora(c, (13.6, .12, 6.6), (13.6, .12, 8.4), .11, (.9, .3, .25)); c.cil(13.5, 9.1, .16, .42, None, None, n=10, r2=.04, corl=(1, .45, .12)); c.cil(12.9, 3.2, .16, .42, None, None, n=10, r2=.04, corl=(1, .45, .12))
    return c


@area('Cais', 6, FORA)
def _(ac):
    c = porto(ac, 21, 18, 6.4, (0, 9.4, 21, 18))
    for x in (4., 13.):
        c.chao('deque', x, 9.2, x + 2.2, 16.4, .02, 1.6, passo=3); c.quad('deque', (x, -.6, 16.4), (x + 2.2, -.6, 16.4), (x + 2.2, .02, 16.4), (x, .02, 16.4), (0, 0, 1), esc=1.); c.quad('deque', (x + 2.2, -.6, 16.4), (x + 2.2, -.6, 9.4), (x + 2.2, .02, 9.4), (x + 2.2, .02, 16.4), (1, 0, 0), esc=1.)
        for z in (10., 12., 14., 16.):
            for q in (.1, 2.1):
                c.cil(x + q, z, .13, 1.1, '02_06_wood_01', '02_06_wood_01', y=-.7, n=7, sombra=False, bloq=False)
    for x in (4., 13.):
        c.anda(x + .45, 8.8, x + 1.75, 10.6)
    barco(c, 8.4, 11.6, -.65); barco(c, 9.4, 14., -.65, (.8, .95, 1.1)); barco(c, 17.6, 12., -.65, (1.1, .8, .7))
    conteiner(c, .8, .6, CONT[1]); conteiner(c, .8, .6, CONT[3], y=1.62); conteiner(c, 5., .6, CONT[0]); conteiner(c, 9.2, .6, CONT[2])
    # guindaste
    for a, b in ((14.6, 1.), (17., 1.), (14.6, 3.6), (17., 3.6)):
        c.caixa(a, b, .3, .3, 3.6, '21_01_pipe01', cor=(1.6, 1.1, .3))
    c.caixa(14.5, .9, 2.9, 3.1, .35, None, y=3.6, cor=(.92, .62, .1), bloq=False, sombra=False); c.caixa(15., 1.2, 1.5, 1.6, 1.2, None, y=3.95, cor=(.92, .62, .1), bloq=False, sombra=False); c.caixa(15.7, 2., .3, 9., .35, None, y=5., cor=(.92, .62, .1), bloq=False, sombra=False); c.caixa(15.84, 10., .04, .04, 3., None, y=2., cor=(.15,) * 3, bloq=False, sombra=False); c.caixote(15.4, 9.6, .9, 1.2)
    for x, z in ((2.4, 3.6), (3.4, 3.4), (10., 3.6), (11., 3.4)):
        c.caixote(x, z, .8)
    for i in range(3):
        c.cil(19. + (i % 2) * .8, 1.2 + i * .6, .34, .95, None, 'metal', n=10, cor=CONT[i], corl=tuple(v * 1.8 for v in CONT[i]))
    for x in (8., 18.6):
        c.cil(x, 8., .07, 2.6, None, '21_01_pipe01', n=6); c.caixa(x - .3, 7.85, .6, .3, .16, None, y=2.6, cor=(1, .95, .7), bloq=False, sombra=False, lum=True); c.brilho(x, 2.5, 8., .5, (255, 240, 180), 120)
    for x in (3.3, 16.):
        for k in range(3):
            c.caixa(x + .2 + (k % 2) * .5, 13. + k * .8, .4, .34, .3, 'caixote', y=.04, uv='fit', uvt='fit', bloq=False)
    for x, z in ((6.4, 5.4), (12.2, 7.)):      # rolos de corda e redes
        c.cil(x, z, .45, .2, 'anel_tronco', 'tecido', n=12, uvt='fit', cor=(1.15, 1., .75))
    c.quad('grade_ferro', (14.6, .03, 7.8), (16.6, .03, 7.8), (16.6, .03, 6.2), (14.6, .03, 6.2), (0, 1, 0), (0, 0, 3, 2), (.45, .65, .6), tipo='c')
    for i in range(21):
        c.vapor(i + .5, -.62, 9.8, .6, (200, 220, 230), 60)
    return c


@area('Embarque e desembarque', 6, FORA)
def _(ac):
    c = porto(ac, 21, 18, 6, (0, 10., 21, 18))
    navio(c, 1.6, 11.6, 14.6, 4.8)
    # passarela e o terminal
    c.quad('deque', (6., .85, 12.6), (7.8, .85, 12.6), (7.8, .02, 9.2), (6., .02, 9.2), (0, 1, .3), esc=1.); c.grade(6., 9.4, 6., 11.6, .7); c.grade(7.8, 9.4, 7.8, 11.6, .7); c.bloq(6., 9.2, 7.8, 12.)
    c.caixa(1., .8, 9., 3., 2.8, None, '15_01_wall', cor=(.5, .55, .62), corl=(1.25, 1.25, 1.25)); c.caixa(.7, .6, 9.8, 4.6, .2, None, y=2.8, cor=(.16, .32, .62), bloq=False, sombra=False)
    for x in (1.2, 5.4, 9.8):
        c.cil(x, 4.8, .09, 2.8, None, '21_01_pipe01', n=6)
    for x in (2., 4., 7.6):
        c.quad('20_01_uminoyeah_window', (x, 1., 3.83), (x + 1.4, 1., 3.83), (x + 1.4, 2.1, 3.83), (x, 2.1, 3.83), (0, 0, 1))
    c.quad('08_01_door01', (5.8, 0, 3.83), (7.2, 0, 3.83), (7.2, 2.2, 3.83), (5.8, 2.2, 3.83), (0, 0, 1)); c.quad('20_01_uminoyeah_window', (10.03, 1., 3.), (10.03, 1., 1.4), (10.03, 2.1, 1.4), (10.03, 2.1, 3.), (1, 0, 0))
    for x in (2., 7.8):
        c.banco(x, 5., 2., .5, '01_01_wood01')
    for i, (x, z, k) in enumerate(((12.4, 3.4, 0), (13., 3.6, 1), (12.6, 4.2, 3), (4.4, 7.6, 2), (5., 7.8, 0))):
        c.caixa(x, z, .5, .28, .5, None, cor=CONT[k]); c.caixa(x + .16, z + .1, .18, .06, .1, None, y=.5, cor=(.15,) * 3, bloq=False, sombra=False)
    c.cil(14.4, 1.6, .07, 2.9, None, '21_01_pipe01', n=6); c.caixa(13.4, 1.55, 2., .1, .8, None, y=2., cor=(.12, .25, .55), bloq=False, sombra=False); c.quad('02_08_gx_poster', (13.5, 2.05, 1.67), (15.3, 2.05, 1.67), (15.3, 2.75, 1.67), (13.5, 2.75, 1.67), (0, 0, 1))
    conteiner(c, 16.6, .8, CONT[2]); conteiner(c, 16.6, .8, CONT[0], y=1.62)
    for x in (11., 17.6):
        c.cil(x, 8.4, .07, 2.6, None, '21_01_pipe01', n=6); c.caixa(x - .3, 8.25, .6, .3, .16, None, y=2.6, cor=(1, .95, .7), bloq=False, sombra=False, lum=True)
    barco(c, 18.6, 14.8, -.65)
    c.quad('telhado', (.5, 2.95, 5.4), (10.7, 2.95, 5.4), (10.7, 3.5, .5), (.5, 3.5, .5), (0, 1, .1), None, (.24, .42, .85)); c.quad('metal', (.5, 2.8, 5.42), (10.7, 2.8, 5.42), (10.7, 2.98, 5.42), (.5, 2.98, 5.42), (0, 0, 1))
    c.quad('metal', (10.72, 2.8, 5.4), (10.72, 2.8, .5), (10.72, 3.5, .5), (10.72, 2.96, 5.4), (1, 0, 0))
    c.quad('brasao', (6., 2.25, 3.86), (7., 2.25, 3.86), (7., 2.8, 3.86), (6., 2.8, 3.86), (0, 0, 1), 'fit', tipo='c')
    for x, z in ((3.6, 5.6), (8.8, 5.8), (15.4, 3.)):
        vaso(c, x, z, 1.2)
    maquina(c, 4.6, 3.95) ; lixeira(c, 10.4, 5.4); c.quad('passadeira', (5.6, .02, 9.), (8.2, .02, 9.), (8.2, .02, 5.6), (5.6, .02, 5.6), (0, 1, 0), (0, 0, 3, 1), (.3, .45, .9), gira=False)
    for i in range(5):      # boias no casco
        c.cil(4. + i * 1.9, 16.45, .3, .1, None, None, y=-.1, n=12, cor=(.95, .3, .2), bloq=False, sombra=False)
    for i in range(21):
        c.vapor(i + .5, -.62, 10.4, .6, (200, 220, 230), 60)
    return c


@area('Submarino do Almirante', 6)
def _(ac):
    c = Cena(ac, 20, 11, 6.4, amb=.62, tom=(.88, 1, 1.05)); c.luz(5, 2.6, 5, (.3, .8, 1), 6, .7); c.luz(13, 2.6, 4, (1, .8, .5), 6, .5)
    c.sala('21_01_floor02', 'par_metal', 3.8, 2., 2., (1., 1., 1.05), (.92, 1., 1.04)); 
    for x in np.arange(0, 20, 2.45):
        c.faixa('z', 'metal', 0, 3.8, x, x + .22, .3, esc=1., cor=(1.4, 1.4, 1.3))
    for x in (2.6, 7.5, 12.4, 17.3):
        c.quadro('z', '09_01_wall02', x - 1.1 + .02, 1.3, 1.1, 1.1, .1, (1.2, 1.2, 1.2)); c.quadro('z', 'wave_001', x - 1.1 + .02, 1.45, .8, .8, .12, (.3, .75, .95), lum=True)
    # ponte de comando
    c.caixa(.2, 1., 1.3, 8.6, .8, '21_01_floor02', 'gaveta_aco', cor=(1.4, 1.4, 1.4))
    for i in range(5):
        micro(c, .8, 1.8 + i * 1.6, .8, 0)
    c.quadro('x', '08_01_monitor02', 5.4, 1.9, 4.4, 1.6, .1, (1.1, 1.2, 1.2), moldura='f_008', lum=True); c.quadro('x', None, 1.8, 1.9, 1.4, 1.4, .1, (.05, .3, .15), moldura='f_008')
    for r in (.55, .35, .15):
        for i in range(16):
            a = 2 * math.pi * i / 16
            c.quadro('x', None, 1.8 + r * math.cos(a), 2.6 + r * math.sin(a) - .02, .07, .05, .13, (.3, 1, .5), lum=True)
    # periscopio
    c.cil(6., 5., .7, .14, 'metal', 'f_008', n=14, bloq=False); c.cil(6., 5., .17, 3.7, None, '09_01_wall02', n=10, corl=(1.5, 1.5, 1.5)); c.caixa(5.75, 4.7, .5, .6, .5, None, y=1.2, cor=(.3, .32, .35), bloq=False, sombra=False); c.caixa(5.95, 4.2, .1, 1.6, .1, None, y=1.3, cor=(.15,) * 3, bloq=False, sombra=False)
    c.sofa(3., 4.4, 1.2, 0, '02_06_book04', (1.4, .7, .7)); c.mesa(9., 4.2, 2.4, 1.6, .7, '21_01_floor02', (1.3, 1.3, 1.3)); c.quad('02_08_gx_poster', (9.2, .72, 5.6), (11.2, .72, 5.6), (11.2, .72, 4.4), (9.2, .72, 4.4), (0, 1, 0), 'fit', (.8, 1, 1.1))
    for i in range(2):
        for y in (.3, 1.3):
            c.caixa(13.4 + i * 3., .3, 2.6, 1.1, .16, 'metal', y=y, cor=(1.3, 1.3, 1.3), bloq=y < 1, sombra=y < 1); c.caixa(13.45 + i * 3., .35, 2.5, 1., .14, None, y=y + .16, cor=(.25, .4, .6), bloq=False, sombra=False); c.caixa(13.5 + i * 3., .4, .5, .9, .1, '03_01_freezer', y=y + .3, bloq=False, sombra=False)
    c.bloq(13.3, .2, 19.1, 1.5)
    for x in (12., 14.6):
        c.caixa(x, 9., 2., .8, 1., '21_01_floor02', 'gaveta_aco', cor=(1.4, 1.4, 1.4))
    c.cil(8.4, 9.6, .45, 1.6, '09_01_wall02', 'gaveta_aco', n=12, corl=(1.4, 1.4, 1.4)); c.caixote(17.6, 9., .8)
    for y, r in ((3.2, .22), (2.95, .14)):
        c.caixa(0, .3, 20, r, r, 'metal', y=y, cor=(1.5, .9, .6), bloq=False, sombra=False, esc=1.)
    for i in range(3):
        c.cadeira(1.7, 2.2 + i * 2.4, 2, 'couro', (.3, .35, .4))
    for x in (3.6, 8.4, 11.4):
        c.quadro('z', 'monitor', x, 1.3, .7, .55, .1, moldura='metal', lum=True)
    for x in (2., 10., 16.2):
        c.cil(x, .55, .24, .05, None, 'metal', y=2.35, n=12, cor=(.9, .2, .18), bloq=False, sombra=False)
    circulo(c, 6., 5., 1.1, (40, 120, 140), .16); estandarte(c, 'x', 9.6, 1.2, .8, 2., (.12, .3, .55)); lampada(c, 'z', 10.2, 2.5)
    c.quad('mural', (9.15, .715, 5.65), (11.25, .715, 5.65), (11.25, .715, 4.35), (9.15, .715, 4.35), (0, 1, 0), 'fit', (.8, .95, 1)) ; livrinhos(c, 10.8, 5.4, .72, 2)
    for x in (3.4, 5.):
        c.caixa(x, 9.6, 1.4, .8, .9, 'metal', 'armario', uv=(0, 0, 2, 1), cor=(.7, .85, .85))
    return c


# ================================================================ PENHASCO (5) E PRAIA (10)
@area('Penhascos', 5, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 7)
    c.agua(0, 0, 21, 18, -4.2); c.moldura(0, '', fundo=4.8)
    L, N = ilha(c, [(21, 11.2), (17.6, 11.8), (14.4, 10.8), (11.6, 12.6), (8.6, 11.4), (6., 9.4), (4.6, 6.2), (5., 3.), (4., 0)])
    c.saida('01_01_sibaf01', cor=(.95, .97, .95))
    c.trilha([(21, 7.), (17., 7.4), (13.4, 7.2), (10.2, 8.6), (7.8, 8.2)], 1.7); c.clareira(7.9, 8., 1.9, 1.7)
    cerca(c, [(6.1, 7.6), (7.2, 9.3), (9., 10.5), (11.2, 11.3), (13.6, 10.2)])
    c.banco(8.8, 9., 1.7, .45, 'madeira'); 
    for x, z, r, h in ((2.2, 9., 1., 2.3), (5.4, 14.2, 1.2, 2.7), (11.2, 16., .9, 1.7), (16.6, 15.2, 1.2, 2.4), (1.6, 14.6, .7, 1.2), (1.6, 2.8, 1., 2.6)):
        escolho(c, x, z, r, h, -4.2)
    for i in range(4, len(L) - 1, 3):      # pedras soltas no pe do penhasco
        x, z = L[i] + N[i] * 1.15
        if 0 < x < 21 and 0 < z < 18:
            c.pedra(x, z, c.R.uniform(.4, .75), c.R.uniform(.5, 1.), y=-4.35, bloq=False, cor=(1.1, .92, .76)); espuma(c, x, z, 1.15, -4.14, 120)
    for x, z, e, t in ((7., 2.6, 1.5, 'folha'), (9.6, 1.2, 1.35, 'folha'), (6., 5.4, 1.05, 'pinho'), (11.8, 2.2, 1.45, 'pinho'), (13.2, .9, 1.3, 'pinho'), (14.6, 2.6, 1.35, 'folha'), (16.4, 1.2, 1.5, 'pinho'), (17.6, 3., 1.3, 'pinho'), (19.2, 1.4, 1.45, 'folha'), (20.2, 3.4, 1.2, 'pinho'), (18.8, 10., 1.1, 'pinho'), (16.8, 9.8, 1., 'folha')):
        c.arvore(x, z, 0, e, t)
    c.pedra(8.4, 5.2, .75, .8, musgo=.8); c.pedra(9.2, 5.8, .35, musgo=.6); c.pedra(15.4, 9.4, .45, musgo=.6)
    for x, z, e in ((10.4, 3.6, 1.2), (12.8, 4.4, 1.05), (15.8, 4.6, 1.1), (18.6, 5., 1.), (19.8, 8.9, 1.), (7.2, 4.4, .95)):
        c.moita(x, z, 0, e)
    for x, z in ((9.6, 6.6), (11.8, 5.6), (14.2, 5.2), (13.4, 8.8), (6.6, 6.8), (17.2, 5.6), (18., 8.8), (11.6, 9.8)):
        c.florada(x, z, 0, c.R.uniform(.55, .75))
    c.semear(5.6, .8, 20.4, 10.4, 70); c.semear(6., 1., 20., 10., 26, tipo='flores')
    return c


def _dentro(x, z, P):
    r = False
    for i in range(len(P)):
        (a, b), (e, f) = P[i], P[i - 1]
        if (b > z) != (f > z) and x < (e - a) * (z - b) / (f - b) + a:
            r = not r
    return r


def palmeira(c, x, z, h=3.2, y=0):
    """palmeira de tronco curvo, folhas recortadas e cocos"""
    px = x
    for i in range(6):
        nx = x + .075 * (i + 1) ** 1.35
        c.cil((px + nx) / 2, z, .17 - i * .014, h / 6, None, 'casca', y=y + h * i / 6, r2=.14 - i * .012, n=8, bloq=False, sombra=False, cor=(1.25, 1.05, .8)); px = nx
    l = c._luz(np.array([[px, y + h, z]]), np.array([[0, 1., 0]]))[0]
    for i in range(9):
        a = i * 2 * math.pi / 9 + .2
        ux, uz = math.cos(a), math.sin(a)
        k = np.minimum(l, 1.05) * (.8 + .22 * (ux + uz) / 1.4)
        P = [(px + ux * r, y + h + q, z + uz * r) for r, q in ((0, .08), (.85, .36), (1.75, -.3))]
        g = .42
        for j, (v0, v1) in enumerate(((0, .5), (.5, 1))):
            A, B = P[j], P[j + 1]
            q = [(A[0] - uz * g, A[1] - .1, A[2] + ux * g), (B[0] - uz * g, B[1] - .1, B[2] + ux * g), (B[0] + uz * g, B[1] - .1, B[2] - ux * g), (A[0] + uz * g, A[1] - .1, A[2] - ux * g)]
            U_ = ((0, v0), (0, v1), (1, v1), (1, v0))
            for f in ((0, 1, 2), (0, 2, 3)):
                c.tris('palmeira', [[q[t] for t in f], [q[t] for t in f[::-1]]], [[U_[t] for t in f], [U_[t] for t in f[::-1]]], k, 'c', lum=True)
    for a in (.4, 2.2, 4.2):
        c.cil(px + .16 * math.cos(a), z + .16 * math.sin(a), .1, .2, None, 'casca', y=y + h - .16, n=7, r2=.05, bloq=False, sombra=False)
    c.somb(x - .01, z - .01, x + .01, z + .01, y, .5, 1.3); c.bloq(x - .4, z - .4, x + .4, z + .4)


def tubo(c, P, R_, tex, cor=(1, 1, 1), n=8, esc=1.):
    """corpo que segue os pontos P com os raios R_ (para esculturas)"""
    P = np.array(P, float); A = []
    for i in range(len(P)):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t)
        u = np.cross(t, (0, 0, 1.)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .05 else np.array((1., 0, 0)); v = np.cross(t, u)
        A.append([P[i] + R_[i] * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v) for k in range(n)])
    for i in range(len(P) - 1):
        m = (P[i] + P[i + 1]) / 2
        for k in range(n):
            j = (k + 1) % n
            q = [A[i][k], A[i][j], A[i + 1][j], A[i + 1][k]]
            nn = sum(q) / 4 - m
            nn = nn / (np.linalg.norm(nn) + 1e-6)
            g = np.cross(q[1] - q[0], q[2] - q[0])
            if np.dot(g, nn) < 0:
                q = [q[1], q[0], q[3], q[2]]
            c.quad(tex, *[tuple(p) for p in q], tuple(nn), None, cor, esc=esc)


def arranjo(c, x, y, z, e=.8):
    """arranjo de flores para vasos e mesas"""
    e *= .72
    if e > .4:
        q = c.R.choice((0, 1))
        c.placa('folhagem', x, y - .04, z, e * 1.1, e * .95, (.95, 1, .95), uv=(q, 0, 1 - q, 1))
    for a, b, t in ((-.24, .0, .8), (.24, .0, .8), (0, .16, .92)):
        c.florada(x + (a + .08) * e, z + (-a + .08) * e, y - .05 + b * e, t * e, sombra=False)


def casco(c, x, y, z, S, tex, n=22, cor=(1, 1, 1), brilho=.3):
    """corpo liso ao longo de x. S: (dx, altura do centro, meia altura, meia largura, u da textura)"""
    S = np.array(S, float)
    a = np.linspace(0, 2 * np.pi, n + 1)
    X = np.repeat(S[:, :1], n + 1, 1) + x
    Y = S[:, 1:2] + S[:, 2:3] * np.cos(a) + y
    Z = S[:, 3:4] * np.sin(a) + z
    G = np.stack([X, Y, Z], 2)
    gu, gv = np.gradient(G, axis=0), np.stack([np.zeros_like(X), -S[:, 2:3] * np.sin(a), S[:, 3:4] * np.cos(a)], 2)
    N = np.cross(gv, gu)
    N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9
    m = np.stack([np.zeros_like(X), np.cos(a) * np.ones_like(X), np.sin(a) * np.ones_like(X)], 2)
    N = np.where((N * m).sum(2)[..., None] < 0, -N, N)
    L = np.array([.45, .8, .4]); L /= np.linalg.norm(L)
    C = np.array(cor, float) * (1 + brilho * np.clip((N @ L - .55) / .45, 0, 1) ** 3)[..., None]
    V = 1 - np.abs((a / np.pi + 1) % 2 - 1) * np.ones_like(X)            # 1 no teto, 0 na barriga
    P, T, K, Q = [], [], [], []
    for i in range(len(S) - 1):
        for j in range(n):
            I = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
            for f in ((0, 1, 2), (0, 2, 3)):
                p = [G[I[k]] for k in f]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) < 1e-6:
                    continue
                if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), sum(N[I[k]] for k in f)) < 0:
                    f = f[::-1]
                P.append([G[I[k]] for k in f]); T.append([(S[I[k][0], 4], V[I[k]]) for k in f]); K.append([C[I[k]] for k in f]); Q.append([N[I[k]] for k in f])
    c.tris(tex, P, T, np.array(K), suave=np.array(Q))


def chapa(c, P, e, tex=None, cor=(1, 1, 1), eixo=2):
    """placa fina recortada no contorno P (x, y), com espessura e ao longo de z"""
    n = len(P)
    f = lambda q, w: (q[0], q[1], q[2] + w)
    T = [[f(P[0], e / 2), f(P[i], e / 2), f(P[i + 1], e / 2)] for i in range(1, n - 1)]
    T = [t if np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))[2] > 0 else t[::-1] for t in T]
    c.tris(tex, T, [[(p[0], p[1]) for p in t] for t in T], cor)
    m = np.mean(P, 0)
    for i in range(n):
        a, b = np.array(P[i], float), np.array(P[(i + 1) % n], float)
        nn = np.array([b[1] - a[1], a[0] - b[0], 0.])
        if np.dot(nn, (a + b) / 2 - m) < 0:
            nn = -nn
        if nn[0] > 0 or nn[1] > 0:
            c.quad(tex, f(a, -e / 2), f(b, -e / 2), f(b, e / 2), f(a, e / 2), tuple(nn), None, np.array(cor) * 1.1)


def helicoptero(c, x, z, y=0):
    """helicoptero da KaibaCorp: nariz para +x"""
    S = [(-4.3, 1.86, .07, .06, 0.), (-3.4, 1.83, .11, .09, .07), (-2.4, 1.78, .16, .13, .16), (-1.7, 1.72, .27, .22, .25), (-1.25, 1.62, .47, .42, .31), (-.8, 1.55, .64, .6, .38), (-.3, 1.52, .72, .7, .46),
         (.25, 1.5, .74, .73, .55), (.75, 1.48, .73, .72, .64), (1.15, 1.45, .69, .68, .71), (1.5, 1.4, .61, .6, .78), (1.8, 1.33, .5, .49, .85), (2.05, 1.26, .36, .36, .91), (2.2, 1.21, .22, .23, .96), (2.27, 1.18, .05, .06, 1.)]
    casco(c, x, y, z, S, 'helicoptero', 24)
    casco(c, x, y, z, [(-1.35, 2.2, .04, .05, .24), (-1.1, 2.24, .16, .24, .26), (-.5, 2.28, .23, .32, .31), (.15, 2.28, .22, .3, .36), (.5, 2.22, .1, .2, .38)], 'helicoptero', 14)
    # cauda: deriva, estabilizador e rotor
    P = [(x - 4.55, y + 2.75, z), (x - 4.2, y + 2.75, z), (x - 3.55, y + 1.9, z), (x - 4.05, y + 1.74, z), (x - 4.5, y + 1.35, z), (x - 4.62, y + 1.4, z)]
    chapa(c, P, .07, None, (.2, .34, .7))
    c.caixa(x - 3.75, z - .62, .34, 1.24, .05, None, y=y + 1.82, cor=(.86, .89, .94), bloq=False, sombra=False)
    c.cil(x - 4.3, z + .1, .02, .02, None, None, y=y + 2.2, n=6, cor=(.3, .3, .33), bloq=False, sombra=False)
    for a in (.5, 2.07, 3.64, 5.21):
        q = (math.cos(a) * .48, math.sin(a) * .48)
        m = (-math.sin(a) * .035, math.cos(a) * .035)
        k = (x - 4.3, y + 2.2)
        c.quad(None, (k[0] - m[0], k[1] - m[1], z + .12), (k[0] + m[0], k[1] + m[1], z + .12), (k[0] + q[0] + m[0], k[1] + q[1] + m[1], z + .12), (k[0] + q[0] - m[0], k[1] + q[1] - m[1], z + .12), (0, 0, 1), 'fit', (.25, .26, .3))
    # rotor principal
    c.cil(x - .25, z, .09, .34, None, 'metal_escuro', y=y + 2.46, n=8, r2=.06, bloq=False, sombra=False)
    c.cil(x - .25, z, .17, .09, 'metal_escuro', 'metal', y=y + 2.76, n=10, bloq=False, sombra=False)
    for a in (.45, 2.02, 3.59, 5.16):
        u, v = math.cos(a), math.sin(a)
        for r0, r1, w0, w1, k in ((.12, .6, .05, .1, (.42, .44, .48)), (.6, 3.1, .11, .12, (.23, .24, .28)), (3.1, 3.45, .12, .11, (.95, .75, .2))):
            f = lambda r, w: (x - .25 + r * u - w * v, y + 2.82 - .022 * r * r, z + r * v + w * u)
            c.quad(None, f(r0, -w0), f(r0, w0), f(r1, w1), f(r1, -w1), (0, 1, 0), (0, 0, .1, .1), k)
    # esquis
    for q in (-.68, .68):
        tubo(c, [(x - 1.35, y + .07, z + q), (x + 1.35, y + .07, z + q), (x + 1.62, y + .12, z + q), (x + 1.8, y + .26, z + q)], (.05,) * 4, 'metal_escuro', BR, 6)
        for a in (-.75, .8):
            tubo(c, [(x + a, y + .08, z + q), (x + a, y + .5, z + q * .82), (x + a, y + .9, z + q * .45)], (.04,) * 3, 'metal_escuro', BR, 5)
    c.cil(x + .1, z + .8, .03, .3, None, None, y=y + .75, n=4, cor=(.2, .2, .2), bloq=False, sombra=False)
    c.brilho(x - 4.5, y + 2.8, z, .28, (255, 70, 60), 120); c.brilho(x + 2.25, y + 1.2, z + .2, .3, (255, 245, 210), 90)
    c.somb_oval(x + .1, z + .05, 2.3, .95, y, .5); c.somb_oval(x - 3., z + .05, 1.7, .22, y, .4)
    c.bloq(x - 2.2, z - .95, x + 2.4, z + .95); c.bloq(x - 4.7, z - .5, x - 2.2, z + .5)


def mesa_posta(c, x, z, r=.86, cor=(.2, .3, .62), n=4, lug=None):
    """mesa redonda de restaurante: toalha com pregas, sobretoalha, pratos com filete, talheres, tacas e flores"""
    h, q = .64, 18
    P, V, C, S = [], [], [], []
    ang = np.linspace(0, 2 * math.pi, q + 1)
    faixas = ((r, h, 1.), (r + .025, h - .07, .97), (r + .09, .07, .74))
    for (r0, y0, k0), (r1, y1, k1) in zip(faixas, faixas[1:]):
        for i in range(q):
            a, b = ang[i], ang[i + 1]
            d = lambda t, y: .055 * (1 - y / h) * math.cos(t * 7)
            p = lambda rr, y, t: (x + (rr + d(t, y)) * math.cos(t), y, z + (rr + d(t, y)) * math.sin(t))
            s = lambda k, y, t: k * (1 + .2 * (1 - y / h) * math.cos(t * 7))
            m = lambda t: (math.cos(t), .15, math.sin(t))
            if math.cos((a + b) / 2) + math.sin((a + b) / 2) < -.35:
                continue
            Q = [(p(r1, y1, a), s(k1, y1, a), m(a)), (p(r1, y1, b), s(k1, y1, b), m(b)), (p(r0, y0, b), s(k0, y0, b), m(b)), (p(r0, y0, a), s(k0, y0, a), m(a))]
            for f in ((0, 2, 1), (0, 3, 2)):
                P.append([Q[g][0] for g in f]); C.append([np.multiply((.97, .96, .98), Q[g][1]) for g in f]); S.append([Q[g][2] for g in f]); V.append([(ang[i] * r + (.2 if g in (1, 2) else 0), Q[g][0][1]) for g in f])
    c.tris('tecido', P, V, np.array(C), suave=np.array(S, float))
    c.disco(x, z, h, [(0, 0, 1), (r, 0, 1)], 'tecido', q, (1.02, 1.01, 1.02))
    a = r * .92                                     # sobretoalha em losango com as pontas caidas
    k = np.array(cor, float)
    c.quad('tecido', (x - a, h + .006, z), (x, h + .006, z + a), (x + a, h + .006, z), (x, h + .006, z - a), (0, 1, 0), (0, 0, 1, 1), k * 1.25)
    for t in lug if lug is not None else range(n):
        w = t * 2 * math.pi / n
        u, v = math.cos(w), math.sin(w)
        px, pz = x + .55 * r * u, z + .55 * r * v
        c.disco(px, pz, h + .012, [(0, 0, .93), (.105, 0, .9), (.172, .022, 1.02)], None, 8, (1, 1, .99))
        c.disco(px, pz, h + .014, [(0, .03, 1.1), (.075, .006, .8)], None, 5, ((.72, .42, .2), (.45, .66, .3), (.86, .5, .22), (.9, .75, .4))[t % 4])
        for s_, l in ((-.23, .17), (.225, .16)):      # garfo e faca
            a0, b0 = px - v * s_, pz + u * s_
            f = lambda d, e: (a0 + u * d - v * e, h + .013, b0 + v * d + u * e)
            c.quad(None, f(-l / 2, -.009), f(-l / 2, .009), f(l / 2, .009), f(l / 2, -.009), (0, 1, 0), 'fit', (.86, .88, .93))
        gx, gz = px - u * .2 - v * .17, pz - v * .2 + u * .17
        c.cil(gx, gz, .012, .07, None, None, y=h, n=3, cor=(.8, .88, .95), bloq=False, sombra=False); c.cil(gx, gz, .025, .1, None, None, y=h + .07, n=5, r2=.05, corl=(.55, .12, .2) if t % 2 else (.8, .9, .98), bloq=False, sombra=False)
    c.cil(x - .06, z + .06, .05, .12, None, 'ouro', y=h, n=8, r2=.07, bloq=False, sombra=False); c.florada(x - .04, z + .08, h + .08, .36, sombra=False)
    vela(c, x + .13, z - .1, h, .2)
    c.somb_oval(x, z, r * 1.32, f=.5); c.bloq(x - r * .9, z - r * .9, x + r * .9, z + r * .9)


def tora(c, a, b, r=.12, cor=(1, 1, 1), n=8):
    """tora de lenha entre os pontos a e b, com o corte claro na ponta b"""
    a, b = np.array(a, float), np.array(b, float)
    tubo(c, [a, b], (r, r * .92), 'casca', cor, n)
    t = (b - a) / np.linalg.norm(b - a)
    u = np.cross(t, (0, 1., 0)) if abs(t[1]) < .95 else np.array((1., 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(u, t)
    P = [b + t * .004 + r * .92 * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * v) for k in range(n)]
    T, V = [], []
    for k in range(n):
        q = [b + t * .004, P[k], P[(k + 1) % n]]
        w = [(.5, .5)] + [(.5 + .5 * math.cos(2 * math.pi * g / n), .5 + .5 * math.sin(2 * math.pi * g / n)) for g in (k, k + 1)]
        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), t) < 0:
            q, w = q[::-1], w[::-1]
        T.append(q); V.append(w)
    c.tris('anel_tronco', T, V, np.array(cor, float) * 1.1)


def fogueira(c, x, z, e=1., acesa=True):
    """fogueira: roda de pedras, cinza com brasas, lenha em pe e labaredas"""
    c.somb_oval(x, z, 1.15 * e, f=.5)
    c.cil(x, z, .62 * e, .05, 'brasa', 'brasa', n=14, uvt='fit', bloq=False, sombra=False, lum=acesa, cor=(1, 1, 1) if acesa else (.5, .5, .52))
    k = c.sombra; c.sombra = False
    for i in range(11):
        a = 2 * math.pi * i / 11 + c.R.uniform(-.1, .1)
        u, v = math.cos(a), math.sin(a)
        q = 1. if u + v > .3 else 1.12          # as de tras recebem a luz do fogo
        c.pedra(x + .76 * e * u, z + .76 * e * v, c.R.uniform(.17, .23) * e, c.R.uniform(.2, .28) * e, cor=(1.02 * q, .9 * q, .78 * q), bloq=False)
    c.sombra = k
    for i in range(5):
        a = 2 * math.pi * i / 5 + .5
        tora(c, (x + .5 * e * math.cos(a), .06, z + .5 * e * math.sin(a)), (x - .07 * e * math.cos(a + .5), .74 * e, z - .07 * e * math.sin(a + .5)), .075 * e, (.95, .72, .55))
    for a in (.4, 2.6):
        tora(c, (x - .55 * e * math.cos(a), .1, z - .55 * e * math.sin(a)), (x + .55 * e * math.cos(a), .12, z + .55 * e * math.sin(a)), .08 * e, (.8, .6, .46))
    if acesa:
        c.chama(x + .16, .1, z + .16, 1.25 * e, brilho=False)
        c.clarao(x, z, 2.7 * e, forca=58)
        c.brilho(x + .1, .7 * e, z + .1, 1.5 * e, (255, 150, 70), 46)
        for i in range(7):
            c.placa('halo', x + c.R.uniform(-.4, .5) * e, c.R.uniform(1., 2.1) * e, z + c.R.uniform(-.4, .4) * e, .08, .08, (1, .7, .3), 'h', pe=False)
    c.bloq(x - .85 * e, z - .85 * e, x + .85 * e, z + .85 * e)


def cacto(c, x, z, h=1.6):
    k = (.42, .68, .36)
    tubo(c, [(x, 0, z), (x, h * .6, z), (x, h, z)], (.2, .22, .06), 'tecido', k); tubo(c, [(x, h * .35, z), (x + .42, h * .42, z), (x + .45, h * .8, z)], (.1, .12, .05), 'tecido', k, 6)
    c.somb(x - .1, z - .1, x + .1, z + .1, 0, .4, .5); c.bloq(x - .3, z - .3, x + .3, z + .3)


def tubo_vidro(c, x, z, cor, h=2., r=.58):
    """capsula de laboratorio com liquido, bolhas e base de metal"""
    c.cil(x, z, r * 1.25, .3, 'metal', 'metal_escuro', n=16); c.cil(x, z, r * 1.28, .06, None, None, y=.24, n=16, cor=cor, bloq=False, sombra=False, lum=True)
    c.cil(x, z, r, h, None, None, y=.3, n=16, cor=np.array(cor) * .62, bloq=False, sombra=False, lum=True)
    c.cil(x, z, r * 1.25, .34, 'metal', 'metal', y=.3 + h, n=16, r2=r * .9, bloq=False, sombra=False)
    for i in range(6):
        c.placa('halo', x + r * .5 + .12 * math.sin(i * 2.), .5 + i * h / 7, z + r * .5, .16, .16, np.minimum(np.array(cor) + .35, 1), 'h', pe=False)
    c.placa('halo', x + .3, .3 + h / 2, z + .3, r * 1.5, h * 1.1, np.array(cor) * .5, 'h', pe=False)
    c.placa('fumaca', x + .3, .4, z + .3, r * 1.2, h * .8, np.array(cor) * .4, 'h')
    for q in (-.25, .2):
        c.caixa(x + q, z - r * 1.6, .1, r, .1, 'metal_escuro', y=.5 + h, bloq=False, sombra=False)


def bancada(c, x, z, w, d, h=.85, n=None):
    """bancada de laboratorio: tampo claro e gavetas de aco"""
    c.bloco(x, z, w, d, h, 'metal', 'gaveta_aco', uv=(0, 0, n or max(1, round(max(w, d) / .8)), 2), cor=(1, 1, 1), sombra=True, bloq=True)


def guardasol(c, x, z, cor):
    """guarda-sol de gomos com franja e a toalha listrada"""
    c.cil(x, z, .045, 2.4, None, 'metal', n=6); n = 12
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        k = np.array(cor if i % 2 else (.98, .97, .93)); p = lambda r, y, t: (x + r * math.cos(t), y, z + r * math.sin(t))
        for r0, y0, r1, y1 in ((0, 2.5, .7, 2.32), (.7, 2.32, 1.3, 1.9)):
            m = (a + b) / 2; g = .86 + .16 * (math.cos(m) + math.sin(m)) / 1.4
            f = [[p(r0, y0, a), p(r1, y1, b), p(r1, y1, a)]] + ([[p(r0, y0, a), p(r0, y0, b), p(r1, y1, b)]] if r0 else [])
            c.tris('tecido', f, [[(q[0], q[2]) for q in t] for t in f], np.minimum(k * g, 1), lum=True)
        c.quad('tecido', p(1.3, 1.76, b), p(1.3, 1.76, a), p(1.3, 1.9, a), p(1.3, 1.9, b), (math.cos(a), 0, math.sin(a)), 'fit', k * .85)
    c.somb(x - .5, z - .5, x + .5, z + .5, 0, .42, 1.)


@area('Praia', 10, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 6)
    c.moldura(0, '', fundo=1.)
    c.chao('20_01_jimen', 0, 0, 21, 11., esc=2.5, passo=3); c.saida('20_01_jimen')
    c.agua(0, 12.2, 21, 18, -.4, (.16, .5, .66)); c.quad('20_01_jimen', (0, -.42, 13.), (21, -.42, 13.), (21, 0, 11.), (0, 0, 11.), (0, 1, .2), None, (.85, .78, .68), esc=2.5); c.anda(0, 11., 21, 18, 0)
    for i in range(21):
        c.brilho(i + .5, -.3, 13. + .25 * math.sin(i * 1.3), .5, (200, 225, 235), 50)
    c.peca('barraca', 6.4, 3., 0, 0, 1.15)
    for x, z, k in ((11.6, 8.2, (.9, .2, .2)), (15.2, 8.8, (.2, .5, .9)), (4., 9., (.95, .7, .15))):
        guardasol(c, x, z, k); c.quad(None, (x + .5, .02, z + 1.6), (x + 1.4, .02, z + 1.6), (x + 1.4, .02, z - .4), (x + .5, .02, z - .4), (0, 1, 0), 'fit', k); c.cil(x + .95, z - .1, .01, .01, None, None, bloq=False, sombra=False)
    # rede de volei
    for x in (13., 18.4):
        c.cil(x, 3., .07, 2.1, None, '02_06_wood_01', n=6)
    [c.caixa(13., 2.98, 5.4, .03, .03, None, y=1.2 + i * .16, bloq=False, sombra=False) for i in range(6)]; [c.caixa(13. + i * .3, 2.98, .02, .03, .8, None, y=1.2, bloq=False, sombra=False) for i in range(19)]
    for a in ((12.8, .8, 5.8, .1), (12.8, 5., 5.8, .1), (12.8, .8, .1, 4.3), (18.5, .8, .1, 4.3)):
        c.quad(None, (a[0], .02, a[1] + a[3]), (a[0] + a[2], .02, a[1] + a[3]), (a[0] + a[2], .02, a[1]), (a[0], .02, a[1]), (0, 1, 0), 'fit', (.2, .4, .8))
    c.cil(15., 5.6, .2, .36, None, None, n=8, corl=(1, .85, .3), r2=.14, bloq=False)
    for x, z, h in ((1.4, 6.8, 3.4), (10.6, 1.6, 3.6), (19.6, 8.6, 3.), (1.2, 1.4, 3.), (11.6, 2.4, 2.8)):
        palmeira(c, x, z, h)
    c.pedra(19.8, 12.4, .9, 1., '06_01_ground01', y=-.4, bloq=False); c.pedra(1., 12.6, .8, .9, '06_01_ground01', y=-.4, bloq=False); barco(c, 8., 14.6, -.36)
    for x, z in ((7.6, 9.8), (8.3, 10.2), (17.6, 10.2)):
        c.cil(x, z, .3, .35, None, '20_01_jimen', n=8, r2=.12, corl=(.95, .88, .75), bloq=False)
    for i in range(21):      # areia molhada e a espuma da onda
        A, B_ = 12.55 + .22 * math.sin(i * .8), 12.55 + .22 * math.sin(i * .8 + .8)
        c.quad('espuma', (i, -.3, B_ * 0 + A + .9), (i + 1, -.3, B_ + .9), (i + 1, -.3, B_), (i, -.3, A), (0, 1, 0), (i / 4, 1, (i + 1) / 4, 0), tipo='c', cor=(.98, 1, 1), lum=True)
    for x, z, k in ((11.6, 8.2, (.9, .2, .2)), (15.2, 8.8, (.2, .5, .9)), (4., 9., (.95, .7, .15))):
        c.quad('toldo' if k[0] > .8 and k[1] < .5 else 'toldo_azul' if k[2] > .5 else 'toldo_ouro', (x + .48, .03, z + 1.65), (x + 1.42, .03, z + 1.65), (x + 1.42, .03, z - .45), (x + .48, .03, z - .45), (0, 1, 0), (0, 0, .5, 1)); c.caixa(x + .6, z - .38, .7, .34, .08, 'travesseiro', 'tecido', y=.03, uvt='fit', bloq=False, sombra=False)
    bola(c, 13.6, 10., .24, (.95, .35, .3)); bola(c, 9.4, 6.6, .22, (.98, .85, .3))
    for i, k in enumerate(((.95, .35, .3), (.3, .6, .95), (.98, .82, .3))):      # pranchas
        x = 2.6 + i * .6
        for t in ([(x - .24, .1, 5.), (x + .24, .1, 5.), (x + .22, 1.5, 4.9)], [(x - .24, .1, 5.), (x + .22, 1.5, 4.9), (x - .22, 1.5, 4.9)], [(x - .22, 1.5, 4.9), (x + .22, 1.5, 4.9), (x, 2.1, 4.85)]):
            c.tris('metal', [t], [[(p[0], p[1]) for p in t]], k)
    c.bloq(2.2, 4.7, 4.2, 5.2); c.caixa(2.2, 4.8, 2., .08, .1, 'madeira', y=1.1, bloq=False, sombra=False)
    c.caixa(9.8, 4.6, .8, .5, .5, 'metal', cor=(.4, .7, .95)); c.caixa(9.78, 4.58, .84, .54, .08, 'metal', y=.5, bloq=False, sombra=False)
    c.semear(.6, .6, 2.6, 8., 8, cor=(1, .95, .6)); c.semear(10., .6, 12.4, 3.4, 8, cor=(1, .95, .6))
    return c


@area('Costões rochosos', 10, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 6.6)
    c.agua(0, 0, 21, 18, -1.1, (.14, .46, .62)); c.moldura(0, '', fundo=1.8)
    L, N = ilha(c, [(21, 9.2), (18., 9.8), (15., 8.8), (12.2, 10.), (9., 9.2), (6.6, 10.6), (3.4, 10.2), (0, 11.4)], 0, -1.1, 'rocha_chao', cor=(1.08, .96, .82), seed=9)
    c.rocha('z', 6., tex='rocha', topo='grass_003', cor=(1.12, .94, .76), irr=.75, incl=.9); c.saida('rocha_chao')
    for x in (1.6, 8.6, 17.8):
        c.quad('hera', (x - 1.3, 2.7, .55), (x + 1.3, 2.7, .55), (x + 1.3, 6.05, .0), (x - 1.3, 6.05, .0), (0, .3, 1), 'fit', tipo='c')
    # contrafortes do paredao, que quebram a linha reta
    for x, r, h in ((.7, 1.5, 3.6), (4.6, 1.15, 2.3), (6., .8, 1.4), (10.8, 1.2, 2.6), (15.8, 1.35, 3.1), (17.4, .8, 1.5), (20.3, 1.3, 3.4)):
        c.pedra(x, .7, r, h, cor=(1.1, .94, .78), musgo=.35)
    # gruta
    c.quad(None, (12.1, 0, .62), (14.5, 0, .62), (14.1, 2.2, .5), (12.6, 2.4, .5), (0, 0, 1), 'fit', (.035, .04, .06), lum=True)
    c.pedra(13.3, .5, 1.4, .9, y=2., bloq=False, cor=(1.08, .92, .77)); c.brilho(13.3, .9, .9, .8, (90, 150, 190), 60)
    # piscinas de mare: agua rasa cercada de pedra, com estrelas-do-mar
    for x, z, r, q in ((5.6, 5.4, 2.1, 1.5), (16.6, 5.6, 1.3, 1.), (10.2, 7.2, 1.05, .8)):
        lagoa(c, x, z, r, q, (.42, .86, .9), 'rocha', 20 if r > 2 else 13, y=.03)
    def estrela(x, z, k, e=.2, y=.04):
        g = c.R.random() * 6
        c.tris(None, [[(x, y + .05, z), (x + e * math.cos(g + i * 1.2566), y, z + e * math.sin(g + i * 1.2566)), (x + e * .42 * math.cos(g + (i + s * .5) * 1.2566), y, z + e * .42 * math.sin(g + (i + s * .5) * 1.2566))][::-s] for i in range(5) for s in (1, -1)], [[(0, 0)] * 3] * 10, k)
    for x, z, k in ((8.4, 5., (1, .5, .25)), (7.9, 6.9, (.95, .35, .4)), (3.4, 7.6, (1, .62, .3)), (14.6, 6.8, (.98, .45, .3)), (12.2, 8.4, (.9, .4, .55))):
        estrela(x, z, k)
    for x, z, r, h in ((2.6, 14.6, 1.4, 3.2), (7.6, 15.8, 1., 2.), (12.2, 13.4, .9, 1.5), (16.4, 15.4, 1.5, 3.6), (19.6, 12.8, .8, 1.3)):
        escolho(c, x, z, r, h, -1.1)
    for i in range(1, len(L) - 1):      # rebentacao na beira
        x, z = L[i] + N[i] * .8
        if i % 3 == 0 and .5 < x < 20.5:
            c.pedra(x, z, c.R.uniform(.35, .7), c.R.uniform(.45, .95), y=-1.2, bloq=False, cor=(1.05, .93, .8))
        if .5 < x < 20.5:
            espuma(c, x, z + .1, 1., -1.03, 110)
    for x, z, r in ((8.6, 3., .8), (9.3, 3.6, .4), (2.4, 4., .6), (18.6, 3.2, .7), (19.4, 8.2, .55), (13.6, 5.4, .45), (2., 8.6, .5), (14.9, 3.4, .35)):
        c.pedra(x, z, r, cor=(1.08, .96, .84), musgo=.3)
    # restos trazidos pelo mar: tronco, rede, caixote, conchas
    tora(c, (10.6, .16, 4.4), (12.6, .16, 5.1), .15, (1.25, 1.2, 1.1)); c.somb_oval(11.6, 4.75, 1.2, .5); tora(c, (11.4, .3, 4.7), (12., .62, 4.3), .06, (1.25, 1.2, 1.1), 5); c.bloq(10.6, 4.3, 12.6, 5.2)
    c.caixote(19., 4.6, .7); c.cil(18.1, 4.9, .3, .8, 'madeira', 'barril', n=12); barco(c, 9.8, 12.4, -1.05)
    for _ in range(5):
        x, z = c.R.uniform(1., 20.), c.R.uniform(2.6, 8.6); c.pedra(x, z, c.R.uniform(.06, .13), .07, cor=c.R.choice(((1.3, 1.2, 1.05), (1.1, 1., .9), (1.35, 1.15, 1.1))), bloq=False)
    return c


# ================================================================ VULCAO (9)
VK = '19_01_wall'
VC = '19_01_imen'


def vulcao(ac, w, d, pz=None, h=(4.4, 4.4), fora=False, amb=.62, tom=(1.1, .9, .82), **k):
    c = Cena(ac, w, d, pz, amb=amb, tom=tom, **k)
    c.alt_r = h
    return c


def fecha_vulcao(c, cor=(1.2, 1.05, .95), topo=VC):
    hx, hz = c.alt_r
    c.chao(VC, esc=3., passo=1.6, cor=(1.15, 1.05, 1.))
    if hx:
        c.rocha('x', hx, tex=VK, cor=cor, topo=topo)
    if hz:
        c.rocha('z', hz, tex=VK, cor=cor, topo=topo)
    c.moldura(max(hx, hz), ''); c.saida(VC, cor=(1.15, 1.05, 1.))


def fumaca(c, x, z, y=.4, n=3, cor=(120, 105, 100)):
    for i in range(n):
        c.brilho(x + .2 * i, y + i * .8, z - .1 * i, .6 + i * .3, cor, 70 - i * 12)


def poca_lava(c, x, z, r, rz=None, n=16, y=.03):
    rz = rz or r
    P = [(x + r * c.R.uniform(.88, 1.1) * math.cos(2 * math.pi * i / n), z + rz * c.R.uniform(.88, 1.1) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    T = [[(x, y, z), (P[(i + 1) % n][0], y, P[(i + 1) % n][1]), (P[i][0], y, P[i][1])] for i in range(n)]
    V = [[(p[0] / 3, p[2] / 3) for p in t] for t in T]
    c.tris('19_01_wave_02', T, V, (1, .16, 0), lum=True); c.tris('19_01_wave_04', [[(p[0], y + .015, p[2]) for p in t] for t in T], V, tipo='a', corm=(204, 150, 0, 220))
    for i, (a, b) in enumerate(P):
        c.pedra(min(max(a, .3), c.w - .3), min(max(b, .3), c.d - .3), c.R.uniform(.25, .45), .4, VK, (1.1, .9, .8), bloq=False)
    c.bloq(max(0, x - r), max(0, z - rz), min(c.w, x + r), min(c.d, z + rz)); c.brilho(x, .5, z, r * 1.2, (255, 110, 30), 110)


@area('Base do vulcão', 9, FORA)
def _(ac):
    c = vulcao(ac, 21, 18, 11, (0, 0), amb=.92, tom=(1.02, .97, .92)); c.luz(4, 4, 4, (1, .4, .1), 6, .4)
    c.chao('ground_03', esc=3., passo=2.); c.moldura(0, '', fundo=1.); c.saida('grass_003')
    # o cone do vulcao
    n = 22
    for y0, y1, r0, r1, k in ((0, 2.4, 7.4, 5.2, 1.15), (2.4, 5., 5.2, 3.2, 1.05), (5., 7., 3.2, 2., .95)):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p = lambda r, y, t: (max(0, 6. + r * math.cos(t) * (1 + .07 * math.sin(t * 5 + y))), y, max(0, 5.6 + r * math.sin(t) * (1 + .07 * math.cos(t * 6 + y))))
            m = (a + b) / 2
            c.quad(VK, p(r0, y0, b), p(r0, y0, a), p(r1, y1, a), p(r1, y1, b), (math.cos(m), .8, math.sin(m)), (i * .7, y0 / 2.5, i * .7 + .7, y1 / 2.5), (k, k * .92, k * .85))
    c.cil(6., 5.6, 1.95, .02, None, None, y=6.9, n=18, cor=(1, .35, .05), bloq=False, sombra=False, lum=True); c.brilho(6., 7.2, 5.6, 2.2, (255, 120, 40), 170); fumaca(c, 6., 5.6, 7.8, 4)
    for i in range(6):
        y = 6.8 - i * 1.1; r = 2.1 + i * .92; c.quad('19_01_wave_02', (6 + (r + .9) * .8, max(.05, y - 1.1) + .12, 5.6 + (r + .9) * .62 + .35), (6 + (r + .9) * .8 + .3, max(.05, y - 1.1) + .12, 5.6 + (r + .9) * .62 - .3), (6 + r * .8 + .25, y + .12, 5.6 + r * .62 - .25), (6 + r * .8, y + .12, 5.6 + r * .62 + .3), (.6, .6, .5), 'fit', (1, .3, .03), lum=True)
    c.bloq(0, 0, 12.6, 9.); c.bloq(2., 8., 10.4, 12.4)
    caminho(c, [(21, 11), (16, 11), (13.6, 8.), (13.4, 3.)], 2., VC); caminho(c, [(16, 11), (11.8, 13.6), (3., 14.6)], 2., VC)
    c.caixa(16.4, 8.4, .14, .14, 1.4, '02_06_wood_01'); c.caixa(15.9, 8.46, 1.3, .08, .55, '02_06_wood_01', y=.9, cor=(1.2, 1.1, 1), bloq=False, sombra=False); c.quad(None, (16.1, 1.02, 8.55), (17., 1.02, 8.55), (17., 1.34, 8.55), (16.1, 1.34, 8.55), (0, 0, 1), 'fit', (.85, .65, .1))
    c.bosque(15.6, .7, 20.4, 6.8, 15, esc=(1.1, 1.8)); c.bosque(8., 15.6, 20., 17.4, 10, esc=(1., 1.5)); c.bosque(17., 13., 20.4, 15., 4, esc=(1., 1.5))
    for x, z, r in ((14.4, 5., .6), (11.8, 11.4, .7), (1.4, 12.4, .8), (6., 16.4, .6), (14., 13.8, .4)):
        c.pedra(x, z, r, cor=(1.1, 1, .92))
    for i in range(7):
        a = -.3 + i * .32; c.pedra(6. + 7.9 * math.cos(a), 5.6 + 7.9 * math.sin(a), c.R.uniform(.35, .7), tex='rocha_vulcao', cor=(1.3, 1.15, 1.1))
    c.semear(12.4, .6, 20.4, 7.4, 22, cor=(.95, .95, .75)); c.semear(.8, 13.4, 20.4, 17.4, 40, cor=(.95, .95, .75)); fumaca(c, 13.4, 5.6, .3, 2)
    sub_mata(c, 8, z0=12.8)
    return c


@area('Trilhas do vulcão', 9, FORA)
def _(ac):
    c = vulcao(ac, 20, 17, 13, (7., 6.), amb=.85, tom=(1.06, .95, .88)); c.luz(14, 1, 3, (1, .4, .1), 5, .5); fecha_vulcao(c)
    K = dict(corl=(1.15, 1.02, .92), esc=2.5, passo=1.6, sombra=False)
    # tres patamares em zigue-zague
    c.caixa(0, 6.4, 15., 4., 1.5, VC, VK, topo_y=True, cor=(1.15, 1.05, 1), **K); c.caixa(0, 0, 15., 6.4, 3., VC, VK, topo_y=True, cor=(1.15, 1.05, 1), **K)
    c.degraus(15., 7.4, 3.4, 2.4, 1.5, 7, 'x', VK, (1.2, 1.08, .98), sobe=-1); c.degraus(1.2, 6.4, 2.4, 3., 1.5, 7, 'z', VK, (1.2, 1.08, .98), sobe=-1, y=1.5)
    c.bloq(0, 10.1, 15.3, 10.8); c.bloq(14.7, 6.2, 15.3, 7.4); c.bloq(14.7, 9.8, 15.3, 10.6); c.bloq(3.6, 6.1, 15.3, 6.8); c.bloq(14.7, 0, 15.3, 6.6); c.bloq(0, 6.1, 1.2, 6.9); c.bloq(.7, 6.4, 1.25, 9.4); c.bloq(3.55, 6.4, 4.1, 8.6)
    for x in np.arange(4., 15., 1.8):
        c.caixa(x, 6.1, .12, .12, .8, '02_06_wood_01', y=3., bloq=False, sombra=False); c.caixa(x, 10.1, .12, .12, .8, '02_06_wood_01', y=1.5, bloq=False, sombra=False)
    for y, z in ((3.6, 6.12), (2.1, 10.12)):
        c.caixa(4. if z < 7 else 1., z, 11. if z < 7 else 13.8, .06, .06, None, y=y, cor=(.6, .5, .35), bloq=False, sombra=False)
    c.quad(None, (9., 3., .3), (11., 3., .3), (10.7, 5., .1), (9.3, 5., .1), (0, 0, 1), 'fit', (.04, .02, .02)); c.pedra(8.6, .8, .6, 1.4, y=3., bloq=False); c.pedra(11.4, .8, .6, 1.5, y=3., bloq=False)
    poca_lava(c, 17.4, 3., 1.5, 1.8); fumaca(c, 17.4, 3.); caminho(c, [(20, 13), (17.6, 12.4), (17., 8.8)], 1.8, 'ground_03')
    for x, z, r in ((3., 13., .8), (8., 14.6, .7), (12.6, 12.2, .5), (18.6, 6.2, .6), (13.6, 15.6, .8)):
        c.pedra(x, z, r, cor=(1.15, 1, .9))
    c.bosque(1., 14.2, 6., 16.4, 5, esc=(.9, 1.3)); c.bosque(15.4, 14.6, 19.4, 16.4, 5, esc=(.9, 1.3))
    for x, z in ((6.2, 8.4), (12.4, 8.), (4.4, 3.)):
        fumaca(c, x, z, 1.7 if z > 6.4 else 3.2, 2)
    for i, (x, y, z) in enumerate(((10.4, 0, 14.6), (15.6, 0, 11.6), (5.4, 0, 12.2))):
        c.pedra(x, z, .3, tex='rocha_vulcao', cor=(1.4, 1.2, 1.1)); c.tufo(x + .5, z + .2, 0, .8, cor=(1, .95, .65))
    lampada(c, 'z', 7.8, 4.4) ; c.chama(12.2, 3., .8, .5)
    c.quad('halo', (15.4, .04, 5.6), (19.6, .04, 5.6), (19.6, .04, .6), (15.4, .04, .6), (0, 1, 0), 'fit', tipo='a', corm=(150, 60, 20, 255))
    for x, z in ((3., 9.6), (9., 12.), (16., 14.6)):
        c.moita(x, z, 0, .7, (.9, .8, .5))
    return c


@area('Encostas do vulcão', 9, FORA)
def _(ac):
    c = vulcao(ac, 21, 17, 10, (7.4, 0), amb=.86, tom=(1.06, .95, .88)); c.luz(9, 1.5, 7, (1, .4, .1), 7, .8); fecha_vulcao(c)
    # rio de lava que desce a encosta
    P = [(0, 5.), (3., 5.4), (6.4, 7.), (9.6, 7.2), (12.4, 4.8), (14., 0)]
    for (a, b), (e, f) in zip(P, P[1:]):
        L = math.hypot(e - a, f - b); nx, nz = -(f - b) / L * .9, (e - a) / L * .9; ux, uz = (e - a) / L * .25, (f - b) / L * .25
        q = [(max(0, a - ux + nx), max(0, b - uz + nz)), (max(0, e + ux + nx), max(0, f + uz + nz)), (max(0, e + ux - nx), max(0, f + uz - nz)), (max(0, a - ux - nx), max(0, b - uz - nz))]
        c.quad('lava', *[(x, .03, z) for x, z in q], (0, 1, 0), None, (1, .8, .7), lum=True);
        for i in range(int(L / .7) + 1):
            t = i / max(1, int(L / .7))
            for s in (-1.15, 1.15):
                x, z = a + (e - a) * t + nx * s, b + (f - b) * t + nz * s
                if .3 < x < 20.6 and .3 < z < 16.6 and not (6.8 < x < 9.2):
                    c.pedra(x, z, c.R.uniform(.25, .5), .45, VK, (1.1, .92, .82), bloq=False)
            x, z = a + (e - a) * t, b + (f - b) * t
            c.bloq(max(0, x - 1.), max(0, z - 1.), min(c.w, x + 1.), min(c.d, z + 1.))
        c.brilho((a + e) / 2, .5, (b + f) / 2, 1.5, (255, 110, 30), 80)
    queda(c, 'x', 5., 1.5, 7., .4, (255, 120, 20, 230))
    c.chao(VK, 7., 5.4, 9., 9., .22, 2., (1.25, 1.1, 1), passo=1.4); c.quad(VK, (7., 0, 9.), (9., 0, 9.), (9., .22, 9.), (7., .22, 9.), (0, 0, 1)); c.quad(VK, (9., 0, 9.), (9., 0, 5.4), (9., .22, 5.4), (9., .22, 9.), (1, 0, 0))
    for x, z, h in ((3., 2., 2.6), (8., 2., 1.6), (17.6, 3., 3.), (19.4, 5.6, 1.6), (2., 14., 2.), (11., 14.6, 1.4)):
        c.pedra(x, z, h * .45, h, VK, (1.15, 1, .9), n=9)
    c.luz(3., 2., 5., (1, .45, .12), 6, .9); caminho(c, [(21, 10), (15, 10.6), (8, 11), (3, 10)], 1.8, 'ground_03'); fumaca(c, 5., 12.6); fumaca(c, 16., 6.4); fumaca(c, 13., 13.6); c.bosque(14., 14., 20.4, 16.4, 5, esc=(.9, 1.3))
    for x, z in ((3., 5.4), (6., 6.8), (10.6, 6.4), (13., 3.)):
        c.quad('halo', (x - 2.4, .035, z + 2.4), (x + 2.4, .035, z + 2.4), (x + 2.4, .035, z - 2.4), (x - 2.4, .035, z - 2.4), (0, 1, 0), 'fit', tipo='a', corm=(130, 50, 15, 255)); c.vapor(x, .9, z, 1.3, (150, 80, 40), 60)
    for x, z in ((6.6, 13.2), (15.8, 8.2), (18.4, 12.8), (3.4, 12.2)):
        c.pedra(x, z, .3, tex='rocha_vulcao', cor=(1.4, 1.2, 1.1)); c.tufo(x + .5, z + .2, 0, .8, cor=(1, .95, .65))
    return c


@area('Cratera principal do vulcão', 9, ESCURO)
def _(ac):
    c = vulcao(ac, 21, 18, 9, (6.4, 6.4), amb=0.62, tom=(1.1, .8, .72))
    for x, z in ((7, 7), (11, 11), (5, 12), (12, 5)):
        c.luz(x, .8, z, (1, .42, .12), 7.5, .8)
    c.chao(VC, 0, 0, 21, 18, esc=3., passo=1.6, cor=(1.15, 1.05, 1.)); c.rocha('x', 6.4, tex=VK, cor=(1.3, 1.05, .95), topo=VC); c.rocha('z', 6.4, tex=VK, cor=(1.3, 1.05, .95), topo=VC); c.moldura(0, ''); c.saida(VC)
    n = 30; x0, z0 = 8.6, 9.
    P = [(x0 + (5.6 + .4 * math.sin(i * 2.1)) * math.cos(2 * math.pi * i / n), z0 + (5.4 + .4 * math.cos(i * 1.7)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    T = [[(x0, .04, z0), (P[(i + 1) % n][0], .04, P[(i + 1) % n][1]), (P[i][0], .04, P[i][1])] for i in range(n)]; V = [[(p[0] / 4, p[2] / 4) for p in t] for t in T]
    c.tris('19_01_wave_02', T, V, (1, .16, 0), lum=True); c.tris('19_01_wave_04', [[(p[0], .06, p[2]) for p in t] for t in T], V, tipo='a', corm=(204, 150, 0, 220))
    for i in range(-12, 13):
        for j in range(-12, 13):
            if (i * i + j * j) * .25 < 27:
                c.anda(x0 + i * .5 - .24, z0 + j * .5 - .24, x0 + i * .5 + .24, z0 + j * .5 + .24, 0)
    for a, b in P:
        c.pedra(a, b, c.R.uniform(.45, .8), c.R.uniform(.4, .8), VK, (1.2, .95, .85), bloq=False)
    for a, b, r in ((6.6, 7., .8), (10., 11., .9), (10.4, 6.6, .6), (6.6, 11.4, .6)):
        c.cil(a, b, r, .3, VC, VK, n=9, cor=(1.1, .9, .8), bloq=False, sombra=False)
    for a, b in ((8.4, 9.), (6., 9.4), (11.4, 9.), (8.6, 5.6), (8.6, 12.6)):
        c.brilho(a, .7, b, 1.5, (255, 130, 40), 90)
    for a, b, h in ((1.6, 2., 3.), (16.4, 2., 3.4), (18.6, 4., 2.), (1.4, 16., 2.2), (15.6, 15.4, 1.8), (19.4, 13.4, 1.4)):
        c.pedra(a, b, h * .42, h, VK, (1.25, 1., .9), n=9)
    fumaca(c, 8.6, 9., 2., 4); fumaca(c, 16.8, 6.); c.caixa(15.6, 8., .14, .14, 1.4, '02_06_wood_01'); c.caixa(15.62, 7.4, .08, 1.3, .55, '02_06_wood_01', y=.9, bloq=False, sombra=False)
    for i in range(10):      # fagulhas
        c.brilho(5. + (i * 1.7) % 7.4, .8 + (i % 4) * .8, 5.6 + (i * 2.3) % 7., .22, (255, 170, 70), 230)
    c.quad('halo', (.4, .035, 17.2), (17., .035, 17.2), (17., .035, .6), (.4, .035, .6), (0, 1, 0), 'fit', tipo='a', corm=(110, 40, 10, 255))
    for x, z in ((14.8, 10.6), (3.2, 4.4), (12.8, 15.6), (17.6, 11.8)):
        c.pedra(x, z, .4, tex='rocha_vulcao', cor=(1.5, 1.2, 1.1))
    return c


@area('Duelo contra Nightshroud', 9, ESCURO)
def _(ac):
    c = vulcao(ac, 21, 18, 9, (6.4, 6.4), amb=0.6, tom=(1.1, .78, .72))
    for x, z in ((4, 4), (13, 4), (4, 14), (13, 14)):
        c.luz(x, .2, z, (1, .42, .12), 8, .9)
    c.agua(0, 0, 21, 18, -.8, tipo='lava'); c.rocha('x', 7.2, tex=VK, cor=(1.3, 1.05, .95), topo=VC, y=-.8); c.rocha('z', 7.2, tex=VK, cor=(1.3, 1.05, .95), topo=VC, y=-.8); c.moldura(6.4, '', fundo=1.4); c.anda(0, 0, 21, 18, 0)
    c.chao(VC, 17.4, 5., 21, 13., esc=3., passo=1.6, cor=(1.15, 1.05, 1.)); c.saida(VC)
    for q in np.arange(5.2, 13., .75):
        c.pedra(17.4, q, .55, 1., VK, (1.2, .95, .85), y=-.8, bloq=False)
    for q in np.arange(17.8, 21, .75):
        c.pedra(q, 13., .5, .9, VK, (1.2, .95, .85), y=-.8, bloq=False)
    # plataforma suspensa por correntes de energia
    c.cil(8.4, 9., 5., .55, '16_01_jimen2', RUI, y=-.35, n=28, cor=(1.25, 1.05, 1.), corl=(1.2, .95, .85), bloq=False, sombra=False)
    for i in range(-10, 11):
        for j in range(-10, 11):
            if (i * i + j * j) * .25 < 21.5:
                c.anda(8.4 + i * .5 - .2, 9 + j * .5 - .2, 8.4 + i * .5 + .2, 9 + j * .5 + .2, 1, .2)
    c.chao(RUI, 13., 8., 17.6, 10., .12, 1.5, (1.2, 1.05, 1.), passo=1.4); c.quad(RUI, (13., -.4, 10.), (17.6, -.4, 10.), (17.6, .12, 10.), (13., .12, 10.), (0, 0, 1), None, (1.1, .9, .8), esc=1.5)
    c.anda(12.4, 8., 17.8, 10., 1, .15); c.campo(6.2, 5., 4.4, 8., (1.7, 1.5, 1.4), .22)
    for i in range(6):
        a = math.pi / 6 + i * math.pi / 3
        x, z = 8.4 + 4.7 * math.cos(a), 9 + 4.7 * math.sin(a)
        c.cil(x, z, .3, 1.1, RUI, RUI, y=.2, n=8, r2=.2, cor=(1.2, 1, .9), bloq=True, sombra=False); c.brilho(x, 1.6, z, .55, (255, 90, 50), 230)
    # a barreira de lava viva
    for a, b, h in ((2.4, 3.4, 2.4), (13.4, 2.8, 2.8), (2.4, 14.4, 2.), (14.6, 15., 2.2)):
        for i in range(5):
            c.brilho(a, -.4 + i * h / 5, b, .85 - i * .13, (255, 120 + i * 20, 30), 200)
    for a, b in ((1.6, 9.), (8.4, 1.6), (8.4, 16.4), (15., 5.6), (15.2, 12.4)):
        c.brilho(a, -.2, b, 1.6, (255, 120, 30), 100)
    circulo(c, 8.4, 9., 4.6, (200, 60, 30), .215)
    for i in range(12):
        c.brilho(1. + (i * 3.1) % 17, .4 + (i % 4) * .8, 1. + (i * 4.3) % 16, .24, (255, 170, 70), 230)
    c.cil(8.4, 9., 5.1, .16, None, 'ouro', y=.02, n=28, cor=(.85, .7, .6), bloq=False, sombra=False)
    return c


@area('Fontes termais', 9, FORA)
def _(ac):
    c = vulcao(ac, 20, 17, 11, (5., 4.4), amb=.95, tom=(1.02, .98, .95)); fecha_vulcao(c, (1.05, .95, .88))
    # deques e passarelas de madeira entre as piscinas
    F = ((5., 5., 3., 2.4), (12.4, 4.6, 2.5, 1.9), (4.8, 12.4, 2.7, 2.2))
    c.trilha([(20, 11), (15.4, 11.2), (11.2, 10.), (8.8, 8.6), (8.8, 5.)], 1.9, 'trilha_pedra', cor=(1.02, .98, .94)); c.trilha([(10.4, 9.6), (9., 11.4), (8.4, 13.4)], 1.5, 'trilha_pedra', y=.016, cor=(1.02, .98, .94))
    for x, z, r, q in F:
        lagoa(c, x, z, r, q, (.5, .92, .9), 'rocha', 20, y=.06)
        for i in range(7):
            a = 2 * math.pi * i / 7; c.vapor(x + r * .55 * math.cos(a), .75 + .3 * (i % 2), z + q * .55 * math.sin(a), 1.05, (205, 215, 222), 62)
        c.vapor(x, 1.6, z, r * .9, (205, 215, 222), 44)
    # a agua quente que cai do rochedo
    for x, z, r, h in ((10.9, .7, 1.1, 2.7), (13.8, .8, 1.2, 3.1), (12.4, .3, 1.35, 4.), (15.3, 1., .8, 1.6)):
        c.pedra(x, z, r, h, cor=(1.02, .93, .86), musgo=.4)
    queda(c, 'z', 12.4, 1.1, 3.2, 2.15)
    # vestiario com varanda, cortina e lanternas
    casa(c, 15.4, 5., 3.6, 2.8, 2.3, 'madeira', 'telhado', 'madeira_escura', andares=1, cort=(.42, .36, .4)); c.caixa(15., 7.8, 4.4, 1.3, .16, 'madeira_clara', 'madeira_escura', topo_y=True, sombra=True)
    c.quad('cortina', (17.6, .2, 7.92), (18.6, .2, 7.92), (18.6, 1.75, 7.92), (17.6, 1.75, 7.92), (0, 0, 1), (0, 0, 2, .8), (.26, .4, .82)); c.caixa(17.4, 7.84, 1.4, .12, .1, 'madeira_escura', y=1.75, bloq=False, sombra=False)
    for x in (15.6, 19.1):
        c.cil(x, 9., .06, 1.9, None, 'madeira_escura', n=6); c.cil(x, 9., .1, .24, None, None, y=1.5, n=10, r2=.1, corl=(1, .55, .3), bloq=False, sombra=False, lum=True); c.brilho(x, 1.6, 9.1, .5, (255, 160, 80), 90)
    c.banco(15.8, 8.1, 1.5, .4, 'madeira_clara')
    for i, (x, z) in enumerate(((9.2, 7.4), (8.2, 9.6), (15., 4.4))):      # baldes e toalhas
        c.cil(x, z, .2, .26, None, 'barril', n=12, r2=.25); c.cil(x, z, .22, .01, 'agua_p', None, y=.22, n=12, cor=(.6, .95, 1), bloq=False, sombra=False)
        for k in range(3):
            c.caixa(x + .42, z - .1, .34, .24, .07, 'tecido', y=k * .07, cor=((.95, .95, .97), (.5, .7, .95), (.97, .8, .5))[(k + i) % 3], bloq=False, sombra=k == 0)
    # biombo de bambu
    for i in range(13):
        c.cil(9.6 + i * .3, 14.8, .1, 1.5 + .06 * (i % 3), 'madeira_clara', 'madeira_clara', n=7, cor=(.86, .95, .6), sombra=False)
    for y in (.4, 1.15):
        c.caixa(9.5, 14.88, 3.8, .08, .07, 'madeira_escura', y=y, bloq=False, sombra=False)
    c.somb(9.5, 14.7, 13.3, 14.9)
    for x, z in ((8.6, 2.2), (7.8, 11.), (14.2, 12.8), (17., 13.)):      # lanternas de pedra
        c.pilar_quad(x - .22, z - .22, .44, .16, 'pedra_lisa'); c.cil(x, z, .12, .7, None, 'pedra_lisa', y=.16, n=8, bloq=False, sombra=False); c.caixa(x - .24, z - .24, .48, .48, .08, 'pedra_lisa', y=.84, bloq=False, sombra=False)
        c.caixa(x - .17, z - .17, .34, .34, .28, None, y=.92, cor=(1, .8, .45), bloq=False, sombra=False, lum=True); c.cil(x, z, .42, .26, None, 'pedra_lisa', y=1.2, n=4, r2=.06, bloq=False, sombra=False); c.brilho(x + .1, 1.05, z + .1, .55, (255, 190, 100), 110); c.clarao(x, z, 1.1, (255, 180, 90), forca=40)
    c.clareira(16.4, 14.8, 4.6, 2.6, 'mancha_grama'); c.clareira(17.6, 2.6, 3., 2.1, 'mancha_grama', y=.016)
    for x, z, e, t in ((15., 15.4, 1.2, 'folha'), (17.4, 15.8, 1.25, 'pinho'), (19.2, 14.6, 1.2, 'folha'), (17.2, 2., 1.25, 'pinho'), (19., 2.6, 1.15, 'folha'), (8., 15.8, 1.05, 'pinho')):
        c.arvore(x, z, 0, e, t)
    for x, z, e in ((13.8, 14., .95), (18.6, 12.6, 1.), (1., 8.8, 1.), (8.4, 4.4, .85), (16., 3.4, .9)):
        c.moita(x, z, 0, e)
    for x, z in ((16., 13.6), (18.2, 13.6), (18., 3.6), (1.8, 9.2)):
        c.florada(x, z, 0, .62, c.R.choice(('rosa', 'vermelha')))
    for x, z in ((1.6, 8.2), (8.2, 6.6), (14.8, 14.2), (19.4, 3.8)):
        c.samambaia(x, z, 0, .8)
    return c


@area('Banhos termais internos', 9)
def _(ac):
    c = Cena(ac, 18, 14, 7); c.sala('piso_azulejo', 'azulejo_parede', 3.8, 1.2, 2., (1.05, 1.02, .98), teto='02_06_wood_01', rodape='02_06_wood_01')
    tanque(c, .8, 1., 6.6, 5., .55, RUI, vapor=8); tanque(c, .8, 8.6, 4.6, 4., .55, '02_06_wood_01', (.5, .85, .75), vapor=5)
    for i in range(5):
        c.pedra(1.4 + i * 1.3, .9, c.R.uniform(.6, .9), c.R.uniform(1., 1.7), VK, (1.15, 1.08, 1.), bloq=False)
    c.cil(3.6, 1.6, .16, .9, None, '02_06_wood_02', y=.9, n=6, bloq=False, sombra=False); queda(c, 'z', 4., .7, 1.7, 1.5)
    # paisagem do vulcao pintada na parede, como nas casas de banho japonesas
    c.quadro('x', None, 10.6, 1.3, 4.4, 2.2, .06, (.55, .78, .95), moldura='02_06_wood_01')
    for i in range(9):
        t = i / 9
        c.quadro('x', None, 10.6, 1.3 + t * 1.5, 3.4 * (1 - t) + .3, .18, .07 + i * .002, (.3, .4, .62) if i < 6 else BR)
    # duchas
    for i in range(4):
        x = 9.4 + i * 2.1
        c.quadro('z', '20_01_uminoyeah_window', x, 1.1, .9, .9, .08, moldura='09_01_wall02'); c.caixa(x - .6, .06, 1.2, .35, .5, RUI); c.caixa(x - .04, .1, .08, .3, .08, '09_01_wall02', y=.8, bloq=False, sombra=False); c.cil(x, 1.1, .24, .28, '02_06_wood_02', '02_06_wood_02', n=8, r2=.27); c.cil(x + .6, .9, .18, .2, None, None, n=8, cor=(.95, .85, .3), corl=(.95, .8, .25), bloq=False)
    for i in range(3):
        c.caixa(10.45 + i * 2.1, 0, .1, 1.6, 1.8, 'par_tabua', bloq=False, sombra=False)
    c.caixa(8.2, 12.2, 5., 1.3, 1.5, '02_06_wood_01'); 
    for i in range(8):
        c.caixa(8.35 + i * .6, 13.52, .5, .02, .5, None, y=.9, cor=(.15, .1, .07), bloq=False, sombra=False); c.caixa(8.4 + i * .6, 12.5, .4, .5, .16, '03_01_freezer', y=1.5, cor=((1, 1, 1), (.7, .85, 1), (1, .75, .8))[i % 3], bloq=False, sombra=False)
    c.banco(9., 6.4, 3., .7, '02_06_wood_02'); c.quadro('z', '20_01_uminoyeah_noren', 17. - .6, 1.5, 1., .9, .09); vaso(c, 16.8, 13., 1.3)
    for x in (6., 13.):
        c.brilho(x, 3.2, .4, .5, (255, 225, 170), 140)
    c.lambri(.9, 'lambri', (.95, .9, .85), capa='madeira_escura')
    for l, L in (('x', 14), ('z', 18)):
        for q in np.arange(0, L - .1, 3.4):
            c.faixa(l, 'madeira_escura', 0, 3.8, q, q + .18, prof=.12)
    for i in range(3):
        c.cil(6.6 + i * .7, 10.6 + (i % 2) * .4, .2, .24, None, 'madeira_clara', r2=.24, n=10, bloq=i < 1); c.caixa(9.4 + i * .8, 6.5, .5, .4, .1, 'lencol', y=.38, cor=((.95, .6, .6), (.6, .8, 1), (1, .95, .7))[i], bloq=False, sombra=False)
    c.sofa(13.8, 9.2, 2.2, 3, 'estofado', (.75, .3, .28)); c.mesa(14., 10.6, 1.8, .8, .42); maquina(c, 15.6, 12.9); lixeira(c, 14.8, 13.3)
    c.pedra(7.2, 7., .4, tex='rocha', cor=(1.1, 1.08, 1.05)); vaso(c, .9, 7.3, 1.2); relogio(c, 'x', 7.4, 2.4, .5)
    return c


def dragao_azul(c, x, z, e=1.):
    """estatua do dragao branco: corpo curvo, pescoco longo, asas de tres dedos e olhos azuis acesos"""
    T, A = 'marmore_branco', np.array((.92, 1.05, 1.28))
    c.bloco(x - 1.15 * e, z - 1.15 * e, 2.3 * e, 2.3 * e, .32 * e, 'pedra_lisa', cor=(.8, .95, 1.2), bloq=True, sombra=True)
    c.bloco(x - .95 * e, z - .95 * e, 1.9 * e, 1.9 * e, .22 * e, 'pedra_lisa', y=.32 * e, cor=(.85, 1., 1.25))
    y = .54 * e; p = lambda a, b, d=0: (x + a * e, y + b * e, z + d * e)
    tubo(c, [p(-.75, .1, .75), p(-.95, .12, .2), p(-.7, .25), p(-.35, .55), p(0, 1.), p(.12, 1.5), p(.05, 1.9), p(.1, 2.3), p(.4, 2.62), p(.62, 2.66)], [e * v for v in (.03, .13, .26, .42, .5, .4, .25, .19, .17, .15)], T, A, 10)
    tubo(c, [p(.35, 2.68), p(.62, 2.7), p(.95, 2.58), p(1.25, 2.46)], [e * v for v in (.12, .25, .2, .07)], T, A * 1.05, 8); tubo(c, [p(.6, 2.5), p(.9, 2.38), p(1.12, 2.3)], [e * v for v in (.13, .11, .04)], T, A * .9, 6)
    for s in (-1, 1):
        tubo(c, [p(-.1, .7, s * .32), p(.25, .5, s * .48), p(.2, .08, s * .5)], [e * v for v in (.28, .22, .12)], T, A, 7); tubo(c, [p(.12, .08, s * .5), p(.62, .05, s * .55)], [e * v for v in (.13, .05)], T, A, 6)
        tubo(c, [p(.2, 1.4, s * .3), p(.55, 1.2, s * .45), p(.8, 1.3, s * .36)], [e * v for v in (.13, .1, .04)], T, A, 6)
        tubo(c, [p(.5, 2.85, s * .14), p(.15, 3.02, s * .22), p(-.15, 3., s * .3)], [e * v for v in (.08, .05, .01)], T, A, 5)
        O, G = p(-.15, 1.45, s * .3), p(-.45, 2.75, s * 1.05)
        D = [p(-.5, 3.1, s * 1.9), p(-.6, 2.3, s * 2.35), p(-.6, 1.5, s * 2.15), p(-.45, .95, s * 1.4), p(-.2, .9, s * .4)]
        tubo(c, [O, G], [.1 * e, .08 * e], T, A, 6)
        for q in D[:4]:
            tubo(c, [G, q], [.07 * e, .015 * e], T, A * 1.05, 5)
        for a, b in list(zip(D, D[1:])) + [(D[4], O)]:
            v = [G, a, b]; m = tuple(np.mean([a, b], 0) * .82 + np.array(G) * .18)
            for t, g in ((v, 1.), (v[::-1], .8)):
                c.tris('cristal', [t], [[(0, 0), (1, 0), (1, 1)] if g == 1. else [(1, 1), (1, 0), (0, 0)]], A * (.62, .74, .92) * g)
        c.placa('halo', x + 1.0 * e, y + 2.64 * e, z + s * .17 * e, .3 * e, .22 * e, (.35, .75, 1), 'h', pe=False)
    c.brilho(x + .9 * e, y + 2.6 * e, z + .1, .7 * e, (90, 170, 255), 130)


AZ = (.75, .95, 1.4)


@area('Portal do Kaibaman', 9, ESCURO)
def _(ac):
    c = Cena(ac, 19, 16, 9, amb=.62, tom=(.9, .92, 1.1)); c.luz(3., 2., 7.6, (.3, .6, 1), 8, 1.3); c.luz(12, 2.6, 2, (1, .55, .25), 5, .7)
    c.chao(VC, esc=3., passo=1.5, cor=(1.15, 1.1, 1.15)); c.rocha('x', 5.6, tex=VK, cor=(1.15, 1.1, 1.1), topo=VC); c.rocha('z', 5.6, tex=VK, cor=(1.15, 1.1, 1.1), topo=VC); c.moldura(5.6, ''); c.saida(VC)
    c.caixa(.4, 4.6, 3.6, 6., .4, '16_01_jimen2', RUI, cor=(1.1, 1.15, 1.3), topo_y=True, passo=1.4); c.degraus(4., 5.8, 1.2, 3.6, .4, 2, 'x', RUI, (1.1, 1.15, 1.3), sobe=-1); c.bloq(.3, 4.4, 1.9, 10.8)
    # o anel do portal
    n = 24
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p = lambda r, t, x: (x, 2.7 + r * math.cos(t), 7.6 + r * math.sin(t))
        m = (a + b) / 2
        c.quad(RUI, p(2.3, b, 1.7), p(2.3, a, 1.7), p(1.8, a, 1.7), p(1.8, b, 1.7), (1, 0, 0), None, (1.2, 1.25, 1.4), esc=1.); c.quad(RUI, p(2.3, b, 1.1), p(2.3, a, 1.1), p(2.3, a, 1.7), p(2.3, b, 1.7), (0, math.cos(m), math.sin(m)), None, (1.1, 1.15, 1.3), esc=1.)
        c.tris('22_01_energy', [[(1.4, 2.7, 7.6), p(1.85, b, 1.4), p(1.85, a, 1.4)]], [[(.5, .5), (.5 + .5 * math.sin(b), .5 + .5 * math.cos(b)), (.5 + .5 * math.sin(a), .5 + .5 * math.cos(a))]], (.45, .75, 1.3), lum=True)
        if i % 3 == 0:
            q = p(2.05, a, 1.75); c.brilho(q[0], q[1], q[2], .3, (120, 200, 255), 220)
    c.brilho(1.9, 2.7, 7.6, 2.4, (90, 160, 255), 170);
    dragao_azul(c, 6.6, 2.4, .95); dragao_azul(c, 6.6, 13.2, .95)
    for x, z, r, h in ((11., 1.6, .8, 2.), (15.6, 1.8, 1., 2.6), (17.4, 4., .6, 1.), (11.4, 14.4, .8, 1.2), (16., 13.8, .7, 1.)):
        c.pedra(x, z, r, h, VK, (1.1, 1.05, 1.1))
    c.cil(12.6, 2.6, .14, 1.4, '02_06_wood_01', '02_06_wood_01', n=6); c.brilho(12.6, 1.6, 2.6, .55, (255, 160, 70), 230)
    for x, z in ((8.8, 6.2), (8.8, 9.6), (12., 6.2), (12., 9.6)):
        c.cil(x, z, .22, .7, RUI, RUI, n=6, r2=.12, cor=(1, 1.15, 1.4)); c.brilho(x, .95, z, .4, (110, 190, 255), 220)
    circulo(c, 6., 7.6, 2.2, (60, 120, 220), .035); circulo(c, 10.4, 7.9, 2.2, (50, 100, 200), .035)
    for x, z in ((1.6, 1.6), (1.4, 13.6), (9.4, 1.2), (17.8, 7.)):
        for _ in range(3):
            cristal(c, x + c.R.uniform(-.4, .4), z + c.R.uniform(-.4, .4), c.R.uniform(.7, 1.8), c.R.uniform(.13, .26))
        c.bloq(x - .5, z - .5, x + .5, z + .5) if x < 17 else None
    for x, z in ((8.8, 6.2), (8.8, 9.6), (12., 6.2), (12., 9.6)):
        cristal(c, x, z, .5, .1, .7)
    return c


def cristal(c, x, z, h, r, y=0, cor=(.35, .7, 1.2), inc=.2):
    """cristal de seis faces, com o brilho interno"""
    n = 6
    a0 = c.R.uniform(0, 6); dx, dz = c.R.uniform(-inc, inc) * h, c.R.uniform(-inc, inc) * h
    B = [(x + r * math.cos(a0 + i * 2 * math.pi / n), y, z + r * math.sin(a0 + i * 2 * math.pi / n)) for i in range(n)]
    M = [(b[0] + dx * .75, y + h * .75, b[2] + dz * .75) for b in B]
    t = (x + dx, y + h, z + dz)
    for i in range(n):
        j = (i + 1) % n; m = a0 + (i + .5) * 2 * math.pi / n
        k = .62 + .5 * max(0, math.cos(m)) + .16 * (i % 2); cc = np.minimum(np.array(cor) * k + .1, 1.3)
        c.quad('cristal', B[j], B[i], M[i], M[j], (math.cos(m), .1, math.sin(m)), (0, .3, .5, 1), cc, lum=True)
        c.tris('cristal', [[M[i], t, M[j]]], [[(0, .3), (.25, 0), (.5, .3)]], np.minimum(cc * 1.35, 1.4), lum=True)
    c.placa('halo', x + dx * .5 + .1, y + h * .5, z + dz * .5 + .1, r * 5, h * 1.3, np.minimum(np.array(cor) * .35, 1), 'h', pe=False)


@area('Caverna azul do Kaibaman', 9, ESCURO)
def _(ac):
    c = Cena(ac, 20, 17, 9, amb=.6, tom=(.65, .85, 1.5)); c.luz(4, 2, 8, (.4, .75, 1.3), 8, 1.); c.luz(12, 2, 3, (.3, .6, 1.2), 6, .9); c.luz(12, 2, 14, (.3, .6, 1.2), 6, .7)
    k = (1.2, 1.25, 1.4)
    c.chao(VC, esc=3., passo=1.5, cor=k); c.rocha('x', 6., tex=VK, cor=k, topo=VC); c.rocha('z', 6., tex=VK, cor=k, topo=VC); c.moldura(0, ''); c.saida(VC, cor=k)
    lagoa(c, 11., 3.4, 3., 2., (.25, .7, 1.2), VK, 20); dragao_azul(c, 3.2, 8.4, 1.45); c.brilho(4., 3., 8.4, 2.8, (80, 150, 255), 90)
    for x, z in ((1.2, 2.), (2.4, 1.2), (5., 1.2), (15.4, 1.4), (17.6, 1.6), (1.2, 13.6), (2.2, 15.2), (18.4, 4.), (7., 1.), (18.6, 14.6), (9.6, 15.4)):
        for _ in range(4):
            cristal(c, x + c.R.uniform(-.5, .5), z + c.R.uniform(-.5, .5), c.R.uniform(.8, 2.4), c.R.uniform(.14, .32))
        c.bloq(x - .7, z - .7, x + .7, z + .7); c.brilho(x + .3, 1., z + .3, 1.4, (80, 160, 255), 90)
    c.cil(11.4, 10.2, 3.6, .1, '16_01_jimen2', RUI, n=24, cor=(1.1, 1.3, 1.6), bloq=False, sombra=False); c.campo(9.7, 7.2, 3.4, 6., (1.3, 1.6, 2.), .12)
    circulo(c, 11.4, 10.2, 3.4, (60, 130, 230), .115); circulo(c, 3.6, 8.4, 2.8, (50, 110, 210), .03)
    for x, z, h in ((7.4, 14.4, 1.4), (14.8, 7.2, .9), (16.6, 11.6, 1.2)):
        cristal(c, x, z, h, .22); cristal(c, x + .4, z + .2, h * .6, .16); c.bloq(x - .4, z - .4, x + .8, z + .6)
    for i in range(8):
        c.brilho(2. + (i * 4.7) % 16, 1. + (i % 3) * .9, 2. + (i * 3.9) % 13, .2, (140, 210, 255), 220)
    return c


@area('Mundo dos Espíritos de Duelo', 9, FORA)
def _(ac):
    c = Cena(ac, 21, 18, 10, amb=.95, tom=(1.05, .95, 1.1)); c.quad('estrelas', (0, -1.6, 18), (21, -1.6, 18), (21, -1.6, 0), (0, -1.6, 0), (0, 1, 0), None, (1.1, 1.05, 1.15), esc=6., lum=True); c.moldura(0, '', fundo=2.2); c.anda(0, 0, 21, 18, 0)
    for i in range(26):
        c.brilho(c.R.uniform(0, 21), -1.3, c.R.uniform(0, 18), c.R.uniform(1., 1.9), (235, 215, 250), 60)
    def ilha(x, z, r, y=0, tex='grass_003', cor=(.95, 1.05, 1.1), n=20, anda=True):
        P = [(x + r * (1 + .08 * math.sin(i * 2.3)) * math.cos(2 * math.pi * i / n), z + r * (1 + .08 * math.cos(i * 1.9)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
        T = [[(x, y, z), (P[(i + 1) % n][0], y, P[(i + 1) % n][1]), (P[i][0], y, P[i][1])] for i in range(n)]; c.tris(tex, T, [[(p[0] / 3, p[2] / 3) for p in t] for t in T], cor)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; m = 2 * math.pi * (i + .5) / n; q = lambda p, f: (x + (p[0] - x) * f, z + (p[1] - z) * f)
            a1, b1 = q(a, .72), q(b, .72); c.quad(VK, (b1[0], y - 1.5, b1[1]), (a1[0], y - 1.5, a1[1]), (a[0], y, a[1]), (b[0], y, b[1]), (math.cos(m), -.2, math.sin(m)), (i, 0, i + 1, .7), (1.2, 1.1, 1.3))
        if anda:
            for i in range(-14, 15):
                for j in range(-14, 15):
                    if math.hypot(i, j) * .5 < r * .86:
                        a, b = x + i * .5, z + j * .5
                        if 0 < a < c.w and 0 < b < c.d:
                            c.anda(max(0, a - .22), max(0, b - .22), min(c.w, a + .22), min(c.d, b + .22), 1, y)
    ilha(7.4, 8.4, 5.8); ilha(18.8, 10., 3.); ilha(15.4, 3.4, 1.8, .6, anda=False); ilha(3.2, 15.8, 1.6, .3, anda=False); ilha(13., 15.6, 1.5, .5, anda=False)
    c.chao(RUI, 12., 9., 17., 11., .03, 1.5, (1.2, 1.15, 1.3)); c.quad(RUI, (12., -.4, 11.), (17., -.4, 11.), (17., .03, 11.), (12., .03, 11.), (0, 0, 1), None, (1.1, 1., 1.2), esc=1.5); c.saida(RUI, cor=(1.2, 1.15, 1.3)); c.chao(RUI, 17., 8.7, 21, 11.3, .02, 1.5, (1.2, 1.15, 1.3))
    # o castelo ao fundo da ilha
    K = (1.35, 1.25, 1.45); T = '16_01_wall_renga2'
    c.caixa(3., 4.6, 2.6, 5.6, 2.6, RUI, T, cor=K); c.quad('porta_nobre', (5.63, 0, 8.4), (5.63, 0, 6.6), (5.63, 2.1, 6.6), (5.63, 2.1, 8.4), (1, 0, 0), 'fit')
    for x, z, h in ((5.2, 4.6, 3.8), (5.2, 10.2, 3.8), (3., 7.4, 5.4)):
        c.cil(x, z, .8, h, None, T, n=12, corl=K); c.cil(x, z, 1.05, 1.7, None, '05_01_yane01', y=h, r2=.03, n=12, corl=(1.3, .7, 1.2), bloq=False, sombra=False); c.brilho(x, h + 1.8, z, .4, (255, 230, 150), 220)
    # espiritos: orbes de luz de seis cores
    for (x, y, z), k in zip(((7., 2.2, 12.4), (11., 2., 5.4), (15.4, 2.2, 3.4), (13., 1.8, 15.6), (3.2, 1.8, 15.8), (17.6, 2., 13.)), ((255, 200, 90), (120, 220, 255), (255, 130, 170), (150, 255, 150), (190, 140, 255), (255, 255, 200))):
        c.brilho(x, y, z, .75, k, 200); c.brilho(x, y, z, .3, (255, 255, 255), 230)
    for x, z in ((15., 3.6), (13.2, 15.8), (3., 15.6)):
        cristal(c, x, z, 1.6, .3, .4, (1., .55, 1.1)); cristal(c, x + .5, z - .3, 1., .22, .4, (.6, .8, 1.2)); cristal(c, x - .4, z + .4, .8, .2, .4, (1.1, .9, .5))
    for x, z in ((8.6, 3.8), (10.6, 12.), (4.4, 12.4), (18.4, 8.)):
        c.peca('pinheiro', x, z, 0, 0, 1.4, cor=(1.3, .9, 1.3))
    circulo(c, 9.5, 8.7, 2.9, (170, 110, 220), .035)
    for y, z in ((1., 5.6), (1., 9.4)):
        c.quad('janela_gotica', (5.64, y, z + .4), (5.64, y, z - .4), (5.64, y + 1.4, z - .4), (5.64, y + 1.4, z + .4), (1, 0, 0), 'fit', lum=True)
    for i in range(7):
        c.caixa(5.3, 4.8 + i * .8, .4, .4, .34, 'pedra_lisa', y=2.6, cor=(1.2, 1.1, 1.3), bloq=False, sombra=False)
    for i in range(9):      # nuvens entre as ilhas
        c.vapor(c.R.uniform(1, 20), -1.2, c.R.uniform(1, 17), 2.2, (200, 170, 230), 70)
    for i in range(16):
        c.brilho(c.R.uniform(0, 21), c.R.uniform(-1., 3.), c.R.uniform(0, 18), .16, (255, 235, 255), 230)
    c.semear(3., 3.4, 12.4, 13.4, 30, cor=(1., .95, 1.1)); c.semear(5.8, 3.6, 12.4, 13.4, 22, tipo='flores', e=(.5, .9)); c.semear(16.6, 7.6, 20.6, 12.4, 10, tipo='flores')
    c.moita(6.4, 5.4, 0, .9, (1.05, .85, 1.1)); c.moita(6.6, 11., 0, .9, (1.05, .85, 1.1))
    return c


# ================================================================ LABORATORIO SAL (11)
def sal(ac, w, d, pz=None, h=3.8, **k):
    """laboratorio branco: paineis limpos, faixa verde-agua e luminarias"""
    c = Cena(ac, w, d, pz, amb=.86, tom=(.97, 1, 1.04), **k)
    c.sala('piso_tec', 'par_tec', h, 2., 2., (.95, 1, 1.04), (1.04, 1.08, 1.12), rodape='metal')
    for l in 'xz':
        c.faixa(l, 'metal', 1.02, .14, prof=.05, cor=(.3, .78, .74)); c.faixa(l, 'metal', h - .5, .08, prof=.08)
    return c


def jaula(c, x, z, w, d, h=1.7, y=0, porta=True):
    c.caixa(x, z, w, d, .12, '21_01_floor02', y=y, cor=(1.2, 1.2, 1.2), bloq=y < .1, sombra=y < .1); c.caixa(x, z, w, d, .1, None, y=y + h, cor=(.5, .52, .56), bloq=False, sombra=False)
    G = (.62, .65, .7)
    for i in range(int(w / .26) + 1):
        c.caixa(x + min(i * .26, w - .06), z + d - .06, .05, .05, h, None, y=y, cor=G, bloq=False, sombra=False)
    for i in range(int(d / .26) + 1):
        c.caixa(x + w - .06, z + min(i * .26, d - .06), .05, .05, h, None, y=y, cor=G, bloq=False, sombra=False)
    c.quad(None, (x + .02, y + .1, z + .02), (x + w, y + .1, z + .02), (x + w, y + h, z + .02), (x + .02, y + h, z + .02), (0, 0, 1), 'fit', (.2, .21, .24)); c.quad(None, (x + .02, y + .1, z + d), (x + .02, y + .1, z), (x + .02, y + h, z), (x + .02, y + h, z + d), (1, 0, 0), 'fit', (.24, .25, .28))
    if y < .1:
        c.bloq(x, z, x + w, z + d)


def banana(c, x, y, z):
    for i in range(3):
        c.caixa(x + i * .07, z + i * .05, .06, .26, .07, None, y=y, cor=(1, .85, .2), bloq=False, sombra=False)


@area('Setor de experiências do SAL', 11)
def _(ac):
    c = sal(ac, 19, 15); c.luz(4, 2, 5, (.3, .9, 1), 6, .5)
    # maca de testes com o capacete
    c.caixa(3., 4.4, 3., 1.5, .7, '03_01_freezer', 'gaveta_aco', cor=(1, 1, 1), corl=(1, 1, 1)); c.caixa(3.1, 4.5, .6, 1.3, .12, None, y=.7, cor=(.5, .7, .85), bloq=False, sombra=False); c.cil(3.3, 6.6, .08, 2.4, None, '09_01_wall02', n=6); c.caixa(3.25, 5.1, .1, 1.5, .1, '09_01_wall02', y=2.3, bloq=False, sombra=False); c.cil(3.3, 5.2, .5, .35, None, '09_01_wall02', y=1.75, r2=.2, n=12, corl=(1.4, 1.4, 1.5), bloq=False, sombra=False); c.brilho(3.3, 1.6, 5.2, .9, (110, 220, 255), 130)
    c.caixa(.2, 1.6, 1.1, 9., .85, '21_01_floor02', 'gaveta_aco', cor=(1, 1, 1))
    for i in range(4):
        micro(c, .8, 2.6 + i * 2.1, .85, 0)
    c.quadro('x', '08_01_monitor02', 4.4, 1.7, 3.4, 1.6, .1, (1.1, 1.2, 1.2), moldura='f_008', lum=True); c.quadro('x', '21_01_monitor_eff01', 8.6, 1.7, 3., 1.6, .1, (1.2, 1.2, 1.2), moldura='f_008', lum=True)
    for i in range(4):
        tubo_vidro(c, 7.4 + i * 1.9, 1.4, ((.3, .8, 1), (.35, 1, .6))[i % 2])
    c.caixa(8.6, 6., 4., 1.3, .8, '21_01_floor02', 'gaveta_aco', cor=(1, 1, 1)); vidros(c, 8.8, 6.3, .8, 8, 2.); micro(c, 11.8, 6.4, .8, 0); c.cadeira(10., 7.8, 3, 'f_008')
    jaula(c, 15.6, .4, 2.4, 1.6); banana(c, 16.4, .14, 1.4); c.caixa(6., 11.6, 5., 1.2, 1.1, '21_01_floor02', 'gaveta_aco', cor=(1, 1, 1)); vidros(c, 6.4, 11.8, 1.1, 6, 1.6); c.caixote(1., 13., .8)
    for x in (3., 9.5, 16.):
        c.quadro('z', None, x, 3.3, 2., .14, .3, (.95, 1, 1), lum=True)
    c.cil(4.4, 5.2, .02, .02, None, None, y=.9, n=4, bloq=False, sombra=False); facho(c, 4.5, .8, 5.2, 2., 3., (.7, .9, 1))
    c.cil(4.4, 7.4, .05, 1.8, None, 'metal', n=6); c.caixa(4.1, 7.2, .6, .4, .5, 'metal', y=1.3, bloq=False, sombra=False); c.quad('codigo', (4.12, 1.34, 7.61), (4.68, 1.34, 7.61), (4.68, 1.76, 7.61), (4.12, 1.76, 7.61), (0, 0, 1), 'fit', lum=True)
    bancada(c, 13., 11.6, 3.6, 1.1); micro(c, 13.3, 11.7, .85, 1); vidros(c, 14.6, 11.8, .85, 5, 1.6); c.cadeira(13.5, 12.9, 3, 'couro', (.4, .45, .5))
    for z in (12.6, 13.8):
        c.quadro('x', 'armario', z, 0, 1., 2., .5)
    c.quadro('x', 'mural', 11.4, 1.3, 1., .9, .07, moldura='metal'); lixeira(c, 12.2, 13.8); relogio(c, 'x', 1.6, 2.5, .5)
    c.quad(None, (2.4, .025, 6.6), (6.6, .025, 6.6), (6.6, .025, 6.5), (2.4, .025, 6.5), (0, 1, 0), cor=(1, .82, .2)); c.quad(None, (2.4, .025, 3.9), (6.6, .025, 3.9), (6.6, .025, 3.8), (2.4, .025, 3.8), (0, 1, 0), cor=(1, .82, .2))
    return c


@area('Treinamento dos macacos', 11)
def _(ac):
    c = sal(ac, 20, 17, h=5.)
    c.chao('grass_003', 1., 1., 13., 12.4, .02, 3., passo=2.)
    for a in ((.8, .8, 12.4, .25), (.8, .8, .25, 11.8), (.8, 12.4, 12.4, .25)):
        c.caixa(*a, .35, 'metal', cor=(1.3,) * 3, bloq=a[1] != 12.4)
    # trepa-trepa, pneus e cordas
    for x, z in ((2.4, 2.2), (6.8, 2.2), (2.4, 4.4), (6.8, 4.4)):
        c.caixa(x, z, .2, .2, 3., '02_06_wood_01')
    for z in (2.2, 4.4):
        c.caixa(2.4, z, 4.6, .16, .16, '02_06_wood_01', y=2.9, bloq=False, sombra=False)
    for i in range(8):
        c.caixa(2.7 + i * .55, 2.2, .08, 2.3, .08, '09_01_wall02', y=2.95, bloq=False, sombra=False)
    for x in (3.6, 5.6):
        c.caixa(x, 3.3, .05, .05, 1.7, None, y=1.2, cor=(.65, .5, .3), bloq=False, sombra=False)
        for i in range(12):
            a, b = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            p = lambda r, t, q: (x + r * math.cos(t), .85 + r * math.sin(t), 3.33 + q); m = (a + b) / 2
            c.quad(None, p(.2, a, .12), p(.2, b, .12), p(.45, b, .12), p(.45, a, .12), (0, 0, 1), 'fit', (.12,) * 3); c.quad(None, p(.45, a, -.1), p(.45, b, -.1), p(.45, b, .12), p(.45, a, .12), (math.cos(m), math.sin(m), 0), 'fit', (.17,) * 3)
    c.peca('arvore', 10.4, 3.4, 0, 0, 1.15, bloq=False); c.bloq(9.6, 2.6, 11.2, 4.2); c.caixa(2., 7., .3, .3, 3.2, '02_06_wood_02'); c.caixa(6., 7., .3, .3, 3.2, '02_06_wood_02')
    for q in (2.1, 3.1):
        c.caixa(2., 7.1, 4.3, .06, .06, None, y=q, cor=(.65, .5, .3), bloq=False, sombra=False)
    for i in range(8):
        c.caixa(2.3 + i * .5, 6.95, .34, .4, .06, '02_06_wood_02', y=2.05, bloq=False, sombra=False)
    # mini campo de duelo com disco
    c.campo(8., 6.4, 2.8, 5., (1.6,) * 3, .04); c.pedra(2.4, 10.6, .7, tex='cascalho', cor=(1.1,) * 3); c.pedra(11.8, 6., .5, tex='cascalho', cor=(1.1,) * 3); banana(c, 3.6, .05, 10.); banana(c, 6.6, .05, 9.6); banana(c, 9., .05, 11.6)
    c.quadro('x', '20_01_uminoyeah_window', 6., 2.2, 7., 1.8, .1, (.8, 1, 1.1), uv=(0, 0, 4, 1), moldura='f_008'); c.quadro('z', '08_01_monitor02', 10., 2.4, 3.6, 1.8, .1, (1.1, 1.2, 1.2), moldura='f_008', lum=True)
    c.caixa(14.6, .6, 4.6, 1.1, .85, 'metal', 'gaveta_aco', cor=(1,) * 3); micro(c, 15.4, .8, .85, 1); micro(c, 17., .8, .85, 1); micro(c, 18.6, .8, .85, 1); c.cadeira(16.2, 2.2, 3, 'f_008'); c.caixote(15., 13.6, .8); c.caixote(16., 13.8, .7); c.grade(13.4, 1., 13.4, 6.4, .9); c.grade(13.4, 9.8, 13.4, 12.4, .9)
    c.semear(1.2, 1.2, 12.6, 12., 34, .03); c.moita(1.6, 6., 0, 1.); c.moita(12.2, 9.4, 0, .9)
    for x, z in ((14.4, 8.4), (16.6, 8.4)):
        bancada(c, x, z, 1.8, .9, .7); 
    baralho(c, 14.8, 8.7, .72, 4); banana(c, 17., .72, 8.7); lixeira(c, 19.4, 4.)
    c.caixa(1.4, 14.2, 2.6, .9, .06, 'tecido', cor=(.35, .6, .9), bloq=False); bola(c, 5., 14.6, .28, (.95, .4, .3)); bola(c, 5.8, 15., .22, (.98, .85, .3))
    for i in range(2):      # duel disks de treino no suporte
        c.caixa(17. + i * 1.2, 13., .8, .5, .7, 'metal'); c.cil(17.4 + i * 1.2, 13.25, .24, .08, None, 'metal_escuro', y=.7, n=10, bloq=False, sombra=False); c.caixa(17.4 + i * 1.2, 13.15, .5, .2, .05, 'metal', y=.72, cor=(.4, .6, .95), bloq=False, sombra=False)
    return c


@area('Cativeiros do laboratório SAL', 11)
def _(ac):
    c = sal(ac, 20, 13, 7.); 
    for x in (3., 9.5, 16.):
        c.quadro('z', None, x, 3.45, 2., .14, .3, (.95, 1, 1), lum=True)
    for i in range(6):
        x = 1.6 + i * 2.6
        jaula(c, x, .3, 2.2, 1.7, 1.5); jaula(c, x, .3, 2.2, 1.7, 1.4, 1.62)
        c.caixa(x + .3, .7, .6, .4, .14, None, y=.12, cor=(.65, .5, .25), bloq=False, sombra=False); banana(c, x + 1.3, .14, 1.2)
        c.quad(None, (x + .8, 1.5, 2.04), (x + 1.4, 1.5, 2.04), (x + 1.4, 1.62, 2.04), (x + .8, 1.62, 2.04), (0, 0, 1), 'fit', ((.9, .3, .2), (.2, .7, .3), (.9, .7, .2))[i % 3], lum=True)
    for z in (4., 7.2, 10.4):
        jaula(c, .3, z - .8, 2., 2.4, 2.2); c.caixa(.7, z, .5, .7, .14, None, y=.12, cor=(.65, .5, .25), bloq=False, sombra=False)
    c.caixa(7., 5.2, 4., 1.4, .8, '21_01_floor02', 'gaveta_aco', cor=(1,) * 3); vidros(c, 7.2, 5.5, .8, 5, 1.4); micro(c, 10.2, 5.6, .8, 0); banana(c, 9., .82, 6.); c.cadeira(8.6, 7., 3, 'f_008')
    for x, z in ((13.8, 5.6), (14.8, 5.8), (5.4, 11.2)):
        c.cil(x, z, .3, .5, None, '09_01_wall02', n=10, cor=(.8, .65, .35), corl=(1.2,) * 3); 
    c.quad(None, (3., .02, 9.6), (20, .02, 9.6), (20, .02, 9.45), (3., .02, 9.45), (0, 1, 0), 'fit', (.95, .8, .15)); c.quad(None, (3., .02, 3.55), (18., .02, 3.55), (18., .02, 3.4), (3., .02, 3.4), (0, 1, 0), 'fit', (.95, .8, .15))
    c.caixa(8., 11.2, 5., 1.1, 1., '21_01_floor02', 'gaveta_aco', cor=(1,) * 3); c.caixote(14.4, 11.2, .8); c.caixote(15.4, 11.4, .7); c.cil(17.8, 1.2, .45, 1.5, '09_01_wall02', 'gaveta_aco', n=12, corl=(1,) * 3)
    c.quadro('x', 'mural', 12., 1.2, 1.2, 1., .07, moldura='metal'); lixeira(c, 12., 5.4); bancada(c, 15.6, 11., 2.6, 1.); micro(c, 16., 11.1, .85, 1); c.cadeira(16.2, 12.2, 3, 'couro', (.4, .45, .5))
    c.caixa(14., 7., 1.5, .8, .1, 'metal', y=.5); c.caixa(14., 7., .06, .8, .9, 'metal', bloq=False, sombra=False)      # carrinho de racao
    for i in range(3):
        c.caixa(14.2 + i * .42, 7.15, .36, .5, .3, 'travesseiro', 'tecido', y=.6, uvt='fit', cor=(.85, .72, .5), bloq=False, sombra=False)
    return c
