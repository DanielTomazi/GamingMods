"""Le a ISO de Marc Ecko's Getting Up (PS2, SLUS-21032), as texturas .st2 e calcula o nome que o PCSX2 procura."""
import functools
import hashlib
import re
import struct

import numpy as np
import xxhash

SETOR = 2048
PK2 = (6118 * SETOR, 949774 * SETOR)


def _coluna(r0, passo, meia):
    r0 = np.array(r0)
    s = r0 + 1

    def troca(v):
        return v.reshape(-1, 2, 4)[:, ::-1].reshape(-1)
    a = np.stack([r0, r0 + passo, troca(s), troca(s) + passo, troca(r0) + meia, troca(r0) + meia + passo, s + meia, s + meia + passo])
    return np.vstack([a, a + 2 * meia])


# Ordem dos pixels dentro de um bloco da memoria do PS2, em 8 e 4 bits.
C8 = _coluna([0, 4, 16, 20, 32, 36, 48, 52, 2, 6, 18, 22, 34, 38, 50, 54], 8, 64)
C4 = _coluna([0, 8, 32, 40, 64, 72, 96, 104, 2, 10, 34, 42, 66, 74, 98, 106, 4, 12, 36, 44, 68, 76, 100, 108, 6, 14, 38, 46, 70, 78,
              102, 110], 16, 128)
CSM1 = np.array([(i & 0xe7) | ((i & 8) << 1) | ((i & 16) >> 1) for i in range(256)])


def _indice(f):
    """O PS2PAK.HSH lista os arquivos do jogo. Os mods podem te-lo mudado de lugar, entao ele e achado pelo diretorio da ISO."""
    f.seek(0)
    d = f.read(289 * SETOR)
    nome = b'PS2PAK.HSH;1'
    for m in re.finditer(re.escape(nome), d):
        r = m.start() - 33
        if d[m.start() - 1] == len(nome) and struct.unpack_from('<I', d, r + 2)[0] == struct.unpack_from('>I', d, r + 6)[0]:
            setor, tam = struct.unpack_from('<I', d, r + 2)[0], struct.unpack_from('<I', d, r + 10)[0]
            f.seek(setor * SETOR)
            linhas = (l.split() for l in f.read(tam).decode('latin1').split('\r\n'))
            return {l[0].lower(): tuple(map(int, l[1:])) for l in linhas if len(l) == 4}
    raise SystemExit('Esta ISO nao e a versao americana (SLUS-21032) de Getting Up.')


def _recursos(b):
    """Arquivos dentro de um .pak: (nome, dados)."""
    o = 0
    while o < len(b) - 24:
        _, inicio, total, tam, _, n = struct.unpack_from('<6I', b, o)
        nome = b[o + 24:o + 24 + n] if 0 < n < 200 else b''
        if inicio == o and tam <= total and o + total <= len(b) + 16 and re.fullmatch(rb'[\x20-\x7e]+\x00?', nome):
            yield nome.rstrip(b'\0').decode().lower(), b[o + total - tam:o + total]
            o += total
        else:
            o += 1


def texturas(iso):
    """{md5: (nome, dados)} de todas as texturas, sem repeticao."""
    T = {}
    with open(iso, 'rb') as f:
        for nome, (disco, tam, pos) in _indice(f).items():
            if not nome.endswith(('.pak', '.st2')):
                continue
            f.seek(PK2[disco] + pos)
            b = f.read(tam)
            for n, d in _recursos(b) if nome.endswith('.pak') else [(nome, b)]:
                if n.endswith('.st2') and len(d) > 180 and d[:4] == b'ST2\0' and struct.unpack_from('<I', d, 8)[0] in (1, 2):
                    T.setdefault(hashlib.md5(d).hexdigest(), (n, d))
    return T


@functools.lru_cache(None)
def _embaralho(w, h):
    y, x = np.mgrid[0:h, 0:w]
    ss, py = (((y + 2) >> 2) & 1) * 4, (((y & ~3) >> 1) + (y & 1)) & 7
    return (y & ~15) * w + (x & ~15) * 2 + py * w * 2 + ((x + ss) & 7) * 4 + (((y >> 1) & 1) + ((x >> 2) & 2))


def _variacao(a):
    a = a.astype(int)
    return np.abs(np.diff(a, axis=0)).sum() + np.abs(np.diff(a, axis=1)).sum()


def niveis(d):
    """Lista de (indices, paleta, 8 bits?) da imagem inteira e das suas reducoes."""
    fmt, w, h = struct.unpack_from('<3I', d, 8)
    quantos = max(1, struct.unpack_from('<I', d, 0x28)[0])
    fim, paleta, *pos = struct.unpack_from('<9I', d, 0x84)
    base, t8 = len(d) - fim, fmt == 1
    P = np.frombuffer(d[base + paleta:base + paleta + 1024], np.uint8).reshape(256, 4)[CSM1][:256 if t8 else 16]
    saida, linear = [], False
    for n, o in enumerate(pos[:quantos]):
        W, H = w >> n, h >> n
        px = np.frombuffer(d[base + o:base + o + (W * H if t8 else W * H // 2)], np.uint8)
        if not t8:
            px = np.stack([px & 15, px >> 4], 1).reshape(-1)
        ix, reto = px[_embaralho(W, H)], px.reshape(H, W)
        if n == 0:   # algumas nao estao embaralhadas: vale a leitura que da a imagem mais lisa
            linear = _variacao(P[reto]) < _variacao(P[ix]) * .97
        saida.append((reto if linear else ix, P, t8))
    return saida


def imagem(d):
    ix, P, _ = niveis(d)[0]
    return P[ix]


@functools.lru_cache(None)
def _ordem(w, h, t8):
    bw, C = (16, C8) if t8 else (32, C4)
    y, x = np.mgrid[0:h, 0:w]
    lado = max(1, -(-w // bw))
    return ((y // 16) * lado + x // bw) * C.size + C[y % 16, x % bw], lado * max(1, -(-h // 16)) * C.size


def _memoria(ix, t8):
    o, n = _ordem(ix.shape[1], ix.shape[0], t8)
    m = np.zeros(n, np.uint8)
    m[o] = ix
    return (m if t8 else m[0::2] | (m[1::2] << 4)).tobytes()


def nomes(d):
    """Todos os nomes que o PCSX2 pode dar a textura: <pixels>-<paleta>-<formato>."""
    N = niveis(d)
    P, t8 = N[0][1], N[0][2]
    paletas = [P]
    if (P[:, 3] >= 127).all():   # texturas opacas chegam ao PS2 com alfa 127 ou 128
        for v in (127, 128):
            q = P.copy()
            q[:, 3] = v
            paletas.append(q)
    cores = {xxhash.xxh3_64_intdigest(p.tobytes()) for p in paletas}
    mem = [_memoria(n[0], t8) for n in N]
    saida = set()
    for i, (ix, _, _) in enumerate(N):
        h, w = ix.shape
        s = (0x13 if t8 else 0x14) | (w.bit_length() - 1) << 6 | (h.bit_length() - 1) << 10
        for j in range(i + 1, len(N) + 1):
            a = xxhash.xxh3_64_intdigest(b''.join(mem[i:j]))
            saida |= {f'{a:x}-{c:x}-{s:08x}' for c in cores}
    return saida
