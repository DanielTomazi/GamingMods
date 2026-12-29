"""Uniformes do jogador. A cabeca e o bone sao do proprio jogador; o corpo vem dos alunos do Ra e do Obelisco
que ja estao no jogo, que andam com os mesmos quadros. Nada disso e distribuido: tudo sai da ISO na instalacao."""
import struct

import numpy as np

U = struct.unpack_from
_o = np.arange(256).reshape(-1, 32)
ORDEM = np.concatenate([_o[:, :8], _o[:, 16:24], _o[:, 8:16], _o[:, 24:]], 1).reshape(-1)
LARG, ALT = 51, 84

# ---------------------------------------------------------------- cores
# Cada uniforme tem cinco partes: copa do bone, aba, paleto, tenis e detalhes (gola, camisa e barras).
# Cada parte tem quatro tons: contorno, sombra, cor e brilho. Antes deles vem sempre o preto.
COPA, ABA, PALETO, TENIS, DETALHE = range(5)
VERMELHO = ((112, 0, 32), (136, 48, 48), (208, 80, 72), (240, 120, 112))
AMARELO = ((116, 66, 8), (190, 132, 34), (242, 204, 78), (255, 238, 158))
AZUL = ((12, 18, 78), (30, 50, 138), (58, 94, 206), (124, 160, 246))
PRETO = ((10, 10, 14), (30, 30, 38), (58, 58, 70), (112, 112, 128))
DOURADO = ((112, 70, 10), (176, 122, 30), (232, 186, 74), (255, 232, 150))
BRANCO = ((70, 70, 82), (150, 150, 162), (200, 200, 200), (255, 255, 255))
BOTA = ((14, 18, 44), (36, 44, 84), (74, 90, 134), (128, 152, 196))


def claro(c, sombra):
    """pano branco com costura e sombra puxando para a cor"""
    return (c[1], sombra, (240, 242, 248), (255, 255, 255))


def escuro(c):
    """pano preto com costura na cor"""
    return (c[1], (26, 26, 34), (54, 54, 66), (106, 106, 124))


B_VERM, B_AMAR, B_AZUL = claro(VERMELHO, (222, 184, 188)), claro(AMARELO, (222, 208, 170)), claro(AZUL, (180, 190, 226))
# nomes das cores: indices das palavras do ganchos (0 original, 1 branco, 2 preto, 3 vermelho, 4 amarelo, 5 azul, 6 dourado)
CORES = (
    # Slifer: copa, aba, paleto, tenis, detalhe
    ((0, 0), (VERMELHO, VERMELHO, VERMELHO, VERMELHO, BRANCO)),
    ((1, 3), (B_VERM, VERMELHO, B_VERM, VERMELHO, VERMELHO)),
    ((2, 3), (escuro(VERMELHO), VERMELHO, escuro(VERMELHO), VERMELHO, VERMELHO)),
    ((3, 1), (VERMELHO, B_VERM, VERMELHO, BRANCO, BRANCO)),
    ((3, 2), (VERMELHO, PRETO, VERMELHO, PRETO, PRETO)),
    # Ra
    ((0, 0), (AMARELO, AMARELO, AMARELO, AMARELO, BRANCO)),
    ((1, 4), (B_AMAR, AMARELO, B_AMAR, AMARELO, AMARELO)),
    ((2, 4), (escuro(AMARELO), AMARELO, escuro(AMARELO), AMARELO, AMARELO)),
    ((4, 1), (AMARELO, B_AMAR, AMARELO, BRANCO, BRANCO)),
    ((4, 2), (AMARELO, PRETO, AMARELO, PRETO, PRETO)),
    # Obelisco
    ((0, 0), (AZUL, AZUL, AZUL, BOTA, BRANCO)),
    ((1, 5), (B_AZUL, AZUL, B_AZUL, BOTA, AZUL)),
    ((2, 5), (escuro(AZUL), AZUL, escuro(AZUL), BOTA, AZUL)),
    ((5, 2), (AZUL, PRETO, AZUL, PRETO, PRETO)),
    ((5, 6), (AZUL, DOURADO, AZUL, BOTA, DOURADO)),
)
VARIACOES = 5
CHAVES = 25                                    # cinco partes com preto e mais quatro tons


def chaves(n):
    """as 25 cores do uniforme n (dormitorio * 5 + variacao)"""
    return np.array([c for p in CORES[n][1] for c in ((0, 0, 0),) + tuple(p)], int)


def tabela():
    """o que vai para o programa do jogo: 75 bytes por uniforme"""
    return b''.join(chaves(n).astype('u1').tobytes() for n in range(len(CORES)))


# A paleta reserva 64 lugares no fim, na ordem da memoria: 48 cores que mudam, 48 receitas e a marca.
# A receita diz de qual par de cores sai o tom: chave * 8 + mistura.
TINTAS, RECEITAS, SELO, ATUAL, FIXAS = 192, 240, 252, 253, 192
MARCA = 0x4D524F44


def receita(parte, tom):
    """tom: 0 preto, 1 contorno, 2 sombra, 3 cor, 4 brilho"""
    q = np.clip(np.round(np.asarray(tom) * 8), 0, 32).astype(int)
    return np.asarray(parte) * 40 + q


def tingir(pal, n):
    """o mesmo que o programa faz no jogo: poe na paleta (na ordem da memoria) as cores do uniforme n"""
    P = pal.copy()
    if struct.unpack('<I', P[SELO].tobytes())[0] != MARCA:
        return P
    K, r = chaves(n), P[RECEITAS:RECEITAS + 12].reshape(-1).astype(int)
    k, f = r >> 3, (r & 7)[:, None]
    P[TINTAS:TINTAS + 48, :3] = K[k] + ((K[np.minimum(k + 1, CHAVES - 1)] - K[k]) * f >> 3)
    P[ATUAL] = np.frombuffer(struct.pack('<I', n + 1), 'u1')
    return P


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


def gravar_tinta(g, x, rec, peso=None):
    """grava a imagem deixando as cores do uniforme em lugares que o jogo troca. rec: receita de cada ponto ou -1"""
    b = blocos(g)
    im, pl = b[4], b[5]
    x = np.where(x[..., 3:] == 0, 0, x).astype('u1')
    m = (rec >= 0) & (x[..., 3] > 0)
    p = np.ones(m.shape) if peso is None else peso
    c, k = np.unique(x[~m], axis=0, return_inverse=True)
    if len(c) > FIXAS:
        c, k = reduzir(x[~m], c, k, p[~m])
    r, q = np.unique(rec[m], return_inverse=True)
    if len(r) > 48:                            # junta os tons mais parecidos da mesma parte
        n = np.bincount(q.reshape(-1), minlength=len(r))
        f = np.sort(r[np.argsort(-n)[:48]])
        q = np.abs(np.where((r[:, None] // 40) == (f[None] // 40), r[:, None] - f[None], 9999)).argmin(1)[q.reshape(-1)]
        r = f
    P = np.zeros((256, 4), 'u1')               # na ordem da memoria
    P[ORDEM[:len(c)]] = c
    alfa = int(x[..., 3].max())
    P[TINTAS:TINTAS + 48, 3] = alfa
    v = np.zeros(48, 'u1')
    v[:len(r)] = r
    P[RECEITAS:RECEITAS + 12] = v.reshape(12, 4)
    P[SELO] = np.frombuffer(struct.pack('<I', MARCA), 'u1')
    a = np.zeros(m.shape, 'u1')
    a[~m] = k.reshape(-1)
    a[m] = ORDEM[TINTAS + q.reshape(-1)]
    s = -(-im['w'] // im['pa']) * im['pa']
    d = bytearray(g)
    d[pl['ini']:pl['ini'] + 1024] = P.tobytes()
    t = np.zeros((im['h'], s), 'u1')
    t[:, :im['w']] = a
    d[im['ini']:im['ini'] + t.size] = t.tobytes()
    return bytes(d)


def vestir(g, n):
    """a textura como fica no jogo com o uniforme n"""
    pl = blocos(g)[5]
    P = np.frombuffer(g, 'u1', 1024, pl['ini']).reshape(-1, 4)
    return g[:pl['ini']] + tingir(P, n).tobytes() + g[pl['ini'] + 1024:]


# ---------------------------------------------------------------- personagem
CONTORNO, SOMBRA, COR, BRILHO = VERMELHO       # os quatro vermelhos do desenho original


def eh(a, *cores):
    return np.any([(a[..., :3] == c).all(-1) for c in cores], 0) & (a[..., 3] > 0)


def manchas(m):
    """numera as areas ligadas pelos lados"""
    r = np.zeros(m.shape, int)
    n = 0
    for y, x in zip(*np.nonzero(m)):
        if r[y, x]:
            continue
        n += 1
        r[y, x] = n
        f = [(y, x)]
        while f:
            b, a = f.pop()
            for v, u in ((b + 1, a), (b - 1, a), (b, a + 1), (b, a - 1)):
                if 0 <= v < m.shape[0] and 0 <= u < m.shape[1] and m[v, u] and not r[v, u]:
                    r[v, u] = n
                    f.append((v, u))
    return r, n


def partes(a):
    """parte e tom de cada ponto de um quadro do jogador (-1 onde nao muda)"""
    parte, tom = np.full(a.shape[:2], -1), np.zeros(a.shape[:2])
    for i, c in enumerate(VERMELHO):
        tom[eh(a, c)] = i + 1
    ver = tom > 0
    linhas = np.arange(a.shape[0])[:, None]
    gola = next(y for y in range(40, 60) if eh(a, (255, 255, 255), (200, 200, 200))[y].any())
    pe = next(y for y in range(gola + 8, 84) if not ver[y].any())
    bone, roupa, pes = ver & (linhas < gola - 2), ver & (linhas >= gola - 2) & (linhas < pe), ver & (linhas > pe)
    parte[roupa], parte[pes] = PALETO, TENIS
    # a aba e a area clara mais baixa; o resto do bone vai para a area mais perto
    L, n = manchas(eh(a, COR, BRILHO) & bone)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    A = [(yy[L == i].mean(), (L == i).sum(), i) for i in range(1, n + 1)]
    aba = [i for y, t, i in A if t >= 40 and y > gola - 14]
    copa = [i for y, t, i in A if t >= 20 and i not in aba]

    def longe(q):
        p = np.nonzero(np.isin(L, q))
        return ((yy[..., None] - p[0]) ** 2 + (xx[..., None] - p[1]) ** 2).min(-1)
    parte[bone] = COPA
    if aba:
        d, c = longe(aba), longe(copa)
        topo = np.nonzero(np.isin(L, aba))[0].min()
        parte[bone & (d < c) & ((d <= 8) | (yy > topo + 6))] = ABA
        M, n = manchas(eh(a, SOMBRA) & bone)   # cada sombra fica inteira de um lado
        for i in range(1, n + 1):
            m = M == i
            if m.sum() >= 6:
                q = (d < c)[m].mean()
                if q > .5 and yy[m].mean() > topo:
                    parte[m] = ABA
                elif q < .15:
                    parte[m] = COPA
    else:                                      # de costas so aparece a ponta, ao lado
        c = np.nonzero(np.isin(L, copa))
        parte[bone & (yy > c[0].max() - 7) & ((xx < c[1].min() - 3) | (xx > c[1].max() + 7))] = ABA
    # letra do escudo do bone
    e = np.nonzero(eh(a, (255, 255, 255), (72, 72, 96), (112, 112, 152)) & (linhas < gola - 14))
    if len(e[0]):
        parte[bone & (yy > e[0].min()) & (yy < e[0].max()) & (xx > e[1].min()) & (xx < e[1].max())] = -1
    # gola e camisa
    b = eh(a, (255, 255, 255), (200, 200, 200)) & (linhas >= gola) & (linhas < pe)
    parte[b] = DETALHE
    tom[b] = np.where(eh(a, (255, 255, 255)), 4, 3)[b]
    return parte, tom, gola, pe


# sobretudo do Obelisco: cor do desenho do jogo -> (parte, tom)
SOBRETUDO = {(16, 16, 64): (PALETO, 1), (8, 24, 112): (PALETO, 2), (56, 72, 136): (PALETO, 3), (80, 88, 168): (PALETO, 3.5), (136, 144, 232): (PALETO, 4),
             (255, 255, 255): (DETALHE, 4), (200, 200, 200): (DETALHE, 3), (240, 216, 128): (DETALHE, 4)}


def quadros(jog, aluno=None):
    """(imagem, receita, pontos que vem do aluno). Sem aluno: o jogador inteiro. Com aluno: a cauda do sobretudo e as pernas dele"""
    r, rec, dele = np.zeros_like(jog), np.full(jog.shape[:2], -1), np.zeros(jog.shape[:2], bool)
    for i in range(28):
        s = np.s_[i // 10 * ALT:i // 10 * ALT + ALT, i % 10 * LARG:i % 10 * LARG + LARG]
        a = jog[s].copy()
        parte, tom, gola, pe = partes(a)
        if aluno is not None:
            b, corte = aluno[s], pe - 3        # a barra do paleto do jogador da lugar a cauda
            a[corte:] = b[corte:]
            # a cauda abre aos poucos a partir da cintura, sem pontas soltas ao lado das maos
            x = np.nonzero(a[corte - 1, :, 3])[0]
            for k in range(6):
                l = a[corte + k]
                l[:max(x[0] - k, 0)] = 0
                l[x[-1] + 1 + k:] = 0
            dele[s][corte:] = True
            parte[corte:] = -1
            for c, (p, t) in SOBRETUDO.items():
                m = eh(a, c)
                m[:corte] = False
                parte[m], tom[m] = p, t
            pano = np.pad(parte >= 0, 1)       # o que encosta no casaco e barra; o resto e bota
            junto = np.any([pano[1 + y:1 + y + ALT, 1 + x:1 + x + LARG] for y in (-1, 0, 1) for x in (-1, 0, 1)], 0)
            for c, t in (((79, 96, 120), 3), ((119, 152, 176), 4)):
                m = eh(a, c)
                m[:corte] = False
                barra = m & junto & (np.arange(ALT)[:, None] < ALT - 14)
                parte[m], tom[m] = TENIS, t
                parte[barra], tom[barra] = DETALHE, t - 1
        r[s] = a
        rec[s] = np.where(parte >= 0, receita(np.maximum(parte, 0), tom), -1)
    return r, rec, dele


# ---------------------------------------------------------------- retratos
R_VERM = np.array([(0, 0, 0), (92, 26, 36), (140, 48, 50), (211, 85, 76), (246, 131, 122)], float)
R_CINZA = np.array([(0, 0, 0), (60, 60, 64), (130, 130, 134), (205, 205, 206), (250, 250, 250)], float)


def na_rampa(x, R):
    """tom de cada cor na escala R (0 a 4) e a cor da escala nesse tom"""
    melhor, tom, cor = np.full(x.shape[:2], 1e9), np.zeros(x.shape[:2]), np.zeros(x.shape)
    for i in range(4):
        v = R[i + 1] - R[i]
        f = np.clip(((x - R[i]) @ v) / (v @ v), 0, 1)
        q = R[i] + f[..., None] * v
        d = ((x - q) ** 2).sum(-1)
        m = d < melhor
        melhor[m], tom[m], cor[m] = d[m], i + f[m], q[m]
    return tom, cor


def degrau(v, a, b):
    f = np.clip((v - a) / (b - a), 0, 1)
    return f * f * (3 - 2 * f)


def retrato(x, yy, xx, casaco):
    """x: retrato do jogador em qualquer tamanho; yy, xx: lugar de cada ponto numa folha de 64 por 64.
    Devolve quanto cada ponto e do uniforme (0 a 1), a parte, o tom e a cor antiga"""
    c = x[..., :3].astype(float)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    v = np.maximum(c.max(-1), 1)
    forca = (r - (g + b) / 2) / v
    # aba: entre as duas curvas; copa: acima
    cima = np.interp(xx, [0, 10.7, 16.6, 23.7, 32, 40.3, 48.6, 53.3, 64], [30, 27.8, 23, 19.5, 18.7, 19.5, 23, 27.8, 30])
    baixo = np.interp(xx, [0, 8, 12, 19, 32, 45, 52, 56, 64], [28.5, 28.5, 31, 34, 32.4, 34, 31, 28.5, 28.5])
    bone, roupa = yy < baixo, (yy > 43) & (abs(xx - 32) > 7.5)
    parte = np.where(yy < cima, COPA, ABA)
    parte[roupa] = PALETO
    peso = np.where(bone, degrau(forca, .22, .42), 0)
    peso = np.where(roupa, degrau(forca, .42, .56), peso)
    tom, velha = na_rampa(c, R_VERM)
    # letras do bone: roxas, douradas e brancas ficam de fora sozinhas; o contorno preto nao muda
    if casaco:
        # debrum da gola: branco, ouro... e os ombros do casaco
        d = roupa & (b - g > 3) & (v < 150) & (v > 40) & (yy < 63.5)
        parte[d] = DETALHE
        tom[d] = np.interp(v, [40, 70, 130], [2.4, 3.2, 4])[d]
        o = (yy > 57) & (abs(xx - 32) > 12) & (abs(r - g) < 14) & (abs(g - b) < 20) & (v > 60)
        t2, v2 = na_rampa(c, R_CINZA)
        parte[o], tom[o], velha[o] = PALETO, np.interp(t2, [0, 4], [0, 3.2])[o], v2[o]
        peso[o] = 1
    return peso, parte, tom, velha


def pintar(x, p, n):
    """retrato com as cores do uniforme n, sem perder a suavidade das bordas"""
    peso, parte, tom, velha = p
    K = chaves(n).reshape(5, 5, 3).astype(float)
    i = np.minimum(tom.astype(int), 3)
    f = (tom - i)[..., None]
    novo = K[parte, i] * (1 - f) + K[parte, i + 1] * f
    r = x.astype(float).copy()
    r[..., :3] = np.clip(r[..., :3] + peso[..., None] * (novo - velha), 0, 255)
    return r


def lugar(forma, lado, mini=False):
    """coordenadas de 64 por 64 para um retrato cujo desenho ocupa `lado` pontos"""
    yy, xx = (np.mgrid[:forma[0], :forma[1]] + .5) / lado * (40 if mini else 64) - .5
    return ((yy - 11.3) * 1.334 + 18.7, (xx - 20) / .76 + 32) if mini else (yy, xx)


def folha_retratos(g, casaco):
    x = ler(g)[0]
    rec, peso = np.full(x.shape[:2], -1), np.ones(x.shape[:2])
    q = x[:64, :64]
    f, p, t, _ = retrato(q, *lugar((64, 64), 64), casaco)
    rec[:64, :64] = np.where((f >= .5) & (q[..., 3] > 0), receita(p, t), -1)
    peso[:64, :64] = 25
    return gravar_tinta(g, x, rec, peso)


def mini(g, casaco):
    x = ler(g)[0]
    f, p, t, _ = retrato(x, *lugar(x.shape, 40, True), casaco)
    return gravar_tinta(g, x, np.where((f >= .5) & (x[..., 3] > 0), receita(p, t), -1))
