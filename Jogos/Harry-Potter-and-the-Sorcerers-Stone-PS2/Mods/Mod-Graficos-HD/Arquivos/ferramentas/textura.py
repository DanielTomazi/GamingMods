"""Texturas .btga: ordem dos pixels na memoria do PS2, paletas e o nome que o PCSX2 da a cada uma."""
import functools
import struct

import numpy as np
import xxhash

T8, T4 = 0x13, 0x14
B32 = np.array([[0,1,4,5,16,17,20,21],[2,3,6,7,18,19,22,23],[8,9,12,13,24,25,28,29],[10,11,14,15,26,27,30,31]])
B4 = np.array([[0,2,8,10],[1,3,9,11],[4,6,12,14],[5,7,13,15],[16,18,24,26],[17,19,25,27],[20,22,28,30],[21,23,29,31]])
C32 = np.array([[0,1,4,5,8,9,12,13],[2,3,6,7,10,11,14,15]])
C32 = np.vstack([C32 + 16 * k for k in range(4)])


def _coluna(r0, passo, meia):
    r0 = np.array(r0)
    s = r0 + 1
    sw = lambda v: v.reshape(-1, 2, 4)[:, ::-1].reshape(-1)
    a = np.stack([r0, r0 + passo, sw(s), sw(s) + passo, sw(r0) + meia, sw(r0) + meia + passo, s + meia, s + meia + passo])
    return np.vstack([a, a + 2 * meia])


C8 = _coluna([0,4,16,20,32,36,48,52,2,6,18,22,34,38,50,54], 8, 64)
C4 = _coluna([0,8,32,40,64,72,96,104,2,10,34,42,66,74,98,106,4,12,36,44,68,76,100,108,6,14,38,46,70,78,102,110], 16, 128)


def _enderecos(w, h, bw, B, C):
    bh, bl = C.shape
    ph, pw = B.shape[0] * bh, B.shape[1] * bl
    y, x = np.mgrid[0:h, 0:w]
    pg = (y // ph) * max(1, bw * 64 // pw) + x // pw
    return (pg * 32 + B[(y % ph) // bh, (x % pw) // bl]) * C.size + C[y % bh, x % bl]


def info(b):
    t = struct.unpack_from('<Q', b, 32)[0]
    pixels, paleta = struct.unpack_from('<2I', b, 24)
    return dict(pixels=pixels, paleta=paleta, psm=t >> 20 & 63, w=1 << (t >> 26 & 15), h=1 << (t >> 30 & 15), tbw=t >> 14 & 63)


@functools.lru_cache(None)
def _mapas(psm, w, h, tbw):
    if psm == T8:
        uw, uh, r = w // 2, h // 2, _enderecos(w, h, tbw, B32, C8)
    else:
        uw, uh, r = w // 2, h // 4, _enderecos(w, h, tbw, B4, C4)
    u = _enderecos(uw, uh, max(1, tbw // 2), B32, C32)
    n = max(int(u.max()) * 4 + 4, (int(r.max()) >> (psm == T4)) + 1)
    return u, r, (n + 255) // 256 * 256


def _memoria(b):
    i = info(b)
    fim = len(b) - i['paleta']
    px = np.frombuffer(b[fim - i['pixels']:fim], '<u4')
    u, r, n = _mapas(i['psm'], i['w'], i['h'], i['tbw'])
    m = np.zeros(n // 4, '<u4')
    m[u.reshape(-1)[:len(px)]] = px[:u.size]
    return i, m.view(np.uint8), r


def indices(b):
    i, m, r = _memoria(b)
    return m[r] if i['psm'] == T8 else (m[r >> 1] >> ((r & 1) * 4)) & 15


def _csm1(p):
    q = p.copy()
    for k in range(0, 256, 32):
        q[k + 8:k + 16], q[k + 16:k + 24] = p[k + 16:k + 24].copy(), p[k + 8:k + 16].copy()
    return q


def paletas(b):
    """A primeira tem as cores. Com quatro, as outras guardam R, G e B no alfa, para a iluminacao."""
    i = info(b)
    P = np.frombuffer(b[len(b) - i['paleta']:], np.uint8).reshape(-1, 4)
    if i['psm'] == T8:
        if i['paleta'] == 4096:
            q = P.reshape(32, 32, 4)
            return [_csm1(q[y:y + 16, x:x + 16].reshape(-1, 4)) for y, x in ((0, 0), (0, 16), (16, 0), (16, 16))]
        return [_csm1(P[:256])]
    if i['paleta'] == 256:
        q = P.reshape(4, 16, 4)
        return [q[y:y + 2, x:x + 8].reshape(-1, 4) for y, x in ((0, 0), (0, 8), (2, 0), (2, 8))]
    return [P[k:k + 16] for k in range(0, len(P), 16)]


def nomes(b):
    """Um nome por paleta: <pixels>-<paleta>-<formato>, como o PCSX2 procura."""
    i, m, _ = _memoria(b)
    t8 = i['psm'] == T8
    bw, B, pw, ph = (16, B32, 128, 64) if t8 else (32, B4, 128, 128)
    largura = max(1, i['tbw'] * 64 // pw)
    blocos = []
    for y in range(0, i['h'], 16):
        for x in range(0, i['w'], bw):
            n = ((y // ph) * largura + x // pw) * 32 + B[(y % ph) // 16, (x % pw) // bw]
            blocos.append(m[n * 256:n * 256 + 256])
    a = xxhash.xxh3_64_intdigest(np.concatenate(blocos).tobytes())
    s = i['psm'] | (i['w'].bit_length() - 1) << 6 | (i['h'].bit_length() - 1) << 10
    return [f'{a:x}-{xxhash.xxh3_64_intdigest(p.tobytes()):x}-{s:08x}' for p in paletas(b)]


def canais(P):
    """Para cada paleta: None se tem imagem propria, ou 0/1/2 se o alfa so repete R/G/B da primeira."""
    out = [None]
    for p in P[1:]:
        achado = None
        if len(P) == 4:
            for c in range(3):
                if (np.abs(p[:, 3].astype(int) - np.minimum(P[0][:, c], 255)) <= 1).all():
                    achado = c
                    break
        out.append(achado)
    return out
