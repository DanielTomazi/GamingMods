"""Leitor de GIM: devolve formato, medidas, dados crus e paleta crua."""
import struct
import numpy as np
U = struct.unpack_from

def ler(g, p0=0):
    if g[p0:p0+4] != b'MIG.': return None
    p = p0 + 16
    img = pal = None
    fim = len(g)
    while p + 16 <= fim:
        i, _, sz, prox, dados = U('<HHIII', g, p)
        if i not in (2, 3, 4, 5, 0xff) or sz < 16: break
        if i in (4, 5):
            q = p + 16
            hs, _, fmt, ordem, w, h, bpp, pa, ha = U('<9H', g, q)
            o, = U('<I', g, q + 28)
            tot, = U('<I', g, q + 32)
            nq, = U('<H', g, q + 0x2a) if q+0x2c<=fim else (1,)
            x = dict(fmt=fmt, ordem=ordem, w=w, h=h, bpp=bpp, pa=pa, ha=ha, dados=bytes(g[q+o:p+sz]), ini=q+o, nq=nq)
            if i == 4: img = x
            else: pal = x
        p += 16 if i in (2, 3) else sz
    if img is None: return None
    return img, pal
