"""Rotina dos personagens nas areas novas.

O jogo guarda o dia de cada personagem em ScrNNNSche.bin: uma lista de registros de 50 bytes
(25 numeros de 16 bits) por padrao de rotina. Cada registro diz a partir de que horario o personagem
fica em que sala, em que passo da grade, virado para onde, quanto ele passeia e quais falas usa.
Aqui essas listas ganham horarios nas areas novas (salas 0x40 em diante). As falas e o duelo do
horario novo sao copiados de um horario do proprio personagem.

Horarios: 1 = 5:45, de 15 em 15 minutos. 10 = 8:00, 42 = 16:00, 54 = 19:00, 66 = 22:00, 73 = 23:45."""
import struct
import zlib
import numpy as np
import formatos
from formatos import ehp_ler

SALA = 0x40
FIM = 74
MUDO = 49999
# a memoria reservada para os textos e as rotinas tem 2,25 MB; o original usa ate 860 KB dela
MAIOR_01 = 437136 + 100000
MAIOR_02 = 709424 + 40000
# so aparecem depois de liberados na historia
TRANCADOS = {10, 11, 12, 13, 14, 15, 16, 17, 24, 25, 26, 31, 32, 36, 37}

# ---------------------------------------------------------------- personagens com nome
# (comeca, termina, area); fora desses horarios vale a rotina original
NOMEADOS = {
    1: [(7, 10, 28), (46, 52, 9), (59, 63, 27)],                                    # Jaden: cochila no terraco, como no anime
    2: [(7, 10, 28), (46, 52, 9), (54, 58, 40), (59, 63, 27)],                                    # Syrus anda com o Jaden
    3: [(6, 10, 30), (46, 52, 28), (54, 58, 97), (59, 63, 27)],                                   # Chumley
    4: [(5, 8, 48), (8, 10, 43), (45, 52, 56), (54, 58, 42), (73, FIM, 46)],        # Alexis: procura o irmao no dormitorio abandonado
    5: [(1, 6, 25), (45, 49, 41), (49, 54, 73), (66, FIM, 25)],                     # Chazz: quarto antigo, poco dos Ojamas, quarto reformado
    6: [(1, 6, 34), (6, 8, 36), (46, 52, 4), (56, 60, 97), (60, FIM, 34)],                        # Bastion: quarto cheio de formulas, biblioteca
    7: [(1, 6, 40), (46, 50, 7), (54, 58, 14), (66, 73, 82), (73, FIM, 40)],        # Zane: o farol a noite continua, agora tambem na base
    8: [(10, 26, 3), (26, 42, 10), (44, 54, 11), (54, 60, 97), (60, 66, 42), (66, FIM, 11)],   # Crowler
    9: [(6, 10, 26), (10, 34, 13), (34, 42, 10), (42, 54, 70), (66, FIM, 26)],      # Banner: alquimia e ruinas
    10: [(3, 14, 89), (14, 26, 9), (26, 42, 0), (42, 54, 14), (54, 64, 37), (64, FIM, 95)],   # Atticus
    11: [(1, 18, 54), (18, 42, 55), (42, 56, 53), (56, 66, 54), (70, FIM, 52)],     # Camula
    12: [(1, 18, 77), (18, 34, 78), (34, 46, 79), (46, 58, 78), (58, 66, 77)],      # Tania
    13: [(1, 26, 24), (26, 42, 19), (42, 58, 24), (58, 66, 20)],                    # Don Zaloog
    14: [(1, 18, 81), (18, 42, 80), (42, 58, 81), (58, 66, 71)],                    # Abidos
    15: [(1, 26, 61), (26, 42, 62), (42, 56, 61), (56, 64, 60), (64, 70, 57)],      # Titan
    16: [(1, 18, 65), (18, 42, 64), (42, 56, 63), (56, 66, 65)],                    # Amnael
    17: [(1, 26, 22), (26, 46, 23), (46, 58, 22), (58, 66, 21)],                    # Kagemaru
    18: [(10, 26, 69), (26, 42, 68), (50, 58, 67), (58, 66, 68), (66, FIM, 69)],    # Damon
    20: [(1, 5, 46), (10, 26, 45), (26, 42, 48), (45, 50, 36), (58, 66, 47), (66, FIM, 46)],   # Jasmine
    21: [(1, 5, 46), (10, 26, 44), (26, 42, 50), (45, 50, 36), (58, 66, 47), (66, FIM, 46)],   # Mindy
    23: [(10, 26, 43), (26, 42, 47), (46, 54, 16), (58, 66, 45), (66, FIM, 44)],                  # Blair
    24: [(10, 26, 70), (42, 52, 71)],                                               # Para e Dox andam juntos
    25: [(10, 26, 70), (42, 52, 71)],
    26: [(6, 18, 100), (24, 36, 98), (44, 56, 29), (66, FIM, 100)],                 # Dark Magician Girl
    27: [(1, 18, 76), (18, 34, 75), (34, 50, 76), (50, 60, 75), (60, 70, 100)],     # Jinzo: usina eletrica
    31: [(10, 26, 86), (34, 46, 84), (58, 66, 42)],                                 # Slade e Jagger: heliporto e cais
    32: [(10, 26, 86), (34, 46, 84), (58, 66, 42)],
    35: [(6, 10, 6), (10, 42, 6), (42, 48, 7), (52, 58, 43), (58, FIM, 6)],         # Fonda: enfermaria e ginasio
    36: [(14, 30, 83), (30, 40, 97), (40, 50, 87), (58, 66, 83), (66, FIM, 87)],                  # The Gambler
    37: [(1, 22, 81), (22, 42, 80), (42, 54, 72), (54, 66, 71)],                    # Yasmin
    38: [(14, 22, 0), (28, 34, 21), (34, 40, 22), (48, 54, 20), (54, 58, 15), (66, FIM, 15)],  # Sheppard cuida dos Sete Portoes
    142: [(10, 26, 101), (42, 58, 103)],                                            # equipe do laboratorio
    146: [(26, 36, 10)],
    148: [(1, 10, 102), (18, 34, 102), (50, 66, 101)],
    149: [(10, 26, 103), (34, 50, 102), (62, FIM, 103)],
    150: [(1, 10, 101), (26, 42, 101), (42, 50, 101), (58, FIM, 102)],
}

# ---------------------------------------------------------------- alunos sem nome
# area: (quem, horarios, quantos ao mesmo tempo)
# quem: S Slifer, R Ra, O Obelisco masculino, A lado do Obelisco feminino, L os outros. * = todos
# horarios: m 5:45, a 8:00, t 16:00, n 19:00, z 22:00
ALUNOS = {
    0: ('*', 'matn', 4), 1: ('*', 'matnz', 3), 2: ('*', 'matn', 3), 3: ('*', 'atn', 3), 4: ('*', 'matnz', 3), 5: ('*', 'matn', 3),
    6: ('*', 'at', 1), 7: ('*', 'matn', 3), 8: ('*', 'matn', 2), 9: ('*', 'matnz', 2), 12: ('*', 'mat', 2), 13: ('*', 'at', 1),
    14: ('*', 'matn', 3), 16: ('*', 'matn', 3), 17: ('*', 'matn', 2), 18: ('*', 'matn', 3), 19: ('L', 'atnz', 1), 20: ('L', 't', 1),
    21: ('L', 'n', 1), 22: ('L', 't', 1), 23: ('L', 'atn', 1), 24: ('L', 'atn', 1), 28: ('S', 'matnz', 2), 29: ('S*', 'atnz', 3),
    30: ('S*', 'matnz', 3), 31: ('R', 'matnz', 2), 32: ('R', 'matnz', 2), 33: ('R', 'matnz', 2), 35: ('R', 'matnz', 3), 36: ('R*', 'matn', 2),
    37: ('O', 'matnz', 2), 38: ('O', 'matnz', 2), 39: ('O', 'matnz', 2), 41: ('O', 'atnz', 1), 42: ('OA*', 'matnz', 3), 48: ('A*', 'matn', 2),
    49: ('AL', 'matn', 1), 50: ('A*', 'matnz', 2), 51: ('A*', 'atnz', 2), 52: ('L', 'atn', 1), 53: ('L', 'atn', 1), 54: ('L', 'at', 1),
    55: ('L', 'atn', 1), 56: ('L', 'matnz', 2), 57: ('L', 'atnz', 1), 58: ('L', 'atnz', 1), 59: ('L', 'atn', 1), 60: ('L', 'atn', 1),
    61: ('L', 'atn', 1), 62: ('L', 'atn', 1), 63: ('L', 'atn', 1), 64: ('L', 'at', 1), 65: ('L', 'at', 1), 66: ('L', 'matnz', 2),
    67: ('*', 'matn', 2), 68: ('*', 'matn', 2), 69: ('L', 'mat', 1), 70: ('L', 'matn', 2), 71: ('L', 'atn', 1), 72: ('L', 'matn', 1),
    73: ('SL', 'matnz', 1), 74: ('L', 'atn', 1), 75: ('L', 'matnz', 1), 76: ('L', 'atnz', 1), 77: ('*', 'matn', 2), 78: ('*', 'matn', 2),
    79: ('L', 'atn', 1), 80: ('L', 'atn', 1), 81: ('L', 'atn', 1), 82: ('*', 'matnz', 2), 83: ('L', 'matn', 2), 84: ('*', 'matn', 2),
    85: ('*', 'matnz', 2), 86: ('*', 'matn', 2), 87: ('L', 'matn', 1), 88: ('*', 'matnz', 2), 89: ('*', 'matnz', 3), 90: ('L', 'matnz', 2),
    91: ('L', 'matn', 1), 92: ('L', 'matn', 1), 93: ('L', 'atn', 1), 94: ('L', 'atn', 1), 95: ('L', 'atn', 1), 96: ('*', 'matnz', 2),
    98: ('L', 'atn', 1), 99: ('L', 'atnz', 1), 100: ('L', 'at', 1),
}
CASA = {**{r: 'S' for r in range(6, 16)}, 16: 'R', 17: 'O', 18: 'A'}
PERIODO = {'m': (1, 10), 'a': (10, 42), 't': (42, 54), 'n': (54, 66), 'z': (66, FIM)}


def ehp_gravar(a):
    """na ordem original: a busca por nome do jogo pode contar com ela"""
    return formatos.ehp_gravar(a, list(a))


def sorte(*n):
    """numero sempre igual para as mesmas entradas"""
    return zlib.crc32(repr(n).encode())


# ---------------------------------------------------------------- lugares para ficar em cada area
def alcance(cel):
    vis, fila = {(31, 45)}, [(31, 45)]
    while fila:
        r, c = fila.pop()
        for p in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= p[0] < cel.shape[0] and 0 <= p[1] < 47 and cel[p] and p not in vis:
                vis.add(p)
                fila.append(p)
    return vis


def lugares(cel, n=10):
    """passos livres, longe da porta e uns dos outros, que nao trancam a passagem: [(coluna, linha, folga)]"""
    vis = alcance(cel)
    total = len(vis)

    def folga(p, k):
        return all((p[0] + a, p[1] + b) in vis for a in range(-k, k + 1) for b in range(-k, k + 1))
    base = [p for p in sorted(vis) if not (25 <= p[0] <= 38 and p[1] >= 40)]
    bons = [p for p in base if folga(p, 2)] or [p for p in base if folga(p, 1)] or base
    if len(bons) < 40:
        bons = sorted(set(bons) | {p for p in base if folga(p, 1)})
    m = np.mean(bons, 0)
    r = []
    # o primeiro perto do meio da area (e o que a camera pega logo), os outros espalhados
    P = np.array(bons, float)
    d = np.hypot(*(P - m).T)
    perto = np.hypot(*(P - (31, 45)).T)
    nota = -np.abs(perto - 16) - d * .2
    dist = np.full(len(P), 99.)
    fora = np.zeros(len(P), bool)
    while len(r) < n and not fora.all():
        v = np.where(fora, -999, nota if not r else np.minimum(dist, 14) * 2 - perto * .35)
        i = int(v.argmax())
        fora[i] = True
        p = bons[i]
        if r and dist[i] < 3:
            break
        t = cel.copy()
        t[p[0] - 1:p[0] + 2, p[1] - 1:p[1] + 2] = 0
        t[31, 45] = 1
        if len(alcance(t)) < total * .95 - 9:
            continue
        r.append((p[1], p[0], folga(p, 2)))
        dist = np.minimum(dist, np.hypot(*(P - p).T))
    return r, total


# ---------------------------------------------------------------- leitura e escrita das rotinas
def blocos(b):
    """[(padrao, [registros])]"""
    r = []
    for o in range(0, len(b) - 49, 50):
        t = list(struct.unpack_from('<25H', b, o))
        if t[0]:
            r.append((t[0], []))
        if r and t[1]:
            r[-1][1].append(t)
    return r


def grava_blocos(bl, resto):
    z = bytes(50)
    s = b''
    for p, L in bl:
        for i, t in enumerate(L):
            s += struct.pack('<25H', p if i == 0 else 0, *t[1:])
        s += z
    return s + resto


def sobra(b, bl):
    """o que vem depois do ultimo bloco (zeros)"""
    n = sum(len(L) + 1 for _, L in bl) * 50
    assert not any(b[n - 50:]), 'fim de rotina inesperado'
    assert grava_blocos(bl, b[n:]) == b, 'rotina em formato inesperado'
    return b[n:]


def vigente(L, h):
    r = L[0]
    for t in L:
        if t[1] <= h:
            r = t
    return r


def visita(L, a, b, sala, lugar, passeia, olha):
    """o personagem passa os horarios de a ate b em outra sala e depois volta ao que faria"""
    fala = min((t for t in L if t[8] != MUDO and t[2]), key=lambda t: (abs(t[1] - a), t[1]))
    volta = list(vigente(L, b))
    novo = [0, a, sala, lugar[0], lugar[1], olha, passeia, 0] + fala[8:]
    r = [t for t in L if not a <= t[1] < b] + [novo]
    if b < FIM and not any(t[1] == b for t in r):
        volta[1] = b
        r.append(volta)
    return sorted(r, key=lambda t: t[1])


def enxuga(L):
    """tira registros repetidos seguidos"""
    r = L[:1]
    for t in L[1:]:
        if t[2:] != r[-1][2:]:
            r.append(t)
    return r


class Rotinas:
    def __init__(s, cels):
        s.lug = []
        s.tam = []
        for c in cels:
            l, t = lugares(np.asarray(c) > 0)
            assert l, 'area sem lugar para personagens'
            s.lug.append(l)
            s.tam.append(t)
        s.quem = {}                 # (area, horario) -> {personagem: lugar}

    def lugar(s, i, area, a, b):
        """primeiro lugar livre durante todo o horario"""
        us = {s.quem[area, h][j] for h in range(a, b) for j in s.quem.get((area, h), {}) if j != i}
        n = len(s.lug[area])
        k = next((k for k in range(n) if k not in us), None)
        return k

    def vai(s, i, L, a, b, area):
        k = s.lugar(i, area, a, b)
        if k is None:
            return None
        for h in range(a, b):
            s.quem.setdefault((area, h), {})[i] = k
        x, z, larga = s.lug[area][k]
        q = sorte(i, area, a) % 10
        amplo = s.tam[area] >= 260 and larga
        passeia = (50 if q < 5 else 8 if q < 8 else 0) if amplo else (5 if q < 5 and larga else 0)
        return visita(L, a, b, SALA + area, (x, z), passeia, (11, 8, 11, 10, 9)[sorte(i, a) % 5])

    # ------------------------------------------------ dia a dia (ST01)
    def dia_a_dia(s, arqs):
        nome = 'Scr%03dSche.bin'
        B = {i: blocos(arqs[nome % i]) for i in range(1, 151)}
        B0 = {i: blocos(arqs[nome % i]) for i in B}
        R = {i: sobra(arqs[nome % i], B[i]) for i in B}
        for i, V in NOMEADOS.items():
            feito = False
            for k, (p, L) in enumerate(B[i]):
                if not any(t[2] and t[8] != MUDO for t in L) or (i <= 7 and p <= 20) or (i > 7 and i not in (142, 148, 149, 150) and p == 1):
                    continue
                for a, b, area in V:
                    N = s.vai(i, L, a, b, area)
                    assert N, (i, a, area)
                    L = N
                B[i][k] = (p, enxuga(L))
                feito = True
            assert feito, i
        s.alunos(B, B0)
        for i in B:
            arqs[nome % i] = grava_blocos(B[i], R[i])
        return arqs

    def alunos(s, B, B0):
        def conta(X):
            n = {}
            for i, bl in X.items():
                L = dict(bl).get(21 if i <= 7 else 2)
                if L and i not in TRANCADOS:
                    for h in range(1, FIM):
                        k = (vigente(L, h)[2], h)
                        n[k] = n.get(k, 0) + 1
            return n
        antes, agora = conta(B0), conta(B)

        def pode(L, a, b):
            """a sala original nao pode perder mais da metade da gente"""
            for h in range(a, b):
                r = vigente(L, h)[2]
                if r and r < SALA and agora.get((r, h), 0) - 1 < max(1, (antes[r, h] + 1) // 2):
                    return False
            return True
        ped = []
        for i in range(41, 136):
            if i in NOMEADOS:
                continue
            P = [(k, p, L) for k, (p, L) in enumerate(B[i]) if p >= 2 and any(t[2] and t[8] != MUDO for t in L)]
            if not P:
                continue
            L = P[0][2]
            salas = [t[2] for t in L if t[2] in CASA]
            casa = CASA[salas[0]] if salas else 'L'
            q = sorte('casa', i)
            v = []
            em = lambda h: vigente(L, h)[2]
            v.append((1, 10, 'm') if not em(1) or q % 4 == 0 else (1, 6, 'm') if q & 1 else (6, 10, 'm'))
            if not em(10):
                v += [(10, 26, 'a'), (26, 42, 'a')]
            else:
                v += [(26, 42, 'a')]
            v.append((42, 54, 't') if q & 2 or not em(42) else (46, 54, 't'))
            v.append((54, 66, 'n') if not em(54) or not q & 2 else (58, 66, 'n'))
            if not em(66):
                v.append((66, FIM, 'z'))
            ped += [(i, casa, P, a, b, c) for a, b, c in v]
        for per in 'zmtna':
            S = [x for x in ped if x[5] == per]
            # primeiro quem tem menos opcoes: os alunos dos dormitorios
            S.sort(key=lambda x: ('ROSAL'.index(x[1]), sorte(x[0], x[3])))
            for i, casa, P, a, b, c in S:
                L = P[0][2]
                m = (a + b) // 2
                a, b = next(((x, y) for x, y in ((a, b), (m, b), (a, m)) if pode(L, x, y)), (0, 0))
                if not a:
                    continue
                ops = []
                for area, (gr, hs, n) in ALUNOS.items():
                    if c not in hs:
                        continue
                    if casa not in gr and '*' not in gr:
                        continue
                    gente = sum(len(set(s.quem.get((area, h), {})) - TRANCADOS) for h in range(a, b)) / (b - a)
                    if gente >= n:
                        continue
                    preso = casa in gr and casa != 'L'
                    dia = sum(bool(set(s.quem.get((area, h), {})) - TRANCADOS) for h in range(1, FIM))
                    ops.append((gente > .5, not preso, dia > 0, gente / n, dia // 8, sorte(i, area, a), area))
                for o in sorted(ops):
                    if s.lugar(i, o[-1], a, b) is None:
                        continue
                    for h in range(a, b):
                        k = (vigente(L, h)[2], h)
                        agora[k] = agora.get(k, 0) - 1
                    for j, (k, p, L) in enumerate(P):
                        L = s.vai(i, L, a, b, o[-1])
                        P[j] = (k, p, L)
                        B[i][k] = (p, L)
                    break
        for i in B:
            B[i] = [(p, enxuga(L)) if any(t[2] >= SALA for t in L) else (p, L) for p, L in B[i]]

    # ------------------------------------------------ torneio final (ST02): as duplas passeiam juntas
    def torneio(s, arqs, duplas):
        nome = 'Scr%03dSche.bin'
        s.quem = {}
        for n, (a, b) in enumerate(duplas):
            Bs = [blocos(arqs[nome % i]) for i in (a, b)]
            Rs = [sobra(arqs[nome % i], x) for i, x in zip((a, b), Bs)]
            ks = [next((k for k, (p, L) in enumerate(x) if p == 2 and len(L) == 1 and L[0][2] and L[0][8] != MUDO), None) for x in Bs]
            if None in ks or Bs[0][ks[0]][1][0][2] != Bs[1][ks[1]][1][0][2]:
                continue
            casa = CASA.get(Bs[0][ks[0]][1][0][2], 'L')
            for ini, fim, c in ((10, 26, 'a'), (42, 54, 't')) if n % 2 else ((26, 42, 'a'), (54, 66, 'n')):
                ops = [x for x, (g, h, q) in ALUNOS.items() if c in h and len(s.lug[x]) >= 2 and (casa in g or '*' in g)]
                area = min(ops, key=lambda x: (len(s.quem.get((x, ini), {})), sorte('dupla', a, x)))
                for i, x, k in zip((a, b), Bs, ks):
                    x[k] = (x[k][0], s.vai(i, x[k][1], ini, fim, area))
            for i, x, r in zip((a, b), Bs, Rs):
                arqs[nome % i] = grava_blocos(x, r)
        return arqs


def pares(arqs):
    """duplas do torneio: quem some quando o outro vira parceiro"""
    r = {}
    for i in range(41, 136):
        b = arqs['Scr%03dDN.bin' % i]
        ps = [struct.unpack_from('<9H', b, o) for o in range(0, len(b) - 17, 18)]
        o = [t[4] for t in ps if t[0] == 1 and t[4] not in (0, i)]
        if len(o) == 1:
            r[i] = o[0]
    return [(i, j) for i, j in r.items() if i < j and r.get(j) == i]


def montar(st01, st02, cels):
    """devolve os dois pacotes com as rotinas novas e o objeto com o resumo"""
    a1, a2 = ehp_ler(st01), ehp_ler(st02)
    if ehp_gravar(a1) != st01 or ehp_gravar(a2) != st02:
        raise ValueError('pacote de rotinas em formato inesperado')
    s = Rotinas(cels)
    n1 = ehp_gravar(s.dia_a_dia(dict(a1)))
    dia = dict(s.quem)
    n2 = ehp_gravar(s.torneio(dict(a2), pares(a2)))
    torneio, s.quem = s.quem, dia
    s.quem2 = torneio
    if len(n1) > MAIOR_01 or len(n2) > MAIOR_02:
        raise ValueError('as rotinas nao cabem na memoria: %d e %d' % (len(n1), len(n2)))
    return n1, n2, s
