"""Formatos do Tag Force (PS2): EHP (pacote), TGMS (modelo), GIM (textura) e HMP (grade de passos)."""
import struct
import numpy as np

U = struct.unpack_from


def ehp_ler(d):
    n, = U('<I', d, 12)
    r = {}
    for i in range(n):
        no, do = U('<2I', d, 16 + 8 * i)
        e = d.index(b'\0', no)
        r[d[no:e].decode('latin1')] = d[do:do + U('<I', d, e + 1)[0]]
    return r


def ehp_gravar(arqs, nomes=None):
    nomes = nomes or sorted(arqs)
    p = 24 + 8 * len(nomes)
    tab, txt = [], b''
    for n in nomes:
        tab.append(p + len(txt))
        txt += n.encode() + b'\0' + struct.pack('<I', len(arqs[n]))
    p = (p + len(txt) + 15) & ~15
    corpo, idx = b'', b''
    ofs = []
    partes = []
    for n in nomes:
        ofs.append(p)
        x = arqs[n] + bytes(-len(arqs[n]) % 16)
        partes.append(x)
        p += len(x)
    for a, b in zip(tab, ofs):
        idx += struct.pack('<2I', a, b)
    cab = b'EHP\x03' + struct.pack('<I', p) + b'NOT ' + struct.pack('<I', len(nomes))
    r = cab + idx + bytes(8) + txt
    return r + bytes(-len(r) % 16) + b''.join(partes)


class Modelo:
    """le um TGMS sem ossos; grupos() devolve (material, textura, triangulos Nx3x12)
    colunas: x y z u v nx ny nz r g b a"""

    def __init__(s, d):
        assert d[:4] == b'TGMS'
        h = U('<17I', d, 0)
        s.d, s.vo = d, h[2]
        s.mo, s.to, s.bo, s.ro, s.no = h[3], h[4], h[5], h[8], h[9]
        s.nm, s.nt = h[10], h[13]

    def grupos(s):
        d = s.d
        R = np.array(U('<16f', d, s.ro)).reshape(4, 4)
        out = []
        for i in range(s.nm):
            m = d[s.mo + 0xA4 * i:s.mo + 0xA4 * (i + 1)]
            nb, fb = U('<HH', m, 0x9C)
            am = np.frombuffer(m, 'u1', 4, 8) / 255.
            T = []
            for j in range(fb, fb + nb):
                vt, np_, fp = U('<IHH', d, s.bo + 24 * j + 16)
                for q in range(fp, fp + np_):
                    k, n, o = U('<3I', d, 0x60 + 12 * q)
                    v = np.frombuffer(d, '<f4', 20 * n, s.vo + o).reshape(n, 20)
                    c = np.frombuffer(d, '<u4', 20 * n, s.vo + o).reshape(n, 20)[:, 16:] / 255.
                    if not vt & 0x1c:
                        c = np.tile(am, (n, 1))
                    p = np.c_[v[:, 2:5], np.ones(n)] @ R
                    x = np.c_[p[:, :3], v[:, :2], v[:, 5:8], c]
                    if k == 3:
                        T.append(x.reshape(-1, 3, 12))
                    else:
                        a = np.arange(n - 2)
                        T.append(x[np.stack([a, a + 1 + (a & 1), a + 2 - (a & 1)], 1)])
            ti, = U('<i', m, 0x1c)
            nome = None
            if ti >= 0:
                s.tcc = getattr(s, 'tcc', {})
                o = s.no + U('<I', d, s.to + 0x28 * ti)[0]
                nome = d[o:d.index(b'\0', o)].decode('latin1').rsplit('.', 1)[0].lower()
                s.tcc[nome] = d[s.to + 0x28 * ti + 0xB]
                tr = U('<4f', d, s.to + 0x28 * ti + 0x14)
                for t in T:
                    t[:, :, 3:5] = t[:, :, 3:5] * tr[2:] + tr[:2]
            out.append((m, nome, np.concatenate(T) if T else np.zeros((0, 3, 12))))
        return out


def tms_gravar(grupos, com_alfa=()):
    """grupos: lista (material 0xA4 bytes, textura ou None, triangulos, usa_cor_de_vertice)
    com_alfa: as texturas que tem transparencia"""
    grupos = sorted((g for g in grupos if len(g[2])), key=lambda g: U('<I', g[0], 0)[0] & 1)
    opacos = sum(1 for g in grupos if not U('<I', g[0], 0)[0] & 1)
    P = np.concatenate([g[2][:, :, :3].reshape(-1, 3) for g in grupos])
    lo, hi = P.min(0), P.max(0)
    cen, esc = (lo + hi) / 2, float((hi - lo).max() / 2)
    texs = []
    for g in grupos:
        if g[1] and g[1] not in texs:
            texs.append(g[1])
    prims, vert, mats, bats = b'', [], b'', b''
    pos = 0
    LIM = 3000
    np_ = 0
    for i, (m, tx, T, vc) in enumerate(grupos):
        n = len(T) * 3
        x = T.reshape(-1, 12)
        v = np.zeros((n, 20), '<f4')
        v[:, 0:2] = x[:, 3:5]
        v[:, 2:5] = (x[:, :3] - cen) / esc
        v[:, 5:8] = x[:, 5:8]
        w = v.view('<u4')
        w[:, 8:16] = 0xcdcdcdcd
        w[:, 16:] = np.clip(np.round(x[:, 8:12] * 255), 0, 255).astype('<u4') if vc else 0xcdcdcdcd
        vert.append(v.tobytes())
        m = bytearray(m)
        struct.pack_into('<i', m, 0x1c, texs.index(tx) if tx else -1)
        nb = -(-n // LIM)
        struct.pack_into('<HH', m, 0x9C, nb, len(bats) // 24)
        for k in range(nb):
            c = min(LIM, n - k * LIM)
            bats += struct.pack('<8hIHH', *[-1] * 8, 0x1ff if vc else 0x1e3, 1, np_)
            prims += struct.pack('<3I', 3, c, pos)
            pos += c * 80
            np_ += 1
        mats += bytes(m)
    nomes, onome = b'', []
    for t in texs:
        onome.append(len(nomes))
        s = t.encode() + b'.tga\0'
        nomes += s + bytes(len(s) & 1)
    # o PS2 le os vertices por DMA, que so aceita enderecos multiplos de 16
    prims += b'\xcd' * (-(0x60 + len(prims)) % 16)
    vo = 0x60 + len(prims)
    mo = vo + pos
    to = mo + len(mats)
    bo = to + 0x28 * len(texs)
    ro = (bo + len(bats) + 15) & ~15
    no = ro + 64
    tt = b''
    for o, t in zip(onome, texs):
        r = bytearray(0x28)
        # o byte mais alto liga a transparencia da textura; sem ele o jogo desenha o retangulo inteiro
        struct.pack_into('<3I2i4fi', r, 0, o, 0, 0x01000101 if t in com_alfa else 0x101, -1, 0, 0, 0, 1, 1, -1)
        tt += bytes(r)
    raiz = struct.pack('<16f', esc, 0, 0, 0, 0, esc, 0, 0, 0, 0, esc, 0, *map(float, cen), 1)
    h = struct.pack('<4s16I6fI', b'TGMS', 0x60, vo, mo, to, bo, 0, 0, ro, no, len(grupos), 0, opacos,
                    len(texs), 0, 0, 0xFFFF, *map(float, lo), *map(float, hi), 0)
    r = h + prims + b''.join(vert) + mats + tt + bats
    r += bytes(ro - len(r)) + raiz + nomes
    return r, texs


def hmp_gravar(alt, cel):
    """alt: alturas (linhas+1, colunas+1); cel: 1 = da para andar (linhas, colunas); passos de 0,5"""
    r, c = cel.shape
    z, x = np.mgrid[0:r + 1, 0:c + 1]
    v = np.stack([x * .5, alt, z * .5], 2).astype('<f4').tobytes()
    return struct.pack('<6H2I', (r + 1) * (c + 1), c + 1, r + 1, r * c, c, r, 0x14, 0x14 + len(v)) + v + cel.astype('u1').tobytes()


def gim_ler(g):
    p = 16
    pal = img = None
    while p < len(g):
        i, _, sz = U('<HHI', g, p)
        if i in (4, 5):
            q = p + 16
            fmt, ordem, w, h, _, pa = U('<6H', g, q + 4)
            o, = U('<I', g, q + 28)
            x = (fmt, w, h, pa, g[q + o:p + sz])
            if i == 4:
                img = x
            else:
                pal = x
        p += 16 if i in (2, 3) else sz
    fmt, w, h, pa, d = img
    P = np.frombuffer(pal[4], 'u1')
    P = P[:len(P) // 4 * 4].reshape(-1, 4)
    if fmt == 5:
        if len(P) == 256:                # paleta na ordem do PS2
            i = np.arange(256)
            P = P[i & ~0x18 | (i & 8) << 1 | (i & 16) >> 1]
        s = (w + pa - 1) // pa * pa
        return P[np.frombuffer(d, 'u1', s * h).reshape(h, s)[:, :w]]
    s = (w // 2 + pa - 1) // pa * pa
    b = np.frombuffer(d, 'u1', s * h).reshape(h, s)
    return P[np.stack([b & 15, b >> 4], 2).reshape(h, -1)[:, :w]]
