"""Uniformes do jogador. A cabeca e o bone sao do proprio jogador; o corpo vem dos alunos do Ra e do Obelisco
que ja estao no jogo, que andam com os mesmos quadros. Nada disso e distribuido: tudo sai da ISO na instalacao."""
import struct

import numpy as np

U = struct.unpack_from
_o = np.arange(256).reshape(-1, 32)
ORDEM = np.concatenate([_o[:, :8], _o[:, 16:24], _o[:, 8:16], _o[:, 24:]], 1).reshape(-1)
LARG, ALT = 51, 84
# do escuro ao claro
AMARELO = [(58, 34, 4), (122, 84, 20), (186, 142, 44), (240, 206, 92), (255, 236, 160)]
AZUL = [(6, 8, 44), (16, 28, 92), (34, 58, 156), (62, 96, 212), (150, 180, 250)]


def blocos(g):
    p, r = 16, {}
    while p < len(g):
        i, _, t, _, do = U('<HHIII', g, p)
        if i in (4, 5):
            q = p + 16
            _, _, fmt, ordem, w, h, _, pa, _ = U('<9H', g, q)
            do, = U('<I', g, q + 28)
            r[i] = dict(fmt=fmt, ordem=ordem, w=w, h=h, pa=pa, ini=q + do, fim=p + t)
        p += 16 if i in (2, 3) else t
    return r


def ler(g):
    """(imagem RGBA com alfa de 0 a 128, blocos)"""
    b = blocos(g)
    im, pl = b[4], b[5]
    assert im['fmt'] == 5 and im['ordem'] == 0
    P = np.frombuffer(g, 'u1', (pl['fim'] - pl['ini']) // 4 * 4, pl['ini']).reshape(-1, 4)
    P = np.r_[P, np.zeros((256, 4), 'u1')][:256][ORDEM]
    s = -(-im['w'] // im['pa']) * im['pa']
    a = np.frombuffer(g, 'u1', s * im['h'], im['ini']).reshape(im['h'], s)[:, :im['w']]
    return P[a].copy(), b


def gravar(g, x, peso=None):
    """mesma textura com outra imagem (ate 256 cores)"""
    b = blocos(g)
    im, pl = b[4], b[5]
    x = np.where(x[..., 3:] == 0, 0, x).astype('u1')
    c, k = np.unique(x.reshape(-1, 4), axis=0, return_inverse=True)
    n = (pl['fim'] - pl['ini']) // 4
    assert n >= 256
    if len(c) > 256:
        c, k = reduzir(x.reshape(-1, 4), c, k, peso)
    P = np.zeros((256, 4), 'u1')
    P[:len(c)] = c
    Q = np.zeros((256, 4), 'u1')
    Q[ORDEM] = P
    r = bytearray(g)
    r[pl['ini']:pl['ini'] + 1024] = Q.tobytes()
    s = -(-im['w'] // im['pa']) * im['pa']
    a = np.zeros((im['h'], s), 'u1')
    a[:, :im['w']] = k.reshape(x.shape[:2])
    r[im['ini']:im['ini'] + a.size] = a.tobytes()
    return bytes(r)


def reduzir(x, c, k, peso):
    """fica com as cores mais usadas e aproxima as outras"""
    n = np.bincount(k.reshape(-1), None if peso is None else peso.reshape(-1), len(c))
    m = np.argsort(-n)[:256]
    d = ((c[:, None].astype(int) - c[m][None]) ** 2).sum(2)
    return c[m], d.argmin(1)[k.reshape(-1)]


def rampa(x, cores, lo=30, hi=240):
    """troca o vermelho por outra cor com o mesmo claro e escuro"""
    v = np.clip((x[..., :3].max(-1).astype(float) * .7 + x[..., 1:3].mean(-1) * .6 - lo) / (hi - lo), 0, 1) * (len(cores) - 1)
    C = np.array(cores, float)
    i = np.minimum(v.astype(int), len(cores) - 2)
    f = (v - i)[..., None]
    r = x.copy()
    r[..., :3] = np.round(C[i] * (1 - f) + C[i + 1] * f)
    return r


def vermelho(x):
    q = x[..., :3].astype(int)
    return (q[..., 0] - np.maximum(q[..., 1], q[..., 2]) > 45) & (q[..., 1] - q[..., 2] < 26) & (x[..., 3] > 0) & (q[..., 1] < 165)


def folha(jog, aluno, cores):
    """folha de quadros: cabeca do jogador com o bone na cor nova sobre o corpo do aluno"""
    r = np.zeros_like(jog)
    for i in range(28):
        y, x = i // 10 * ALT, i % 10 * LARG
        a, b = jog[y:y + ALT, x:x + LARG], aluno[y:y + ALT, x:x + LARG]
        v = vermelho(a)
        # a gola: primeira linha de paleto abaixo do bone
        alfa = a[..., 3] > 0
        larg = alfa.sum(1)
        n = min(range(42, 56), key=lambda q: (larg[q], q))
        while not v[n].any():
            n += 1
        n -= 1
        corpo = np.nonzero(alfa[n:].any(0))[0]
        q = b.copy()
        q[:n] = 0
        # o cabelo do aluno que passa da gola fica de fora
        q[:, :max(corpo[0] - 3, 0)] = 0
        q[:, corpo[-1] + 5:] = 0
        for l in range(n, n + 4):
            p = np.nonzero(alfa[l])[0]
            q[l, :max(p[0] - 2, 0)] = 0
            q[l, p[-1] + 3:] = 0
        h = a.copy()
        h[v] = rampa(a, cores)[v]
        cab = alfa.copy()
        cab[n:] = False
        q[cab] = h[cab]
        r[y:y + ALT, x:x + LARG] = q
    return r


# retratos: do escuro ao claro, para bone/paleto e para a gola do Obelisco (branca por fora, azul por dentro)
R_AMARELO = [(44, 28, 4), (112, 78, 14), (184, 138, 34), (232, 190, 66), (250, 222, 120), (255, 240, 176)]
R_AZUL = [(8, 10, 36), (22, 32, 92), (38, 60, 156), (62, 98, 212), (106, 146, 240), (166, 196, 255)]
GOLA = [(10, 12, 40), (30, 42, 118), (70, 88, 178), (196, 204, 238), (232, 236, 252), (248, 250, 255)]


def retrato(x, dorm):
    """x: retrato do jogador (quadrado). dorm 1 Ra, 2 Obelisco"""
    n = np.nonzero((x[..., 3] > 0).any(1))[0][-1] + 1
    e = n / 64
    q = x[..., :3].astype(int)
    d = q[..., 0] - np.maximum(q[..., 1], q[..., 2])
    v = (d > 12) & (q[..., 1] - q[..., 2] < np.maximum(8, d * .3)) & (x[..., 3] > 0)
    yy, xx = np.mgrid[:x.shape[0], :x.shape[1]] / e
    # o rosto nao muda
    v &= ~((yy > 32) & (yy < 46) & (xx > 13) & (xx < 51) & (abs(xx - 32) < 20 - (yy - 32) * .3))
    r = x.copy()
    c = [None, R_AMARELO, R_AZUL][dorm]
    r[v] = rampa(x, c, 24, 236)[v]
    if dorm == 2:
        g = v & (yy > 43)
        r[g] = rampa(x, GOLA, 34, 190)[g]
        o = (yy > 58) & (abs(xx - 32) > 11) & (q.min(-1) > 95)
        r[o] = rampa(x, R_AZUL[:4], 60, 300)[o]
    return r


def folha_retratos(g, dorm):
    x = ler(g)[0]
    x[:64, :64] = retrato(x[:64, :64], dorm)
    p = np.ones(x.shape[:2])
    p[:64, :64] = 25
    return gravar(g, x, p)


def mini(g, dorm):
    x = ler(g)[0]
    m = np.nonzero(x[..., 3])
    a, b = m[0].max() + 1, m[1].max() + 1
    x[:a, :b] = retrato(x[:a, :b], dorm)
    return gravar(g, x)
