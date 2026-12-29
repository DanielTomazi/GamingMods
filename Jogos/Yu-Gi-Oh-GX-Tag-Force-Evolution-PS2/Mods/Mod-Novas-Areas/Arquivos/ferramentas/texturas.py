"""Texturas proprias das areas novas. Tudo e desenhado por codigo: nada vem do jogo nem do anime.

Cada textura tem tamanho em pixels, tamanho no mundo (em unidades do mapa) e numero de cores.
As imagens que repetem fecham nas bordas."""
import math
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEX = {}


def tex(nome, w, h, mundo=1., cores=256, desenho=None):
    """w, h: tamanho gravado. O jogo so le direito lados que sao potencia de dois; com qualquer outro a imagem
    sai embaralhada. desenho = tamanho em que a figura e desenhada, quando a proporcao dela e outra."""
    assert w & (w - 1) == 0 == h & (h - 1), (nome, w, h)

    def f(fn):
        g = fn if desenho is None else lambda a, b: redimensionar(fn(*desenho), a, b)
        TEX[nome] = (g, w, h, mundo if isinstance(mundo, tuple) else (mundo, mundo), cores)
        return fn
    return f


def redimensionar(x, w, h):
    """muda o tamanho sem trazer para a borda a cor do que e transparente"""
    a = x[..., 3:] if x.shape[2] == 4 else np.ones(x.shape[:2] + (1,))
    f = lambda c: np.asarray(Image.fromarray(c.astype('f4'), 'F').resize((w, h), Image.Resampling.BICUBIC), float)
    k = np.stack([f(x[..., i] * a[..., 0]) for i in range(3)], 2)
    c = np.stack([f(x[..., i]) for i in range(3)], 2)
    b = f(a[..., 0])[..., None]
    r = np.where(b > .02, k / np.maximum(b, .02), c)
    return np.clip(np.concatenate([r, b], 2) if x.shape[2] == 4 else r, 0, 1)


# ---------------------------------------------------------------- ferramentas
def cor(s):
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def ruido(h, w, gy, gx, sem, oit=4, pers=.5):
    """ruido em 0..1 que fecha nas bordas"""
    r = np.zeros((h, w))
    a = t = 0.
    a = 1.
    R = np.random.RandomState(sem)
    for _ in range(oit):
        if gy > h or gx > w:
            break
        G = R.rand(gy, gx)
        y, x = np.arange(h) * gy / h, np.arange(w) * gx / w
        i, j = y.astype(int), x.astype(int)
        u, v = y - i, x - j
        u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
        i1, j1 = (i + 1) % gy, (j + 1) % gx
        u, v = u[:, None], v[None]
        r += a * ((G[i][:, j] * (1 - v) + G[i][:, j1] * v) * (1 - u) + (G[i1][:, j] * (1 - v) + G[i1][:, j1] * v) * u)
        t += a
        a *= pers
        gy *= 2
        gx *= 2
    r /= t
    return (r - r.min()) / (np.ptp(r) + 1e-9)


def celulas(h, w, gy, gx, sem, jit=.8):
    """celulas irregulares: (distancia a borda, indice da celula)"""
    R = np.random.RandomState(sem)
    py = (np.arange(gy)[:, None] + .5 + (R.rand(gy, gx) - .5) * jit) / gy
    px = (np.arange(gx)[None] + .5 + (R.rand(gy, gx) - .5) * jit) / gx
    if gy % 2 == 0:
        px = px + (np.arange(gy)[:, None] % 2) * .5 / gx
    y, x = np.mgrid[0:h, 0:w]
    y, x = (y + .5) / h, (x + .5) / w
    d1 = np.full((h, w), 9.)
    d2 = d1.copy()
    k = np.zeros((h, w), int)
    asp = gx / gy
    for n, (a, b) in enumerate(zip(py.ravel(), px.ravel())):
        dy, dx = np.abs(y - a), np.abs(x - b % 1)
        dy, dx = np.minimum(dy, 1 - dy) * gy, np.minimum(dx, 1 - dx) * gx
        d = np.hypot(dy, dx)
        m = d < d1
        d2 = np.where(m, d1, np.minimum(d2, d))
        k = np.where(m, n, k)
        d1 = np.where(m, d, d1)
    return d2 - d1, k


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def relevo(h, f):
    """claro na borda de cima e da esquerda, escuro na de baixo e da direita"""
    return 1 + f * ((h - np.roll(h, 1, 0)) + (h - np.roll(h, 1, 1)))


def mist(a, b, t):
    t = np.asarray(t)[..., None]
    return a * (1 - t) + b * t


def rampa(t, *cs):
    t = np.clip(t, 0, 1) * (len(cs) - 1)
    i = np.minimum(t.astype(int), len(cs) - 2)
    C = np.array([cor(c) for c in cs])
    return C[i] + (C[i + 1] - C[i]) * (t - i)[..., None]


def veios(h, w, sem, n=7, forca=1.6, ao_longo='x'):
    """fibra de madeira ao longo do eixo, fechando nas bordas"""
    if ao_longo == 'y':
        return veios(w, h, sem, n, forca).T
    y = np.arange(h)[:, None] / h
    d = ruido(h, w, 2, 2, sem, 3) * forca + ruido(h, w, max(4, h // 8), 2, sem + 1, 2) * .25
    a = .5 + .5 * np.sin(2 * np.pi * (y * n + d * 1.7))
    f = ruido(h, w, h // 2, 3, sem + 2, 2)
    return np.clip(.4 * a ** 1.6 + .6 * f, 0, 1)


class Tela:
    """desenho com bordas lisas (4x)"""

    def __init__(s, w, h, c=(0, 0, 0, 0), k=4):
        s.w, s.h, s.k = w, h, k
        s.im = Image.new('RGBA', (w * k, h * k), s._c(c))
        s.d = ImageDraw.Draw(s.im)

    @staticmethod
    def _c(c):
        if isinstance(c, str):
            c = tuple(int(c[i:i + 2], 16) for i in range(0, len(c), 2))
        return tuple(c) if len(c) == 4 else (*c, 255)

    def _p(s, L):
        return [(x * s.k, y * s.k) for x, y in L]

    def ret(s, x0, y0, x1, y1, c, r=0, o=None, e=1):
        b = [x0 * s.k, y0 * s.k, x1 * s.k - 1, y1 * s.k - 1]
        s.d.rounded_rectangle(b, r * s.k, s._c(c) if c else None, s._c(o) if o else None, round(e * s.k))

    def lin(s, L, c, e=1):
        s.d.line(s._p(L), s._c(c), round(e * s.k), 'curve')

    def pol(s, L, c):
        s.d.polygon(s._p(L), s._c(c))

    def elip(s, x, y, rx, ry, c, o=None, e=1):
        s.d.ellipse([(x - rx) * s.k, (y - ry) * s.k, (x + rx) * s.k, (y + ry) * s.k], s._c(c) if c else None, s._c(o) if o else None, round(e * s.k))

    def arco(s, x, y, rx, ry, a, b, c, e=1):
        s.d.arc([(x - rx) * s.k, (y - ry) * s.k, (x + rx) * s.k, (y + ry) * s.k], a, b, s._c(c), round(e * s.k))

    def txt(s, x, y, t, tam, c, anc='mm'):
        try:
            f = ImageFont.load_default(tam * s.k)
            s.d.text((x * s.k, y * s.k), t, s._c(c), f, anc)
        except (TypeError, ValueError, OSError):
            pass

    def fim(s):
        return np.asarray(s.im.resize((s.w, s.h), Image.LANCZOS), float) / 255


def deg(h, w, a, b, vert=True):
    t = np.linspace(0, 1, h if vert else w)
    t = np.repeat(t[:, None], w, 1) if vert else np.repeat(t[None], h, 0)
    return mist(cor(a), cor(b), t)


def sobre(fundo, img):
    a = img[..., 3:]
    return fundo[..., :3] * (1 - a) + img[..., :3] * a


# ---------------------------------------------------------------- pisos
def tabuas(h, w, n, sem, cs, junta='2a1408', comp=2, veio=.55, desg=0., alt=None):
    """tabuas ao longo de x com emendas desencontradas"""
    R = np.random.RandomState(sem)
    out = np.zeros((h, w, 3))
    e = h // n
    H = np.zeros((h, w))
    for i in range(n):
        y0 = i * e
        y1 = h if i == n - 1 else y0 + e
        v = veios(max(32, y1 - y0), w, sem + 7 * i, R.randint(1, 4), 1.2)[:y1 - y0]
        off = R.randint(w)
        k = ((np.arange(w) - off) % w) * comp // w
        tom = np.array([R.uniform(.0, 1) for _ in range(comp)])[k]
        desl = np.array([R.randint(w) for _ in range(comp)])[k]
        v = v[np.arange(y1 - y0)[:, None], (np.arange(w) + desl)[None] % w]
        out[y0:y1] = rampa(np.clip(.15 + tom * .5 + (v - .5) * veio + .1, 0, 1), *cs)
        p = ((np.arange(w) - off) % w) % (w // comp)
        b = np.zeros((y1 - y0, w))
        b[0] = b[-1] = .5
        b[0] = 1
        b[:, p == 0] = 1
        b[:, p == w // comp - 1] = np.maximum(b[:, p == w // comp - 1], .35)
        out[y0:y1] = mist(out[y0:y1], cor(junta), b * .85)
        out[y0 + 1] *= 1.12
        out[y0 + 1:y1][:, p == 1] *= 1.12
    if desg:
        m = ruido(h, w, 5, 5, sem + 99, 4)
        out *= (1 - desg * suave(.45, .8, m))[..., None]
    return out


@tex('piso_tabua', 256, 256, 2., 16)
def _(w, h):
    x = tabuas(h, w, 8, 3, ('7a4220', '95552b', 'ab6a38', 'bf7f49'))
    return x * (1 + .05 * (ruido(h, w, 3, 3, 8, 3) - .5))[..., None]


@tex('piso_tabua_velha', 256, 256, 2., 16)
def _(w, h):
    x = tabuas(h, w, 7, 21, ('55442f', '604d37', '6c5840', '78634a'), '1c140d', 2, .5, .12)
    R = np.random.RandomState(4)
    for _ in range(26):
        i, j = R.randint(7) * (h // 7) + R.choice((4, 30)), R.randint(w)
        x[i % h:(i + 2) % h or h, j:j + 2] *= .3
    return x


@tex('deque', 256, 256, 2., 16)
def _(w, h):
    x = tabuas(h, w, 6, 31, ('7d6a52', '98836a', 'b09b80', 'c1ad92'), '241a12', 1, .7, .15)
    for i in range(6):
        for a in (.12, .62):
            for dy in (9, 33):
                yy, xx = i * (h // 6) + dy, int(a * w)
                x[yy:yy + 2, xx:xx + 2] *= .35
    return x


@tex('piso_taco', 256, 256, 2., 16)
def _(w, h):
    """parquete em quadros cruzados"""
    out = np.zeros((h, w, 3))
    q = 64
    R = np.random.RandomState(12)
    cs = ('86481f', 'a35f2d', 'bb783f', 'cd8f55')
    for i in range(h // q):
        for j in range(w // q):
            b = np.zeros((q, q, 3))
            for k in range(4):
                v = veios(32, q, R.randint(9999), 2, 1.)[:16]
                t = rampa(np.clip(R.uniform(.15, .8) + (v - .5) * .45, 0, 1), *cs)
                t[0] = mist(t[0], cor('3c1c0a'), .8)
                t[1] *= 1.12
                t[:, 0] = mist(t[:, 0], cor('3c1c0a'), .8)
                b[k * 16:k * 16 + 16] = t
            out[i * q:i * q + q, j * q:j * q + q] = b if (i + j) % 2 else b.transpose(1, 0, 2)
    return out


def marmore(h, w, sem, base, veio, forca=.6):
    n = ruido(h, w, 3, 3, sem, 5, .55)
    r = np.abs(ruido(h, w, 4, 4, sem + 5, 5, .6) - .5) * 2
    v = np.clip(1 - r * 9, 0, 1) * .8 + np.clip(1 - np.abs(n - .5) * 16, 0, 1) * .35
    return mist(mist(cor(base), cor(base) * .93, n), cor(veio), np.clip(v * forca, 0, 1))


@tex('piso_marmore', 256, 256, 2., 16)
def _(w, h):
    """placas claras com losango azul nos cantos"""
    x = marmore(h, w, 40, 'f1eee6', 'b3aca6')
    y = marmore(h, w, 50, '40598f', '7f97c6', .8)
    q = 128
    i, j = np.mgrid[0:h, 0:w]
    a, b = np.minimum(i % q, q - i % q), np.minimum(j % q, q - j % q)
    m = (a + b) < 24
    x = np.where(((i // q + j // q) % 2 == 1)[..., None], x * .93, x)
    x = np.where(m[..., None], y, x)
    g = ((np.minimum(a, b) < 1) & ~m) | (np.abs(a + b - 24) < 1.2)
    x = np.where(g[..., None], cor('8f8a88'), x)
    f = ((i % q == 1) | (j % q == 1)) & ~m
    return np.where(f[..., None], np.minimum(x * 1.08, 1), x)


@tex('piso_xadrez', 256, 256, 2., 16)
def _(w, h):
    """marmore em xadrez"""
    a, b = marmore(h, w, 61, 'ece8df', 'aea79f'), marmore(h, w, 66, '3a3f4d', '8088a0', .7)
    q = 64
    i, j = np.mgrid[0:h, 0:w]
    x = np.where(((i // q + j // q) % 2 == 0)[..., None], a, b)
    x = np.where(((i % q == 0) | (j % q == 0))[..., None], x * .55, x)
    return np.where(((i % q == 1) | (j % q == 1))[..., None], np.minimum(x * 1.15 + .03, 1), x)


@tex('piso_tec', 256, 256, 2., 16)
def _(w, h):
    """placas claras e polidas da Academia"""
    q = 128
    i, j = np.mgrid[0:h, 0:w]
    n = ruido(h, w, 4, 4, 71, 4)
    t = np.array([[.0, .5], [.6, .15]])[i // q, j // q]
    x = rampa(.3 + t * .5 + (n - .5) * .25, 'c3d2d6', 'd6e2e3', 'e9f1f0')
    p, r = i % q, j % q
    borda = np.minimum(np.minimum(p, q - 1 - p), np.minimum(r, q - 1 - r))
    x = np.where((borda == 0)[..., None], cor('7d9298'), x)
    x = np.where((borda == 1)[..., None], np.where(((p == 1) | (r == 1))[..., None], np.minimum(x * 1.1, 1), x * .88), x)
    c = np.minimum(np.abs(p - q / 2), 999) + np.abs(r - q / 2)
    return np.where((c < 5)[..., None], cor('8fb4bd'), x)


@tex('piso_azulejo', 128, 128, 1., 16)
def _(w, h):
    q = 32
    R = np.random.RandomState(5)
    i, j = np.mgrid[0:h, 0:w]
    t = R.rand(h // q, w // q)[i // q, j // q]
    p, r = i % q, j % q
    x = rampa(.2 + .6 * t + .2 * (1 - (p + r) / (2 * q)), 'c5d6db', 'dce8ea', 'f3f9f8')
    b = np.minimum(np.minimum(p, q - 1 - p), np.minimum(r, q - 1 - r))
    x = np.where((b == 1)[..., None], np.minimum(x * 1.06, 1), x)
    return np.where((b == 0)[..., None], cor('8ea2a8'), x)


@tex('azulejo_parede', 128, 128, 1., 16)
def _(w, h):
    x = TEX['piso_azulejo'][0](w, h)
    i, j = np.mgrid[0:h, 0:w]
    return x * (1.02 - .06 * ((i // 32 + j // 32) % 2))[..., None]


@tex('piso_metal', 256, 256, 2., 16)
def _(w, h):
    q = 128
    i, j = np.mgrid[0:h, 0:w]
    n = ruido(h, w, 64, 3, 81, 3)
    m = ruido(h, w, 4, 4, 82, 4)
    x = rampa(.25 + .35 * n + .4 * m, '555b63', '6c737c', '868e97')
    p, r = i % q, j % q
    b = np.minimum(np.minimum(p, q - 1 - p), np.minimum(r, q - 1 - r))
    x = np.where((b < 2)[..., None], cor('25292f'), x)
    x = np.where((b == 2)[..., None], x * np.where((p == 2) | (r == 2), 1.35, .7)[..., None], x)
    for a in (10, q - 11):
        for c in (10, q - 11):
            d = np.hypot(p - a, r - c)
            x = np.where((d < 3.4)[..., None], cor('9aa2ab') * (1.1 - .12 * (p - a + r - c))[..., None], x)
            x = np.where(((d >= 3.4) & (d < 4.6))[..., None], x * .5, x)
    # antiderrapante no meio de duas das placas
    s = ((i // q + j // q) % 2 == 1) & (b > 20)
    u, v = (p + r) % 16, (p - r) % 16
    k = ((u < 3) & ((p // 8 + r // 8) % 2 == 0)) | ((v < 3) & ((p // 8 + r // 8) % 2 == 1))
    return np.where((s & k)[..., None], np.minimum(x * 1.35, 1), x)


@tex('grelha', 128, 128, 1., 16)
def _(w, h):
    i, j = np.mgrid[0:h, 0:w]
    p, r = i % 16, j % 32
    x = np.where(((p < 5) | (r < 4))[..., None], cor('8b939c'), cor('15181c'))
    x = np.where((p == 0)[..., None], cor('c4cbd2'), x)
    return np.where(((p == 4) & (r > 3))[..., None], cor('565d65'), x)


def pedras(h, w, gy, gx, sem, cs, junta, larg=.09, jit=.35, rel=.9, textura=.35):
    d, k = celulas(h, w, gy, gx, sem, jit)
    R = np.random.RandomState(sem + 1)
    t = R.rand(gy * gx)[k]
    n = ruido(h, w, 16, 16, sem + 2, 4, .6)
    g = suave(larg * .3, larg * 1.6, d)
    x = rampa(np.clip(.1 + .55 * t + (n - .5) * textura * 1.6 + .12, 0, 1), *cs)
    hh = g * .7 + n * .3
    x = x * np.clip(relevo(hh, rel), .55, 1.5)[..., None]
    return np.clip(mist(cor(junta) * (.7 + .6 * n)[..., None], x, g), 0, 1)


@tex('laje', 256, 256, 2., 16)
def _(w, h):
    """lajes antigas, cortadas e desencontradas"""
    return blocos(h, w, 4, 3, 90, ('6b6a6c', '807e7e', '989590', 'aaa69e'), '29282b', .4)


def blocos(h, w, nl, nc, sem, cs, junta, rel=.5, raio=3, gasto=.5):
    """fiadas de blocos com cantos gastos"""
    R = np.random.RandomState(sem)
    d = np.zeros((h, w))
    t = np.zeros((h, w))
    i, j = np.mgrid[0:h, 0:w]
    e = h / nl
    for l in range(nl):
        y0, y1 = round(l * e), round((l + 1) * e)
        cts = np.cumsum(R.uniform(.7, 1.3, nc))
        cts = np.round(cts / cts[-1] * w).astype(int)
        off = R.randint(w)
        for a, b in zip([0, *cts[:-1]], cts):
            xs = (np.arange(a, b) + off) % w
            p = np.minimum(np.arange(b - a), np.arange(b - a)[::-1])[None]
            q = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1])[:, None]
            m = np.where((p < raio) & (q < raio), raio - np.hypot(raio - p, raio - q), np.minimum(p, q))
            d[y0:y1, xs] = m
            t[y0:y1, xs] = R.rand()
    n = ruido(h, w, 12, 12, sem + 1, 5, .6)
    f = ruido(h, w, 40, 40, sem + 2, 2)
    d = d + (n - .5) * 3 * gasto
    g = suave(.6, 2.6, d)
    x = rampa(np.clip(.1 + .5 * t + .5 * (n - .5) + .25 * (f - .5) + .2, 0, 1), *cs)
    x = x * np.clip(relevo(np.minimum(d, 5) / 5 * .8 + n * .5, rel), .6, 1.45)[..., None]
    return np.clip(mist(cor(junta) * (.7 + .6 * n)[..., None], x, g), 0, 1)


@tex('bloco_castelo', 256, 256, 2., 16)
def _(w, h):
    return blocos(h, w, 6, 4, 101, ('5a5660', '6d6872', '827c84', '958e92'), '211f27', .7)


@tex('bloco_areia', 256, 256, 2., 16)
def _(w, h):
    return blocos(h, w, 5, 3, 111, ('a5895a', 'bd9f6b', 'd1b57f', 'e0c793'), '5c4526', .6)


@tex('tijolo', 128, 128, 1., 16)
def _(w, h):
    return blocos(h, w, 8, 3, 121, ('8a3f2c', '9f4d36', 'b26045', 'c0735a'), '8f8275', .5, 2, .3)


@tex('tijolo_claro', 128, 128, 1., 16)
def _(w, h):
    return blocos(h, w, 8, 3, 131, ('d3d2cd', 'e0dfd9', 'ebeae5', 'f6f5f1'), 'a5a29d', .35, 2, .3)


@tex('pedra_irregular', 256, 256, 2., 16)
def _(w, h):
    return pedras(h, w, 6, 6, 141, ('8d897f', 'a39e92', 'b8b2a4', 'cac4b5'), '4d4a42', .1, .75, .8)


def lombos(h, w, gy, gx, sem, torce=.12):
    """altura de pedra gasta pela agua: massas arredondadas com fendas entre elas"""
    a, b = ruido(h, w, 4, 4, sem + 5, 4) - .5, ruido(h, w, 4, 4, sem + 6, 4) - .5
    R = np.random.RandomState(sem)
    py, px = (np.arange(gy)[:, None] + R.rand(gy, gx)) / gy, (np.arange(gx)[None] + R.rand(gy, gx)) / gx
    amp = R.uniform(.7, 1.25, (gy, gx))
    y, x = np.mgrid[0:h, 0:w]
    y, x = (y + .5) / h + a * torce, (x + .5) / w + b * torce
    r = np.full((h, w), -9.)
    for u, v, m in zip(py.ravel(), px.ravel(), amp.ravel()):
        dy, dx = np.abs(y % 1 - u), np.abs(x % 1 - v)
        dy, dx = np.minimum(dy, 1 - dy) * gy, np.minimum(dx, 1 - dx) * gx
        r = np.maximum(r, m * (1.15 - (dy ** 2 + dx ** 2)))
    return (r - r.min()) / np.ptp(r)


def pinta_pedra(H, n, f, cs, forca, fenda=.5):
    """luz de cima e da direita sobre a altura H, com sombra nas fendas"""
    gy = np.roll(H, 1, 0) - np.roll(H, -1, 0)
    gx = np.roll(H, 1, 1) - np.roll(H, -1, 1)
    l = 1 + forca * (-gy * .8 + gx * -.45)
    x = rampa(np.clip(.16 + .42 * H + .38 * (n - .5) + .22 * (f - .5) + .12, 0, 1), *cs)
    borrado = sum(np.roll(np.roll(H, i, 0), j, 1) for i in (-9, 0, 9) for j in (-9, 0, 9)) / 9
    oc = np.clip(1 + fenda * 3.2 * (H - borrado), .45, 1.18) * np.clip(.62 + H * .75, .5, 1.05)
    return np.clip(x * np.clip(l, .55, 1.5)[..., None] * oc[..., None], 0, 1)


@tex('rocha', 256, 256, 2.6, 16)
def _(w, h):
    """paredao natural: colunas gastas, fendas e poeira"""
    H = lombos(h, w, 4, 5, 151, .22) * .62 + lombos(h, w, 9, 11, 155, .16) * .24
    n, f = ruido(h, w, 6, 6, 153, 6, .6), ruido(h, w, 64, 64, 154, 2)
    return pinta_pedra(H + n * .2, n, f, ('5b544c', '7d7468', '9c9284', 'b9ae9e', 'cfc6b6'), 9., .62)


@tex('agua_p', 128, 128, 3., 16)
def _(w, h):
    x = TEX['agua'][0](256, 256)
    return x.reshape(128, 2, 128, 2, 3).mean((1, 3))


@tex('rocha_p', 128, 128, 2.6, 16)
def _(w, h):
    """a mesma pedra, menor, para pedras soltas"""
    x = TEX['rocha'][0](256, 256)
    return x.reshape(128, 2, 128, 2, 3).mean((1, 3))


@tex('rocha_chao', 256, 256, 2.6, 16)
def _(w, h):
    """chao de pedra gasta, sem juntas"""
    H = lombos(h, w, 3, 3, 191, .3) * .3
    n, f = ruido(h, w, 5, 5, 193, 6, .62), ruido(h, w, 72, 72, 194, 2)
    x = pinta_pedra(H + n * .34, n, f, ('7d6f5c', '978872', 'b09f86', 'c6b59b'), 6., .3)
    c = np.abs(ruido(h, w, 3, 3, 195, 5, .55) - .5)
    return x * (1 - .38 * (1 - suave(.0, .016, c)) * suave(.45, .6, n))[..., None]


def _(w, h):
    """paredao em camadas"""
    a = ruido(h, w, 3, 3, 151, 5, .55)
    y = np.arange(h)[:, None] / h
    s = (y * 5 + a * 1.3) % 1
    d, k = celulas(h, w, 5, 4, 152, .9)
    t = np.random.RandomState(3).rand(20)[k]
    n = ruido(h, w, 14, 9, 153, 5, .62)
    H = s * .55 + suave(0, .3, d) * .45 + n * .5
    x = rampa(np.clip(.12 + .3 * t + .35 * n + .22 * s, 0, 1), '5e5852', '7c746a', '9a9184', 'b5ab9b')
    x *= np.clip(relevo(H, 1.1), .5, 1.5)[..., None]
    return np.clip(x * (1 - .55 * (1 - suave(0, .1, d)))[..., None], 0, 1)


@tex('rocha_vulcao', 256, 256, 2.6, 16)
def _(w, h):
    H = lombos(h, w, 6, 6, 161, .3) * .55 + lombos(h, w, 13, 13, 165, .2) * .2
    n, f = ruido(h, w, 6, 6, 162, 6, .62), ruido(h, w, 64, 64, 164, 2)
    return pinta_pedra(H + n * .25, n, f, ('4a3b3a', '574543', '65514c', '735e55', '82695c'), 5., .4)


def _(w, h):
    d, k = celulas(h, w, 6, 6, 161, .9)
    n = ruido(h, w, 8, 8, 162, 5, .62)
    t = np.random.RandomState(3).rand(36)[k]
    x = rampa(np.clip(.1 + .35 * t + .5 * n, 0, 1), '33262a', '4c383a', '69504c', '86695f')
    x *= np.clip(relevo(suave(0, .35, d) * .5 + n * .6, 1.2), .5, 1.6)[..., None]
    return np.clip(x * (.35 + .65 * suave(0, .12, d))[..., None], 0, 1)


@tex('terra', 256, 256, 2., 16)
def _(w, h):
    """terra batida, com pedrinhas miudas"""
    n = ruido(h, w, 4, 4, 171, 6, .6)
    f = ruido(h, w, 56, 56, 172, 2)
    x = rampa(np.clip(.2 + .55 * n + .34 * (f - .5), 0, 1), '7d5e3a', '94734a', 'a8875a', 'b99a6c')
    x *= np.clip(relevo(n * .9 + f * .22, 1.), .8, 1.2)[..., None]
    R = np.random.RandomState(7)
    i, j = np.mgrid[0:h, 0:w]
    for _ in range(46):
        a, b, r = R.randint(h), R.randint(w), R.uniform(.9, 2.3)
        dy, dx = (i - a + h // 2) % h - h // 2, (j - b + w // 2) % w - w // 2
        q = np.hypot(dy * 1.25, dx) / r
        x = np.where((np.hypot((dy - 1.1) * 1.25, dx - .8) / r < 1)[..., None], x * .8, x)
        x = np.where((q < 1)[..., None], cor(R.choice(('b8a68b', 'a3927a', '8f7d66')))[None, None], x)
    return np.clip(x, 0, 1)


def _(w, h):
    n = ruido(h, w, 5, 5, 171, 5, .6)
    f = ruido(h, w, 48, 48, 172, 2)
    x = rampa(np.clip(.15 + .6 * n + .3 * (f - .5) + .05, 0, 1), '7a5c38', '92714a', 'a9875c', 'bd9d72')
    x *= np.clip(relevo(n * .7 + f * .35, .9), .75, 1.25)[..., None]
    R = np.random.RandomState(7)
    i, j = np.mgrid[0:h, 0:w]
    for _ in range(38):
        a, b, r = R.randint(h), R.randint(w), R.uniform(1.4, 4.2)
        dy, dx = (i - a + h // 2) % h - h // 2, (j - b + w // 2) % w - w // 2
        q = np.hypot(dy * 1.25, dx) / r
        c = cor(R.choice(('b8a68b', '9c8b74', '82705a')))
        x = np.where((np.hypot((dy - 1.5) * 1.25, dx - 1) / r < 1)[..., None], x * .72, x)
        x = np.where((q < 1)[..., None], c * (1.12 - .16 * (dy + dx) / r)[..., None], x)
    return np.clip(x, 0, 1)


def beirada(h, w, sem, larg=.16):
    """alfa de uma faixa que corre para baixo: cheia no meio, borda irregular"""
    x = np.abs((np.arange(w) + .5) / w * 2 - 1)[None]
    n = ruido(h, w, 6, 4, sem, 5, .62) - .5
    return suave(0, larg, 1 - x + n * .34 - .14)


@tex('trilha', 128, 128, (1., 1.6), 16)
def _(w, h):
    """trilha de terra batida: some no gramado dos dois lados"""
    x = TEX['terra'][0](256, 256)[::2, ::2]
    a = beirada(h, w, 176)
    return np.concatenate([np.clip(x * (.86 + .16 * a)[..., None], 0, 1), a[..., None]], 2)


@tex('mancha_terra', 128, 128, 1., 16)
def _(w, h):
    """clareira de terra, redonda e irregular"""
    i, j = np.mgrid[0:h, 0:w] / 63.5 - 1
    n = ruido(h, w, 5, 5, 178, 5, .6) - .5
    a = suave(0, .17, .86 - np.hypot(i, j) + n * .34)
    x = TEX['terra'][0](256, 256)[::2, ::2]
    return np.concatenate([np.clip(x * (.86 + .16 * a)[..., None], 0, 1), a[..., None]], 2)


@tex('mancha_grama', 128, 128, 1., 16)
def _(w, h):
    """gramado que nasce no meio da pedra, com borda irregular"""
    i, j = np.mgrid[0:h, 0:w] / 63.5 - 1
    n = ruido(h, w, 6, 6, 179, 5, .62) - .5
    a = suave(0, .16, .86 - np.hypot(i, j) + n * .4)
    x = TEX['grama'][0](256, 256)[::2, ::2]
    return np.concatenate([np.clip(x * (.8 + .16 * a)[..., None], 0, 1), a[..., None]], 2)


@tex('trilha_pedra', 128, 128, (1., 1.), 16)
def _(w, h):
    """caminho de pedras com grama entre elas e borda solta"""
    d, k = celulas(h, w, 4, 4, 143, .6)
    R = np.random.RandomState(5)
    n = ruido(h, w, 12, 12, 144, 4, .6)
    x = rampa(np.clip(.25 + .4 * R.rand(16)[k] + .4 * (n - .5), 0, 1), '8f8a7e', 'aca696', 'c5beac', 'dad3c2')
    g = suave(.05, .17, d)
    x = x * np.clip(relevo(g * .7 + n * .3, .7), .6, 1.35)[..., None]
    u = np.abs((np.arange(w) + .5) / w * 2 - 1)[None] * np.ones((h, 1))
    a = np.clip(g + (u < .74) * .55, 0, 1) * suave(0, .05, .985 - u - (1 - g) * .0)
    x = mist(cor('6e6a4a') * (.7 + .6 * n)[..., None], x, g)
    return np.concatenate([np.clip(x, 0, 1), a[..., None]], 2)


def _(w, h):
    x = TEX['terra'][0](w, h)
    m = ruido(h, w, 4, 4, 175, 4)
    return np.clip(x * (.92 + .22 * m)[..., None], 0, 1)


@tex('grama', 256, 256, 2., 16)
def _(w, h):
    """gramado aparado: miudo, com manchas suaves, como o do jogo"""
    n = ruido(h, w, 3, 3, 181, 5, .55)
    f, g = ruido(h, w, 80, 80, 182, 2), ruido(h, w, 40, 64, 183, 3)
    x = rampa(np.clip(.26 + .3 * n + .5 * (f - .5) + .4 * (g - .5) + .04, 0, 1), '4a7f26', '5c962d', '70aa38', '86bd48', '9ccb58')
    x *= np.clip(relevo(f * .5 + g * .5, .55), .84, 1.16)[..., None]
    return np.clip(x, 0, 1)


def _(w, h):
    """gramado com folhas riscadas uma a uma"""
    n = ruido(h, w, 4, 4, 181, 4)
    im = Image.fromarray((rampa(.2 + .5 * n, '3f7a26', '56942f', '6fae3c') * 255).astype('u1'))
    k = 2
    im = im.resize((w * k, h * k), Image.BICUBIC)
    d = ImageDraw.Draw(im)
    R = np.random.RandomState(9)
    P = ['3c7524', '4c8a2b', '5d9d33', '70b03d', '86c24b', '9bd05c']
    for q in range(3600):
        x, y = R.randint(w * k), R.randint(h * k)
        a, l = R.normal(0, .5), R.uniform(7, 15)
        t = q / 3600 * 3.2 + R.uniform(-1, 2.2) + (n[y // k, x // k] - .5) * 2.5
        c = tuple(int(v * 255) for v in cor(P[int(np.clip(t, 0, 5))]))
        for ox in (-w * k, 0, w * k):
            for oy in (-h * k, 0, h * k):
                if -20 < x + ox < w * k + 20 and -20 < y + oy < h * k + 20:
                    d.line([(x + ox, y + oy), (x + ox + math.sin(a) * l, y + oy - math.cos(a) * l)], c, 2)
    return np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255


@tex('areia', 256, 256, 2., 16)
def _(w, h):
    n = ruido(h, w, 3, 3, 191, 4)
    f = ruido(h, w, 64, 64, 192, 2)
    y = np.arange(h)[:, None] / h
    o = .5 + .5 * np.sin(2 * np.pi * (y * 11 + n * 2.2))
    x = rampa(np.clip(.3 + .3 * n + .2 * o + .3 * (f - .5), 0, 1), 'd3b57c', 'e3c993', 'efdaab', 'f8e9c4')
    return np.clip(x * np.clip(relevo(o * .5 + f * .2, .5), .85, 1.15)[..., None], 0, 1)


@tex('cascalho', 128, 128, 1., 16)
def _(w, h):
    return pedras(h, w, 9, 9, 201, ('77726a', '918b81', 'aaa498', 'c4beb1'), '3e3a34', .16, .9, 1., .2)


@tex('concreto', 256, 256, 2., 16)
def _(w, h):
    n = ruido(h, w, 3, 3, 211, 5, .6)
    f = ruido(h, w, 80, 80, 212, 2)
    x = rampa(np.clip(.2 + .5 * n + .35 * (f - .5) + .1, 0, 1), '8f918f', 'a4a6a3', 'b6b8b4', 'c6c8c3')
    i, j = np.mgrid[0:h, 0:w]
    g = (i % 128 < 2) | (j % 128 < 2)
    x = np.where(g[..., None], x * .62, x)
    g = (i % 128 == 2) | (j % 128 == 2)
    return np.clip(np.where(g[..., None], x * 1.12, x), 0, 1)


@tex('saibro', 256, 256, 2., 16)
def _(w, h):
    n = ruido(h, w, 4, 4, 215, 4)
    f = ruido(h, w, 90, 90, 216, 2)
    return rampa(np.clip(.25 + .35 * n + .5 * (f - .5) + .1, 0, 1), 'b0b0b0', 'cfcfcf', 'e8e8e8', 'ffffff')


@tex('carpete', 64, 64, .5, 64)
def _(w, h):
    """claro, para receber a cor de cada sala"""
    f = ruido(h, w, 32, 32, 221, 2)
    i, j = np.mgrid[0:h, 0:w]
    t = ((i // 2 + j // 2) % 2) * .12
    l = (np.minimum(i % 32, 32 - i % 32) + np.minimum(j % 32, 32 - j % 32) == 16)
    return rampa(np.clip(.35 + .4 * f + t, 0, 1), 'b9b9b9', 'd6d6d6', 'f4f4f4') * np.where(l, .82, 1)[..., None]


def tapete(w, h, fundo, borda, fio, det, sem=1):
    """tapete persa: faixas, medalhao no centro e ramos"""
    t = Tela(w, h, fundo)
    t.ret(0, 0, w, h, fio)
    t.ret(4, 4, w - 4, h - 4, borda)
    m = w * .15
    t.ret(m - 5, m - 5, w - m + 5, h - m + 5, fio)
    t.ret(m - 2, m - 2, w - m + 2, h - m + 2, fundo)
    n = 13
    p = (4 + m - 5) / 2
    for i in range(n):
        a = p + (w - 2 * p) * i / (n - 1)
        for x, y in ((a, p), (a, h - p), (p, a), (w - p, a)):
            if i % 2 == 0:
                for k in range(8):
                    q = k * math.pi / 4
                    t.elip(x + 6.5 * math.cos(q), y + 6.5 * math.sin(q), 3.4, 3.4, fio)
                t.elip(x, y, 4.4, 4.4, det)
                t.elip(x, y, 2, 2, fio)
            else:
                t.pol([(x - 5, y), (x, y - 5), (x + 5, y), (x, y + 5)], det)
    c = w / 2
    for r, k in ((.29, fio), (.275, borda), (.2, fio), (.187, fundo), (.12, fio), (.105, det), (.05, fio)):
        L = []
        for i in range(96):
            a = i / 96 * 2 * math.pi
            q = r * w * (1 + .13 * math.cos(8 * a))
            L.append((c + q * math.cos(a), c + q * math.sin(a)))
        t.pol(L, k)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        t.elip(c + .155 * w * math.cos(a), c + .155 * w * math.sin(a), 5, 5, det)
        a = k * math.pi / 4
        t.elip(c + .235 * w * math.cos(a), c + .235 * w * math.sin(a), 5.5, 5.5, fio)
        t.elip(c + .235 * w * math.cos(a), c + .235 * w * math.sin(a), 3, 3, det)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = c + sx * .27 * w, c + sy * .27 * w
            for r, a0 in ((15, 0), (9, 180)):
                t.arco(x, y, r, r, a0, a0 + 250, fio, 1.8)
            for k in range(5):
                a = k * 2 * math.pi / 5
                t.elip(x + 7 * math.cos(a), y + 7 * math.sin(a), 4, 4, det)
            t.elip(x, y, 4, 4, fio)
    x = t.fim()[..., :3]
    f = ruido(h, w, h // 2, w // 2, sem, 1)
    return np.clip(x * (.9 + .2 * f)[..., None], 0, 1)


@tex('tapete_vermelho', 256, 256, 2., 16)
def _(w, h):
    return tapete(w, h, '8f1d24', '5a1018', 'd9ab4c', 'e9d9b4')


@tex('tapete_azul', 256, 256, 2., 16)
def _(w, h):
    return tapete(w, h, '24458f', '142a60', 'd8b660', 'e6e9f2')


@tex('tapete_ouro', 256, 256, 2., 16)
def _(w, h):
    return tapete(w, h, 'c58a26', '7c4715', 'f2dc9a', '9c2f22')


@tex('passadeira', 128, 128, 1., 16)
def _(w, h):
    """passadeira de festa: a cor vem da sala; os fios claros ficam nas bordas"""
    x = np.ones((h, w, 3)) * cor('d8d8d8')
    f = ruido(h, w, 64, 64, 231, 1)
    x *= (.88 + .2 * f)[..., None]
    i, j = np.mgrid[0:h, 0:w]
    b = np.minimum(i, h - 1 - i)
    x = np.where(((b >= 6) & (b < 12))[..., None], cor('ffffff'), x)
    x = np.where((b < 3)[..., None], x * .6, x)
    d = np.abs(i - 64) + np.abs((j % 32) - 16)
    return np.where(((d > 9) & (d < 12))[..., None], x * .84, x)


# ---------------------------------------------------------------- paredes
@tex('par_reboco', 128, 128, 1.5, 16)
def _(w, h):
    n = ruido(h, w, 5, 5, 301, 5, .6)
    f = ruido(h, w, 50, 50, 302, 2)
    x = rampa(np.clip(.3 + .35 * n + .35 * (f - .5) + .1, 0, 1), 'd2cec6', 'e4e0d8', 'f4f1ea')
    return np.clip(x * np.clip(relevo(f * .4 + n * .3, .35), .9, 1.1)[..., None], 0, 1)


@tex('par_papel', 128, 128, 1., 16)
def _(w, h):
    """papel de parede adamascado, claro para receber a cor do dormitorio"""
    t = Tela(w, h, 'e6e6e6')
    for ox, oy in ((32, 32), (96, 96)):
        for dx in (-128, 0, 128):
            for dy in (-128, 0, 128):
                x, y = ox + dx, oy + dy
                c = 'fbfbfb'
                t.pol([(x, y - 27), (x + 7, y - 13), (x + 4, y), (x - 4, y), (x - 7, y - 13)], c)
                for s in (-1, 1):
                    t.arco(x + s * 11, y - 5, 10, 11, 20, 320, c, 2.6) if s < 0 else t.arco(x + s * 11, y - 5, 10, 11, 220, 520, c, 2.6)
                    t.elip(x + s * 13, y - 5, 3.4, 3.4, c)
                    t.arco(x + s * 8, y + 12, 8, 9, 0, 360, c, 2.2)
                t.pol([(x, y + 26), (x + 5, y + 14), (x, y + 4), (x - 5, y + 14)], c)
                t.elip(x, y - 1, 3.4, 3.4, 'd2d2d2')
    return t.fim()[..., :3]


@tex('par_listra', 128, 64, 1., 32)
def _(w, h):
    j = np.arange(w) % 32
    v = np.where(j < 16, .97, .87) + np.where((j == 0) | (j == 15), -.12, 0) + np.where((j == 19) | (j == 28), .08, 0)
    f = ruido(h, w, 32, 64, 311, 1)
    return np.clip((v[None] * (.98 + .04 * f))[..., None] * np.ones(3), 0, 1)


@tex('par_tec', 256, 256, 2., 16)
def _(w, h):
    """painel da Academia: placas claras com friso luminoso e parafusos"""
    n = ruido(h, w, 4, 4, 321, 3)
    x = rampa(.35 + .4 * n, 'd3e2e2', 'e2eeec', 'f0f8f6')
    i, j = np.mgrid[0:h, 0:w]
    q = j % 128
    x = x * (1.03 - .1 * i / h)[..., None]
    for a in (0, 178):
        x[a:a + 2] = cor('6f8c92')
        x[a + 2] = np.minimum(x[a + 2] * 1.12, 1)
    x[150:164] = cor('2f6f86')
    x[152:155] = cor('8fe6ee')
    x[164] = cor('a9c2c4')
    v = q < 2
    x = np.where((v & ((i < 150) | (i > 164)))[..., None], cor('7f9ba0'), x)
    x = np.where(((q == 2) & ((i < 150) | (i > 164)))[..., None], np.minimum(x * 1.1, 1), x)
    for a in (10, 140, 188, 246):
        for b in (10, 118):
            d = np.hypot(i - a, q - b)
            x = np.where((d < 2.6)[..., None], cor('8aa3a8'), x)
    # ventilacao em uma das placas de baixo
    m = (j > 150) & (j < 234) & (i > 200) & (i < 236)
    return np.where((m & (i % 6 < 3))[..., None], cor('5c757b'), x)


@tex('lambri', 128, 128, 1., 16)
def _(w, h):
    """almofadas de madeira para a parte de baixo das paredes"""
    v = veios(h, w, 331, 8, .5, 'y')
    x = rampa(.25 + .5 * v, '5a2f17', '7a4524', '955a32', 'ab6f42')
    i, j = np.mgrid[0:h, 0:w]
    b = np.minimum(np.minimum(i - 16, h - 17 - i), np.minimum(j - 12, w - 13 - j))
    for k, f in ((0, .45), (1, .6), (2, 1.25), (7, 1.3), (8, .65)):
        cima = (i - 16 == b) | (j - 12 == b)
        g = f if f < 1 else None
        x = np.where((b == k)[..., None], x * np.where(cima, (2 - f) if k > 5 else f, f if k > 5 else min(1.4, 2 - f))[..., None], x)
    x = np.where((b > 8)[..., None], x * 1.08, x)
    x[:3] *= 1.2
    x[-3:] *= .6
    x[:, 0] *= .5
    return np.clip(x, 0, 1)


@tex('lambri_branco', 128, 128, 1., 16)
def _(w, h):
    i, j = np.mgrid[0:h, 0:w]
    x = np.ones((h, w, 3)) * cor('eceae4')
    b = np.minimum(np.minimum(i - 16, h - 17 - i), np.minimum(j - 12, w - 13 - j))
    cima = (i - 16 == b) | (j - 12 == b)
    for k, a, c in ((0, .68, 1.05), (1, .8, 1.05), (7, 1.06, .7), (8, 1.04, .82)):
        x = np.where((b == k)[..., None], x * np.where(cima, a, c)[..., None], x)
    x = np.where((b == 4)[..., None], cor('d8b767'), x)
    x[:3] *= 1.04
    x[-3:] *= .75
    x[:, 0] *= .8
    return np.clip(x, 0, 1)


@tex('par_tabua', 256, 256, 2., 16)
def _(w, h):
    """tabuas em pe, do dormitorio Slifer"""
    x = tabuas(w, h, 8, 341, ('8a6a45', 'a07d54', 'b69366', 'c7a678'), '3a2817', 1, .7, .12).transpose(1, 0, 2)
    for a in (20, 236):
        for i in range(8):
            for d in (9, 22):
                x[a:a + 2, i * 32 + d:i * 32 + d + 2] *= .4
    return x


@tex('par_tabua_velha', 256, 256, 2., 16)
def _(w, h):
    x = tabuas(w, h, 8, 351, ('3a3129', '4d4135', '615342', '736450'), '0f0c0a', 2, .9, .5).transpose(1, 0, 2)
    return x


@tex('par_ruina', 256, 256, 2., 16)
def _(w, h):
    """reboco caido, com o tijolo a mostra"""
    b = blocos(h, w, 12, 5, 361, ('6b4a3e', '7f584a', '906857', 'a07a68'), '3a322e', .6, 2, .4)
    n = ruido(h, w, 6, 6, 362, 5, .6)
    p = ruido(h, w, 3, 3, 363, 5, .62)
    g = rampa(np.clip(.2 + .55 * n, 0, 1), '938a80', 'aaa195', 'bfb7aa')
    r = np.abs(ruido(h, w, 3, 3, 365, 5, .65) - .5)
    g = mist(g, cor('4b443d'), np.clip(1 - r * 70, 0, 1) * .8)
    m = suave(.655, .675, p)
    s = suave(.64, .66, np.roll(p, (3, 3), (0, 1)))
    return np.clip(mist(g, b * (1 - .45 * (1 - s))[..., None], m) * (1 - .25 * (suave(.62, .655, p) - m))[..., None], 0, 1)


@tex('par_metal', 256, 256, 2., 16)
def _(w, h):
    """chapas com nervuras"""
    i, j = np.mgrid[0:h, 0:w]
    s = np.sin(j / 16 * 2 * np.pi)
    n = ruido(h, w, 3, 24, 371, 4)
    x = rampa(np.clip(.45 + .28 * s + .3 * (n - .5), 0, 1), '4e565e', '727b84', '98a2ab', 'bcc5cc')
    for a in (0, 128):
        x[a:a + 10] = cor('5f6871')
        x[a] = cor('aab3bb')
        x[a + 9] = cor('2f353b')
        for k in range(8, w, 32):
            x[a + 3:a + 7, k:k + 4] = cor('9ba5ad')
            x[a + 6, k:k + 4] = cor('41484f')
    return x


@tex('par_laboratorio', 256, 256, 2., 16)
def _(w, h):
    i, j = np.mgrid[0:h, 0:w]
    n = ruido(h, w, 5, 5, 381, 4)
    x = rampa(.3 + .5 * n, '8f9aa0', 'a5b0b5', 'bac4c8')
    b = np.minimum(np.minimum(i % 128, 127 - i % 128), np.minimum(j % 128, 127 - j % 128))
    x = np.where((b < 2)[..., None], cor('3b444a'), x)
    x = np.where((b == 2)[..., None], np.where(((i % 128 == 2) | (j % 128 == 2))[..., None], np.minimum(x * 1.25, 1), x * .75), x)
    for a in (8, 119):
        for c in (8, 119):
            x = np.where((np.hypot(i % 128 - a, j % 128 - c) < 2.4)[..., None], cor('59646b'), x)
    m = (i >= 104) & (i < 124)
    z = ((i + j) // 12) % 2 == 0
    return np.where(m[..., None], np.where(z[..., None], cor('e8bb23'), cor('26282b')), x)


GLIFOS = 'olho ank ave agua homem sol vaso cobra pena barco'.split()


def glifo(t, k, x, y, e, c):
    q = lambda *L: [(x + a * e, y + b * e) for a, b in L]
    z = max(1.2, e * .14)
    if k == 'olho':
        t.lin(q((-.9, .0), (-.4, -.35), (.3, -.35), (.9, 0), (.3, .3), (-.4, .3), (-.9, 0)), c, z)
        t.elip(x, y, .24 * e, .24 * e, c)
        t.lin(q((-.1, .3), (-.2, .9)), c, z)
        t.lin(q((.2, .3), (.6, .8), (.9, .6)), c, z)
        t.lin(q((-.9, -.5), (-.2, -.75), (.7, -.6)), c, z)
    elif k == 'ank':
        t.elip(x, y - .5 * e, .32 * e, .42 * e, None, c, z)
        t.lin(q((0, -.1), (0, .95)), c, z * 1.2)
        t.lin(q((-.55, .12), (.55, .12)), c, z * 1.2)
    elif k == 'ave':
        t.pol(q((-.8, .3), (-.3, -.3), (.1, -.35), (.2, -.8), (.55, -.85), (.85, -.6), (.5, -.55), (.4, .1), (.1, .45), (-.3, .45)), c)
        t.lin(q((-.05, .4), (-.05, .95), (.25, .95)), c, z)
        t.lin(q((.2, .4), (.2, .95), (.45, .95)), c, z)
    elif k == 'agua':
        for d in (-.5, 0, .5):
            t.lin(q(*[(-.9 + .3 * i, d + (.13 if i % 2 else -.13)) for i in range(7)]), c, z)
    elif k == 'homem':
        t.elip(x, y - .7 * e, .2 * e, .2 * e, c)
        t.pol(q((-.3, -.4), (.3, -.4), (.18, .2), (.35, .95), (.1, .95), (0, .35), (-.1, .95), (-.35, .95), (-.18, .2)), c)
        t.lin(q((-.25, -.3), (-.75, .05)), c, z)
        t.lin(q((.25, -.3), (.6, -.05), (.75, -.5)), c, z)
    elif k == 'sol':
        t.elip(x, y, .36 * e, .36 * e, c)
        t.elip(x, y, .75 * e, .75 * e, None, c, z)
    elif k == 'vaso':
        t.pol(q((-.3, -.8), (.3, -.8), (.2, -.5), (.6, 0), (.3, .8), (-.3, .8), (-.6, 0), (-.2, -.5)), c)
    elif k == 'cobra':
        t.lin(q((-.9, .5), (-.5, .2), (-.1, .5), (.3, .2), (.5, -.2), (.4, -.7), (.75, -.8)), c, z * 1.4)
    elif k == 'pena':
        t.pol(q((-.15, .9), (-.35, -.3), (0, -.95), (.35, -.4), (.1, .9)), c)
    elif k == 'barco':
        t.pol(q((-.95, -.1), (-.6, .4), (.6, .4), (.95, -.1), (.55, .15), (-.55, .15)), c)
        t.lin(q((0, .1), (0, -.8)), c, z)
        t.pol(q((.08, -.75), (.6, -.1), (.08, -.1)), c)


@tex('hieroglifos', 256, 256, 2., 16)
def _(w, h):
    """parede do Templo dos Guardioes do Tumulo: fiadas entalhadas"""
    x = blocos(h, w, 4, 2, 391, ('b29463', 'c5a874', 'd6bb87', 'e2ca9a'), '5c4526', .5)
    t = Tela(w, h)
    R = np.random.RandomState(8)
    for l in range(4):
        for c in range(6):
            glifo(t, GLIFOS[(l * 7 + c * 3 + R.randint(3)) % 10], (c + .5) * w / 6, (l + .5) * 64, 15, 'ffffff')
    a = t.fim()[..., 3]
    x = mist(x, cor('74552c'), a * .8)
    x = x * np.clip(1 + .8 * (np.roll(a, (-1, -1), (0, 1)) - a) * -1, .7, 1.4)[..., None]
    return np.clip(x, 0, 1)


@tex('circuito', 256, 256, 2., 16)
def _(w, h):
    """parede escura com trilhas de energia"""
    n = ruido(h, w, 6, 6, 395, 4)
    x = rampa(.2 + .5 * n, '14181f', '1f2630', '2c3542')
    t = Tela(w, h)
    R = np.random.RandomState(6)
    for _ in range(20):
        a, b = R.randint(0, 16) * 16 + 8, R.randint(0, 16) * 16 + 8
        L = [(a, b)]
        for k in range(3):
            d = R.choice((-1, 1)) * R.randint(1, 4) * 16
            a, b = (a + d, b) if k % 2 == 0 else (a, b + d)
            L.append((a, b))
        for dx in (-256, 0, 256):
            for dy in (-256, 0, 256):
                M = [(p + dx, q + dy) for p, q in L]
                t.lin(M, '2f8f8a', 2)
                t.elip(*M[0], 4, 4, '7ff0dc')
                t.elip(*M[-1], 4, 4, '7ff0dc')
    x = sobre(x, t.fim())
    i, j = np.mgrid[0:h, 0:w]
    return np.where(((i % 128 < 2) | (j % 128 < 2))[..., None], cor('07090c'), x)


@tex('telhado', 128, 128, 1.2, 16)
def _(w, h):
    """telhas em escama, claras para receber a cor do dormitorio"""
    i, j = np.mgrid[0:h, 0:w]
    e = 32
    x = np.zeros((h, w))
    for l in range(-1, 5):
        y0 = l * e
        q = (j + (l % 2) * 16) % 32 - 15.5
        m = (i >= y0) & (i < y0 + e + 10 - (np.abs(q) / 16) ** 2 * 10)
        v = .62 + .36 * (i - y0) / e - .012 * np.abs(q)
        v = np.where(i - y0 < 6, v * .75, v)
        v = np.where(np.abs(q) > 14.6, v * .6, v)
        x = np.where(m & (x == 0), v, x)
    return np.clip(x, .2, 1)[..., None] * np.ones(3)


# ---------------------------------------------------------------- materiais de moveis
@tex('madeira', 128, 128, 1., 16)
def _(w, h):
    v = veios(h, w, 401, 11, .28)
    return rampa(.12 + .72 * v, '8a4c24', 'a4622f', 'bd7a42', 'd39358')


@tex('madeira_escura', 128, 128, 1., 16)
def _(w, h):
    v = veios(h, w, 411, 12, .28)
    return rampa(.1 + .75 * v, '3a1a10', '54291a', '6d3a25', '844b31')


@tex('madeira_clara', 128, 128, 1., 16)
def _(w, h):
    v = veios(h, w, 421, 11, .28)
    return rampa(.12 + .72 * v, 'c49a62', 'd8b27c', 'e7c794', 'f2d9ac')


@tex('madeira_velha', 128, 128, 1., 16)
def _(w, h):
    v = veios(h, w, 431, 12, .45)
    n = ruido(h, w, 6, 6, 432, 4)
    return rampa(np.clip(.6 * v + .45 * n - .05, 0, 1), '3b3027', '55463a', '6f5e4d', '88765f')


@tex('tecido', 64, 64, .5, 32)
def _(w, h):
    i, j = np.mgrid[0:h, 0:w]
    t = np.where((i // 2 + j // 2) % 2 == 0, .93, 1.)
    n = ruido(h, w, 4, 4, 441, 3)
    return np.clip(t * (.92 + .1 * n), 0, 1)[..., None] * np.ones(3)


@tex('estofado', 128, 128, .8, 16)
def _(w, h):
    """capitone: losangos fofos com botoes"""
    i, j = np.mgrid[0:h, 0:w]
    q = 64
    a, b = (i + j) % q, (i - j) % q
    u, v = np.minimum(a, q - a) / 32, np.minimum(b, q - b) / 32
    f = np.minimum(u, v)
    lu = ((a - 32) + (b - 32)) / 64
    x = .62 + .36 * suave(0, .7, f) - .1 * lu
    for dy, dx in ((0, 0), (32, 32)):
        d = np.hypot((i - dy + 32) % 64 - 32, (j - dx + 32) % 64 - 32)
        x = np.where(d < 4.4, .82 - .03 * ((i - dy + 32) % 64 - 32), x)
        x = np.where((d >= 4.4) & (d < 6), .45, x)
    return np.clip(x, .3, 1)[..., None] * np.ones(3)


@tex('couro', 64, 64, .6, 32)
def _(w, h):
    d, k = celulas(h, w, 12, 12, 451, .9)
    n = ruido(h, w, 3, 3, 452, 3)
    return np.clip(.8 + .16 * suave(0, .3, d) + .1 * (n - .5), 0, 1)[..., None] * np.ones(3)


@tex('lencol', 128, 128, 1., 16)
def _(w, h):
    """colcha acolchoada, clara"""
    i, j = np.mgrid[0:h, 0:w]
    n = ruido(h, w, 3, 3, 461, 4)
    q = 32
    p, r = i % q, j % q
    b = np.minimum(np.minimum(p, q - p), np.minimum(r, q - r)) / 16
    x = .8 + .17 * suave(0, .55, b) + .07 * (n - .5) - .03 * ((p + r) / 32 - 1)
    x = np.where((b < .04), .74, x)
    return np.clip(x, 0, 1)[..., None] * np.ones(3)


@tex('travesseiro', 64, 64, 1., 32)
def _(w, h):
    i, j = np.mgrid[0:h, 0:w] / 63. * 2 - 1
    r = np.maximum(np.abs(i), np.abs(j))
    n = ruido(h, w, 3, 3, 471, 3)
    x = 1 - .16 * suave(.6, 1, r) - .05 * (n - .4) - .04 * (i + j) * r
    return np.clip(x, 0, 1)[..., None] * np.array([.98, .985, 1.])


@tex('cortina', 128, 128, .9, 16)
def _(w, h):
    """pregas de pano, clara"""
    i, j = np.mgrid[0:h, 0:w]
    s = .5 + .5 * np.cos(j / w * 2 * np.pi * 4 + .5 * np.sin(j / w * 2 * np.pi * 3))
    f = ruido(h, w, 40, 64, 481, 1)
    x = .5 + .48 * s ** .8 + .03 * (f - .5)
    x[-12:-8] *= .8
    x[:7] *= .75
    x = x[..., None] * np.ones(3)
    x[-8:-4] = cor('ffffff') * x[-8:-4]
    return np.clip(x, 0, 1)


@tex('metal', 64, 64, .8, 32)
def _(w, h):
    n = ruido(h, w, 32, 2, 491, 2)
    m = ruido(h, w, 2, 2, 492, 2)
    return rampa(.2 + .4 * n + .35 * m, 'a2a9b0', 'bfc6cc', 'dbe1e5')


@tex('metal_escuro', 64, 64, .8, 32)
def _(w, h):
    n = ruido(h, w, 32, 2, 495, 2)
    m = ruido(h, w, 3, 3, 496, 3)
    return rampa(.2 + .35 * n + .4 * m, '363b42', '4b525a', '626a73')


@tex('ouro', 64, 64, .8, 64)
def _(w, h):
    n = ruido(h, w, 3, 3, 501, 4)
    s = .5 + .5 * np.sin(np.arange(h) / h * 4 * np.pi)[:, None]
    return rampa(np.clip(.25 * s + .7 * n, 0, 1), '8f5d12', 'c8922a', 'edc255', 'fff0ae')


@tex('pedra_lisa', 128, 128, 1.2, 16)
def _(w, h):
    x = marmore(h, w, 511, 'cfcabf', '8d877d', .45)
    f = ruido(h, w, 40, 40, 512, 2)
    return np.clip(x * (.93 + .13 * f)[..., None], 0, 1)


@tex('marmore_branco', 128, 128, 1.2, 16)
def _(w, h):
    return marmore(h, w, 521, 'f6f4ef', 'b7b3b6', .6)


@tex('casca', 64, 128, (.7, 1.4), 64)
def _(w, h):
    d, k = celulas(h, w, 6, 7, 531, .9)
    n = ruido(h, w, 6, 14, 532, 4)
    x = rampa(np.clip(.15 + .5 * n + .25 * suave(0, .35, d), 0, 1), '3d2a1b', '5b4129', '7a5a3a', '94714c')
    return np.clip(x * np.clip(relevo(n + suave(0, .3, d) * .5, .7), .6, 1.4)[..., None], 0, 1)


@tex('anel_tronco', 64, 64, 1., 32)
def _(w, h):
    i, j = np.mgrid[0:h, 0:w] / 32. - 1
    r = np.hypot(i, j) + .06 * ruido(h, w, 3, 3, 535, 2)
    x = rampa(.5 + .5 * np.sin(r * 34), 'b88f5a', 'd8b27d')
    return np.where((r > .93)[..., None], cor('5b4129'), x)


# ---------------------------------------------------------------- livros, telas, portas, janelas
def lombadas(w, h, sem, cols, tit='f3e2b0'):
    t = Tela(w, h, '120c09')
    R = np.random.RandomState(sem)
    x = 0
    ant = None
    while x < w - 3:
        l = int(R.choice((8, 9, 10, 11, 12, 14)))
        if w - x - l < 7:
            l = w - x
        a = R.uniform(.0, .16) * h
        c = ant
        while c == ant:
            c = cols[R.randint(len(cols))]
        ant = c
        k = np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)])
        for q in range(l):
            u = (q + .5) / l
            f = .62 + .55 * math.sin(math.pi * min(1, u * 1.15 + .02)) ** .7
            t.ret(x + q, a, x + q + 1, h, tuple(int(v) for v in np.clip(k * f, 0, 255)))
        t.ret(x, a, x + .8, h, (10, 7, 6))
        t.ret(x + 1, a, x + l, a + 1.2, tuple(int(v) for v in np.clip(k * 1.5 + 20, 0, 255)))
        m = R.randint(4)
        if m == 0:
            for y in (.14, .2, .8, .86):
                t.ret(x + 1, a + (h - a) * y, x + l, a + (h - a) * y + 1.2, tit)
        elif m == 1:
            t.ret(x + 2, a + (h - a) * .25, x + l - 1, a + (h - a) * .5, tit)
            t.ret(x + l * .45, a + (h - a) * .29, x + l * .62, a + (h - a) * .46, tuple(int(v) for v in k // 2))
        elif m == 2:
            t.ret(x + 1, a + (h - a) * .12, x + l, a + (h - a) * .3, tuple(int(v) for v in k // 2))
            t.ret(x + l * .42, a + (h - a) * .4, x + l * .6, a + (h - a) * .74, tit)
        else:
            t.ret(x + l * .4, a + (h - a) * .16, x + l * .62, a + (h - a) * .62, tit)
            t.elip(x + l / 2, a + (h - a) * .82, 1.8, 1.8, tit)
        x += l
    return t.fim()[..., :3]


@tex('livros_a', 256, 64, (1.6, 1), 16)
def _(w, h):
    return lombadas(w, h, 5, ['8c2323', '23407c', '2c6638', '6b3a1c', '9b7a2a', '4a2a68', '2a6a72', 'b8a98a'])


@tex('livros_b', 256, 64, (1.6, 1), 16)
def _(w, h):
    return lombadas(w, h, 17, ['1f3566', '702020', 'a89671', '3b5a34', '8a5a24', '35304f', 'c9c1ae', '7d3550'])


@tex('paginas', 64, 32, .5, 16)
def _(w, h):
    f = ruido(h, w, 16, 2, 541, 1)
    return rampa(f, 'c9bd9f', 'f4ecd6')


@tex('livro_aberto', 128, 64, 1., 32)
def _(w, h):
    t = Tela(w, h, 'f5eeda')
    t.ret(0, 0, w, h, None, 0, '7a4a2a', 2.5)
    t.lin([(64, 0), (64, 64)], 'a99c7d', 3)
    R = np.random.RandomState(3)
    for a in (8, 71):
        for k in range(8):
            if a == 71 and k < 3:
                continue
            t.lin([(a, 9 + k * 6), (a + R.uniform(34, 48), 9 + k * 6)], '6c6353', 1.4)
    t.ret(74, 8, 112, 24, 'b9c9d6', 0, '5a6a78', 1)
    return t.fim()[..., :3]


@tex('papeis', 64, 64, 1., 16)
def _(w, h):
    t = Tela(w, h, 'f8f6ee')
    t.ret(0, 0, w, h, None, 0, 'b9b3a2', 1.4)
    R = np.random.RandomState(4)
    for k in range(9):
        t.lin([(8, 9 + k * 5.5), (8 + R.uniform(26, 46), 9 + k * 5.5)], '59616e', 1.4)
    return t.fim()[..., :3]


@tex('capa', 64, 64, .6, 32)
def _(w, h):
    t = Tela(w, h, 'd4d4d4')
    t.ret(3, 3, w - 3, h - 3, None, 2, 'ffffff', 1.6)
    t.ret(14, 14, w - 14, 28, 'f4f4f4')
    t.elip(32, 44, 7, 7, None, 'ffffff', 1.6)
    return t.fim()[..., :3]


@tex('porta_tec', 128, 256, 1., 16)
def _(w, h):
    """porta automatica da Academia, em duas folhas"""
    x = deg(h, w, 'dce9ec', 'b4c9d0')
    t = Tela(w, h)
    for a, s in ((0, 1), (64, -1)):
        t.ret(a + 1, 2, a + 63, h - 2, None, 2, '6d8894', 2)
        t.ret(a + 9, 30, a + 55, 104, '27465c', 6, '8fb0bd', 2.5)
        t.pol([(a + 13, 98), (a + 40, 34), (a + 51, 34), (a + 24, 98)], '4f7f98')
        t.ret(a + 9, 116, a + 55, 150, 'c2d6dc', 3, '7f9ba6', 1.5)
        t.ret(a + 9, 160, a + 55, 244, 'c8dadf', 3, '7f9ba6', 1.5)
        for k in range(4):
            t.lin([(a + 17, 214 + k * 7), (a + 47, 214 + k * 7)], '8aa5b0', 2)
        t.ret(a + (52 if s > 0 else 6), 126, a + (58 if s > 0 else 12), 142, '2f6f86', 2)
    t.ret(0, 8, w, 20, '2f6f86')
    t.ret(0, 11, w, 14, '8fe6ee')
    t.lin([(64, 0), (64, h)], '39525d', 2.2)
    return sobre(x, t.fim())


def porta_mad(w, h, cs, det, arco=False):
    v = veios(h, w, 601, 9, .4, 'y')
    x = rampa(.2 + .55 * v, *cs)
    i, j = np.mgrid[0:h, 0:w]
    A = np.ones((h, w))
    for (a, b, c, d) in ((14, 16, 58, 104), (70, 16, 114, 104), (14, 122, 58, 240), (70, 122, 114, 240)):
        k = np.minimum(np.minimum(j - a, c - j), np.minimum(i - b, d - i))
        cima = (j - a == k) | (i - b == k)
        for q, f, g in ((0, .45, 1.3), (1, .6, 1.25), (6, 1.3, .55), (7, 1.2, .7)):
            A = np.where(k == q, np.where(cima, f, g), A)
        A = np.where(k > 7, 1.07, A)
    x = x * A[..., None]
    t = Tela(w, h)
    t.ret(112, 124, 122, 150, det, 2, '5a3a10', 1)
    t.elip(117, 132, 4.2, 4.2, 'fff0b8', '6a4412', 1)
    return np.clip(sobre(x, t.fim()), 0, 1)


@tex('porta_madeira', 128, 256, 1., 16)
def _(w, h):
    return porta_mad(w, h, ('5d2f17', '7c4524', '985c33', 'ae7244'), 'd0a040')


@tex('porta_branca', 128, 256, 1., 16)
def _(w, h):
    return porta_mad(w, h, ('d9d6cd', 'e6e3da', 'f0eee7', 'faf9f5'), 'e0b450')


@tex('porta_nobre', 256, 256, 2., 16)
def _(w, h):
    """porta dupla do Obelisco, azul com frisos dourados"""
    x = deg(h, w, '2c4f9c', '1c356f')
    t = Tela(w, h)
    t.ret(0, 0, w, h, None, 0, 'd9ae4c', 5)
    for a in (8, 132):
        t.ret(a, 8, a + 116, h - 6, None, 3, 'c69a3c', 2)
        t.ret(a + 14, 22, a + 102, 128, '284689', 40, 'e0b95c', 3)
        t.ret(a + 14, 144, a + 102, 240, '223c78', 4, 'e0b95c', 3)
        c = a + 58
        for k in range(8):
            q = k * math.pi / 4
            t.elip(c + 17 * math.cos(q), 76 + 17 * math.sin(q), 7, 7, None, 'e9cb7c', 2)
        t.elip(c, 76, 8, 8, 'e9cb7c')
        t.pol([(c, 160), (c + 22, 192), (c, 224), (c - 22, 192)], 'd9ae4c')
        t.pol([(c, 172), (c + 14, 192), (c, 212), (c - 14, 192)], '223c78')
    t.lin([(128, 0), (128, h)], '0f1d40', 3)
    for a in (118, 138):
        t.ret(a - 3, 118, a + 3, 160, 'f6dc93', 3, '7a5518', 1)
    return sobre(x, t.fim())


@tex('porta_castelo', 256, 256, 2., 16)
def _(w, h):
    """porta dupla de castelo, com ferragens"""
    x = tabuas(w, h, 8, 611, ('3b2115', '4d2d1c', '603a25', '724a31'), '0d0705', 1, .8, .2).transpose(1, 0, 2)
    t = Tela(w, h)
    for y in (34, 128, 222):
        t.ret(0, y - 9, w, y + 9, '34363c', 0, '15161a', 1.5)
        t.lin([(0, y - 7), (w, y - 7)], '6a6e78', 1.2)
        for k in range(8):
            t.elip(16 + k * 32, y, 4.4, 4.4, '8b909b', '1c1d22', 1)
    t.lin([(128, 0), (128, h)], '080504', 4)
    for a in (104, 152):
        t.elip(a, 158, 12, 13, None, 'b08a3a', 4)
        t.elip(a, 145, 5, 5, 'd3ab54')
    return sobre(x, t.fim())


@tex('porta_ferro', 128, 256, 1., 16)
def _(w, h):
    n = ruido(h, w, 6, 6, 621, 4)
    x = rampa(.25 + .5 * n, '4d565e', '636d76', '7b868f')
    t = Tela(w, h)
    t.ret(1, 1, w - 1, h - 1, None, 3, '262b30', 4)
    t.ret(26, 26, 102, 66, '1b2227', 4, '9aa5ae', 3)
    t.pol([(30, 62), (56, 30), (70, 30), (44, 62)], '3b4a54')
    for y in (90, 170):
        t.ret(8, y, w - 8, y + 14, '56616a', 0, '2a3036', 2)
        for k in range(6):
            t.elip(17 + k * 19, y + 7, 3, 3, 'a7b2ba')
    t.elip(64, 134, 21, 21, None, 'c8a32c', 5)
    for k in range(3):
        a = k * math.pi / 3
        t.lin([(64 - 20 * math.cos(a), 134 - 20 * math.sin(a)), (64 + 20 * math.cos(a), 134 + 20 * math.sin(a))], 'c8a32c', 3.4)
    for k in range(-1, 9):
        t.pol([(k * 18, 236), (k * 18 + 9, 236), (k * 18 + 25, 252), (k * 18 + 16, 252)], 'e0b322')
    return sobre(x, t.fim())


def ceu(w, h, a='3f8fe0', b='c9ecff', mar=.7, sem=1, c1='2d79b8'):
    x = deg(h, w, a, b)
    n = ruido(h, w, 5, 3, sem, 5, .55)
    y = np.linspace(0, 1, h)[:, None]
    x = mist(x, cor('ffffff'), suave(.52, .74, n) * suave(0, .25, y) * (1 - suave(mar - .12, mar, y)))
    m = int(h * mar)
    f = ruido(h - m, w, max(2, (h - m) // 3), 5, sem + 1, 2)
    x[m:] = rampa(.2 + .5 * f, c1, '4aa0d6', '9fd6ee')
    return x


@tex('janela_dia', 128, 128, 1., 16)
def _(w, h):
    """caixilho branco com o mar da ilha ao fundo"""
    x = ceu(w, h, sem=631)
    t = Tela(w, h)
    t.pol([(0, 92), (26, 78), (52, 86), (80, 74), (128, 90), (128, 96), (0, 96)], '3c7a4a')
    t.pol([(16, 128), (72, 0), (92, 0), (36, 128)], (255, 255, 255, 46))
    c, s = 'f4f2ec', 'a9a59b'
    for a in (0, 61, 122):
        t.ret(a, 0, a + 6, h, c)
        t.ret(a + 5, 0, a + 6.4, h, s)
    for a in (0, 48, 121):
        t.ret(0, a, w, a + 6, c)
        t.ret(0, a + 5.4, w, a + 7, s)
    return sobre(x, t.fim())


@tex('janela_noite', 128, 128, 1., 16)
def _(w, h):
    x = deg(h, w, '0b1030', '2a3a72')
    t = Tela(w, h)
    R = np.random.RandomState(5)
    for _ in range(40):
        t.elip(R.uniform(0, w), R.uniform(0, 90), .7, .7, 'dfe6ff')
    t.elip(92, 30, 15, 15, 'f5efc8')
    t.pol([(0, 128), (0, 92), (30, 84), (60, 96), (100, 86), (128, 95), (128, 128)], '0a1220')
    for a in (0, 61, 122):
        t.ret(a, 0, a + 6, h, '5b4a3a')
    for a in (0, 48, 121):
        t.ret(0, a, w, a + 6, '6b5846')
    return sobre(x, t.fim())


@tex('janela_gotica', 128, 256, 1., 16)
def _(w, h):
    """vitral de castelo"""
    t = Tela(w, h, '17141c')
    R = np.random.RandomState(6)
    cs = ['8f1f35', 'b5304a', '3f2a78', '5a3fa8', '28407f', 'c08a2e', '6a1840']
    L = [(4, h - 4), (4, 70), (14, 40), (34, 18), (64, 4), (94, 18), (114, 40), (124, 70), (124, h - 4)]
    t.pol(L, '2a2440')
    for i in range(9):
        for j in range(4):
            x, y = 8 + j * 28, 76 + i * 20
            k = cs[R.randint(7)]
            t.pol([(x + 1, y + 10), (x + 14, y + 1), (x + 27, y + 10), (x + 14, y + 19)], k)
    for k in range(10):
        a = k * math.pi / 5
        t.pol([(64, 46), (64 + 30 * math.cos(a), 46 + 30 * math.sin(a)), (64 + 30 * math.cos(a + .55), 46 + 30 * math.sin(a + .55))], cs[k % 7])
    t.elip(64, 46, 9, 9, 'f0d27a')
    t.elip(64, 46, 31, 31, None, '0c0a10', 3)
    t.lin(L + [L[0]], '0c0a10', 5)
    for x in (64,):
        t.lin([(x, 76), (x, h)], '0c0a10', 4)
    for y in (76, 136, 196):
        t.lin([(4, y), (124, y)], '0c0a10', 3)
    return t.fim()[..., :3]


@tex('janela_quebrada', 128, 128, 1., 16)
def _(w, h):
    x = deg(h, w, '1b2433', '35465a')
    t = Tela(w, h)
    t.pol([(10, 8), (54, 8), (40, 30), (50, 44), (22, 40), (10, 50)], '7f93a5')
    t.pol([(120, 70), (120, 118), (76, 118), (92, 100), (84, 84)], '6f8496')
    t.lin([(68, 8), (92, 28), (84, 44)], '8fa3b5', 1.2)
    v = '5a4a3a'
    for a in (0, 60, 121):
        t.ret(a, 0, a + 7, h, v, 0, '2a2119', 1)
    for a in (0, 52, 121):
        t.ret(0, a, w, a + 7, v, 0, '2a2119', 1)
    t.pol([(0, 20), (4, 12), (128, 84), (124, 96)], '4a3c2e')
    return sobre(x, t.fim())


@tex('tela', 256, 128, 1., 16)
def _(w, h):
    """telao da Academia: painel azul com campo de duelo e graficos"""
    x = deg(h, w, '0d2a55', '12508c')
    t = Tela(w, h)
    for k in range(0, w, 16):
        t.lin([(k, 0), (k, h)], (90, 180, 230, 40), .8)
    for k in range(0, h, 16):
        t.lin([(0, k), (w, k)], (90, 180, 230, 40), .8)
    for a in (0, 1):
        for i in range(5):
            u, v = 66 + i * 26, (24 if a == 0 else 72)
            t.ret(u, v, u + 18, v + 26, (30, 90, 150, 200), 1.5, '7fd8f4', 1.3)
            if (i + a) % 2:
                t.ret(u + 3, v + 3, u + 15, v + 15, 'ffcf6a' if a else 'ff8a6a')
    t.lin([(62, 61), (196, 61)], 'e8fbff', 1.6)
    t.ret(8, 10, 56, 40, (20, 60, 110, 230), 3, '7fd8f4', 1.4)
    t.txt(32, 25, '4000', 14, 'ffffff')
    t.ret(202, 88, 248, 118, (20, 60, 110, 230), 3, '7fd8f4', 1.4)
    t.txt(225, 103, '2600', 14, 'ffe08a')
    for i, v in enumerate((14, 24, 18, 32, 27)):
        t.ret(10 + i * 9, 116 - v, 17 + i * 9, 116, '4fd0c0')
    t.lin([(204, 20), (214, 34), (224, 26), (234, 48), (246, 40)], 'ff9f5a', 2)
    t.ret(0, 0, w, h, None, 0, '06182f', 3)
    return sobre(x, t.fim())


@tex('monitor', 128, 128, 1., 16)
def _(w, h):
    x = deg(h, w, '123a66', '0b2244')
    t = Tela(w, h)
    t.ret(6, 6, 122, 20, '2a78b8', 2)
    t.txt(30, 13, 'DECK', 9, 'ffffff')
    for i in range(3):
        for j in range(4):
            t.ret(8 + j * 17, 27 + i * 24, 21 + j * 17, 47 + i * 24, ['d9a441', 'c96a3a', '3d9a72', '9a4a9a'][(i * 2 + j) % 4], 1.2, 'f2f6fa', 1)
    t.ret(80, 27, 121, 95, '17497c', 2, '6fc4ea', 1.2)
    for i in range(7):
        t.lin([(85, 35 + i * 8), (85 + (30, 22, 27, 15, 29, 20, 25)[i], 35 + i * 8)], 'a9e2f7', 1.8)
    t.ret(8, 102, 121, 121, '0a1a34', 2, '3f86b8', 1)
    t.lin([(12, 112), (30, 106), (46, 116), (64, 108), (82, 114), (100, 105), (117, 111)], '6af0b0', 1.8)
    return sobre(x, t.fim())


@tex('codigo', 128, 128, 1., 16)
def _(w, h):
    t = Tela(w, h, '06140c')
    R = np.random.RandomState(8)
    for i in range(14):
        a = 6 + 8 * R.randint(0, 3)
        for _ in range(R.randint(1, 4)):
            l = R.uniform(8, 26)
            t.lin([(a, 9 + i * 8.4), (min(a + l, 122), 9 + i * 8.4)], R.choice(['3fe07a', '2aa75a', 'a6ffc4']), 2.6)
            a += l + 5
            if a > 110:
                break
    return t.fim()[..., :3]


@tex('teclado', 128, 64, 1., 32)
def _(w, h):
    t = Tela(w, h, 'c8cdd2')
    t.ret(0, 0, w, h, None, 3, '7f878f', 2)
    for i in range(5):
        for j in range(14):
            t.ret(6 + j * 8.4, 7 + i * 10, 13 + j * 8.4, 15.4 + i * 10, 'f3f5f7' if (i + j) % 7 else '9fb9cc', 1.4, '8d959d', .8)
    t.ret(32, 47.5, 88, 56, 'f3f5f7', 1.4, '8d959d', .8)
    return t.fim()[..., :3]


@tex('armario', 64, 128, 1., 32)
def _(w, h):
    """porta de armario de aco"""
    x = deg(h, w, 'dfe9ee', 'b7c8d1')
    t = Tela(w, h)
    t.ret(0, 0, w, h, None, 1, '5f7682', 2)
    t.ret(5, 5, w - 5, h - 5, None, 1, '9db2bd', 1.4)
    for y in (14, 20, 26, 32, 100, 106, 112):
        t.lin([(18, y), (46, y)], '6d8490', 2.2)
        t.lin([(18, y + 1.8), (46, y + 1.8)], 'f3f8fa', 1)
    t.ret(47, 58, 54, 76, '4e636e', 1.5)
    t.ret(12, 42, 34, 50, 'f8f8f2', 1, '8a9aa3', 1)
    return sobre(x, t.fim())


@tex('gaveta', 64, 64, 1., 64)
def _(w, h):
    v = veios(h, w, 641, 3, 1.)
    x = rampa(.2 + .6 * v, '7a4524', '955a32', 'ab6f42')
    i, j = np.mgrid[0:h, 0:w]
    b = np.minimum(np.minimum(i, h - 1 - i), np.minimum(j, w - 1 - j))
    c = (i == b) | (j == b)
    for k, p, q in ((0, .4, .4), (1, .5, .5), (2, 1.3, .7), (7, .7, 1.25)):
        x = np.where((b == k)[..., None], x * np.where(c, p, q)[..., None], x)
    t = Tela(w, h)
    t.ret(24, 29, 40, 35, 'e2b95a', 2.5, '6a4412', 1)
    return np.clip(sobre(x, t.fim()), 0, 1)


@tex('gaveta_aco', 64, 64, 1., 32)
def _(w, h):
    x = deg(h, w, 'cdd8de', 'a9b8c1')
    t = Tela(w, h)
    t.ret(0, 0, w, h, None, 1, '56686f', 2)
    t.ret(3, 3, w - 3, h - 3, None, 1, 'eef4f7', 1)
    t.ret(20, 14, 44, 24, 'f8f8f2', 1, '7c8c94', 1.2)
    t.ret(20, 34, 44, 41, '66787f', 2, '3f4e55', 1)
    return sobre(x, t.fim())


@tex('caixote', 128, 128, 1., 16)
def _(w, h):
    x = tabuas(h, w, 5, 651, ('9a7142', 'b1864f', 'c79c62', 'd8b179'), '3c2612', 1, .7, .15)
    f = tabuas(h, w, 5, 655, ('7d5628', '95693a', 'a97d4a'), '3c2612', 1, .6, .1)
    i, j = np.mgrid[0:h, 0:w]
    b = np.minimum(np.minimum(i, h - 1 - i), np.minimum(j, w - 1 - j))
    di = np.abs(i - j)
    x = np.where((di < 11)[..., None], f * np.where(di > 9, .55, 1.12)[..., None], x)
    x = np.where((b < 16)[..., None], f * np.where((b < 1) | (b == 15), .5, 1.15)[..., None], x)
    for a in (8, 119):
        for c in (8, 119):
            x = np.where((np.hypot(i - a, j - c) < 2.6)[..., None], cor('54504a'), x)
    return np.clip(x, 0, 1)


@tex('barril', 128, 128, (.8, 16), 16)
def _(w, h):
    x = tabuas(w, h, 8, 661, ('6e4522', '845630', '9a693f'), '24140a', 1, .6).transpose(1, 0, 2)
    for a in (8, 40, 76, 108):
        x[a:a + 11] = cor('5c626a')
        x[a:a + 2] = cor('a5acb4')
        x[a + 10] = cor('22262b')
    return x


@tex('conteiner', 128, 128, 1.4, 16)
def _(w, h):
    j = np.arange(w) % 16
    v = np.interp(j, [0, 4, 6, 12, 15], [.95, .95, .6, .6, .8])
    x = np.repeat(v[None], h, 0)
    x[:6] = .75
    x[-6:] = .5
    n = ruido(h, w, 6, 6, 671, 4)
    x = x * (1 - .2 * suave(.6, .9, n))
    return x[..., None] * np.ones(3)


def pan(w, h):
    return Tela(w, h)


@tex('lousa', 256, 128, 1., 16)
def _(w, h):
    """lousa verde com a aula de duelo"""
    n = ruido(h, w, 3, 5, 681, 4)
    x = rampa(.2 + .6 * n, '1d5140', '26604b', '327059')
    t = Tela(w, h)
    g = (240, 248, 240, 225)
    for i in range(3):
        t.ret(14 + i * 28, 20, 34 + i * 28, 48, None, 1, g, 1.5)
        t.lin([(18 + i * 28, 40), (30 + i * 28, 40)], g, 1.3)
    t.txt(50, 60, 'ATK 1500', 11, g)
    t.lin([(98, 34), (126, 34)], g, 2)
    t.lin([(119, 28), (127, 34), (119, 40)], g, 2)
    t.ret(134, 16, 162, 54, None, 1, (255, 224, 120, 235), 2)
    t.txt(148, 64, 'ATK 2100', 11, (255, 224, 120, 235))
    t.lin([(14, 76), (160, 76)], g, 1.2)
    for i, s in enumerate(('1. DRAW PHASE', '2. MAIN PHASE', '3. BATTLE PHASE')):
        t.txt(16, 87 + i * 13, s, 10, g, 'lm')
    t.elip(208, 44, 24, 24, None, g, 1.6)
    t.pol([(208, 24), (226, 55), (190, 55)], (240, 248, 240, 60))
    t.lin([(208, 24), (226, 55), (190, 55), (208, 24)], g, 1.5)
    t.txt(208, 84, 'POLYMERIZATION', 8, g)
    for k in range(3):
        t.lin([(178, 96 + k * 8), (178 + (58, 44, 52)[k], 96 + k * 8)], (240, 248, 240, 150), 1.3)
    return sobre(x, t.fim())


FORM = ['E = mc^', 'a^ + b^ = c^', 'f(x) = 3x^ - 2x + 1', 'sin x = cos (90 - x)', 'P(A) = 1/40', 'x = -b / 2a', 'ATK 1900 > 1700', 'C(40,5) = 658008', 'n(n+1) / 2', 'lim x>0 = 1',
        'v = d / t', 'H2O + Na', '4000 - 2400 = 1600', 'y = log x', 'r^ x 3.14', 'A + B = 45', 'dy/dx = 2x', '6 x 7 = 42', '1.4142', 'F = ma', 'Fe + O2', '1/8 + 3/8 = 1/2']


@tex('formulas', 256, 256, 2., 16)
def _(w, h):
    """as contas que o Bastion escreve pelas paredes. Fundo transparente"""
    t = Tela(w, h)
    R = np.random.RandomState(11)
    y = 9
    n = 0
    while y < h - 5:
        x = R.uniform(2, 14)
        while x < w - 40:
            s = FORM[(n * 7 + R.randint(3)) % len(FORM)]
            n += 1
            k = float(R.choice((9, 11, 13)))
            larg = len(s) * k * .56
            if x + larg > w - 2:
                break
            v = y + R.uniform(-2, 2)
            for q in s.split('^'):
                t.txt(x, v, q, k, '23324e', 'lm')
                u = x + len(q) * k * .5
                if q is not s.split('^')[-1]:
                    t.txt(u, v - k * .35, '2', k * .6, '23324e', 'lm')
                x = u + k * .3
            x += len(s) * 0 + R.uniform(8, 16)
        y += 16
    t.arco(200, 150, 20, 20, 0, 360, '23324e', 1.4)
    t.lin([(180, 150), (220, 150)], '23324e', 1.4)
    t.lin([(20, 206), (60, 206), (60, 176), (20, 206)], '23324e', 1.4)
    r = t.fim()
    r[..., :3] = cor('23324e')
    return r


@tex('campo_duelo', 128, 256, 1., 16)
def _(w, h):
    """marcacao do campo: zonas de carta dos dois lados. Fundo transparente"""
    t = Tela(w, h)
    c = 'ffffff'
    t.ret(3, 3, w - 3, h - 3, None, 10, c, 2.6)
    t.lin([(3, 128), (125, 128)], c, 2.4)
    t.elip(64, 128, 17, 17, None, c, 2.4)
    t.elip(64, 128, 9, 9, None, c, 1.6)
    for s in (0, 1):
        for l in (0, 1):
            y = (74, 38)[l] if s == 0 else (150, 186)[l]
            for i in range(5):
                t.ret(12 + i * 21.4, y, 29 + i * 21.4, y + 28, None, 1.5, c, 1.7)
    for y in (12, 226):
        t.lin([(26, y + 8), (102, y + 8)], c, 1.6)
    r = t.fim()
    r[..., :3] = 1
    return r


@tex('verso_carta', 64, 128, 1., 32, desenho=(64, 96))
def _(w, h):
    t = Tela(w, h, '6b3a1a')
    t.ret(0, 0, w, h, None, 3, '2c1408', 2)
    t.ret(5, 5, w - 5, h - 5, '9a5c2a', 2, 'd8a55a', 1.6)
    for k in range(7):
        t.elip(32, 48, 23 - k * 3.2, 35 - k * 5, ('5a2c12', 'b87638')[k % 2])
    t.elip(32, 48, 4, 6, '1c0c05')
    return t.fim()[..., :3]


def carta(w, h, quadro, ceu_, sem):
    t = Tela(w, h, '3a2412')
    t.ret(2, 2, w - 2, h - 2, quadro, 1.5)
    t.ret(6, 6, w - 6, 14, 'f4ead2', 1)
    t.ret(8, 20, w - 8, 60, ceu_, 0, '4a3216', 1.3)
    R = np.random.RandomState(sem)
    t.elip(32, 40, 13, 13, (255, 255, 255, 120))
    L = [(32 + (10 + 6 * (k % 2)) * math.cos(k * math.pi / 5 - 1.57), 41 + (10 + 6 * (k % 2)) * math.sin(k * math.pi / 5 - 1.57)) for k in range(10)]
    t.pol(L, ['c0392b', '2c5aa0', '7d3c98', '1e8449'][sem % 4])
    t.ret(6, 66, w - 6, h - 6, 'f0e4c8', 1, '7a5a32', 1)
    for k in range(3):
        t.lin([(10, 72 + k * 6), (w - 10 - k * 7, 72 + k * 6)], '6a5638', 1.3)
    return t.fim()[..., :3]


@tex('cartas', 256, 64, (2, .75), 16, desenho=(256, 96))
def _(w, h):
    """quatro cartas inventadas, lado a lado"""
    return np.concatenate([carta(64, 96, q, c, i) for i, (q, c) in enumerate((('d8953a', '7fc0e8'), ('c8a868', 'e8a27f'), ('3f9a7e', 'cfe8b0'), ('9a5aa0', 'e8d27f')))], 1)


@tex('poster', 128, 128, 1., 16)
def _(w, h):
    """cartaz de torneio"""
    x = deg(h, w, 'f0a43a', 'b8322c')
    t = Tela(w, h)
    for k in range(12):
        a = k * math.pi / 6
        t.pol([(64, 58), (64 + 120 * math.cos(a), 58 + 120 * math.sin(a)), (64 + 120 * math.cos(a + .26), 58 + 120 * math.sin(a + .26))], (255, 226, 140, 120))
    t.pol([(64, 14), (92, 54), (112, 40), (100, 82), (64, 100), (28, 82), (16, 40), (36, 54)], '26203c')
    t.pol([(64, 30), (78, 62), (64, 88), (50, 62)], 'd8352c')
    t.elip(56, 58, 4, 3, 'ffe88a')
    t.elip(72, 58, 4, 3, 'ffe88a')
    t.ret(0, 102, w, 124, '26203c')
    t.txt(64, 113, 'DUEL ACADEMY', 13, 'ffe9a8')
    t.ret(0, 0, w, h, None, 0, 'fff4d8', 3)
    return sobre(x, t.fim())


@tex('mural', 256, 128, 1., 16)
def _(w, h):
    """quadro de avisos de cortica"""
    n = ruido(h, w, 40, 80, 691, 2)
    x = rampa(n, 'b9854a', 'cc9a5e', 'dcb078')
    t = Tela(w, h)
    R = np.random.RandomState(13)
    for i in range(12):
        a, b = 10 + (i % 6) * 41 + R.uniform(-3, 3), 9 + (i // 6) * 60 + R.uniform(-3, 3)
        p, q = R.uniform(26, 34), R.uniform(36, 48)
        t.ret(a + 1.5, b + 1.5, a + p + 1.5, b + q + 1.5, (60, 35, 15, 110))
        t.ret(a, b, a + p, b + q, ['fbf8ee', 'fff2b8', 'd6ecf8', 'f8d9d9'][R.randint(4)])
        for k in range(5):
            t.lin([(a + 4, b + 10 + k * 7), (a + p - R.uniform(4, 13), b + 10 + k * 7)], '6d7480', 1.2)
        t.elip(a + p / 2, b + 3.5, 2.3, 2.3, ['d03030', '2f6fd0', '2fa050'][i % 3])
    return sobre(x, t.fim())


# ---------------------------------------------------------------- recortes (com transparencia)
def folhas(t, x, y, r, n, R, cs, comp=(7, 13), larg=.38):
    P = []
    for _ in range(n):
        a = R.uniform(0, 2 * math.pi)
        q = r * math.sqrt(R.uniform(0, 1))
        P.append((q / r, x + q * math.cos(a), y + q * math.sin(a) * .92, a))
    P.sort(key=lambda p: -p[0])
    for q, u, v, a in P:
        l = R.uniform(*comp)
        b = a + R.normal(0, .7)
        c, s = math.cos(b), math.sin(b)
        luz = (y - v + (x - u) * .5) / r
        i = int(np.clip((luz + 1) / 2 * len(cs) + R.uniform(-1, 1), 0, len(cs) - 1))
        L = [(0, 0), (.35, larg), (.7, larg * .8), (1, 0), (.7, -larg * .8), (.35, -larg)]
        t.pol([(u + (p * c - w * s) * l, v + (p * s + w * c) * l) for p, w in L], cs[i])


LUZ = np.array([.42, .78, .46])      # de onde vem a luz nas folhagens: direita, cima, frente


def limpa(t, fundo, corte=.5):
    """tira o serrilhado das folhas e espalha a cor para fora do contorno (sem borda escura)"""
    r = t.fim() if isinstance(t, Tela) else t
    a = r[..., 3]
    c = np.where(a[..., None] > .02, r[..., :3] / 1., cor(fundo))
    for _ in range(3):
        m = a < .35
        s = sum(np.roll(np.where(m[..., None], 0, c), d, (0, 1)) for d in ((0, 1), (1, 0), (0, -1), (-1, 0)))
        n = sum(np.roll((~m).astype(float), d, (0, 1)) for d in ((0, 1), (1, 0), (0, -1), (-1, 0)))
        c = np.where((m & (n > 0))[..., None], s / np.maximum(n, 1)[..., None], c)
        a = np.where(m & (n > 0), .36, a)
    return np.concatenate([c, r[..., 3:]], 2)


def folha(t, x, y, a, l, larg, c, nervo=None):
    co, se = math.cos(a), math.sin(a)
    t.pol([(x + (p * co - q * se) * l, y + (p * se + q * co) * l) for p, q in ((0, 0), (.22, larg * .8), (.5, larg), (.78, larg * .62), (1, 0), (.78, -larg * .62), (.5, -larg), (.22, -larg * .8))], c)
    if nervo:
        t.lin([(x, y), (x + co * l * .85, y + se * l * .85)], nervo, .5)


def tom(cs, v):
    """cor da rampa cs para v em 0..1"""
    v = min(max(v, 0), .9999) * (len(cs) - 1)
    i = int(v)
    a, b = cor(cs[i]), cor(cs[i + 1])
    return tuple(int(k * 255) for k in a + (b - a) * (v - i))


def massa(t, blobos, n, R, cs, comp=(5, 9), larg=.36, chao=None, base=.0, brotos=None):
    """folhagem com volume: folhas na superficie de varias esferas, iluminadas pela normal.
    blobos: (x, y, raio, profundidade)"""
    L = []
    ys = [b[1] + b[2] for b in blobos]
    y1, y0 = max(ys), min(b[1] - b[2] for b in blobos)
    S = sum(b[2] ** 2 for b in blobos)
    for bx, by, br, bz in blobos:
        for _ in range(int(n * br * br / S)):
            v = R.normal(size=3)
            v /= np.linalg.norm(v)
            if v[2] < -.25:
                v[2] = -v[2]
            q = R.uniform(.82, 1.04)
            p = (bx + v[0] * br * q, by - v[1] * br * q * .92, bz + v[2] * br * q)
            # uma folha tapada por outra esfera na frente fica mais escura
            oc = 0
            for cx, cy, cr, cz in blobos:
                if (cx, cy) != (bx, by):
                    d = math.sqrt((p[0] - cx) ** 2 + (p[1] - cy) ** 2 + (p[2] - cz) ** 2) / cr
                    oc += max(0, 1.12 - d) * 1.1
            lz = max(0, float(v @ LUZ)) * .72 + .2 + .22 * (1 - (p[1] - y0) / (y1 - y0)) - oc * .55 + (q - .95) * 1.1 + R.uniform(-.09, .09)
            L.append((p[2] + v[2] * 2, p[0], p[1], math.atan2(-v[1] * .8 + .75, v[0]) + R.normal(0, .55), R.uniform(*comp), lz))
    L.sort()
    for bx, by, br, bz in blobos:
        t.elip(bx, by, br * .88, br * .8, tom(cs, .12))
    for z, x, y, a, l, lz in L:
        folha(t, x - math.cos(a) * l * .4, y - math.sin(a) * l * .4, a, l, larg, tom(cs, base + lz))
    if brotos:
        P = [q for q in L if q[5] > .35]
        for k in range(brotos[0]):
            z, x, y, a, l, lz = P[R.randint(len(P))]
            brotos[1](t, x, y, R, lz)


VERDE = ['0f2a12', '1c4419', '2e6322', '44852d', '62a63c', '8ac653']


@tex('copa', 128, 128, 1., 64)
def _(w, h):
    """tufo cheio de folhas largas: monta as copas grandes"""
    t = Tela(w, h)
    massa(t, [(64, 70, 42, 0), (38, 78, 24, 8), (92, 76, 24, 8), (62, 42, 28, 6), (40, 52, 21, 14), (88, 50, 22, 12), (64, 74, 26, 26)], 1500, np.random.RandomState(21), VERDE, (6, 10.5), .4)
    return limpa(t, '2e6322')


def arvore_folha(t, w, h, sem, cs, esc=1.):
    """arvore inteira: tronco com galhos e copa em cachos"""
    R = np.random.RandomState(sem)
    cx = w / 2
    for a, b, l, c in ((0, 0, 8., '3a2415'), (1.5, 0, 4.4, '5b3b23'), (3.2, 0, 1.6, '7d5534')):
        t.pol([(cx - l * .8 + a, h - 1), (cx - l * .42 + a, h - 52), (cx + l * .42 + a, h - 52), (cx + l * .8 + a, h - 1)], c)
    for s, k in ((-1, 0), (1, 5), (-1, 12)):
        t.lin([(cx, h - 34 - k), (cx + s * 24, h - 62 - k)], '3f2817', 4)
    for q in range(16):
        y = h - 3 - q * 3
        t.lin([(cx - 4, y), (cx - 1 + R.uniform(-2, 3), y - 5)], '2c1b10', .7)
    e = w / 160
    B = [(80, 88, 44, 0), (40, 92, 27, 6), (120, 92, 27, 6), (52, 58, 29, 8), (108, 58, 30, 8), (80, 40, 31, 6), (62, 100, 24, 22), (100, 102, 24, 20), (80, 74, 30, 26), (30, 74, 17, 12), (131, 74, 17, 12)]
    massa(t, [(x * e, y * e, r * e, z * e) for x, y, r, z in B], 2900, R, cs, (5.4 * esc, 9 * esc), .4)
    return limpa(t, cs[2])


@tex('arvore_a', 128, 256, 1., 64, desenho=(160, 192))
def _(w, h):
    return arvore_folha(Tela(w, h, k=3), w, h, 31, VERDE)


def _(w, h):
    """copa de folhas largas"""
    t = Tela(w, h)
    R = np.random.RandomState(21)
    cs = ['1f4a1c', '2b6324', '3a7c2c', '4f9836', '6cb544', '8fd05a']
    for x, y, r in ((64, 64, 42), (38, 72, 26), (90, 74, 26), (64, 38, 27), (44, 46, 24), (86, 46, 24), (64, 92, 25)):
        t.elip(x, y, r * .86, r * .82, '265a20')
    folhas(t, 64, 64, 53, 620, R, cs)
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('2b6324'), r[..., :3])
    return r


@tex('pinheiro', 128, 256, 1., 16)
def _(w, h):
    """conifera inteira, galho por galho"""
    t = Tela(w, h, k=3)
    R = np.random.RandomState(22)
    cs = ['0b2216', '14351f', '1f4d2a', '2f6a36', '48893f', '6ea94e']
    t.pol([(58, 254), (61, 40), (67, 40), (71, 254)], '3a2616')
    t.pol([(64, 254), (64, 120), (66, 120), (68, 254)], '5e4128')
    G = []
    N = 14
    for k in range(N):
        f = k / (N - 1)
        y = 10 + 196 * f ** 1.12
        r = 7 + 50 * f ** .85
        m = 9 + int(17 * f)
        for i in range(m):
            a = 2 * math.pi * (i + R.uniform(-.35, .35)) / m + k * 2.4
            G.append((math.sin(a), a, y + R.uniform(-3, 3), r * R.uniform(.86, 1.1), f))
    G.sort(key=lambda g: (g[0] > -.2, round(-g[4] * 13), g[0]))
    for s, a, y, r, f in G:
        c = math.cos(a)
        x1, y1 = 64 + c * r, y + r * (.42 + .3 * s) + 4
        luz = .30 + .26 * c * .6 + .34 * s * .7
        n = 8 + int(r * .55)
        for q in range(n):
            u = (q + 1) / n
            x, yy = 64 + (x1 - 64) * u, y + (y1 - y) * u ** 1.35
            l = (3.2 + r * .13) * (1.18 - u * .55)
            v = luz * (.12 + 1.35 * u ** 1.3) + .03 + R.uniform(-.06, .06)
            for lado in (-1, 1):
                dx, dy = c * l * .62 + lado * .25 * l, l * (.5 + .28 * s) + .3 * l
                t.lin([(x, yy), (x + dx + lado * l * .36, yy + dy * .8)], tom(cs, v + (.12 if lado > 0 else -.02)), 1.9)
            t.lin([(x, yy), (x + c * l * .7, yy + l * .3)], tom(cs, v + .1), 1.7)
    t.lin([(64, 3), (64, 20)], '3f7d3c', 2.2)
    return limpa(t, '1f4d2a')


@tex('moita', 128, 64, 1., 64, desenho=(128, 80))
def _(w, h):
    t = Tela(w, h, k=3)
    massa(t, [(64, 46, 31, 0), (32, 54, 23, 6), (97, 53, 24, 6), (48, 38, 21, 12), (82, 38, 22, 12), (64, 56, 22, 22), (18, 64, 13, 12), (111, 64, 13, 12)], 1500, np.random.RandomState(26), VERDE, (4.4, 7.5), .42)
    return limpa(t, '2e6322')


def _petala(cs, r):
    def f(t, x, y, R, lz):
        c = cs[R.randint(len(cs))]
        for q in range(5):
            b = q * 2 * math.pi / 5 + 1.1
            v = .74 + .26 * min(1, lz + .35)
            t.elip(x + r * .62 * math.cos(b), y + r * .56 * math.sin(b), r * .56, r * .5, tuple(int(k * 255 * v) for k in cor(c)))
        t.elip(x, y, r * .3, r * .27, 'f4b62a')
    return f


@tex('canteiro', 128, 128, 1., 64)
def _(w, h):
    """quatro moitinhas floridas: rosa, amarela, branca e azul, vermelha"""
    t = Tela(w, h, k=4)
    R = np.random.RandomState(27)
    for k, (cs, r) in enumerate(((('f79ac0', 'ec6a9c', 'fbd3e2'), 4.6), (('ffd84a', 'ffb52e', 'fff0a4'), 4.4), (('ffffff', '8fa8f4', 'c9b4f7'), 4.4), (('ec4640', 'ff7a5c', 'c92c3a'), 4.6))):
        x, y = (k % 2) * 64, (k // 2) * 64
        massa(t, [(x + 32, y + 40, 19, 0), (x + 15, y + 47, 12, 5), (x + 49, y + 47, 12, 5), (x + 32, y + 48, 13, 13)], 230, R, VERDE, (5, 8.5), .3, brotos=(17, _petala(cs, r)))
    return limpa(t, '2e6322')


@tex('samambaia', 128, 64, 1., 16, desenho=(128, 80))
def _(w, h):
    """samambaia em leque"""
    t = Tela(w, h, k=3)
    R = np.random.RandomState(28)
    cs = ['12301a', '1f4d22', '34702c', '539440', '7fb85a']
    A = sorted(np.linspace(-1.36, 1.36, 11) + R.normal(0, .05, 11), key=lambda a: -abs(a))
    for i, a in enumerate(A):
        l = 66 - 9 * abs(a) + R.uniform(-5, 4)
        P = []
        for q in range(21):
            u = q / 20
            P.append((64 + math.sin(a) * l * u * (1 + .12 * u), 77 - math.cos(a * .82) * l * u + 30 * u * u * (.35 + .55 * abs(a))))
        luz = .42 + .22 * math.sin(a) + .22 * (1 - abs(a) / 1.3)
        for q in range(2, 20):
            (x, y), (x2, y2) = P[q], P[q + 1]
            d = math.atan2(y2 - y, x2 - x)
            m = (3 + 7 * math.sin(math.pi * min(1, .12 + q / 21))) * (1 - .35 * (q > 15))
            for s in (-1, 1):
                folha(t, x, y, d + s * 1.0, m, .17, tom(cs, luz + (.13 if s * math.cos(d) < 0 else -.1) + R.uniform(-.04, .04)))
        t.lin(P, '8fb765', .8)
    return limpa(t, '34702c')


@tex('folhagem', 128, 128, 1., 16)
def _(w, h):
    """planta de vaso: folhas largas e lustrosas, em arco"""
    t = Tela(w, h, k=3)
    R = np.random.RandomState(29)
    cs = ['0e2f1c', '19502a', '2a7638', '479c49', '7cc465', 'b9e58e']
    F = []
    for k in range(46):
        a = R.uniform(-1.35, 1.35)
        F.append((R.uniform(0, 1), a, R.uniform(62, 100) * (1 - .22 * abs(a))))
    F.sort(key=lambda f: (f[0] > .45, -abs(f[1])))
    for z, a, l in F:
        P = []
        for q in range(15):
            u = q / 14
            P.append((64 + math.sin(a) * l * u * (1 + .15 * u), 124 - math.cos(a * .72) * l * u * 1.16 + (16 + 40 * abs(a)) * u ** 2.6))
        e, d = [], []
        lar = R.uniform(4.6, 6.6)
        for q in range(15):
            (x0, y0), (x1, y1) = P[max(q - 1, 0)], P[min(q + 1, 14)]
            n = math.hypot(x1 - x0, y1 - y0) + 1e-6
            m = lar * (max(0, math.sin(math.pi * min(1, (q / 14) ** .8))) ** .75) * (.35 if q < 3 else 1)
            e.append((P[q][0] - (y1 - y0) / n * m, P[q][1] + (x1 - x0) / n * m))
            d.append((P[q][0] + (y1 - y0) / n * m, P[q][1] - (x1 - x0) / n * m))
        luz = .3 + .24 * z + .2 * math.sin(a) + .1
        t.pol(e + d[::-1], tom(cs, luz - .12))
        t.pol([*P, *d[::-1]] if a > 0 else [*P, *e[::-1]], tom(cs, luz + .1))
        t.lin(P[1:], tom(cs, luz + .34), .9)
    return limpa(t, '2a7638')


def _(w, h):
    """conifera inteira, em camadas"""
    t = Tela(w, h)
    R = np.random.RandomState(22)
    t.pol([(58, 256), (60, 120), (68, 120), (71, 256)], '4e3520')
    cs = ['163a22', '1f4e2b', '2b6534', '3a7e3f', '52984c']
    for k in range(9, -1, -1):
        y = 14 + k * 21
        l = 9 + k * 5
        t.pol([(64, y - 14), (64 + l * .8, y + 22), (64 - l * .8, y + 22)], cs[1])
        for _ in range(46 + k * 8):
            u = R.uniform(-1, 1)
            v = y + 4 + abs(u) * 15 + R.uniform(-8, 6)
            q = 6 + k * .7
            i = int(np.clip(2.2 - u * 1.6 + R.uniform(-1.4, 1.4), 0, 4))
            t.lin([(64 + u * l * .8, v), (64 + u * l * .8 + u * q, v + q)], cs[i], 2.2)
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('1f4e2b'), r[..., :3])
    return r


@tex('palmeira', 128, 128, 1., 16)
def _(w, h):
    """uma folha de palmeira, do talo (embaixo) para a ponta"""
    t = Tela(w, h)
    for k in range(26):
        y = 122 - k * 4.4
        l = 50 * math.sin(math.pi * min(1, (k + 5) / 30)) ** .8
        for s in (-1, 1):
            t.pol([(64, y), (64 + s * l * .5, y - 13), (64 + s * l, y - 11), (64 + s * l * .5, y - 7)], ('3f8a34', '5aa843')[k % 2] if s > 0 else ('2f7029', '458f36')[k % 2])
    t.lin([(64, 127), (64, 6)], '9cc26a', 2)
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('3f8a34'), r[..., :3])
    return r


@tex('capim', 64, 32, 1., 16)
def _(w, h):
    """tufinho baixo; a base tem a cor do gramado, para nascer do chao"""
    t = Tela(w, h)
    R = np.random.RandomState(23)
    cs = ['3f6f22', '4d8229', '629a34', '7fb544']
    for k in range(34):
        x = 32 + R.normal(0, 10)
        l = R.uniform(11, 27) * max(.3, 1 - abs(x - 32) / 34)
        a = R.normal(0, .3) + (x - 32) / 34
        x2, y2 = x + math.sin(a) * l, 32 - math.cos(a) * l
        t.pol([(x - 1.1, 32), (x + 1.1, 32), ((x + x2) / 2 + .9 + a, 32 - l * .56), (x2, y2), ((x + x2) / 2 - .7 + a, 32 - l * .56)], cs[int(np.clip(k / 10 + R.uniform(-1, 1), 0, 3))])
    return limpa(t, '4d8229')


def _(w, h):
    t = Tela(w, h)
    R = np.random.RandomState(23)
    cs = ['2f6a20', '41842a', '58a036', '78bb46', '98d05c']
    for k in range(95):
        x = R.uniform(8, 120)
        l = R.uniform(24, 60) * (1 - abs(x - 64) / 110)
        a = R.normal(0, .25) + (x - 64) / 160
        t.pol([(x - 1.7, 64), (x + 1.7, 64), (x + math.sin(a) * l, 64 - l)], cs[int(np.clip(k / 24 + R.uniform(-1, 1), 0, 4))])
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('41842a'), r[..., :3])
    return r


@tex('beiral', 128, 32, 1., 16)
def _(w, h):
    """grama que cai pela beira do barranco: cheia em cima, em pontas embaixo"""
    t = Tela(w, h)
    R = np.random.RandomState(33)
    cs = ['4a7f26', '5c962d', '70aa38', '86bd48']
    t.ret(0, 0, w, 9, '5c962d')
    for k in range(190):
        x, l = R.uniform(-4, w + 4), 9 + R.uniform(3, 21) * R.uniform(.4, 1)
        b = R.normal(0, 3)
        y = R.uniform(-2, 6)
        for o in (-w, 0, w):
            t.pol([(x - 2.4 + o, y), (x + 2.4 + o, y), (x + b + o, l)], cs[int(np.clip(R.uniform(0, 4) - y * .1, 0, 3))])
    return limpa(t, '5c962d')


@tex('helicoptero', 256, 128, 1., 64)
def _(w, h):
    """fuselagem aberta: da cauda (esquerda) ao nariz, do teto (cima) a barriga"""
    t = Tela(w, h, 'eef1f5')
    t.ret(0, 86, w, h, '1f3f86')
    t.pol([(0, 74), (120, 74), (200, 90), (w, 96), (w, 104), (190, 99), (118, 86), (0, 86)], 'd9a93a')
    t.pol([(0, 77), (120, 77), (200, 93), (w, 99), (w, 104), (190, 99), (118, 86), (0, 86)], '1f3f86')
    for x in (96, 104, 112):
        t.ret(x, 14, x + 5, 28, '3c444e', 1)
    t.ret(60, 8, 90, 26, 'd3d9e0', 3, '9aa5b2', 1)
    # porta e janelas
    t.ret(126, 34, 168, 92, None, 5, '8b97a6', 1.3)
    t.ret(131, 39, 163, 64, '16324c', 5, '6c7a8a', 1.6)
    t.pol([(134, 62), (146, 41), (152, 41), (140, 62)], '3f7ba4')
    t.ret(96, 40, 120, 63, '16324c', 5, '6c7a8a', 1.6)
    t.pol([(99, 61), (108, 42), (113, 42), (104, 61)], '3f7ba4')
    t.ret(134, 72, 141, 75, '5a6674', 1)
    # para-brisa: do teto ate quase o nariz
    t.pol([(178, 0), (240, 0), (248, 74), (214, 80), (180, 66)], '6c7a8a')
    t.pol([(181, 0), (237, 0), (244, 71), (214, 76), (183, 63)], '143049')
    t.pol([(186, 60), (200, 4), (212, 4), (199, 66)], '356f9a')
    t.pol([(206, 68), (219, 4), (223, 4), (211, 70)], '5b9cc4')
    t.lin([(210, 0), (208, 78)], '6c7a8a', 2)
    t.lin([(120, 0), (120, 34)], 'b9c3cf', 1); t.lin([(0, 30), (92, 30)], 'c8d0da', 1)
    t.txt(56, 56, 'KC', 22, '1f3f86')
    t.elip(247, 90, 4, 4, 'fff2b8', '8b97a6', 1)
    return t.fim()[..., :3]


@tex('flores', 64, 32, 1., 32)
def _(w, h):
    """florzinhas do campo, baixas"""
    t = Tela(w, h)
    R = np.random.RandomState(24)
    for k in range(30):
        x, a = 32 + R.normal(0, 11), R.normal(0, .35)
        l = R.uniform(8, 19)
        t.pol([(x - 1, 32), (x + 1, 32), (x + math.sin(a) * l, 32 - l)], ['3f6f22', '4d8229', '629a34'][k % 3])
    for k in range(9):
        x, y = 10 + k * 5.6 + R.uniform(-2, 2), R.uniform(7, 21)
        t.lin([(x, 31), (x, y)], '4d8229', .8)
        _petala((('ffffff', 'ffe27a', 'f7b1cf')[k % 3],), 3.1)(t, x, y, R, .8)
    return limpa(t, '4d8229')


def _(w, h):
    t = Tela(w, h)
    R = np.random.RandomState(24)
    for k in range(60):
        x, l, a = R.uniform(8, 120), R.uniform(16, 40), R.normal(0, .3)
        t.pol([(x - 1.8, 64), (x + 1.8, 64), (x + math.sin(a) * l, 64 - l)], ['2f6a20', '41842a', '58a036'][k % 3])
    for k in range(17):
        x, y = 9 + k * 6.9 + R.uniform(-2, 2), R.uniform(12, 40)
        t.lin([(x, 64), (x, y)], '3c7a28', 1.4)
        c = ['f25c6e', 'ffd24a', 'ffffff', 'b07ae0', 'ff8fc0'][R.randint(5)]
        for q in range(5):
            b = q * 2 * math.pi / 5
            t.elip(x + 3.3 * math.cos(b), y + 3.3 * math.sin(b), 2.7, 2.7, c)
        t.elip(x, y, 1.9, 1.9, 'f0a020')
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('41842a'), r[..., :3])
    return r


@tex('hera', 128, 128, 1., 16, desenho=(128, 192))
def _(w, h):
    """trepadeira que desce da beira: cheia em cima, em ramos soltos embaixo; fecha nos lados"""
    t = Tela(w, h, k=3)
    R = np.random.RandomState(25)
    cs = ['12301a', '234f22', '38742c', '55953b', '7bb552']
    F = []
    for k in range(26):
        q = (k + .5) / 26
        m = 1 - abs(2 * q - 1) ** 2.4                    # o tufo afina nos lados
        x, l = w * (.06 + .88 * q) + R.uniform(-3, 3), h * (.16 + m * R.choice((.2, .32, .45, .6, .8), p=(.2, .25, .25, .2, .1)))
        y, d = h * (.02 + .12 * (1 - m) + .07 * R.random()), R.uniform(-.2, .2)
        while y < l:
            f = y / l
            for _ in range(3 if f < .6 else 2):
                s = 11 * (1 - .55 * f)
                F.append((x + R.normal(0, s * .45), y + R.uniform(-4, 4), R.uniform(6.5, 11) * (1 - .3 * f), 1.57 + R.normal(0, .8), .3 + .3 * R.random() + .18 * (R.random() < .3)))
            x += d * 3 + R.normal(0, .8)
            y += 4.6
    R.shuffle(F)
    F.sort(key=lambda f: f[4])
    for x, y, l, a, v in F:
        for o in (0,):
            folha(t, x + o - math.cos(a) * l / 2, y - math.sin(a) * l / 2, a, l, .42, tom(cs, v))
    return limpa(t, '38742c')


@tex('maquina', 64, 128, (1, 2), 64)
def _(w, h):
    """frente de maquina de bebidas"""
    t = Tela(w, h, 'c9d2dc')
    t.ret(3, 3, w - 3, 16, '2b62b8', 2)
    t.lin([(10, 10), (40, 10)], 'ffffff', 3)
    t.ret(5, 20, w - 5, 82, '16202c', 2, '8a96a4', 1.5)
    K = ('d8392f', '2f7bd8', '36a852', 'e8a92a', 'f0f0f0', '8a45b8')
    for j in range(3):
        for i in range(5):
            x, y = 9 + i * 9.6, 25 + j * 19
            t.ret(x, y, x + 6.6, y + 12, K[(i * 2 + j) % 6], 1.5)
            t.ret(x + 1, y + 1.5, x + 2.4, y + 10, (255, 255, 255, 120))
        t.ret(7, 38 + j * 19, w - 7, 40 + j * 19, 'b8c4d0')
    t.ret(44, 86, 56, 100, '3a4654', 1.5)
    t.ret(46, 88, 54, 91, '5ce08a')
    t.ret(8, 104, w - 8, 120, '1c242e', 2, '8a96a4', 1.5)
    return t.fim()[..., :3]


@tex('brasao', 64, 64, 1., 16)
def _(w, h):
    """escudo dourado dos estandartes, com transparencia"""
    t = Tela(w, h)
    t.pol([(8, 8), (32, 3), (56, 8), (54, 36), (32, 61), (10, 36)], 'f0d27a')
    t.pol([(13, 12), (32, 8), (51, 12), (49, 34), (32, 54), (15, 34)], '6b4a16')
    t.pol([(32, 12), (37, 26), (48, 18), (43, 34), (32, 49), (21, 34), (16, 18), (27, 26)], 'ffe9a8')
    t.elip(32, 30, 4, 4, '8a5a18')
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('f0d27a'), r[..., :3])
    return r


@tex('relogio', 64, 64, 1., 16)
def _(w, h):
    t = Tela(w, h)
    t.elip(32, 32, 30, 30, '3a4048')
    t.elip(32, 32, 26, 26, 'f8f8f2')
    for k in range(12):
        a = k * math.pi / 6
        t.lin([(32 + 21 * math.cos(a), 32 + 21 * math.sin(a)), (32 + 24 * math.cos(a), 32 + 24 * math.sin(a))], '30343a', 2)
    t.lin([(32, 32), (22, 24)], '16181c', 3)
    t.lin([(32, 32), (40, 14)], '16181c', 2)
    t.elip(32, 32, 2.5, 2.5, 'c0392b')
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('3a4048'), r[..., :3])
    return r


@tex('raquete', 32, 64, (1, 2), 16)
def _(w, h):
    t = Tela(w, h)
    for k in range(5):
        t.lin([(6 + k * 5, 4), (6 + k * 5, 36)], 'f4f4ee', 1)
    for k in range(7):
        t.lin([(3, 6 + k * 5), (29, 6 + k * 5)], 'f4f4ee', 1)
    for k in range(40):
        a, b = k * math.pi / 20, (k + 1) * math.pi / 20
        t.lin([(16 + 13 * math.cos(a), 19 + 17 * math.sin(a)), (16 + 13 * math.cos(b), 19 + 17 * math.sin(b))], 'd8453a', 3)
    t.lin([(12, 35), (16, 43)], 'd8453a', 2.5); t.lin([(20, 35), (16, 43)], 'd8453a', 2.5)
    t.lin([(16, 42), (16, 62)], '3a2a22', 4.5)
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('c8c0b8'), r[..., :3])
    return r


@tex('grade_ferro', 128, 128, 1., 16)
def _(w, h):
    """alambrado"""
    t = Tela(w, h)
    for k in range(-8, 17):
        t.lin([(k * 16, 0), (k * 16 + 128, 128)], 'cdd5da', 1.7)
        t.lin([(k * 16, 0), (k * 16 - 128, 128)], '9aa5ac', 1.7)
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('b4bec4'), r[..., :3])
    return r


@tex('teia', 128, 128, 1., 16)
def _(w, h):
    t = Tela(w, h)
    c = (225, 228, 235, 120)
    for k in range(7):
        a = .05 + k * (math.pi / 2 - .1) / 6
        t.lin([(0, 0), (124 * math.cos(a), 124 * math.sin(a))], c, 1)
    for q in range(1, 7):
        for k in range(6):
            a, b = .05 + k * (math.pi / 2 - .1) / 6, .05 + (k + 1) * (math.pi / 2 - .1) / 6
            r = q * 19 * (1 + .07 * math.sin(k * 3 + q))
            m = (a + b) / 2
            t.lin([(r * math.cos(a), r * math.sin(a)), (r * .9 * math.cos(m), r * .9 * math.sin(m)), (r * math.cos(b), r * math.sin(b))], c, .9)
    r = t.fim()
    r[..., :3] = .9
    return r


@tex('olho_wdjat', 256, 128, 1., 16)
def _(w, h):
    """Olho de Wdjat dourado, fundo transparente"""
    t = Tela(w, h)
    c = 'f2c84e'
    t.lin([(20, 30), (70, 10), (140, 9), (236, 36)], c, 9)
    t.lin([(18, 56), (64, 32), (140, 28), (196, 44), (236, 62)], c, 7)
    t.lin([(18, 56), (66, 76), (140, 78), (196, 62), (236, 62)], c, 7)
    t.elip(120, 53, 21, 21, c)
    t.elip(120, 53, 9, 9, '4a2c08')
    t.lin([(108, 77), (104, 122)], c, 9)
    t.lin([(138, 77), (172, 108), (206, 116), (222, 102), (208, 92), (196, 100)], c, 7)
    r = t.fim()
    r[..., :3] = np.where(r[..., 3:] < .02, cor('f2c84e'), r[..., :3])
    return r


@tex('circulo_magico', 256, 256, 1., 16)
def _(w, h):
    t = Tela(w, h)
    c = 'ffffff'
    for r, e in ((122, 4), (110, 1.6), (84, 2.4), (40, 2.4), (33, 1.4)):
        t.elip(128, 128, r, r, None, c, e)
    for o in (0, 1):
        L = [(128 + 84 * math.cos(k * 2 * math.pi / 3 + o * math.pi / 3 - math.pi / 2), 128 + 84 * math.sin(k * 2 * math.pi / 3 + o * math.pi / 3 - math.pi / 2)) for k in range(4)]
        t.lin(L, c, 2.6)
    for k in range(14):
        a = k * 2 * math.pi / 14
        glifo(t, GLIFOS[k % 10], 128 + 97 * math.cos(a), 128 + 97 * math.sin(a), 9, c)
    glifo(t, 'olho', 128, 128, 23, c)
    r = t.fim()
    r[..., :3] = 1
    return r


@tex('selo', 128, 128, 1., 16)
def _(w, h):
    t = Tela(w, h, '2a2622')
    t.elip(64, 64, 61, 61, '5a4a34', 'c89a3c', 4)
    t.elip(64, 64, 46, 46, '3c3226', 'e4bd62', 2.4)
    for k in range(8):
        a = k * math.pi / 4
        t.pol([(64 + 45 * math.cos(a), 64 + 45 * math.sin(a)), (64 + 18 * math.cos(a - .3), 64 + 18 * math.sin(a - .3)), (64 + 18 * math.cos(a + .3), 64 + 18 * math.sin(a + .3))], 'c89a3c')
    glifo(t, 'olho', 64, 64, 18, 'ffe9a4')
    return t.fim()[..., :3]


# ---------------------------------------------------------------- agua, lava, luz (somadas ou nao)
@tex('agua', 256, 256, 3., 16)
def _(w, h):
    n = ruido(h, w, 5, 3, 702, 4)
    m = ruido(h, w, 11, 5, 704, 3)
    a = np.clip(1 - np.abs(n - .5) * 11, 0, 1) * .6 + np.clip(1 - np.abs(m - .5) * 9, 0, 1) * .4
    return rampa(np.clip(.22 + .35 * (ruido(h, w, 3, 3, 705, 3)) + .5 * a, 0, 1), '86aebf', 'a9cad8', 'd5ecf4', 'ffffff')


@tex('caustica', 128, 128, 1.6, 16)
def _(w, h):
    """reflexos claros sobre preto, para somar por cima da agua"""
    n = ruido(h, w, 4, 4, 711, 3)
    m = ruido(h, w, 5, 5, 713, 3)
    c = np.clip(1 - np.abs(n - .5) * 13, 0, 1) ** 1.5 * .8 + np.clip(1 - np.abs(m - .5) * 13, 0, 1) ** 1.5 * .6
    return np.clip(c, 0, 1)[..., None] * np.array([.9, 1, 1])


@tex('lava', 256, 256, 3., 16)
def _(w, h):
    d, k = celulas(h, w, 6, 6, 721, .95)
    n = ruido(h, w, 5, 5, 722, 5, .6)
    q = np.clip(d * 2.4 + (n - .5) * .75, 0, 1)
    return rampa(1 - q, '3a0f08', '8c1d06', 'e2500a', 'ffa51e', 'fff0a0')


@tex('espuma', 128, 64, 2., 16)
def _(w, h):
    """beira de onda: branca em cima, some para baixo"""
    n = ruido(h, w, 6, 10, 731, 4)
    y = np.linspace(0, 1, h)[:, None]
    a = np.clip(suave(.25, .6, n + (1 - y) * .55 - .3) * (1 - y ** 2), 0, 1)
    return np.concatenate([np.ones((h, w, 3)), a[..., None]], 2)


@tex('queda', 128, 256, (1.5, 3.), 16)
def _(w, h):
    """cortina de cachoeira"""
    f = ruido(h, w, 4, 26, 741, 3, .6)
    g = ruido(h, w, 9, 40, 742, 2)
    x = rampa(np.clip(.65 * f + .35 * g, 0, 1), '6fa8c8', '9cc9de', 'd2ecf5', 'ffffff')
    i, j = np.mgrid[0:h, 0:w]                      # fios soltos nas beiradas, em vez de uma borda reta
    b = np.minimum(j, w - 1 - j) / w
    return np.concatenate([x, (b > .015 + .13 * ruido(h, w, 3, 22, 743, 3, .6) ** 1.5).astype(float)[..., None]], 2)


@tex('halo', 64, 64, 1., 256)
def _(w, h):
    i, j = np.mgrid[0:h, 0:w] / 31.5 - 1
    r = np.hypot(i, j)
    v = np.clip(1 - r, 0, 1)
    return np.clip(v ** 2.2 * .85 + np.clip(1 - r * 3, 0, 1) * .3, 0, 1)[..., None] * np.ones(3)


@tex('facho', 64, 128, 1., 64)
def _(w, h):
    """luz de janela no chao, somada: some nas bordas"""
    i, j = np.mgrid[0:h, 0:w]
    y, x = i / (h - 1), j / (w - 1)
    v = suave(0, .12, x) * suave(0, .12, 1 - x) * suave(0, .3, y) * (.35 + .65 * suave(0, .7, y))
    v = v * np.where((np.abs(x - .5) < .045), .45, 1) * np.where(np.abs(y - .55) < .03, .45, 1)
    return np.clip(v, 0, 1)[..., None] * np.ones(3)


@tex('estrelas', 256, 256, 3., 16)
def _(w, h):
    n = ruido(h, w, 3, 3, 751, 5, .6)
    x = rampa(n ** 1.6, '070818', '17164a', '43308a', '8a5ac8')
    t = Tela(w, h)
    R = np.random.RandomState(9)
    for _ in range(120):
        a, b, r = R.uniform(2, 254), R.uniform(2, 254), R.choice((.6, .8, 1.3))
        t.elip(a, b, r, r, 'ffffff')
    return sobre(x, t.fim())


@tex('cristal', 128, 128, 1., 16)
def _(w, h):
    d, k = celulas(h, w, 6, 6, 761, .95)
    t = np.random.RandomState(4).rand(36)[k]
    x = rampa(np.clip(.2 + .7 * t, 0, 1), '3f7fc4', '6fb0e8', 'a9dcff', 'e8fbff')
    return np.where((d < .06)[..., None], cor('f4ffff'), x)


@tex('chama', 64, 128, 1., 128)
def _(w, h):
    """labaredas com transparencia: miolo claro, pontas vermelhas"""
    i, j = np.mgrid[0:h, 0:w]
    y, x = 1 - (i + .5) / h, (j + .5) / w - .5
    n = ruido(h, w, 5, 3, 771, 4) - .5
    f = np.zeros((h, w))
    for cx, al, la, fase in ((0, .97, .25, 0.), (-.17, .62, .15, 2.1), (.18, .7, .15, 4.), (-.05, .8, .16, 1.), (.09, .5, .14, 5.2)):
        q = y / al
        eixo = cx * (1 - .45 * q) + .07 * np.sin(q * 5.2 + fase) * q + n * .16 * q
        l = la * np.sqrt(np.clip(q * 9 + .25, 0, 1)) * np.clip(1 - q, 0, 1) ** .72 + 1e-4
        f = np.maximum(f, np.clip(1 - (np.abs(x - eixo) / l) ** 1.7, 0, 1) * np.clip(1.25 - q * .75, 0, 1))
    c = rampa(np.clip(f * 1.12 - y * .12, 0, 1), 'c3200a', 'e8480f', 'f98a1c', 'ffc744', 'fff0a8', 'fffbe6')
    return np.concatenate([c, (suave(.02, .3, f) * suave(0, .05, y) * .96)[..., None]], 2)


@tex('brasa', 64, 64, 1., 32)
def _(w, h):
    """cinza com brasas acesas"""
    d, k = celulas(h, w, 7, 7, 775, .9)
    n = ruido(h, w, 6, 6, 776, 4)
    q = np.random.RandomState(8).rand(49)[k]
    i, j = np.mgrid[0:h, 0:w] / 31.5 - 1
    v = np.clip((1 - suave(.0, .22, d)) * (1.15 - np.hypot(i, j)) * 1.5 + (q > .8) * .4 * n, 0, 1)
    b = rampa(np.clip(.2 + .5 * q * n + .2 * n, 0, 1), '1d1917', '453d39', '8b8078')
    return np.clip(mist(b, rampa(v, 'b0240a', 'ff7a1c', 'ffd86a'), suave(.15, .5, v)), 0, 1)


def _(w, h):
    """chama sobre preto, para somar"""
    i, j = np.mgrid[0:h, 0:w]
    y, x = 1 - i / (h - 1), j / (w - 1) - .5
    n = ruido(h, w, 5, 4, 771, 3) - .5
    l = .30 * np.sin(np.pi * np.clip(y * .8 + .2, 0, 1)) ** .8 * (1 - y ** 2) + .001
    d = np.abs(x + n * .22 * y) / l
    v = np.clip(1.25 - d, 0, 1) * suave(0, .08, y) * (1 - y * .35)
    return rampa(v, '000000', '7a1c02', 'f06a10', 'ffc23a', 'fff6c8')


@tex('fumaca', 64, 64, 1., 64)
def _(w, h):
    """vapor e nevoa sobre preto, para somar"""
    i, j = np.mgrid[0:h, 0:w] / 31.5 - 1
    n = ruido(h, w, 4, 4, 781, 4)
    return np.clip((1 - np.hypot(i, j)) * (.35 + n * .9), 0, 1)[..., None] * np.ones(3)


@tex('toldo', 128, 64, 1., 16)
def _(w, h):
    j = np.arange(w) % 64
    x = np.where((j < 32)[None, :, None], cor('d23a34'), cor('f6f1e4')) * np.ones((h, w, 1))
    return x * (1 - .25 * (np.linspace(0, 1, h)[:, None, None]) ** 3)


def _toldo(c):
    def f(w, h):
        x = TEX['toldo'][0](w, h)
        m = x[..., :1] - x[..., 2:] > .3
        return np.where(m, cor(c) * (x[..., :1] / x[..., :1].max()), x)
    return f


tex('toldo_azul', 128, 64, 1., 16)(_toldo('2f68c8'))
tex('toldo_ouro', 128, 64, 1., 16)(_toldo('f0b428'))
tex('toldo_verde', 128, 64, 1., 16)(_toldo('2f9a58'))


@tex('bandeirola', 128, 32, 1., 16)
def _(w, h):
    t = Tela(w, h)
    t.lin([(0, 2), (w, 2)], 'efe6d0', 2)
    for k, c in enumerate(('d23a34', 'f2c230', '3b74d0', '3fa060')):
        t.pol([(k * 32 + 2, 2), (k * 32 + 30, 2), (k * 32 + 16, 30)], c)
    return t.fim()


# ---------------------------------------------------------------- gravacao
_feitas = {}
NATURAL = ('rocha', 'rocha_p', 'rocha_chao', 'rocha_vulcao', 'terra', 'grama', 'areia', 'trilha', 'mancha_terra', 'par_reboco', 'par_ruina', 'concreto', 'marmore_branco', 'piso_marmore', 'pedra_lisa', 'agua', 'agua_p')


def imagem(nome):
    """a textura pronta, RGBA de 0 a 255 com alfa de 0 a 127"""
    if nome not in _feitas:
        fn, w, h, _, n = TEX[nome]
        x = fn(w, h)
        a = np.clip(x[..., 3], 0, 1) if x.shape[2] == 4 else np.ones((h, w))
        r = np.concatenate([np.round(np.clip(x[..., :3], 0, 1) * 255), np.round(a * 127)[..., None]], 2).astype('u1')
        assert r.shape == (h, w, 4), (nome, r.shape)
        _feitas[nome] = r
    return _feitas[nome]


def gim(nome):
    """grava como as texturas do jogo: indexada, 256 ou 16 cores"""
    return gravar_gim(imagem(nome), TEX[nome][4], nome in NATURAL)


def foto_gim(im):
    """a foto que aparece no canto do mapa: 128x128, com um ponto de folga em volta para o filtro nao puxar a borda oposta"""
    x = np.asarray(im.convert('RGB').resize((126, 126), Image.Resampling.LANCZOS))
    x = np.pad(x, ((1, 1), (1, 1), (0, 0)), 'edge')
    return gravar_gim(np.dstack([x, np.full((128, 128), 127, 'u1')]), 256, True)


def gravar_gim(r, n, natural=False):
    h, w = r.shape[:2]
    q4 = n <= 16
    k = 16 if q4 else 256
    if r[..., 3].min() == 127:
        im = Image.fromarray(r[..., :3])
        p = im.quantize(min(n, 256), Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        if natural:      # poucas cores em pedra e terra fazem curvas de nivel; o pontilhado tira
            p = im.quantize(palette=p, dither=Image.Dither.FLOYDSTEINBERG)
        pal = np.array(p.getpalette()[:n * 3], 'u1').reshape(-1, 3)
        pal = np.c_[pal, np.full(len(pal), 127, 'u1')]
        idx = np.asarray(p)
    else:
        x = r.copy()
        x[x[..., 3] < 6, 3] = 0
        p = Image.fromarray(x.astype('u1'), 'RGBA').quantize(min(n, 256), Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        idx = np.asarray(p)
        m = int(idx.max()) + 1
        pal = np.array([x[idx == i].mean(0) if (idx == i).any() else (0, 0, 0, 0) for i in range(m)]).round().astype('u1')
        pal[pal[:, 3] < 14, 3] = 0
    P = np.zeros((k, 4), 'u1')
    P[:len(pal)] = pal
    if not q4:       # o jogo guarda as paletas de 256 na ordem do PS2: em cada 32 cores, a 2a e a 3a oitava trocadas
        i = np.arange(256)
        P = P[i & ~0x18 | (i & 8) << 1 | (i & 16) >> 1]
    d = (idx[:, ::2] | idx[:, 1::2] << 4).astype('u1').tobytes() if q4 else idx.astype('u1').tobytes()

    def bloco(tipo, fmt, bw, bh, bits, lin, alt, dados):
        c = struct.pack('<2H6H', 0x30, 0, fmt, 0, bw, bh, bits, 16) + struct.pack('<2H5I', alt, 2, 0, 0x30, 0x40, 0x40 + len(dados), 0)
        c += struct.pack('<4H4I', 1 if tipo == 4 else 2, 1, 3, 1, 0x40, 0, 0, 0)
        return struct.pack('<2H3I', tipo, 0, 0x50 + len(dados), 0x50 + len(dados), 0x10) + c + dados
    pal_b = bloco(5, 3, k, 1, 32, 16, 1, P.tobytes())
    img_b = bloco(4, 4 if q4 else 5, w, h, 4 if q4 else 8, 16, 8, d)
    c = pal_b + img_b
    r3 = struct.pack('<2H3I', 3, 0, 0x10 + len(c), 0x10, 0x10) + c
    r2 = struct.pack('<2H3I', 2, 0, 0x10 + len(r3), 0x10, 0x10) + r3
    return b'MIG.00.1PSP\0' + bytes(4) + r2


@tex('solo', 32, 32, 1., 16)
def _(w, h):
    return rampa(ruido(h, w, 4, 4, 77, 3), '2a1a10', '4a3220', '6a4a30')


@tex('raio', 64, 128, 1., 64)
def _(w, h):
    """feixe de holofote, somado: abre para baixo e some nas bordas"""
    i, j = np.mgrid[0:h, 0:w]
    y, x = i / (h - 1), np.abs(j / (w - 1) - .5) * 2
    l = .22 + .72 * y
    v = suave(0, .55, (l - x) / l) * (.55 - .4 * y) * suave(0, .06, y) * suave(0, .1, 1 - y)
    return np.clip(v, 0, 1)[..., None] * np.ones(3)


@tex('jorro', 64, 64, 1., 64)
def _(w, h):
    """agua que espirra do chafariz, somada: fios que caem e somem nas bordas"""
    i, j = np.mgrid[0:h, 0:w]
    y, x = i / (h - 1), (j / (w - 1) - .5) * 2
    n = ruido(h, w, 2, 16, 811, 3)
    v = np.clip(n * 1.5 - .35, 0, 1) * suave(0, .5, 1 - np.abs(x)) * suave(0, .15, y) * suave(0, .25, 1 - y)
    return np.clip(v[..., None] * np.array((.75, .92, 1.)), 0, 1)
