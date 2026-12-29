"""Kit de montagem: junta pecas, texturas e a luz pintada nos vertices, do jeito que o jogo faz.

As texturas sao desenhadas em texturas.py; o que ainda vem do jogo e lido da ISO de quem instala.
Coordenadas de uma cena: x cresce para a direita e para baixo na tela, z para a esquerda e para baixo,
y para cima. 1 unidade = 2 passos do personagem = 64 pixels."""
import math
import random
import struct
import numpy as np
from formatos import U, ehp_ler, ehp_gravar, Modelo, tms_gravar, hmp_gravar, gim_ler
from texturas import TEX, gim
from trocas import troca, PECA

UP = np.array([0, 1., 0])
PORTA = (3.0, .5)              # centro e meia largura da saida, em unidades do mapa
XSAIDA = 6.0                   # a coluna 12 da grade e a saida
ENTRA = (6, 11)                # linha e coluna onde o jogador aparece


# ---------------------------------------------------------------- acervo tirado da ISO
# nome: (mapa, x0, x1, z0, z1, y0, y1, texturas que ficam de fora)
PAREDE2 = ('02_06_wall_01', '02_06_floor_01', '02_06__black01', None)
RECORTES = {
    'beliche': ('02_04', -3.3, -.3, -1.74, -.05, .01, 2.3, PAREDE2),
    'estante': ('02_08', -.05, .9, -1.74, -1.2, .0, 1.7, PAREDE2 + ('02_08_gx_poster', '02_06_wood_01')),
    'computador': ('02_04', -3.24, -1.9, -.02, 2.3, .01, 1.35, PAREDE2 + ('02_06_carten_01', '02_06_wood_01', '02_06_carten_02')),
    'kotatsu': ('02_08', .1, 1.85, -1.1, 1.05, .005, .7, PAREDE2),
    'tv': ('02_04', .45, 1.55, -1.74, -1.1, .01, 1.2, PAREDE2),
    'cama': ('02_07', -3.2, .95, -1.72, .75, .01, 1.45, PAREDE2 + ('02_07_ramp01', '02_06_wood_01', '02_07_seihuku_blue', '02_07_seihuku_white', '02_08_wood01', '02_03_carten01')),
    'sofa': ('02_07', .95, 1.92, -.05, 2.3, .01, 1.2, PAREDE2),
    'tv_grande': ('02_07', -.9, .75, 1.3, 2.2, .55, 1.8, PAREDE2 + ('02_08_wood01', '02_06_wood_01')),
    'abajur': ('02_07', -3.2, -2.6, .45, .95, .5, 1.75, PAREDE2 + ('02_08_wood01', '02_07_bed_shits', '02_03_carten01', '02_03_box01', '02_06_wood_01')),
    'casaco_azul': ('02_07', -9, 9, -9, 9, 0, 9, '02_07_seihuku_blue'),
    'casaco_branco': ('02_07', -9, 9, -9, 9, 0, 9, '02_07_seihuku_white'),
    'livros': ('02_03', -3.24, -.55, .95, 2.3, .005, 1.3, PAREDE2 + ('01_01_wood01', '02_08_wood01')),
    'mesa_diretor': ('11_01', -2.3, -.7, -1.45, 1.85, .01, 1.2, ('11_01_carpet01', '04_01_wood01', '11_01_chair01', None)),
    'cadeira_diretor': ('11_01', -2.5, -1.6, -.3, .7, .01, 1.2, ('11_01_carpet01', '11_01_desk01', None)),
    'pinheirinho': ('11_01', -2.4, -1.65, -3.35, -2.6, .85, 2, ('11_01_carpet01', '11_01_desk01', None)),
    'planta': ('11_01', -2.3, -.8, 1.5, 2.95, .01, 2, ('11_01_carpet01', '11_01_desk01', None)),
    'telao': ('11_01', 1.6, 5.2, -5.3, -5.0, 1.1, 2.7, ('11_01_wall01',)),
    'aparador': ('11_01', -2.4, -.6, -3.4, -2.5, .01, .85, ('11_01_carpet01', '04_01_wood01', None)),
    'mesa_centro': ('11_01', 1.65, 3.85, 1.65, 3.85, -.01, 1, ('11_01_carpet01', '11_01_carpet02', '02_06_book03', '03_01_freezer')),
    'bancada_metal': ('11_01', 1.5, 5.3, -5.2, -4.0, .01, 1.0, ('11_01_carpet01', '11_01_wall01', '08_01_monitor02')),
    'armarios': ('09_01', -7.9, -1.8, .8, 1.95, .1, 2.1, ('09_01_wall01',)),
    'gacha': ('09_01', 4.5, 6.6, 1.9, 4.2, .01, 1.1, (None,)),
    'gondola': ('09_01', 4.3, 7.1, -1.2, 1.2, .01, 1.6, (None,)),
    'arena': ('10_01', -3.9, 3.9, -5.5, 5.5, .0, .9, ('08_01_wall01',)),
    'farol': ('15_01', 6.0, 8.6, 4.4, 7.2, 1.45, 11.6, ('15_01_hikari', '15_01_hasi', '15_01_jimen', '15_01_jimen2', '15_01_ana', '15_01_jimen_side1', None)),
    'heliponto': ('15_01', -7.7, 1.8, -7.8, -3.5, 1.4, 3.6, ('15_01_jimen', '15_01_jimen2', '15_01_wall', '15_01_jimen_grass', '15_01_jimen_grass2', '20_01_wood01', '15_01_ana')),
    'lareira': ('16_01', -5.4, -3.4, -16, -14.0, .02, 3.9, ('16_01_jimen', '16_01_jimen2', '16_01_wall1', '16_01_wall_wood', '16_01_wall_wood2', '16_01_wall_wood2_damage', '16_01_wall1_damage', '16_01_woodwall1', '16_01_ishikoro', None)),
    'armario_velho': ('16_01', -9.75, -9.0, -9.8, -8.6, .01, 1.5, ('16_01_jimen', '16_01_wall1', '16_01_ishikoro', None)),
    'comoda': ('16_01', -9.95, -9.3, 8.5, 9.5, .01, .6, ('16_01_jimen', '16_01_wall1', '16_01_ishikoro', None)),
    'escada': ('16_01', -5.15, -3.6, 7.9, 11.75, -.01, 2.75, ('16_01_jimen', '16_01_jimen_wood', '16_01_ishikoro')),
    'pinheiro': ('11_01', -2.4, -.8, 1.5, 2.95, .01, 2, '04_01_wood01'),
    'arbusto': ('07_01', -1.0, 8.7, 5.4, 16.4, -.05, 4.2, '04_01_wood01'),
    'arvore': ('14_01', -7.2, -3.1, -17.6, -11.9, 3.7, 6.4, ('ground_01', 'ground_03', 'criff_07', 'grass_001', 'grass_003', '14_01_wood_01', None)),
    'pilar_a': ('07_01', -15.2, .6, -6.6, -3.6, .0, 19, ('01_01_sibaf01', '04_01_wood01', '07_01_wall02', '07_01_sky_dd', None)),
    'cachoeira': ('18_01', -5.5, 6.5, -10.4, -4.4, -1, 6, ('grass_001', 'grass_003', 'wood_pera_001', 'wood_broad_001', 'wood_tree_001', None)),
    'ruinas': ('18_01', -16.0, -6.4, 4.8, 12.6, .02, 5, ('grass_001', 'grass_003', 'wood_pera_001', 'wood_broad_001', 'ground_01', 'ground_03', None)),
    'barraca': ('20_01', -2.6, 1.9, -5.1, -1.2, .9, 4.5, ('20_01_jimen', '20_01_wall', '20_01_wood01', None)),
    'cabana': ('20_01', -2.2, -.6, -1.5, .7, .9, 3, ('20_01_jimen', '20_01_wall', '20_01_wood01', None)),
    'painel': ('22_01', 6.5, 7.1, 8.2, 8.6, .01, .7, (None,)),
    'maquina': ('22_01', 3.8, 4.4, 13.8, 14.4, .01, .7, (None,)),
    'canos': ('22_01', -10.8, -9.8, -9, -6.9, 10.5, 11.1, (None,)),
    'reator': ('21_01', -4.6, -.3, 16.4, 21.2, .02, 8, ('21_01_floor01', '21_01_floor02', '21_01_wall01', '21_01_wall02', '21_01_wall03', None)),
    'slifer': ('01_01', -11.5, 2, -16, 7.8, .02, 9, ('01_01_ground01', '01_01_ground02', '01_01_ground03', '01_01_sibaf01', None)),
    'conteiner': ('01_02', -9, 9, 5, 15, .02, 6, ('01_01_ground01', '01_01_ground02', '01_01_ground03', '01_01_sibaf01', None)),
    'ra': ('04_01', -11, 11, -16, 15, .02, 9, ('01_01_sibaf01', '01_01_ground02', '01_01_ground03', '04_01_wood01', None)),
    'obelisco': ('05_01', -3.1, 1.2, -7.4, 4.6, .02, 14, ('01_01_sibaf01', '01_01_ground02', '01_01_ground03', '04_01_wood01', None)),
    'obelisco_f': ('06_01', -10.5, 7.2, -3, 11.7, -1.2, 9, ('01_01_sibaf01', '06_01_water01', '06_01_wave01', '04_01_wood01', '04_01_wall01', '06_01_wall03', None)),
    'fonte': ('06_01', -2.8, .8, -13.4, -8.0, -.1, 1.2, ('01_01_sibaf01', '04_01_wood01', None)),
}


def curto(n):
    """tira o prefixo variavel do nome da textura (pg_, bg_, bg)"""
    if n is None:
        return None
    for p in ('pg_', 'bg_', 'bg'):
        if n.startswith(p):
            return n[len(p):]
    return n


class Acervo:
    def __init__(s, ler_mapa):
        """ler_mapa(nome) devolve os bytes do BG_<nome>.EHP"""
        s.ler, s.cache, s.pecas, s.tex, s.mat, s.feitas = ler_mapa, {}, {}, {}, {}, {}
        for n in ('01_01', '01_02', '02_03', '02_04', '02_07', '02_08', '03_01', '04_01', '05_01', '06_01', '07_01', '08_01',
                  '09_01', '10_01', '11_01', '14_01', '15_01', '16_01', '18_01', '19_01', '20_01', '21_01', '22_01', '22_02'):
            a = ehp_ler(ler_mapa(n))
            for k, d in a.items():
                if k.endswith('.gim'):
                    s.tex.setdefault(curto(k[:-4].lower()), (k[:-4].lower(), d))
            s.cache[n] = a
        g = s._grupos('11_01')
        s.base = next(m for m, t, _ in g if t and U('<2I', m, 0x18)[0] == 3 and U('<I', m, 0)[0] == 0)
        s.vazio = a = s.cache['11_01']
        s.vazio = (a['bg_11_01.tma'], a['bg_11_01.tmt'])

    def _grupos(s, n):
        k = ('g', n)
        if k not in s.cache:
            r = []
            for nome, d in s.cache[n].items():
                if nome.endswith('.tms') and 'door' not in nome and 'mask' not in nome:
                    r += [(m, curto(t), T) for m, t, T in Modelo(d).grupos()]
            s.cache[k] = r
        return s.cache[k]

    def peca(s, nome):
        """lista (material, textura, triangulos) com o centro em 0,0 e a base em y = 0"""
        if nome == 'arvinha' and nome not in s.pecas:
            # duas figuras cruzadas, como as arvores da floresta do jogo
            m = next(m for m, t, _ in s._grupos('18_01') if t == 'wood_pera_001')
            T = []
            for x, z in ((.75, .0), (0, .75)):
                p = [(-x, 0, z), (x, 0, -z), (x, 1.9, -z), (-x, 1.9, z)]
                k = [(0, 0), (1, 0), (1, 1), (0, 1)]
                for f in ((0, 1, 2), (0, 2, 3)):
                    T.append([[*p[i], *k[i], 0, 1, 0, *((.55,) * 3 if i < 2 else (.95,) * 3), 1] for i in f])
            s.pecas[nome] = ([(m, 'wood_pera_001', np.array(T, float))], np.array([1.5, 1.9, 1.5]))
        if nome not in s.pecas:
            mapa, x0, x1, z0, z1, y0, y1, fora = RECORTES[nome]
            r = []
            for m, t, T in s._grupos(mapa):
                if isinstance(fora, str):
                    if t != fora:
                        continue
                elif t in fora:
                    continue
                P = T[:, :, :3]
                ok = ((P[:, :, 0] >= x0) & (P[:, :, 0] <= x1) & (P[:, :, 1] >= y0 - 1e-3) & (P[:, :, 1] <= y1) & (P[:, :, 2] >= z0) & (P[:, :, 2] <= z1)).all(1)
                if ok.any():
                    r.append((m, t, T[ok].copy()))
            assert r, nome
            P = np.concatenate([T[:, :, :3].reshape(-1, 3) for _, _, T in r])
            lo, hi = P.min(0), P.max(0)
            for _, _, T in r:
                T[:, :, 0] -= (lo[0] + hi[0]) / 2
                T[:, :, 1] -= lo[1]
                T[:, :, 2] -= (lo[2] + hi[2]) / 2
            s.pecas[nome] = (r, (hi - lo))
        return s.pecas[nome]

    def gim(s, nome):
        if nome not in s.feitas:
            s.feitas[nome] = gim(nome)
        return s.feitas[nome]

    def material(s, tipo, cor=(255, 255, 255, 255)):
        """tipos: o opaco, c recorte (folhas, grades), t transparente, a luz somada, h halo, s sombra"""
        k = (tipo, cor)
        if k not in s.mat:
            m = bytearray(s.base)
            if tipo == 'c':
                # como as arvores do jogo: junto dos opacos, sem mistura, so descarta o que e transparente
                struct.pack_into('<I', m, 0x18, 7)
                m[0x28:0x2c] = bytes((7, 0x38, 0xFF, 7))
            elif tipo == 'p':
                # como as faixas pintadas do campo do jogo: sobre o chao, junto dos opacos. O 0x10 nao grava a
                # profundidade: sem ele a beirada transparente de uma mancha apaga, em listras, a trilha por baixo
                struct.pack_into('<I', m, 0x18, 0x1B)
                m[0x2c:0x30] = bytes((0, 2, 3, 0))
            elif tipo in 'tashf':
                struct.pack_into('<I', m, 0, 1)
                struct.pack_into('<I', m, 0x18, 0xB if tipo == 't' else 0x1B)
                m[0x2c:0x30] = bytes((0, 2, 10 if tipo in 'ah' else 3, 0))
                # as cores fixas da mistura: sem elas o fundo e multiplicado por zero e a luz sai preta
                m[0x30:0x38] = b'\xff\xff\xff\0' * 2 if tipo in 'ah' else bytes(8)
                m[8:12] = bytes(cor)
                m[0x24:0x28] = bytes(cor)
            s.mat[k] = bytes(m)
        return s.mat[k]


# ---------------------------------------------------------------- ferramentas de forma
MANCHADO = ('grama', 'terra', 'areia', 'rocha_chao', 'rocha', 'rocha_vulcao')


def _suave2(x, z, sem):
    """ruido suave em 0..1 para qualquer ponto"""
    G = np.random.RandomState(sem % 100000).rand(64, 64)
    i, j = np.floor(x).astype(int), np.floor(z).astype(int)
    u, v = x - i, z - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    i, j = i % 64, j % 64
    a, b = (i + 1) % 64, (j + 1) % 64
    return (G[i, j] * (1 - u) + G[a, j] * u) * (1 - v) + (G[i, b] * (1 - u) + G[a, b] * u) * v


def _dist(x, z, P):
    """distancia do ponto a linha quebrada P"""
    p = np.array([x, z])
    a, b = P[:-1], P[1:]
    d = b - a
    t = np.clip(((p - a) * d).sum(1) / ((d * d).sum(1) + 1e-9), 0, 1)
    return float(np.sqrt((((a + d * t[:, None]) - p) ** 2).sum(1)).min())


def _cruza(A, B, f=.02):
    """algum triangulo de A passa por cima de um de B? encostar pela beirada nao conta"""
    A, B = np.asarray(A, float), np.asarray(B, float)
    i, j = np.nonzero(((np.minimum(A.max(1)[:, None], B.max(1)[None]) - np.maximum(A.min(1)[:, None], B.min(1)[None])) > f).all(2))
    if not len(i):
        return False
    a, b = A[i], B[j]
    livre = np.zeros(len(i), bool)
    for p in (a, b):
        for k in range(3):
            d = p[:, (k + 1) % 3] - p[:, k]
            n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
            x, y = (a * n[:, None]).sum(2), (b * n[:, None]).sum(2)
            livre |= np.minimum(x.max(1), y.max(1)) - np.maximum(x.min(1), y.min(1)) < f
    return bool((~livre).any())


_ESF = {}


def _esfera(n):
    """icosaedro dividido n vezes: (vertices, faces)"""
    if n not in _ESF:
        if n == 0:
            f = (1 + 5 ** .5) / 2
            V = [(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]
            F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
            V = np.array(V, float)
            V /= np.linalg.norm(V, axis=1)[:, None]
            _ESF[0] = V, np.array(F)
        else:
            V, F = _esfera(n - 1)
            V, m, N = list(map(tuple, V)), {}, []

            def meio(a, b):
                k = (min(a, b), max(a, b))
                if k not in m:
                    p = np.array(V[a]) + np.array(V[b])
                    m[k] = len(V)
                    V.append(tuple(p / np.linalg.norm(p)))
                return m[k]
            for a, b, c in F:
                x, y, z = meio(a, b), meio(b, c), meio(c, a)
                N += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
            _ESF[n] = np.array(V), np.array(N)
    return _ESF[n]


def _domo(n, m):
    """meia esfera de n lados e m aneis, sem fundo: (vertices, faces)"""
    if (n, m) not in _ESF:
        V, F = [], []
        for j in range(m):
            e = -.435 + (math.pi / 2 + .435) * j / m
            for i in range(n):
                a = 2 * math.pi * (i + .5 * (j % 2)) / n
                V.append((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)))
        V.append((0, 1, 0))
        for j in range(m - 1):
            for i in range(n):
                a, b, k = j * n + i, j * n + (i + 1) % n, (j + 1) * n
                c, d = k + i, k + (i + 1) % n
                F += [(a, c, b), (b, c, d)] if j % 2 == 0 else [(a, c, d), (a, d, b)]
        k = (m - 1) * n
        F += [(k + i, len(V) - 1, k + (i + 1) % n) for i in range(n)]
        _ESF[n, m] = np.array(V), np.array(F)
    return _ESF[n, m]


# ---------------------------------------------------------------- cena
class Cena:
    """uma area. w, d: tamanho do chao; pz: posicao z da saida no lado direito"""

    def __init__(s, ac, w, d, pz=None, amb=1.0, tom=(1, 1, 1), semente=1):
        s.ac, s.w, s.d = ac, w, d
        s.pz = d / 2 if pz is None else pz
        s.amb = np.array(tom, float) * amb
        s.luzes, s.g = [], {}
        s.oz = PORTA[0] - s.pz
        s.ox = XSAIDA - w
        assert s.oz == 0 and s.ox == 0, (w, d, s.oz, s.ox)
        s.col, s.lin = 14, math.ceil(d * 2) + 1
        assert s.lin <= 64
        s.cel = np.zeros((s.lin, s.col), int)
        s.alt = np.zeros((s.lin + 1, s.col + 1))
        s.R = random.Random(semente)
        s.sombra = True
        s.canto = ''         # paredes que escurecem o chao junto delas
        s.pisos, s.trilhas = [], []
        s.solidos, s.fechada = [], False
        s.postos, s.separada, s.placas = [], False, []

    # ---- grade de passos
    def _faixa(s, x0, z0, x1, z1, folga=0.):
        a = [math.floor((x0 + s.ox) * 2 + folga), math.floor((z0 + s.oz) * 2 + folga), math.ceil((x1 + s.ox) * 2 - folga), math.ceil((z1 + s.oz) * 2 - folga)]
        return max(a[0], 0), max(a[1], 0), min(a[2], s.col), min(a[3], s.lin)

    def anda(s, x0, z0, x1, z1, v=1, y=None):
        a, b, c, d = s._faixa(x0, z0, x1, z1, .02)
        s.cel[b:d, a:c] = v
        if y is not None:
            s.alt[b:d + 1, a:c + 1] = y

    def bloq(s, x0, z0, x1, z1):
        s.anda(x0 + .1, z0 + .1, x1 - .1, z1 - .1, 0)

    def rampa(s, x0, z0, x1, z1, ya, yb, eixo):
        """altura que varia de ya a yb ao longo do eixo x ou z"""
        a, b, c, d = s._faixa(x0, z0, x1, z1, .02)
        s.cel[b:d, a:c] = 1
        for i in range(a, c + 1):
            for j in range(b, d + 1):
                t = (i - a) / max(1, c - a) if eixo == 'x' else (j - b) / max(1, d - b)
                s.alt[j, i] = ya + (yb - ya) * t

    # ---- luz pintada
    def luz(s, x, y, z, cor, raio, forca=1.0):
        s.luzes.append((np.array([x, y, z], float), np.array(cor, float) * forca, raio))

    def _luz(s, P, N):
        """P, N: (n,3) -> cor (n,3)"""
        sh = .42 + .58 * np.maximum(N[:, 1], 0) + .36 * np.maximum(N[:, 0], 0) + .27 * np.maximum(N[:, 2], 0)
        c = np.minimum(sh, 1)[:, None] * s.amb
        for p, cor, r in s.luzes:
            v = p - P
            q = np.linalg.norm(v, axis=1) + 1e-6
            f = np.maximum(0, 1 - q / r) ** 1.5 * (.35 + .65 * np.maximum(0, (v * N).sum(1) / q))
            c = c + f[:, None] * cor
        return c

    def _pos(s, k, T, solido=True):
        s.g.setdefault(k, []).append(T)
        s.postos.append((k, T))
        if solido and k[0] in 'ocmt':
            s.solidos.append(T[:, :, :3])

    # ---- colisao
    FOLGA = .3

    def colisao(s):
        """cruza a grade com o que foi construido: parede, porta, grade ou movel na altura do corpo fecham o
        passo, e lugar sem chao tambem. As passagens estreitas continuam abertas."""
        if s.fechada:
            return
        s.fechada = True
        T = np.concatenate(s.solidos) + np.array([s.ox, 0, s.oz])
        y = (s.alt[:-1, :-1] + s.alt[1:, :-1] + s.alt[:-1, 1:] + s.alt[1:, 1:]) / 4
        D = np.full(s.cel.shape, 9.)
        chao = np.full(s.cel.shape, -99.)
        lo, hi = T[:, :, 1].min(1), T[:, :, 1].max(1)
        a0, a1 = y[s.cel > 0].min(), y[s.cel > 0].max()
        L = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1)
        N = np.clip(np.ceil(L / .11), 1, 90).astype(int)
        for n in np.unique(N):
            q = T[N == n]
            i, j = np.mgrid[0:n + 1, 0:n + 1]
            m = i + j <= n
            u, v = i[m] / n, j[m] / n
            P = (q[:, :1] + (q[:, 1:2] - q[:, :1]) * u[:, None] + (q[:, 2:] - q[:, :1]) * v[:, None]).reshape(-1, 3)
            P = P[P[:, 1] < a1 + 1.35]
            c, r = np.floor(P[:, 0] * 2).astype(int), np.floor(P[:, 2] * 2).astype(int)
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    R, C = r + dr, c + dc
                    ok = (R >= 0) & (R < s.lin) & (C >= 0) & (C < s.col)
                    R, C, Q = R[ok], C[ok], P[ok]
                    h = Q[:, 1] - y[R, C]
                    d = np.maximum(np.abs(Q[:, 0] - (C * .5 + .25)), np.abs(Q[:, 2] - (R * .5 + .25)))
                    k = (h > .34) & (h < 1.3)
                    np.minimum.at(D, (R[k], C[k]), d[k])
                    k = (h < .3) & (d < .2)
                    np.maximum.at(chao, (R[k], C[k]), Q[k, 1])
        s.falta = [(int(r), int(c)) for r, c in zip(*np.nonzero((s.cel > 0) & (chao < y - .3)))]
        s.torto = [(int(r), int(c)) for r, c in zip(*np.nonzero((s.cel > 0) & (chao >= y - .3) & (np.abs(chao - y) > .13)))]
        antes = s.cel.copy()
        pode = (s.cel > 0) & (D > .1) & (chao >= y - .3)
        pode[5:7, 11:13] |= s.cel[5:7, 11:13] > 0            # a soleira da saida nunca fecha
        livre = pode & (D >= s.FOLGA)
        livre[5:7, 11:13] |= pode[5:7, 11:13]
        # junta ao trecho principal os que so se alcancam raspando na parede
        while True:
            ini = ENTRA
            vis, fila, pai = {ini}, [ini], {}
            while fila:
                p = fila.pop()
                for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)):
                    if 0 <= q[0] < s.lin and 0 <= q[1] < s.col and livre[q] and q not in vis:
                        vis.add(q)
                        fila.append(q)
            fila, visto, fim = list(vis), set(vis), None
            while fila and not fim:
                nova = []
                for p in fila:
                    for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)):
                        if 0 <= q[0] < s.lin and 0 <= q[1] < s.col and pode[q] and q not in visto:
                            visto.add(q)
                            pai[q] = p
                            nova.append(q)
                            if livre[q] and sum(livre[max(q[0] - 1, 0):q[0] + 2, max(q[1] - 1, 0):q[1] + 2].ravel()) >= 4:
                                fim = q
                                break
                    if fim:
                        break
                fila = nova
            if not fim:
                break
            while fim in pai:
                livre[fim] = True
                fim = pai[fim]
        s.cel = np.zeros_like(s.cel)
        for p in vis:
            s.cel[p] = 1
        s.fechou = int((antes > 0).sum() - s.cel.sum())

    @staticmethod
    def _t(tex, esc=2., piso=False):
        """nome antigo ou novo -> (textura, cor que multiplica, tamanho no mundo)"""
        tex, k = troca(tex, piso)
        return tex, k, TEX[tex][3] if tex in TEX else esc

    def quad(s, tex, a, b, c, d, n, uv=None, cor=(1, 1, 1), tipo='o', esc=2., passo=None, ao=(1, 1), corm=(255, 255, 255, 255), lum=False, gira=False):
        """quadrilatero a b c d. uv: 'fit' estica a imagem inteira; senao repete a cada `esc` unidades.
        ao = escurecimento (lado ab, lado dc); lum = brilha sozinho"""
        if tex is None and tipo == 'o' and tuple(n) == (0, 1, 0) and not lum and max(cor) < .95:
            L, H = abs(b[0] - a[0]), abs(d[2] - a[2])
            if min(L, H) > .9 and a[1] == c[1] and abs(b[2] - a[2]) < 1e-6:
                tex, gira = 'passadeira', H > L
                uv = (0, 0, 1, max(1, round(H))) if gira else (0, 0, max(1, round(L)), 1)
                cor = np.minimum(np.array(cor, float) * 1.2, 1)
        tex, k, esc = s._t(tex, esc)
        cor = np.array(cor, float) * k
        if tuple(n) == (0, 1, 0) and tipo == 'o' and a[1] < .3 and (abs(c[0] - a[0]) + .1) * (abs(c[2] - a[2]) + .1) > .6:
            s.pisos.append((min(a[0], c[0]), min(a[2], c[2]), max(a[0], c[0]), max(a[2], c[2]), tex))
        if tuple(n) == (0, 1, 0) and tex in MANCHADO and tipo == 'o':
            passo = min(passo or 1.5, 1.5)
        a, b, c, d = (np.array(p, float) for p in (a, b, c, d))
        n = np.array(n, float)
        n /= np.linalg.norm(n)
        L, H = np.linalg.norm(b - a), np.linalg.norm(d - a)
        nx = 1 if not passo else max(1, round(L / passo))
        ny = 1 if not passo else max(1, round(H / passo))
        if tex == 'hera':
            uv = (0, 0, max(1, round(L / 1.35)), 1)
        if isinstance(uv, tuple):
            u0, v0, u1, v1 = uv
        elif uv == 'fit':
            u0, v0, u1, v1 = 0, 0, 1, 1
        else:
            e = esc if isinstance(esc, tuple) else (esc, esc)
            u0, v0, u1, v1 = 0, 0, L / e[0], H / e[1]
        t, r = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1))
        t, r = t.ravel()[:, None], r.ravel()[:, None]
        P = (a * (1 - t) + b * t) * (1 - r) + (d * (1 - t) + c * t) * r
        k = np.tile(n, (len(P), 1))
        C = np.ones((len(P), 3)) if lum else s._luz(P, k)
        C = C * np.array(cor) * (ao[0] * (1 - r) + ao[1] * r)
        if n[1] > .9 and tex in MANCHADO and tipo == 'o':      # manchas largas, para o chao nao parecer ladrilho
            C = C * (.86 + .26 * _suave2(P[:, 0] / 4.1, P[:, 2] / 3.7, 5) + .09 * (_suave2(P[:, 0] / 1.7, P[:, 2] / 1.7, 6) - .5))[:, None]
        uu, vv = u0 + (u1 - u0) * t, v0 + (v1 - v0) * r
        V = np.c_[P, vv if gira else uu, uu if gira else vv, k, np.clip(C, 0, 1), np.ones(len(P))]
        if tipo == 's':
            V[:, 11] = corm[3] / 255.
        if n[1] > .9 and passo and s.canto:
            m = np.minimum(P[:, 0] if 'x' in s.canto else 9, P[:, 2] if 'z' in s.canto else 9)
            V[:, 8:11] *= np.clip(.62 + .5 * m, 0, 1)[:, None]
        i = (np.arange(ny)[:, None] * (nx + 1) + np.arange(nx)).ravel()
        I = np.concatenate([np.stack([i, i + 1, i + nx + 2], 1), np.stack([i, i + nx + 2, i + nx + 1], 1)])
        if np.dot(np.cross(b - a, d - a), n) < 0:
            I = I[:, ::-1]
        s._pos((tipo, tex, corm if tipo in 'ta' else None), V[I])

    def tris(s, tex, P, uv, cor=(1, 1, 1), tipo='o', corm=(255,) * 4, suave=None, lum=False):
        """P (n,3,3), uv (n,3,2); normal da face ou `suave` (n,3,3)"""
        tex, k, _ = s._t(tex)
        cor = np.asarray(cor, float) * k
        P = np.array(P, float)
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        N = np.repeat(n[:, None], 3, 1) if suave is None else suave
        c = np.ones((len(P) * 3, 3)) if lum else s._luz(P.reshape(-1, 3), N.reshape(-1, 3))
        cor = np.asarray(cor, float)
        c = np.clip(c * (cor if cor.ndim == 1 else cor.reshape(-1, 3)), 0, 1).reshape(-1, 3, 3)
        s._pos((tipo, tex, corm if tipo in 'ta' else None), np.concatenate([P, np.array(uv, float), N, c, np.ones((len(P), 3, 1))], 2))

    # ---- pecas do jogo
    def peca(s, nome, x, z, y=0, rot=0, esc=1., bloq=True, cor=(1, 1, 1), sombra=True):
        """rot em quartos de volta"""
        if hasattr(s, 'p_' + nome):
            e = esc if isinstance(esc, tuple) else (esc,) * 3
            q = s.sombra
            s.sombra = q and sombra
            getattr(s, 'p_' + nome)(x, z, y, rot % 4, e, bloq, np.array(cor, float))
            s.sombra = q
            return
        r, tam = s.ac.peca(nome)
        co, se = [(1, 0), (0, 1), (-1, 0), (0, -1)][rot % 4]
        ex = np.array(esc if isinstance(esc, tuple) else (esc,) * 3, float)
        w, d = (tam[0] * ex[0], tam[2] * ex[2])
        if rot % 2:
            w, d = d, w
        l = s._luz(np.array([[x, y + .6, z]]), UP[None])[0]
        for m, t, T in r:
            T = T.copy()
            t, k = PECA.get(t, (t, (1, 1, 1)))
            T[:, :, 8:11] *= k
            p = T[:, :, :3] * ex
            T[:, :, 0] = p[:, :, 0] * co + p[:, :, 2] * se + x
            T[:, :, 2] = -p[:, :, 0] * se + p[:, :, 2] * co + z
            T[:, :, 1] = p[:, :, 1] + y
            q = T[:, :, 5:8].copy()
            T[:, :, 5] = q[:, :, 0] * co + q[:, :, 2] * se
            T[:, :, 7] = -q[:, :, 0] * se + q[:, :, 2] * co
            T[:, :, 8:11] = np.clip(T[:, :, 8:11] * l * np.array(cor), 0, 1)
            s._pos(('m', t, m) if t != 'copa' else ('c', t, None), T)
        cx = (x - w / 2, z - d / 2, x + w / 2, z + d / 2)
        if bloq:
            s.bloq(*cx)
        if sombra and s.sombra:
            s.somb(*cx, y)
        return cx

    # ---- versoes proprias das pecas
    def _base(s, x, z, w, d, rot, bloq):
        """medidas ja viradas e o canto de tras"""
        if rot % 2:
            w, d = d, w
        if bloq:
            s.bloq(x - w / 2, z - d / 2, x + w / 2, z + d / 2)
        return x - w / 2, z - d / 2, w, d

    def p_pinheiro(s, x, z, y, rot, e, bloq, cor):
        if e[0] < .9:
            s.moita(x, z, y, e[0] * 1.2, cor, 2)
        else:
            s.arvore(x, z, y, e[0] * .82, 'pinho' if rot or (x + z) % 2 < .8 else 'folha', cor, bloq)

    def p_arbusto(s, x, z, y, rot, e, bloq, cor):
        for a, b, t in ((-1.4, -1.2, 1.5), (.9, -1.5, 1.3), (-.2, .2, 1.6), (1.5, .8, 1.2), (-1.7, 1.2, 1.2)):
            s.arvore(x + a * e[0] * 1.7, z + b * e[0] * 1.7, y, t, 'folha' if t > 1.25 else 'pinho', cor, bloq)

    p_arvore = p_arbusto

    def p_livros(s, x, z, y, rot, e, bloq, cor):
        cor = np.minimum(cor, 1)
        """livros empilhados no chao, um aberto e papeis"""
        K = ((.62, .18, .2), (.2, .34, .62), (.72, .56, .24), (.25, .46, .3), (.48, .3, .56), (.8, .76, .66))
        k = e[0]
        for a, b, n in ((-.55, -.3, 7), (-.15, -.42, 4), (.35, -.25, 9), (-.45, .3, 3), (.62, .3, 2)):
            for i in range(n):
                c = K[s.R.randrange(6)]
                u, v = x + (a + s.R.uniform(-.03, .03)) * k, z + (b + s.R.uniform(-.03, .03)) * k
                s.caixa(u, v, .34, .25, .065, 'capa', 'paginas', y=y + i * .067, cor=np.array(c) * cor, corl=cor, uvt='fit', bloq=False, sombra=False)
            s.somb(x + a * k, z + b * k, x + a * k + .34, z + b * k + .25, y, .35, .12)
        for a, b, t in ((.05, .28, 'livro_aberto'), (.45, .62, 'papeis'), (-.15, .7, 'papeis')):
            s.caixa(x + a * k, z + b * k, .42 if t[0] == 'l' else .24, .28, .02, t, 'paginas', y=y, cor=cor, uvt='fit', bloq=False, sombra=False)
        if bloq:
            s.bloq(x - .6 * k, z - .45 * k, x + .8 * k, z + .3 * k)

    def p_abajur(s, x, z, y, rot, e, bloq, cor):
        s.cil(x, z, .1, .03, 'ouro', 'ouro', y=y, n=10, bloq=False, sombra=False)
        s.cil(x, z, .03, .2, None, 'ouro', y=y + .03, n=6, r2=.02, bloq=False, sombra=False)
        s.cil(x, z, .18, .22, None, 'tecido', y=y + .2, r2=.11, n=12, cor=(1, .9, .68), bloq=False, sombra=False, lum=True)
        s.brilho(x, y + .32, z, .55, (255, 214, 140), 150)

    def p_mesa_centro(s, x, z, y, rot, e, bloq, cor):
        x, z, w, d = s._base(x, z, 1.9 * e[0], 1.35 * e[2], rot, bloq)
        s.mesa(x, z, w, d, .4, 'madeira_escura', cor)
        s.quad('tecido', (x + w * .3, .404, z + d), (x + w * .7, .404, z + d), (x + w * .7, .404, z), (x + w * .3, .404, z), UP, None, (.93, .9, .82))
        s.caixa(x + w * .42, z + d * .3, .34, .24, .03, 'livro_aberto', 'paginas', y=.405, uvt='fit', bloq=False, sombra=False)
        s.cil(x + w * .7, z + d * .7, .045, .07, None, None, y=.4, n=8, cor=(.95, .95, .97), bloq=False, sombra=False)

    def p_mesa_diretor(s, x, z, y, rot, e, bloq, cor):
        """mesa grande, com paineis e filete dourado"""
        x, z, w, d = s._base(x, z, 1.1 * e[0], 2.9 * e[2], rot, bloq)
        s.caixa(x + .08, z + .08, w - .16, d - .16, .6, 'madeira_escura', 'lambri', cor=cor, corl=np.array(cor) * (.8, .62, .58), uv=(0, .1, 1 if w < d else 3, 1), bloq=False, sombra=False)
        s.bloco(x, z, w, d, .07, 'madeira_escura', y=.62, cor=np.array(cor) * 1.05)
        s.faixa_caixa(x + .07, z + .07, w - .14, d - .14, .56, .04)
        s.quad('couro', (x + .12, .694, z + d - .3), (x + w - .12, .694, z + d - .3), (x + w - .12, .694, z + .3), (x + .12, .694, z + .3), UP, None, (.2, .36, .28))
        s.somb(x, z, x + w, z + d)
        s.caixa(x + .2, z + .5, .22, .3, .02, 'papeis', 'paginas', y=.695, uvt='fit', bloq=False, sombra=False)
        s.cil(x + .5, z + d - .55, .05, .1, None, 'ouro', y=.695, n=8, bloq=False, sombra=False)

    def faixa_caixa(s, x, z, w, d, y, h, tex='ouro'):
        """friso dourado em volta de um movel"""
        s.quad(tex, (x + w + .006, y, z + d), (x + w + .006, y, z), (x + w + .006, y + h, z), (x + w + .006, y + h, z + d), (1, 0, 0))
        s.quad(tex, (x, y, z + d + .006), (x + w, y, z + d + .006), (x + w, y + h, z + d + .006), (x, y + h, z + d + .006), (0, 0, 1))

    def p_cadeira_diretor(s, x, z, y, rot, e, bloq, cor):
        """poltrona giratoria de couro; rot 0 olha para +x, 1 para +z, 2 para -x"""
        k = np.array((.24, .22, .25)) * 1.5 * cor
        q = .3 * e[0]
        s.cil(x, z, .22, .06, 'metal_escuro', 'metal_escuro', n=8, bloq=False)
        s.cil(x, z, .04, .28, None, 'metal', y=.06, n=6, bloq=False, sombra=False)
        s.bloco(x - q, z - q, 2 * q, 2 * q, .14, 'couro', y=.33, cor=k)
        a, b, w, d = {0: (x - q, z - q, .13, 2 * q), 1: (x - q, z - q, 2 * q, .13), 2: (x + q - .13, z - q, .13, 2 * q), 3: (x - q, z + q - .13, 2 * q, .13)}[rot]
        s.bloco(a, b, w, d, .62, 'estofado', y=.45, cor=k)
        for t in (0, 2 * q - .09):
            if rot % 2:
                s.bloco(x - q + t, z - q, .09, 2 * q, .07, 'couro', y=.62, cor=k)
            else:
                s.bloco(x - q, z - q + t, 2 * q, .09, .07, 'couro', y=.62, cor=k)
        if bloq:
            s.bloq(x - q, z - q, x + q, z + q)

    def p_aparador(s, x, z, y, rot, e, bloq, cor):
        x, z, w, d = s._base(x, z, 1.7 * e[0], .75 * e[2], rot, bloq)
        n = 3 if w > d else 2
        s.caixa(x, z, w, d, .62, 'madeira', 'gaveta', cor=cor, uv=(0, 0, n, 2), bloq=False)
        s.bloco(x - .04, z - .04, w + .08, d + .08, .06, 'madeira', y=.62, cor=np.array(cor) * 1.05)

    def p_kotatsu(s, x, z, y, rot, e, bloq, cor):
        """mesinha aquecida com a manta e quatro almofadas"""
        w, d = .62 * e[0], .62 * e[2]
        P, V = [], []
        o, i = [(x - w * 1.45, z - d * 1.45), (x + w * 1.45, z - d * 1.45), (x + w * 1.45, z + d * 1.45), (x - w * 1.45, z + d * 1.45)], [(x - w, z - d), (x + w, z - d), (x + w, z + d), (x - w, z + d)]
        s.somb(*o[0], *o[2], f=.4, b=.2)
        for k in (1, 2, 0, 3):
            a, b, c, f = o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]
            n = ((a[0] + b[0]) / 2 - x, .7, (a[1] + b[1]) / 2 - z)
            s.quad('lencol', (b[0], .015, b[1]), (a[0], .015, a[1]), (f[0], .34, f[1]), (c[0], .34, c[1]), n, None, np.array((.85, .32, .3)) * cor)
        s.bloco(x - w, z - d, 2 * w, 2 * d, .06, 'madeira', y=.34, cor=cor)
        for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            u, v = x + a * (w * 1.45 + .32), z + b * (d * 1.45 + .32)
            s.caixa(u - .27, v - .27, .54, .54, .1, 'travesseiro', 'tecido', uvt='fit', cor=np.array((.95, .78, .35) if a else (.45, .62, .9)) * cor, bloq=False)
        for a, b in ((-.3, .2), (.25, -.25)):
            s.cil(x + a * w, z + b * d, .05, .08, 'madeira_clara', None, y=.4, n=8, corl=(.92, .94, .98), bloq=False, sombra=False)
        s.cil(x + .05, z + .1, .13, .05, None, 'madeira_clara', y=.4, n=10, r2=.18, bloq=False, sombra=False)
        for a, b in ((0, 0), (.09, .03), (-.07, .06), (.02, -.08)):
            s.cil(x + .05 + a, z + .1 + b, .05, .06, None, None, y=.43, n=6, r2=.03, cor=(1, .6, .12), bloq=False, sombra=False)
        s.caixa(x - .4 * w, z - .6 * d, .3, .2, .02, 'livro_aberto', 'paginas', y=.4, uvt='fit', bloq=False, sombra=False)
        if bloq:
            s.bloq(x - w * 1.45, z - d * 1.45, x + w * 1.45, z + d * 1.45)

    def p_tv(s, x, z, y, rot, e, bloq, cor, w=1., mov=True):
        """televisao virada para +z (rot par) ou +x"""
        w *= e[0]
        y0 = y
        if mov:
            a, b, l, d = s._base(x, z, w * 1.25, .55, rot, bloq)
            s.caixa(a, b, l, d, .42, 'madeira', 'gaveta', cor=cor, uv=(0, 0, 2 if l > d else 1, 1), bloq=False)
            s.filete(a, b, l, d, .423, 'madeira', cor)
            y0 = .42
        a, b, l, d = s._base(x, z, w, .1, rot, False)
        s.caixa(x - .14, z - .14, .28, .28, .03, 'metal_escuro', y=y0, bloq=False, sombra=False)
        s.caixa(a, b, l, d, w * .6, None, y=y0 + .07, cor=(.12, .12, .14), bloq=False, sombra=False)
        q = .04
        if l > d:
            s.quad('tela', (a + q, y0 + .07 + q, b + d + .005), (a + l - q, y0 + .07 + q, b + d + .005), (a + l - q, y0 + .07 + w * .6 - q, b + d + .005), (a + q, y0 + .07 + w * .6 - q, b + d + .005), (0, 0, 1), 'fit', lum=True)
        else:
            s.quad('tela', (a + l + .005, y0 + .07 + q, b + d - q), (a + l + .005, y0 + .07 + q, b + q), (a + l + .005, y0 + .07 + w * .6 - q, b + q), (a + l + .005, y0 + .07 + w * .6 - q, b + d - q), (1, 0, 0), 'fit', lum=True)

    def p_tv_grande(s, x, z, y, rot, e, bloq, cor):
        s.p_tv(x, z, y, rot, e, bloq, cor, 1.5, y < .1)

    def p_computador(s, x, z, y, rot, e, bloq, cor):
        """mesa de estudo com computador e cadeira; rot 1 ou 3: encostada no fundo z"""
        a, b, w, d = s._base(x, z, .7, 1.7, rot, bloq)
        s.bloco(a, b, w, d, .06, 'madeira', y=.6, cor=cor)
        if w > d:
            s.caixa(a + w - .45, b, .43, d - .06, .6, 'madeira', 'gaveta', cor=cor, uv=(0, 0, 1, 3), bloq=False, sombra=False)
            s.caixa(a + .02, b, .06, d - .06, .6, 'madeira', cor=np.array(cor) * .85, bloq=False, sombra=False)
            m = (a + .35, b + .1, .58, .06)
            s.quad('monitor', (m[0] + .03, .8, m[1] + .065), (m[0] + .55, .8, m[1] + .065), (m[0] + .55, 1.13, m[1] + .065), (m[0] + .03, 1.13, m[1] + .065), (0, 0, 1), 'fit', lum=True)
            s.caixa(a + .42, b + .36, .44, .19, .025, 'teclado', 'metal', y=.66, uvt='fit', bloq=False, sombra=False)
            s.cadeira(a + .45, b + d + .12, 3, 'estofado', (.3, .45, .85))
        else:
            s.caixa(a, b + .02, w - .06, .43, .6, 'madeira', 'gaveta', cor=cor, uv=(0, 0, 1, 3), bloq=False, sombra=False)
            s.caixa(a, b + d - .08, w - .06, .06, .6, 'madeira', cor=np.array(cor) * .85, bloq=False, sombra=False)
            m = (a + .1, b + .6, .06, .58)
            s.quad('monitor', (m[0] + .065, .8, m[1] + .55), (m[0] + .065, .8, m[1] + .03), (m[0] + .065, 1.13, m[1] + .03), (m[0] + .065, 1.13, m[1] + .55), (1, 0, 0), 'fit', lum=True)
            s.caixa(a + .36, b + .68, .19, .44, .025, 'teclado', 'metal', y=.66, uvt='fit', bloq=False, sombra=False)
            s.cadeira(a + w + .12, b + .65, 2, 'estofado', (.3, .45, .85))
        s.caixa(*m, .4, None, y=.77, cor=(.18, .2, .24), bloq=False, sombra=False)
        s.caixa(m[0] + m[2] / 2 - .1, m[1] + m[3] / 2 - .1, .2, .2, .02, 'metal_escuro', y=.66, bloq=False, sombra=False)

    def p_cama(s, x, z, y, rot, e, bloq, cor):
        """cama de casal com dossel baixo e criados-mudos"""
        s.cama(x - 1.7, z - 1.15, 3.3, 2.3, 'x', cor, 'madeira_escura')

    def p_armario_velho(s, x, z, y, rot, e, bloq, cor):
        cor = np.minimum(cor, 1) * (.85, .8, .76)
        x, z, w, d = s._base(x, z, .7 * e[0], 1.2 * e[2], rot, bloq)
        n = 2 if max(w, d) > 1 else 1
        s.caixa(x, z, w, d, 1.5 * e[1], 'madeira_velha', 'porta_madeira', cor=cor, corl=np.array(cor) * (.62, .58, .55), uv=(0, 0, n, 1), bloq=False)
        s.bloco(x - .04, z - .04, w + .08, d + .08, .08, 'madeira_velha', y=1.5 * e[1], cor=cor)

    # ---- blocos
    ALT = .034      # acima dos tapetes, para a sombra nao disputar com eles

    def somb(s, x0, z0, x1, z1, y=0, f=.38, b=.3):
        """sombra macia no chao, embaixo e em volta da base"""
        y += s.ALT
        q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        o = [(x0 - b * .6, z0 - b * .6), (x1 + b, z0 - b * .6), (x1 + b, z1 + b * 1.4), (x0 - b * .6, z1 + b * 1.4)]
        T = [((q[0], q[1], q[2]), (1, 1, 1)), ((q[0], q[2], q[3]), (1, 1, 1))]
        for i in range(4):
            j = (i + 1) % 4
            T += [((q[i], o[i], o[j]), (1, 0, 0)), ((q[i], o[j], q[j]), (1, 0, 1))]
        s._sombra([[(p[0], y, p[1]) for p in tr] for tr, _ in T], [a for _, a in T], f)

    def _sombra(s, P, A, f):
        P, A = np.array(P, float), np.array(A, float)
        inv = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1] < 0
        P[inv], A[inv] = P[inv][:, ::-1], A[inv][:, ::-1]
        n = len(P)
        s._pos(('s', None, None), np.concatenate([P, np.zeros((n, 3, 2)), np.tile(UP, (n, 3, 1)), np.zeros((n, 3, 3)), A[..., None] * f], 2))

    def somb_oval(s, x, z, rx, rz=None, y=0, f=.4, n=14):
        """sombra redonda, mais comprida para o lado oposto da luz"""
        rz = rz or rx
        y += s.ALT
        an = np.linspace(0, 2 * np.pi, n + 1)
        r1 = [(x + rx * .5 * math.cos(a), y, z + rz * .5 * math.sin(a)) for a in an]
        r2 = [(x + rx * 1.06 * math.cos(a) - .05 * rx, y, z + rz * 1.12 * math.sin(a) + .08 * rz) for a in an]
        P, A = [], []
        for i in range(n):
            P += [[(x, y, z), r1[i + 1], r1[i]], [r1[i], r1[i + 1], r2[i + 1]], [r1[i], r2[i + 1], r2[i]]]
            A += [(1, .8, .8), (.8, .8, 0), (.8, 0, 0)]
        s._sombra(P, A, f)

    def caixa(s, x, z, w, d, h, topo, lado=None, y=0, cor=(1, 1, 1), corl=None, bloq=True, uv=None, uvt=None, esc=2., sombra=True, passo=None, ao=.75, topo_y=False, lum=False):
        """caixa apoiada em y com canto de tras em x, z. topo_y: da para andar em cima"""
        lado = topo if lado is None else lado
        corl = cor if corl is None else corl
        x1, z1, y1 = x + w, z + d, y + h
        s.quad(topo, (x, y1, z1), (x1, y1, z1), (x1, y1, z), (x, y1, z), UP, uvt, cor, esc=esc, passo=passo, lum=lum)
        s.quad(lado, (x1, y, z1), (x1, y, z), (x1, y1, z), (x1, y1, z1), (1, 0, 0), uv, corl, esc=esc, passo=passo, ao=(ao, 1), lum=lum)
        s.quad(lado, (x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1), (0, 0, 1), uv, corl, esc=esc, passo=passo, ao=(ao, 1), lum=lum)
        if topo_y:
            s.anda(x, z, x1, z1, 1, y1)
        elif bloq:
            s.bloq(x, z, x1, z1)
        if sombra and s.sombra and y < .05:
            s.somb(x, z, x1, z1, 0)

    def cil(s, x, z, r, h, topo, lado=None, y=0, n=12, r2=None, cor=(1, 1, 1), corl=None, bloq=True, esc=2., uvt=None, sombra=True, lum=False):
        r2 = r if r2 is None else r2
        lado = topo if lado is None else lado
        corl = cor if corl is None else corl
        a = np.linspace(0, 2 * np.pi, n + 1)
        c, k = np.cos(a), np.sin(a)
        e = TEX[s._t(lado)[0]][3] if s._t(lado)[0] in TEX else (esc, esc)
        et = TEX[s._t(topo)[0]][3][0] if s._t(topo)[0] in TEX else esc
        per = max(1, round(2 * np.pi * max(r, r2) / e[0]))
        P, V, N = [], [], []
        for i in range(n):
            j = i + 1
            p = [(x + r * c[i], y, z + r * k[i]), (x + r * c[j], y, z + r * k[j]), (x + r2 * c[j], y + h, z + r2 * k[j]), (x + r2 * c[i], y + h, z + r2 * k[i])]
            t = [(i / n * per, 0), (j / n * per, 0), (j / n * per, h / e[1]), (i / n * per, h / e[1])]
            m = [(c[i], 0, k[i]), (c[j], 0, k[j]), (c[j], 0, k[j]), (c[i], 0, k[i])]
            for q in ((0, 2, 1), (0, 3, 2)):
                P.append([p[f] for f in q]); V.append([t[f] for f in q]); N.append([m[f] for f in q])
        s.tris(lado, P, V, corl, suave=np.array(N, float), lum=lum)
        if topo and r2 > .02:
            P, V = [], []
            for i in range(n):
                P.append([(x, y + h, z), (x + r2 * c[i + 1], y + h, z + r2 * k[i + 1]), (x + r2 * c[i], y + h, z + r2 * k[i])])
                f = (lambda q, w: (.5 + q * .5, .5 - w * .5)) if uvt == 'fit' else (lambda q, w: (q * r2 / et, -w * r2 / et))
                V.append([f(0, 0), f(c[i + 1], k[i + 1]), f(c[i], k[i])])
            s.tris(topo, P, V, cor, lum=lum)
        if bloq:
            q = max(r, r2) * .85
            s.bloq(x - q, z - q, x + q, z + q)
        if sombra and s.sombra and y < .05:
            s.somb_oval(x, z, r * 1.45, y=0, f=.42)

    def chao(s, tex, x0=0, z0=0, x1=None, z1=None, y=0, esc=2., cor=(1, 1, 1), passo=1., anda=True, tipo='o', corm=(255,) * 4, uv=None, lum=False):
        x1 = s.w if x1 is None else x1
        z1 = s.d if z1 is None else z1
        tex, k, _ = s._t(tex, esc, True)
        cor = np.array(cor, float) * k
        s.quad(tex, (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), UP, uv, cor, tipo, esc, passo, corm=corm, lum=lum)
        if anda:
            s.anda(x0, z0, x1, z1, 1, y)

    def tapete(s, tex, x0, z0, x1, z1, y=.02, cor=(1, 1, 1), uv='fit', esc=1.):
        s.quad(tex, (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), UP, uv, cor, esc=esc, passo=2 if s.luzes else None)

    def parede(s, lado, tex, h, a=0, b=None, y=0, esc=2., cor=(1, 1, 1), p=0, passo=None, borda=True):
        """lado 'x': parede do fundo esquerdo (x = p, corre em z); 'z': fundo direito (z = p, corre em x)"""
        passo = passo or (1. if s.luzes else 2.)
        if lado == 'x':
            b = s.d if b is None else b
            s.quad(tex, (p, y, b), (p, y, a), (p, y + h, a), (p, y + h, b), (1, 0, 0), None, cor, esc=esc, passo=passo, ao=(.8, 1))
        else:
            b = s.w if b is None else b
            s.quad(tex, (a, y, p), (b, y, p), (b, y + h, p), (a, y + h, p), (0, 0, 1), None, cor, esc=esc, passo=passo, ao=(.8, 1))

    def faixa(s, lado, tex, y, h, a=0, b=None, prof=.06, esc=2., cor=(1, 1, 1), p=0, sombra=False):
        """rodape, viga ou moldura encostada na parede"""
        if lado == 'x':
            b = s.d if b is None else b
            s.caixa(p, a, prof, b - a, h, tex, y=y, esc=esc, cor=cor, bloq=False, sombra=False, ao=1)
        else:
            b = s.w if b is None else b
            s.caixa(a, p, b - a, prof, h, tex, y=y, esc=esc, cor=cor, bloq=False, sombra=False, ao=1)

    def quadro(s, lado, tex, c, y, w, h, p=.05, cor=(1, 1, 1), uv='fit', tipo='o', lum=False, moldura=None, corm=(255,) * 4):
        """imagem na parede, centrada em c, com a base em y"""
        a, b = c - w / 2, c + w / 2
        if moldura:
            m = .12
            s.faixa(lado, moldura, y - m, h + 2 * m, a - m, b + m, prof=p - .02 if p > .05 else .05)
            p = max(p, .06)
        if lado == 'x':
            s.quad(tex, (p, y, b), (p, y, a), (p, y + h, a), (p, y + h, b), (1, 0, 0), uv, cor, tipo, lum=lum, corm=corm)
        else:
            s.quad(tex, (a, y, p), (b, y, p), (b, y + h, p), (a, y + h, p), (0, 0, 1), uv, cor, tipo, lum=lum, corm=corm)

    # ---- casca
    def moldura(s, h=3.2, lados='xz', b=.5, fundo=1.2, saida=True, cor=.16):
        """as bordas pretas da maquete: alto das paredes, frente cortada e a passagem da saida"""
        W, D = s.w, s.d
        k = (0, 0, 0)
        g = (cor,) * 3

        def q(a, b_, c, d, n, c0, c1):
            a, b_, c, d = (np.array(p, float) for p in (a, b_, c, d))
            P = np.array([[a, b_, c], [a, c, d]])
            C = np.array([[c0, c0, c1], [c0, c1, c1]], float)
            if np.dot(np.cross(b_ - a, d - a), n) < 0:
                P, C = P[:, ::-1], C[:, ::-1]
            V = np.concatenate([P, np.zeros((2, 3, 2)), np.tile(np.array(n, float), (2, 3, 1)), C, np.ones((2, 3, 1))], 2)
            s._pos(('o', None, None), V)
        hx = h if 'x' in lados else 0
        hz = h if 'z' in lados else 0
        if hx:
            q((0, hx, D), (0, hx, 0), (-b, hx, -b), (-b, hx, D), (0, 1, 0), g, k)
            q((0, 0, D), (0, hx, D), (-b, hx, D), (-b, 0, D), (0, 0, 1), g, k)
        if hz:
            q((0, hz, 0), (W, hz, 0), (W, hz, -b), (-b, hz, -b), (0, 1, 0), g, k)
            q((W, 0, 0), (W, hz, 0), (W, hz, -b), (W, 0, -b), (1, 0, 0), g, k)
        # frente esquerda (z = D) e frente direita (x = W, com a passagem)
        x0 = -b if hx else 0
        q((x0, 0, D), (W, 0, D), (W + b, 0, D + b), (x0, 0, D + b), (0, 1, 0), g, k)
        q((x0, 0, D + b), (W + b, 0, D + b), (W + b, -fundo, D + b), (x0, -fundo, D + b), (0, 0, 1), g, k)
        z0 = -b if hz else 0
        P0, P1 = s.pz - PORTA[1], s.pz + PORTA[1]
        tr = [(z0, P0), (P1, D)] if saida else [(z0, D)]
        for a, c in tr:
            if c - a < .05:
                continue
            q((W, 0, a), (W, 0, c), (W + b, 0, c + (b if c == D else 0)), (W + b, 0, a), (0, 1, 0), g, k)
            q((W + b, 0, a), (W + b, 0, c + (b if c == D else 0)), (W + b, -fundo, c + (b if c == D else 0)), (W + b, -fundo, a), (1, 0, 0), g, k)
        if saida:
            f = W + 1.
            q((W + b, 0, P1), (f, 0, P1), (f + b, 0, P1 + b), (W + b, 0, P1 + b), (0, 1, 0), g, k)
            q((W + b, 0, P1 + b), (f + b, 0, P1 + b), (f + b, -fundo, P1 + b), (W + b, -fundo, P1 + b), (0, 0, 1), g, k)
            q((f, 0, P0 - b), (f, 0, P1), (f + b, 0, P1 + b), (f + b, 0, P0 - b), (0, 1, 0), g, k)
            q((f + b, 0, P0 - b), (f + b, 0, P1 + b), (f + b, -fundo, P1 + b), (f + b, -fundo, P0 - b), (1, 0, 0), g, k)
            q((W + b, 0, P0), (f, 0, P0), (f, 0, P0 - b), (W + b, 0, P0 - b), (0, 1, 0), g, k)

    # ---- moveis feitos com as texturas do jogo
    def degraus(s, x, z, w, d, h, n, eixo, tex, cor=(1, 1, 1), sobe=-1, y=0):
        """escada andavel. eixo x ou z; sobe = -1: a parte alta fica no lado menor do eixo"""
        for i in range(n):
            hh = h * (i + 1) / n
            k = n - 1 - i if sobe < 0 else i
            j = i if sobe > 0 else n - 1 - i
            if eixo == 'x':
                s.caixa(x + w * j / n, z, w / n, d, hh, tex, y=y, cor=cor, bloq=False, sombra=False, esc=1.5, ao=.7)
            else:
                s.caixa(x, z + d * j / n, w, d / n, hh, tex, y=y, cor=cor, bloq=False, sombra=False, esc=1.5, ao=.7)
        a, b = (y, y + h) if sobe > 0 else (y + h, y)
        s.rampa(x, z, x + w, z + d, a, b, eixo)

    def pedra(s, x, z, r=.5, h=None, tex='rocha', cor=(1, 1, 1), y=0, bloq=True, n=7, musgo=0.):
        """pedra gasta: esfera cortada por planos, com as normais suaves e a base escura"""
        h = r * 1.1 if h is None else h
        R = s.R
        V, F = _domo(*((13, 5) if r > 1.1 else (10, 4) if r > .6 else (7, 3) if r > .3 else (6, 2)))
        V = V.copy()
        g = R.random() * 6.28
        for _ in range(9):
            a, e = R.uniform(0, 6.28), R.uniform(-.25, 1.1)
            d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)])
            k = V @ d
            c = R.uniform(.62, .9)
            V -= np.maximum(k - c, 0)[:, None] * d * .88
        V *= (1 + .07 * np.sin(V[:, 0] * 5 + g) * np.cos(V[:, 2] * 4.3 + g * 2) + .05 * np.sin(V[:, 1] * 7 + g))[:, None]
        V[:, 1] = np.maximum(V[:, 1], -.42) + .42
        V *= np.array([r * 1.08, h / V[:, 1].max(), r * 1.08])
        P = V[F]
        N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        vn = np.zeros_like(V)
        for k in range(3):
            np.add.at(vn, F[:, k], N)
        vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-9
        nf = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)
        S = vn[F] * .8 + nf[:, None] * .2
        S /= np.linalg.norm(S, axis=2)[..., None] + 1e-9
        eixo = np.abs(vn[F].sum(1)).argmax(1)
        W = P + np.array([x * 1.7, 0, z * 1.7])
        uv = np.where((eixo == 0)[:, None, None], W[..., [2, 1]], np.where((eixo == 1)[:, None, None], W[..., [0, 2]], W[..., [0, 1]])) / 2.6
        k = .52 + .48 * np.clip(P[..., 1] / (h * .55 + 1e-6), 0, 1)
        C = np.array(cor, float) * k[..., None]
        if musgo:
            m = np.clip((S[..., 1] - .45) * 2.2, 0, 1)[..., None] * musgo
            C = C * (1 - m) + C * np.array([.62, .92, .42]) * m
        if tex != 'rocha_vulcao' and tex not in ('19_01_wall_k', '19_01_imen'):
            tex = 'rocha_p'
        # as faces de baixo nunca aparecem
        ok = nf[:, 1] > -.35
        s.tris(tex, (P + np.array([x, y, z]))[ok], uv[ok], C[ok], suave=S[ok])
        if bloq:
            q = r * .92
            s.bloq(x - q, z - q, x + q, z + q)
        if -.05 < y < .05 and s.sombra:
            if r > .16:
                s.somb_oval(x, z, r * 1.5, y=y, f=.48, n=7 if r < .6 else 10)

    def rocha(s, lado, h, a=0, b=None, tex='19_01_wall', cor=(1, 1, 1), p=0, fundo=1., passo=.85, y=0, topo=None, cort=(1, 1, 1), irr=.45, incl=.5, esc=2.6, borda=True):
        """paredao de pedra no fundo x ou z, com saliencias e reentrancias suaves. topo: o que ha em cima"""
        b = (s.d if lado == 'x' else s.w) if b is None else b
        nx = max(3, round((b - a) / passo))
        ny = max(3, round(h / passo))
        sem = nx * 31 + ny + (lado == 'x') * 7
        t = np.linspace(a, b, nx + 1)
        v = np.linspace(0, 1, ny + 1)
        T, W = np.meshgrid(t, v)
        n1, n2 = _suave2(T / 2.6, W * h / 5.2, sem), _suave2(T / 1.05, W * h / 1.7, sem + 1)
        D = (n1 - .5) * 2.3 * irr + (n2 - .5) * 1.05 * irr
        D *= np.minimum(1, .35 + W * 2.2)
        G = np.zeros((ny + 1, nx + 1, 3))
        q = p - incl * W + D * .8 - irr * .35
        q += max(0, p + .08 - q[0].min()) * (1 - W) ** 2      # o pe sempre encosta no chao
        if a <= 0:                       # fecha o canto
            T = T.copy()
            T[:, 0] = -(incl * v + irr * 1.6)
        yy = y + W * h
        yy[-1] += (n1[-1] - .5) * .5
        G[..., 1] = yy
        G[..., 0], G[..., 2] = (q, T) if lado == 'x' else (T, q)
        gu, gv = np.gradient(G, axis=1), np.gradient(G, axis=0)
        N = np.cross(gu, gv)
        N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9
        if N[..., 0 if lado == 'x' else 2].mean() < 0:
            N = -N
        oc = np.clip(.86 + D / (irr + 1e-6) * .26, .55, 1.1) * (.6 + .4 * np.minimum(1, W * h / 1.4))
        P, V, C, S = [], [], [], []
        for j in range(ny):
            for i in range(nx):
                I = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
                for f in ((0, 1, 2), (0, 2, 3)) if lado == 'z' else ((0, 2, 1), (0, 3, 2)):
                    P.append([G[I[k]] for k in f])
                    V.append([(T[I[k]] / esc, W[I[k]] * h / esc) for k in f])
                    C.append([np.array(cor, float) * oc[I[k]] for k in f])
                    S.append([N[I[k]] for k in f])
        s.tris(tex, P, V, np.array(C), suave=np.array(S))
        if topo:
            P, V = [], []
            ax = 0 if lado == 'x' else 2
            for i in range(nx):
                u, r = G[ny, i], G[ny, i + 1]
                w, z = u.copy(), r.copy()
                w[ax] = z[ax] = p - incl - fundo - irr
                for f in ((u, r, z), (u, z, w)):
                    f = [np.array(k) for k in f]
                    if np.cross(f[1] - f[0], f[2] - f[0])[1] < 0:
                        f = f[::-1]
                    P.append(f); V.append([(k[0] / 2, -k[2] / 2) for k in f])
            s.tris(topo, P, V, cort)
            if s._t(topo)[0] == 'grama':         # a grama que cai pela beira
                for i in range(nx):
                    u, r = G[ny, i], G[ny, i + 1]
                    o = np.array([.07, 0, 0] if lado == 'x' else [0, 0, .07])
                    b0, b1 = u + o - UP * .42, r + o - UP * .42
                    n = (1, .6, 0) if lado == 'x' else (0, .6, 1)
                    s.quad('beiral', b0, b1, r + o + UP * .02, u + o + UP * .02, n, (i * passo / 1.6, 0, (i + 1) * passo / 1.6, 1), cort, 'c')

    def pilar_quad(s, x, z, l=.5, h=3.2, tex='16_01_wall_renga', cor=(1, 1, 1), bloq=True):
        s.caixa(x, z, l, l, h, tex, cor=cor, esc=1.5, passo=1.2 if s.luzes else None)

    def arco(s, lado, c, w=1.6, h=2.4, tex='16_01_wall_renga', cor=(1, 1, 1), escuro=(.03, .03, .04), p=0.02, vao=None):
        """passagem em arco na parede"""
        k = .28
        s.quadro(lado, vao, c, 0, w, h - .2, p + .02, escuro, uv=None)
        for q in (c - w / 2 - k, c + w / 2):
            if lado == 'x':
                s.caixa(p, q, .3, k, h, tex, cor=cor, esc=1., bloq=False, sombra=False)
            else:
                s.caixa(q, p, k, .3, h, tex, cor=cor, esc=1., bloq=False, sombra=False)
        if lado == 'x':
            s.caixa(p, c - w / 2 - k, .34, w + 2 * k, .35, tex, y=h - .1, cor=cor, esc=1., bloq=False, sombra=False)
        else:
            s.caixa(c - w / 2 - k, p, w + 2 * k, .34, .35, tex, y=h - .1, cor=cor, esc=1., bloq=False, sombra=False)

    # ---- moveis
    def filete(s, x, z, w, d, y, tex, cor=(1, 1, 1), e=.02):
        """fio claro nas quinas da frente de um tampo: e o que da acabamento ao movel"""
        k = np.minimum(np.array(cor, float) * 1.45 + .04, 1)
        s.quad(tex, (x, y, z + d), (x + w, y, z + d), (x + w, y, z + d - e), (x, y, z + d - e), UP, None, k)
        s.quad(tex, (x + w - e, y, z + d), (x + w, y, z + d), (x + w, y, z), (x + w - e, y, z), UP, None, k)

    def bloco(s, x, z, w, d, h, tex, lado=None, y=0, cor=(1, 1, 1), corl=None, sombra=False, bloq=False, uv=None, uvt=None, ao=.75, fio=True):
        """caixa de movel com o fio claro nas quinas de cima"""
        s.caixa(x, z, w, d, h, tex, lado, y, cor, corl, bloq, uv, uvt, sombra=sombra, ao=ao)
        if fio:
            s.filete(x, z, w, d, y + h + .003, tex, cor)

    def mesa(s, x, z, w=1.4, d=.9, h=.62, tex='madeira', cor=(1, 1, 1)):
        tex, k, _ = s._t(tex)
        cor = np.array(cor, float) * k
        t = .06
        for a, b in ((x + .06, z + .06), (x + w - .16, z + .06), (x + .06, z + d - .16), (x + w - .16, z + d - .16)):
            s.caixa(a, b, .1, .1, h - t, tex, cor=cor * .8, bloq=False, sombra=False)
        s.caixa(x + .08, z + .08, w - .16, d - .16, .1, tex, y=h - t - .1, cor=cor * .72, bloq=False, sombra=False)
        s.bloco(x, z, w, d, t, tex, y=h - t, cor=cor, ao=.9)
        s.bloq(x, z, x + w, z + d)
        s.somb(x, z, x + w, z + d, f=.45)

    def cadeira(s, x, z, dir_=0, tex='madeira', cor=(1, 1, 1), t=.42, almofada=(.72, .25, .25)):
        """dir_: 0 olha para +x, 1 para +z, 2 para -x, 3 para -z"""
        tex, k, _ = s._t(tex)
        cor = np.array(cor, float) * k
        estof = tex in ('estofado', 'couro', 'tecido')
        mad, cm = ('madeira_escura', np.array((1.25, 1.05, .9))) if estof else (tex, cor)
        g = .045
        for a, b in ((x + .01, z + .01), (x + t - g - .01, z + .01), (x + .01, z + t - g - .01), (x + t - g - .01, z + t - g - .01)):
            s.caixa(a, b, g, g, .3, mad, cor=cm * .8, bloq=False, sombra=False)
        s.caixa(x, z, t, t, .055, mad, y=.28, cor=cm, bloq=False, sombra=False)
        s.fofo(x + .02, z + .02, t - .04, t - .04, .335, .085, tex if estof else 'tecido', cor if estof else almofada)
        # encosto: painel curvo, com as costas de madeira e o topo arredondado
        n, H, e = 3, .56, .05
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            f = lambda u: -.055 * (1 - (2 * u - 1) ** 2)            # arqueado para tras
            h = lambda u: H - .05 * abs(2 * u - 1) ** 2.5
            p = lambda u, b, y: {0: (x + b + f(u) + .02, y, z + u * t), 1: (x + u * t, y, z + b + f(u) + .02), 2: (x + t - b - f(u) - .02, y, z + u * t), 3: (x + u * t, y, z + t - b - f(u) - .02)}[dir_]
            m = (2 * (u0 + u1) / 2 - 1) * .42
            nf = {0: (1, .05, -m), 1: (-m, .05, 1), 2: (-1, .05, -m), 3: (-m, .05, -1)}[dir_]
            frente = dir_ in (0, 1)
            y0, y1a, y1b = .32, .32 + h(u0), .32 + h(u1)
            q = e if frente else 0.
            N = nf if frente else tuple(-v for v in nf)
            fc = (cor if estof else cm * 1.05) if frente else cm
            ft = (tex if estof else mad) if frente else mad
            A, B, C, D = p(u0, q, y0), p(u1, q, y0), p(u1, q, y1b), p(u0, q, y1a)
            s.quad(ft, A, B, C, D, N, (u0, 0, u1, 1.1) if estof and frente else None, fc, ao=(.72, 1.06))
            s.quad(mad, p(u0, 0, y1a), p(u1, 0, y1b), p(u1, e, y1b), p(u0, e, y1a), UP, None, cm * 1.25)
        a, b = p(1, 0, 0), p(1, e, 0)
        s.quad(mad, (a[0], .32, a[2]), (b[0], .32, b[2]), (b[0], .32 + H - .05, b[2]), (a[0], .32 + H - .05, a[2]), (0, 0, 1) if dir_ in (0, 2) else (1, 0, 0), None, cm)
        s.bloq(x, z, x + t, z + t)
        s.somb(x, z, x + t, z + t, f=.3, b=.13)

    def fofo(s, x, z, w, d, y, h, tex, cor=(1, 1, 1), uv='fit'):
        """almofada: caixa de quinas chanfradas"""
        b = min(w, d) * .16
        c = np.array(cor, float)
        s.quad(tex, (x + b, y + h, z + d - b), (x + w - b, y + h, z + d - b), (x + w - b, y + h, z + b), (x + b, y + h, z + b), UP, uv, c)
        m = y + h * .5
        s.quad(tex, (x + b * .3, m, z + d), (x + w, m, z + d), (x + w - b, y + h, z + d - b), (x + b, y + h, z + d - b), (0, .7, .7), (0, 0, 1, .15), c)
        s.quad(tex, (x + w, m, z + d), (x + w, m, z + b * .3), (x + w - b, y + h, z + b), (x + w - b, y + h, z + d - b), (.7, .7, 0), (0, 0, 1, .15), c)
        s.quad(tex, (x, y, z + d), (x + w, y, z + d), (x + w, m, z + d), (x, m, z + d), (0, 0, 1), (0, 0, 1, .15), c * .85)
        s.quad(tex, (x + w, y, z + d), (x + w, y, z), (x + w, m, z), (x + w, m, z + d), (1, 0, 0), (0, 0, 1, .15), c * .85)

    def disco(s, x, z, y, aneis, tex=None, n=14, cor=(1, 1, 1)):
        """pratos e tampos: aneis = [(raio, altura, tom)] de dentro para fora"""
        P, V, C = [], [], []
        cor = np.array(cor, float)
        for (r0, h0, c0), (r1, h1, c1) in zip(aneis, aneis[1:]):
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                f = lambda r, h, t: (x + r * math.cos(t), y + h, z + r * math.sin(t))
                q = [(f(r0, h0, a), c0), (f(r0, h0, b), c0), (f(r1, h1, b), c1), (f(r1, h1, a), c1)]
                for k in ((0, 1, 2), (0, 2, 3)):
                    if r0 < 1e-6 and k == (0, 1, 2):
                        continue
                    k = k if np.cross(np.subtract(q[k[1]][0], q[k[0]][0]), np.subtract(q[k[2]][0], q[k[0]][0]))[1] > 0 else k[::-1]
                    P.append([q[j][0] for j in k]); C.append([np.multiply(cor, q[j][1]) for j in k]); V.append([(q[j][0][0], q[j][0][2]) for j in k])
        s.tris(tex, P, V, np.array(C), suave=np.tile(UP, (len(P), 3, 1)))

    def banco(s, x, z, w, d, tex='madeira', h=.38, cor=(1, 1, 1)):
        tex, k, _ = s._t(tex)
        cor = np.array(cor, float) * k
        if tex in ('estofado', 'couro', 'tecido'):
            s.caixa(x + .04, z + .04, w - .08, d - .08, .12, 'metal', cor=(.6, .62, .66), bloq=False, sombra=False)
            s.bloco(x, z, w, d, h - .12, tex, y=.12, cor=cor)
        else:
            for q in (.08, .86):
                if w > d:
                    s.caixa(x + q * w, z + .04, .09, d - .08, h - .07, tex, cor=cor * .8, bloq=False, sombra=False)
                else:
                    s.caixa(x + .04, z + q * d, w - .08, .09, h - .07, tex, cor=cor * .8, bloq=False, sombra=False)
            n = 3
            for i in range(n):
                if w > d:
                    s.caixa(x, z + d * i / n + .01, w, d / n - .02, .07, tex, y=h - .07, cor=cor, bloq=False, sombra=False)
                else:
                    s.caixa(x + w * i / n + .01, z, w / n - .02, d, .07, tex, y=h - .07, cor=cor, bloq=False, sombra=False)
        s.bloq(x, z, x + w, z + d)
        s.somb(x, z, x + w, z + d, f=.4)

    def estante(s, x, z, lado='z', w=1.6, h=2.1, p=.42, cor=(1, 1, 1), mad='madeira', cheia=1.):
        """estante com fundo, prateleiras e livros recuados. 'x' olha para +x, 'z' olha para +z"""
        mad, k, _ = s._t(mad)
        cor = np.array(cor, float) * k
        W, D = (p, w) if lado == 'x' else (w, p)
        e, rec = .07, .13

        def cx(a, b, y, l, hh, pr, c=1., t=mad, fio=False):
            """a = posicao ao longo, b = recuo a partir das costas"""
            q = (x + b, z + a, pr, l) if lado == 'x' else (x + a, z + b, l, pr)
            s.caixa(*q, hh, t, y=y, cor=cor * c, bloq=False, sombra=False)
            if fio:
                s.filete(*q, y + hh + .003, t, cor * c)
        for a in (0, w - e):
            cx(a, 0, 0, e, h, p, .95)
        cx(0, 0, 0, w, .1, p, .8)
        cx(-.04, 0, h, w + .08, .09, p + .05, 1.05, fio=True)
        n = max(2, round(h / .5))
        v = (h - .1) / n
        f = p - rec
        for i in range(n):
            y0 = .1 + i * v
            if i:
                cx(e, 0, y0 - .045, w - 2 * e, .045, p - .02, 1.12)
            u = s.R.random()
            t = ('livros_a', 'livros_b')[(i + s.R.randrange(2)) % 2]
            L = w - 2 * e
            m = L if s.R.random() < cheia else L * s.R.uniform(.25, .75)
            hh = v - .045 - s.R.uniform(.05, .11)
            br = 1.12 + .1 * s.R.random()

            def face(t, q0, q1, yy, h2, uv, c, off):
                if lado == 'x':
                    X = x + off
                    s.quad(t, (X, yy, z + q1), (X, yy, z + q0), (X, yy + h2, z + q0), (X, yy + h2, z + q1), (1, 0, 0), uv, c, ao=(1, 1))
                else:
                    Z = z + off
                    s.quad(t, (x + q0, yy, Z), (x + q1, yy, Z), (x + q1, yy + h2, Z), (x + q0, yy + h2, Z), (0, 0, 1), uv, c, ao=(1, 1))
            face(None, e, w - e, y0, v - .045, 'fit', (.10, .065, .045), .06)
            face(t, e, e + m, y0, hh, (u, 0, u + m / 1.6, 1), (br * 1.05,) * 3 if lado == 'x' else (br * 1.45,) * 3, f)
            if m < L - .3:
                for q in range(3):
                    c = s.R.choice(((.6, .2, .2), (.2, .35, .6), (.7, .6, .35), (.25, .45, .3)))
                    cx(e + m + .05, .06, y0 + q * .055, .26, .05, p - .2, 1, 'capa')
                    s.g[('o', 'capa', None)][-1][:, :, 8:11] *= np.array(c) / np.maximum(cor, .3)
        s.bloq(x, z, x + W, z + D)
        if s.sombra:
            s.somb(x, z, x + W, z + D, 0)

    def cama(s, x, z, w=2.1, d=1.1, lado='x', col=(.62, .72, .95), mad='madeira_escura', lencol='lencol'):
        """cama com cabeceira, colcha dobrada e travesseiro; cabeceira encostada na parede x ou z"""
        mad, k, _ = s._t(mad)
        lencol, k2, _ = s._t(lencol)
        k = np.array(k, float)
        col = np.array(col, float) * k2

        def cx(a, b, y, l, m, h, t, c=(1, 1, 1), fio=False, uvt=None):
            """a ao longo da cama, b na largura"""
            q = (x + a, z + b, l, m) if lado == 'x' else (x + b, z + a, m, l)
            s.caixa(*q, h, t, y=y, cor=c, bloq=False, sombra=False, uvt=uvt, ao=.8)
            if fio:
                s.filete(*q, y + h + .003, t, c)
        for a in (0, w - .1):
            for b in (0, d - .1):
                cx(a, b, 0, .1, .1, .14, mad, k * .7)
        cx(0, 0, .12, w, d, .18, mad, k, True)
        cx(.05, .04, .3, w - .1, d - .08, .13, 'tecido', (.97, .97, 1))
        cx(.62, .0, .33, w - .66, d, .14, lencol, col, True)
        cx(.62, -.005, .47, .2, d + .01, .025, 'tecido', (1, 1, 1))
        cx(.0, 0, .12, .09, d, .86, mad, k, True)
        cx(.0, -.04, .96, .12, d + .08, .06, mad, k * 1.1, True)
        cx(w - .05, 0, .12, .07, d, .42, mad, k, True)
        n = 2 if d > 1.45 else 1
        for i in range(n):
            l = (d - .2) / n
            cx(.15, .1 + i * l + .04, .43, .4, l - .08, .11, 'travesseiro', uvt='fit')
        W, D = (w, d) if lado == 'x' else (d, w)
        s.bloq(x, z, x + W, z + D)
        s.somb(x, z, x + W, z + D, f=.45)

    def sofa(s, x, z, w=2., dir_=1, tex='estofado', cor=(1, 1, 1)):
        """dir_ 1: de costas para z menor, olha para +z; 0: olha para +x; 2: -x; 3: -z"""
        tex, k, _ = s._t(tex)
        cor = np.array(cor, float) * k

        def cx(a, b, y, l, m, h, t=tex, c=1., fio=True):
            q = ((x + b, z + a, m, l), (x + a, z + b, l, m), (x + .85 - b - m, z + a, m, l), (x + a, z + .85 - b - m, l, m))[dir_]
            s.caixa(*q, h, t, y=y, cor=cor * c if t == tex else (.45, .32, .25), bloq=False, sombra=False)
            if fio:
                s.filete(*q, y + h + .003, t, cor * c)
        for a in (.05, w - .15):
            for b in (.05, .7):
                cx(a, b, 0, .1, .1, .1, 'madeira_escura', fio=False)
        cx(0, 0, .09, w, .85, .19, c=.85, fio=False)
        cx(0, 0, .28, w, .24, .56)
        n = max(1, round((w - .36) / .8))
        l = (w - .36) / n
        for i in range(n):
            cx(.18 + i * l + .012, .24, .28, l - .024, .62, .13, c=1.08)
        for a in (0, w - .18):
            cx(a, 0, .28, .18, .85, .27, c=.96)
        W, D = (w, .85) if dir_ % 2 else (.85, w)
        s.bloq(x, z, x + W, z + D)
        s.somb(x, z, x + W, z + D, f=.42)

    def coluna(s, x, z, r=.32, h=3.2, tex='pedra_lisa', cor=(1, 1, 1), n=14):
        """coluna com base, fuste canelado e capitel"""
        tex, k, _ = s._t(tex)
        cor = np.array(cor, float) * k
        s.bloco(x - r * 1.4, z - r * 1.4, r * 2.8, r * 2.8, .16, tex, cor=cor, sombra=True, bloq=True)
        s.cil(x, z, r * 1.25, .1, None, tex, y=.16, r2=r * 1.02, n=n, cor=cor * 1.05, bloq=False, sombra=False)
        a = np.linspace(0, 2 * np.pi, 2 * n + 1)
        R = np.where(np.arange(2 * n + 1) % 2 == 0, r, r * .93)
        P, V, C = [], [], []
        y0, y1 = .26, h - .34
        for i in range(2 * n):
            c0, s0, c1, s1 = math.cos(a[i]), math.sin(a[i]), math.cos(a[i + 1]), math.sin(a[i + 1])
            if (c0 + s0) + (c1 + s1) < -.4:        # as costas nunca aparecem
                continue
            p = [(x + R[i] * c0, y0, z + R[i] * s0), (x + R[i + 1] * c1, y0, z + R[i + 1] * s1), (x + R[i + 1] * .9 * c1, y1, z + R[i + 1] * .9 * s1), (x + R[i] * .9 * c0, y1, z + R[i] * .9 * s0)]
            t = [(i * .12, 0), (i * .12 + .12, 0), (i * .12 + .12, h), (i * .12, h)]
            for q in ((0, 2, 1), (0, 3, 2)):
                P.append([p[f] for f in q]); V.append([t[f] for f in q]); C.append([cor * (1.08 if f % 3 == 0 and i % 2 == 0 or f % 3 and i % 2 else .8) for f in q])
        s.tris(tex, P, V, np.array(C))
        s.cil(x, z, r * .92, .16, None, tex, y=h - .34, r2=r * 1.25, n=n, cor=cor * 1.05, bloq=False, sombra=False)
        s.bloco(x - r * 1.4, z - r * 1.4, r * 2.8, r * 2.8, .18, tex, y=h - .18, cor=cor)

    # ---- luz
    def placa(s, tex, x, y, z, w, h, cor=(1, 1, 1), tipo='c', uv=(0, 0, 1, 1), giro=0., alfa=1., pe=True, corp=None):
        """figura de frente para a camera; y = pe da figura (ou o centro, com pe=False)"""
        e = np.array([1, 0, -1]) / 2 ** .5
        u = np.array([0, 1., 0]) if pe else np.array([-1, 2, -1]) / 6 ** .5
        c, k = math.cos(giro), math.sin(giro)
        p = np.array([x, y, z], float)
        if tipo == 'c' and pe:       # duas copas na mesma distancia da camera se misturam em listras
            while any(abs(x + z - a) < .028 and abs(x - z - b) < (w + v) * .7 for a, b, v in s.placas):
                x, z = x + .015, z + .015
            s.placas.append((x + z, x - z, w))
            p = np.array([x, y, z], float)
        if pe:
            p = p + u * h / 2
        Q = []
        for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
            a, b = a * w, b * h
            Q.append(p + e * (a * c - b * k) + u * (a * k + b * c))
        t = [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]
        cb = np.array(cor if corp is None else corp, float)
        cor = np.array(cor, float)
        V = [[*Q[i], *t[i], 0, 1, 0, *np.clip(cb if i < 2 else cor, 0, 1), alfa] for q in ((0, 1, 2), (0, 2, 3)) for i in q]
        s._pos((tipo, tex, None), np.array(V, float).reshape(2, 3, 12), False)

    def brilho(s, x, y, z, r, cor, forca=230):
        """halo de luz virado para a camera"""
        k = np.array(cor[:3], float) / 255 * forca / 255
        o = min(r, 1.) * .55                             # adiante do objeto, senao a chama recorta o halo
        s.placa('halo', x + o, y + o, z + o, 2.3 * r, 2.3 * r, np.minimum(k * 1.1, 1), 'h', pe=False)

    def vapor(s, x, y, z, r, cor=(190, 205, 215), forca=70):
        s.placa('fumaca', x, y, z, 2.4 * r, 2 * r, np.array(cor, float) / 255 * forca / 255, 'h', pe=False)

    def chama(s, x, y, z, h=.5, cor=(1, 1, 1), brilho=True):
        """labareda com transparencia; o clarao em volta e fraco, para nao estourar"""
        c = np.array(cor, float)
        q = s.R.choice((0, 1))
        s.placa('chama', x, y - .02 * h, z, h * .62, h * 1.12, c, 'f', uv=(q, 0, 1 - q, 1))
        if h > .6:
            for d, k in ((-.17, .66), (.19, .58)):
                q = 1 - q
                s.placa('chama', x + d * h + .05, y - .02 * h, z - d * h + .05, h * .42, h * k, c, 'f', uv=(q, 0, 1 - q, 1))
        if brilho:
            s.brilho(x, y + h * .42, z, h * 1.25, tuple(int(a * b) for a, b in zip(c, (255, 150, 70))), 62)

    def clarao(s, x, z, r, cor=(255, 150, 70), y=.05, forca=70):
        """luz quente espalhada no chao em volta de um fogo ou lampada"""
        k = np.array(cor, float) / 255 * forca / 255
        s.quad('halo', (x - r, y, z + r), (x + r, y, z + r), (x + r, y, z - r), (x - r, y, z - r), UP, 'fit', k, 'h', lum=True)

    def tocha(s, x, y, z, cor=(1, .55, .15), luz=4.5, forca=.9, suporte='madeira_escura'):
        """tocha com aro de ferro"""
        s.caixa(x - .05, z - .05, .1, .1, .1, 'metal_escuro', y=y - .42, bloq=False, sombra=False)
        s.cil(x, z, .035, .5, None, suporte, y=y - .5, n=6, r2=.07, bloq=False, sombra=False)
        s.cil(x, z, .08, .1, None, 'metal_escuro', y=y - .06, n=8, r2=.12, bloq=False, sombra=False)
        q = max(cor)
        verde = cor[0] < .75 * q
        s.chama(x, y, z, .55, tuple(c / q for c in cor) if verde else (1, 1, 1))

    def janela(s, lado, c, y=1.0, w=1.4, h=1.2, tex='janela_dia', clarao=True, cor=(1, 1, 1), marco='madeira_escura', cort=None):
        """janela com marco saliente, peitoril, luz no chao e cortinas (cort = cor do pano)"""
        tex, k, _ = s._t(tex)
        n = max(1, round(w / h / 1.05)) if tex in ('janela_dia', 'janela_noite', 'janela_quebrada') else 1
        a, b = c - w / 2, c + w / 2
        e = .1
        s.quadro(lado, tex, c, y, w, h, .05, np.array(cor) * k, (0, 0, n, 1), lum=True)
        for q in (a - e, b):
            s.faixa(lado, marco, y - .02, h + .04, q, q + e, prof=.13)
        s.faixa(lado, marco, y + h, e, a - e, b + e, prof=.15)
        s.faixa(lado, marco, y - e, e, a - e - .08, b + e + .08, prof=.22, cor=(1.12,) * 3)
        if cort is not None:
            q = min(.45, w * .24)
            for u, v in ((a - .16, a - .16 + q), (b + .16 - q, b + .16)):
                s.quadro(lado, 'cortina', (u + v) / 2, max(.12, y - .4), v - u, y + h + .16 - max(.12, y - .4), .19, cort, (0, 0, max(1, round(q / .4)) * .5, 1))
            s.faixa(lado, 'ouro', y + h + .14, .05, a - .3, b + .3, prof=.23)
        if clarao and tex == 'janela_dia':
            q = (255, 238, 196, 255)
            k = .34
            q = tuple(int(v * k) for v in q[:3]) + (255,)
            if lado == 'x':
                s.quad('facho', (.35, .016, b + .5), (.35, .016, a + .5), (3., .016, a + 1.1), (3., .016, b + 1.1), UP, 'fit', tipo='a', corm=q)
            else:
                s.quad('facho', (a + .5, .016, .35), (b + .5, .016, .35), (b + 1.1, .016, 3.), (a + 1.1, .016, 3.), UP, 'fit', tipo='a', corm=q)

    def porta(s, lado, c, tex='porta_tec', w=1.1, h=2., marco='madeira_escura', cor=(1, 1, 1), uv='fit'):
        """porta com batentes salientes e soleira"""
        a, b = c - w / 2, c + w / 2
        e = .13
        s.quadro(lado, tex, c, 0, w, h, .05, cor, uv)
        for q in (a - e, b):
            s.faixa(lado, marco, 0, h, q, q + e, prof=.14)
        s.faixa(lado, marco, h, .15, a - e - .04, b + e + .04, prof=.18, cor=(1.1,) * 3)
        s.faixa(lado, marco, 0, .03, a - e, b + e, prof=.3, cor=(.9,) * 3)

    # ---- casca da sala
    def lambri(s, h=.9, tex='lambri', cor=(1, 1, 1), lados='xz', capa=None):
        """painel na parte de baixo das paredes, com friso"""
        for l in lados:
            L = s.d if l == 'x' else s.w
            n = max(1, round(L / h))
            if l == 'x':
                s.quad(tex, (.035, .12, L), (.035, .12, 0), (.035, h, 0), (.035, h, L), (1, 0, 0), (0, 0, n, 1), cor, passo=1.5, ao=(.8, 1))
            else:
                s.quad(tex, (0, .12, .035), (L, .12, .035), (L, h, .035), (0, h, .035), (0, 0, 1), (0, 0, n, 1), np.array(cor) * 1.25, passo=1.5, ao=(.8, 1))
            s.faixa(l, capa or tex, h, .07, prof=.09, cor=np.array(cor) * 1.15)
            s.faixa(l, capa or tex, 0, .14, prof=.08, cor=np.array(cor) * .8)

    def sala(s, piso, par, h=3.2, escp=2., escw=2., corp=(1, 1, 1), corw=(1, 1, 1), rodape=None, teto=None):
        s.canto = 'xz'
        s.chao(piso, esc=escp, cor=corp)
        s.canto = ''
        s.parede('x', par, h, esc=escw, cor=corw)
        s.parede('z', par, h, esc=escw, cor=corw)
        if rodape:
            s.faixa('x', rodape, 0, .18)
            s.faixa('z', rodape, 0, .18)
            s.faixa('x', rodape, .18, .03, prof=.08, cor=(1.2,) * 3)
            s.faixa('z', rodape, .18, .03, prof=.08, cor=(1.2,) * 3)
        t = teto or rodape
        if t:
            for l in 'xz':
                s.faixa(l, t, h - .16, .16, prof=.14, cor=(1.1,) * 3)
                s.faixa(l, t, h - .26, .1, prof=.08, cor=(.85,) * 3)
        s.moldura(h)
        s.saida(piso, escp, corp)

    def saida(s, tex, esc=2., cor=(1, 1, 1), y=0):
        """soleira que leva para fora: e pisando ali que o mapa do campus abre"""
        P0, P1 = s.pz - PORTA[1], s.pz + PORTA[1]
        s.chao(tex, s.w, P0, s.w + 1., P1, y, esc, cor)
        s.anda(s.w + .5, P0, s.w + 1., P1, 1, y)
        s.quad('facho', (s.w - .4, y + .02, P1), (s.w - .4, y + .02, P0), (s.w + 1, y + .02, P0), (s.w + 1, y + .02, P1), UP, (.05, 0, .4, 1), tipo='a', corm=(88, 74, 42, 255))

    def grade(s, x0, z0, x1, z1, h=.8, tex='metal', cor=(1, 1, 1), y=0, n=None, bloq=True):
        """guarda-corpo reto em x ou z, com balaustres"""
        L = max(abs(x1 - x0), abs(z1 - z0))
        n = n or max(1, round(L / .8))
        tex, k, _ = s._t(tex)
        cor = np.array(cor, float) * k
        g = .05
        for i in range(n + 1):
            t = i / n
            a, b = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            s.caixa(a - g, b - g, 2 * g, 2 * g, h, tex, y=y, cor=cor, bloq=False, sombra=False)
            if i < n:
                for q in (.25, .5, .75):
                    t = (i + q) / n
                    a, b = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
                    s.caixa(a - .018, b - .018, .036, .036, h - .1, tex, y=y + .05, cor=cor * .85, bloq=False, sombra=False)
        A, B_ = min(x0, x1), min(z0, z1)
        s.caixa(A - g, B_ - g, abs(x1 - x0) + 2 * g, abs(z1 - z0) + 2 * g, .05, tex, y=y + .08, cor=cor * .9, bloq=False, sombra=False)
        s.caixa(A - g * 1.4, B_ - g * 1.4, abs(x1 - x0) + 2.8 * g, abs(z1 - z0) + 2.8 * g, .07, tex, y=y + h - .02, cor=cor * 1.15, bloq=False, sombra=False)
        if bloq:
            s.bloq(min(x0, x1) - .15, min(z0, z1) - .15, max(x0, x1) + .15, max(z0, z1) + .15)

    def campo(s, x, z, w, d, cor=(1, 1, 1), y=.025):
        """linhas do campo de duelo"""
        s.quad('campo_duelo', (x, y, z + d), (x + w, y, z + d), (x + w, y, z), (x, y, z), UP, 'fit', cor, tipo='c')

    # ---- natureza
    def agua(s, x0, z0, x1, z1, y=-.25, cor=(.16, .5, .74), tipo='mar'):
        """mar, agua clara ou lava, com reflexos somados por cima"""
        if tipo == 'lava':
            s.quad('lava', (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), UP, None, passo=3, lum=True)
            s.quad('caustica', (x0, y + .03, z1), (x1, y + .03, z1), (x1, y + .03, z0), (x0, y + .03, z0), UP, (0, 0, (x1 - x0) / 5, (z1 - z0) / 5), tipo='a', corm=(110, 60, 10, 255))
        else:
            s.quad('agua', (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), UP, None, np.minimum(np.array(cor, float) * (1.15 if tipo == 'mar' else 1.35), 1), passo=2, lum=tipo != 'mar')
            q = (40, 74, 86, 255) if tipo == 'mar' else (60, 84, 88, 255)
            s.quad('caustica', (x0, y + .03, z1), (x1, y + .03, z1), (x1, y + .03, z0), (x0, y + .03, z0), UP, (0, 0, (x1 - x0) / 2.6, (z1 - z0) / 2.6), tipo='a', corm=q)

    def caixote(s, x, z, l=.7, y=0, tex='caixote', cor=(1, 1, 1)):
        s.caixa(x, z, l, l, l, 'caixote', y=y, cor=cor, uv='fit', uvt='fit', bloq=y < .1, sombra=y < .1)
        s.filete(x, z, l, l, y + l + .003, 'madeira', cor)

    def arvore(s, x, z, y=0, e=1., tipo='folha', cor=(1, 1, 1), bloq=True):
        """arvore de copa cheia ou conifera, virada para a camera; cada uma com tamanho e tom proprios"""
        R = s.R
        l = np.minimum(s._luz(np.array([[x, y + 1.2, z]]), UP[None])[0], 1.12)
        v = R.uniform(.9, 1.08)
        cor = np.array(cor, float) * l * np.array([v * R.uniform(.93, 1.1), v, v * R.uniform(.9, 1.03)])
        q = R.choice((0, 1))
        uv = (q, 0, 1 - q, 1)
        if tipo == 'pinho':
            h = 3.05 * e * R.uniform(.88, 1.12)
            s.placa('pinheiro', x, y - .04, z, h * .5 * R.uniform(.94, 1.1), h, cor, uv=uv, corp=cor * .8)
            r = .8 * e
        else:
            h = 3. * e * R.uniform(.9, 1.1)
            s.placa('arvore_a', x, y - .03, z, h * .83 * R.uniform(.95, 1.08), h, cor, uv=uv, corp=cor * .86)
            r = 1.05 * e
        if s.sombra:
            s._ns = (getattr(s, '_ns', 0) + 1) % 24
            s.somb_oval(x + .05, z + .05, r, y=y + s._ns * .0004, f=.46)
        if bloq:
            s.bloq(x - .45, z - .45, x + .45, z + .45)

    def moita(s, x, z, y=0, e=1., cor=(1, 1, 1), n=3, tex='moita', bloq=None):
        """arbusto baixo e cheio; n = quantas massas de folhas"""
        R = s.R
        cor = np.array(cor, float) * np.minimum(s._luz(np.array([[x, y + .5, z]]), UP[None])[0], 1.1)
        n = 1 if n <= 2 else 2
        for i in range(n):
            a = (i - (n - 1) / 2) * .62 * e
            t = e * R.uniform(.92, 1.12) * (1.12 if n == 1 else 1.)
            u, v = x + a * .7 + .1 * i, z - a * .7 + .1 * i
            if s.sombra:
                s.somb_oval(u, v, .55 * t, .5 * t, y=y, f=.36)
            q = R.choice((0, 1))
            k = R.uniform(.92, 1.06)
            s.placa(tex, u, y - .13 * t, v, 1.42 * t, 1.12 * t, cor * k, uv=(q, 0, 1 - q, 1), corp=cor * k * .82)
        if bloq if bloq is not None else e > .85:
            q = .3 * e + .12 * n
            s.bloq(x - q, z - q, x + q, z + q)

    FLOR = {'rosa': (0, .5), 'amarela': (.5, .5), 'azul': (0, 0), 'vermelha': (.5, 0)}

    def florada(s, x, z, y=0, e=.7, qual=None, cor=(1, 1, 1), sombra=True):
        """moitinha florida: rosa, amarela, azul ou vermelha"""
        R = s.R
        u, v = s.FLOR[qual or R.choice(sorted(s.FLOR))]
        k = np.array(cor, float) * np.minimum(s._luz(np.array([[x, y + .4, z]]), UP[None])[0], 1.1)
        q = (u + .004, v + .004, u + .496, v + .496)
        if R.random() < .5:
            q = (q[2], q[1], q[0], q[3])
        if sombra and s.sombra:
            s.somb_oval(x, z, .42 * e, y=y, f=.32)
        s.placa('canteiro', x, y - .06 * e, z, e, e, k, uv=q, corp=k * .9)

    def samambaia(s, x, z, y=0, e=.9, cor=(1, 1, 1)):
        k = np.array(cor, float) * np.minimum(s._luz(np.array([[x, y + .4, z]]), UP[None])[0], 1.1)
        q = s.R.choice((0, 1))
        if s.sombra:
            s.somb_oval(x, z, .45 * e, y=y, f=.34)
        s.placa('samambaia', x, y - .02, z, 1.25 * e, .8 * e, k, uv=(q, 0, 1 - q, 1), corp=k * .85)

    def gramado(s, x, z):
        """ha grama neste ponto? olha o ultimo piso posto ali e as trilhas"""
        g = False
        for x0, z0, x1, z1, tex in s.pisos:
            if x0 <= x <= x1 and z0 <= z <= z1:
                g = tex == 'grama'
        return g and not any(_dist(x, z, P) < l for P, l in s.trilhas)

    def tufo(s, x, z, y=0, e=1., tipo='capim', cor=(1, 1, 1), forca=False):
        """tufinho de capim ou florzinhas do campo; so nasce em gramado"""
        if not forca and y > -.1 and not s.gramado(x, z):
            return
        k = np.array(cor, float) * np.minimum(s._luz(np.array([[x, y + .2, z]]), UP[None])[0], 1.1)
        e = e * (.62 if tipo == 'capim' and y > -.1 else .8)
        q = s.R.choice((0, 1))
        s.placa(tipo, x, y - .01, z, e, e * .5, k, uv=(q, 0, 1 - q, 1), corp=k)

    def semear(s, x0, z0, x1, z1, n, y=0, tipo='capim', e=(.45, .8), livre=True, cor=(1, 1, 1)):
        """espalha tufos em grupinhos de tres, poucos e so onde ha gramado"""
        R = s.R
        if tipo == 'flores' and livre:
            for _ in range(max(2, round(n * .4))):
                x, z = R.uniform(x0, x1), R.uniform(z0, z1)
                if s.gramado(x, z):
                    s.florada(x, z, y, R.uniform(.5, .66))
            return
        for _ in range(max(1, round(n * .16))):
            x, z = R.uniform(x0, x1), R.uniform(z0, z1)
            for _ in range(R.choice((2, 3, 3, 4))):
                a, b = x + R.uniform(-.42, .42), z + R.uniform(-.42, .42)
                s.tufo(min(max(a, x0), x1), min(max(b, z0), z1), y, R.uniform(*e), R.choice(tipo) if isinstance(tipo, tuple) else tipo, cor)

    # ---- trilhas e clareiras
    def trilha(s, pts, larg=1.7, tex='trilha', y=.012, cor=(1, 1, 1), curva=6):
        """caminho de borda irregular que some no gramado; passa suave pelos pontos"""
        P = np.array(pts, float)
        if len(P) > 2 and curva:
            Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
            L = []
            for i in range(1, len(Q) - 2):
                a, b, c, d = Q[i - 1:i + 3]
                for t in np.linspace(0, 1, curva, endpoint=False):
                    L.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            P = np.array(L + [P[-1]])
        s.trilhas.append((P, larg * .5))
        l = larg * 1.16
        d = np.gradient(P, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        n = np.c_[-d[:, 1], d[:, 0]] * l / 2
        c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        A, B = P + n, P - n
        for M in (A, B):
            M[:, 0] = np.clip(M[:, 0], 0, s.w)
            M[:, 1] = np.clip(M[:, 1], 0, s.d)
        _, k, e = s._t(tex)
        T, V = [], []
        for i in range(len(P) - 1):
            q = [(A[i][0], y, A[i][1]), (B[i][0], y, B[i][1]), (B[i + 1][0], y, B[i + 1][1]), (A[i + 1][0], y, A[i + 1][1])]
            w = [(0, c[i] / e[1]), (1, c[i] / e[1]), (1, c[i + 1] / e[1]), (0, c[i + 1] / e[1])]
            for f in ((0, 1, 2), (0, 2, 3)):
                f = f if np.cross(np.subtract(q[f[1]], q[f[0]]), np.subtract(q[f[2]], q[f[0]]))[1] > 0 else f[::-1]
                T.append([q[j] for j in f]); V.append([w[j] for j in f])
        s.tris(tex, T, V, np.array(cor, float), 'p', suave=np.tile(UP, (len(T), 3, 1)))

    def clareira(s, x, z, rx, rz=None, tex='mancha_terra', y=.014, cor=(1, 1, 1)):
        """mancha irregular no gramado: terra, areia ou folhas secas"""
        rz = rz or rx
        s.trilhas.append((np.array([[x - rx * .3, z], [x + rx * .3, z]]), min(rx, rz) * .8))
        a, b, c, d = max(x - rx, 0), max(z - rz, 0), min(x + rx, s.w), min(z + rz, s.d)
        f = lambda u, v: ((u - x) / rx * .5 + .5, (z - v) / rz * .5 + .5)
        (u0, v0), (u1, v1) = f(a, d), f(c, b)
        s.quad(tex, (a, y, d), (c, y, d), (c, y, b), (a, y, b), UP, (u0, v0, u1, v1), cor, 'p')

    def bosque(s, x0, z0, x1, z1, n, nome='arvinha', esc=(.9, 1.3), y=0, bloq=True, dist=.9):
        feitos = []
        for _ in range(n * 12):
            if len(feitos) >= n:
                break
            x, z = s.R.uniform(x0, x1), s.R.uniform(z0, z1)
            if any((x - a) ** 2 + (z - b) ** 2 < dist ** 2 for a, b in feitos):
                continue
            feitos.append((x, z))
        for x, z in sorted(feitos, key=lambda p: p[0] + p[1]):
            e = s.R.uniform(*esc)
            t = 'pinho' if s.R.random() < .6 else 'folha'
            s.arvore(x, z, y, e * .95, t, (1, 1, 1), bloq)

    # ---- fechamento
    PASSO = .012         # menos que isso, duas superficies empatam na profundidade do jogo e saem listradas

    def separar(s):
        """afasta as superficies planas que caem umas sobre as outras quase na mesma altura, na ordem em que foram
        postas: vale para o chao e para o que fica encostado nas paredes"""
        if s.separada:
            return 0
        s.separada, mexeu = True, 0
        for e in (1, 0, 2):
            o = [i for i in range(3) if i != e]
            L = []
            for n, (k, T) in enumerate(s.postos):
                if k[0] not in 'ocpsaht' or not len(T):
                    continue
                q = T[:, :, e]
                if np.ptp(q) > 1e-6 or T[0, 0, 5 + e] < .9:
                    continue
                P = T[:, :, o]
                lo, hi = P.min((0, 1)), P.max((0, 1))
                if (hi - lo).min() < .02:
                    continue
                # quadrilatero inteiro: basta a caixa; o resto compara triangulo a triangulo
                area = np.abs((P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 1, 1] - P[:, 0, 1]) * (P[:, 2, 0] - P[:, 0, 0])).sum() / 2
                caixa = area > .995 * (hi - lo).prod()
                L.append([float(q[0, 0]), n, k[0], T, lo, hi, np.array([[lo, (hi[0], lo[1]), hi], [lo, hi, (lo[0], hi[1])]]) if caixa else P])
            L.sort(key=lambda u: (u[2] not in 'oc', u[0], u[1]))     # luz e sombra depois do que e solido
            feitos = []
            for u in L:
                y = alvo = u[0]
                sob = s.PASSO if u[2] in 'saht' else 1e-9
                for v in feitos:
                    if v[2] in 'oc' and -sob < y - v[0] < .1 and v[7] + s.PASSO > alvo + 1e-9 and (np.minimum(u[5], v[5]) - np.maximum(u[4], v[4])).min() > .03 and _cruza(u[6], v[6]):
                        alvo = v[7] + s.PASSO
                if alvo > y:
                    u[3][:, :, e] = alvo
                    mexeu += 1
                feitos.append(u + [alvo])
        return mexeu

    def montar(s):
        """lista de grupos do modelo e a grade"""
        s.separar()
        G = []
        mapa = {}
        # as pedras soltas usam a pedra pequena; com paredao na cena, aproveitam a grande
        if any(k[1] == 'rocha' for k in s.g):
            for k in [k for k in s.g if k[1] == 'rocha_p']:
                s.g.setdefault((k[0], 'rocha', k[2]), []).extend(s.g.pop(k))
        ordem = {'p': .5, 's': 1, 'c': 2, 't': 3, 'a': 4, 'f': 4.5, 'h': 5}
        # as manchas do chao se cobrem por ordem de desenho: a mais baixa primeiro
        baixo = lambda q: min(float(T[:, :, 1].min()) for T in q[1]) if q[0][0] == 'p' else 0
        for (tipo, tex, x), L in sorted(s.g.items(), key=lambda q: (ordem.get(q[0][0], 0), baixo(q))):
            T = np.concatenate(L)
            T[:, :, 0] += s.ox
            T[:, :, 2] += s.oz
            if tipo in 'cthf':      # o mais longe da camera primeiro
                T = T[np.argsort(T[:, :, :3].sum((1, 2)).reshape(-1), kind='stable')] if tipo != 'c' else s._fundo(T)
            if tipo == 'm':
                m, vc = x, True
            else:
                m = s.ac.material(tipo, x or (255,) * 4)
                vc = tipo not in 'ta'
            nome = None
            if tex in TEX:
                nome = 'dx_' + tex
                mapa[nome] = s.ac.gim(tex)
            elif tex:
                nome = s.ac.tex[tex][0]
                mapa[nome] = s.ac.tex[tex][1]
            G.append((m, nome, T, vc))
        return G, mapa

    @staticmethod
    def _fundo(T):
        """ordena por pares de triangulos, para nao separar as metades de cada figura"""
        if len(T) % 2:
            return T
        k = T[:, :, :3].sum((1, 2)).reshape(-1, 2).sum(1)
        return T.reshape(-1, 2, 3, 12)[np.argsort(k, kind='stable')].reshape(-1, 3, 12)

    def pacote(s, hospede):
        """o .EHP da area. hospede = nome do mapa que o jogo acha que esta abrindo"""
        s.colisao()
        G, tex = s.montar()
        tms, usadas = tms_gravar(G, {n for n, d in tex.items() if gim_ler(d)[..., 3].min() < 120})
        s.cel[:, 13:] = 0
        a = {hospede + '.tms': tms, hospede + '.hmp': hmp_gravar(s.alt, s.cel), hospede + '.tma': s.ac.vazio[0], hospede + '.tmt': s.ac.vazio[1]}
        for t in usadas:
            a[t + '.gim'] = tex[t]
        return ehp_gravar(a)

    def alcance(s):
        """quantos passos da para dar a partir da entrada; e se a saida e alcancavel"""
        s.colisao()
        ini = ENTRA
        if not s.cel[ini]:
            return 0, False
        vis, fila = {ini}, [ini]
        while fila:
            r, c = fila.pop()
            for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= a < s.lin and 0 <= b < 13 and s.cel[a, b] and (a, b) not in vis:
                    vis.add((a, b))
                    fila.append((a, b))
        return len(vis), any(c == 12 for _, c in vis)
