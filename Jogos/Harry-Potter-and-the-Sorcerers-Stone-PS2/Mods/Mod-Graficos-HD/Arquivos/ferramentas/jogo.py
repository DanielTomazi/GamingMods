"""Leitura da ISO e dos pacotes .HOG do jogo. A ISO e aberta somente para leitura."""
import struct


class Jogo:
    def __init__(self, caminho):
        self.f = open(caminho, 'rb')
        self.arquivos = self._listar()

    def _listar(self):
        f = self.f
        f.seek(16 * 2048)
        vol = f.read(2048)
        if vol[1:6] != b'CD001':
            raise SystemExit('Este arquivo nao e uma ISO comum. Se estiver comprimida (CHD, CSO, GZ), converta para .iso.')
        saida = {}

        def andar(setor, tamanho, pasta):
            f.seek(setor * 2048)
            d = f.read(tamanho)
            o = 0
            while o < tamanho:
                r = d[o]
                if r == 0:
                    o = (o // 2048 + 1) * 2048
                    continue
                ini = struct.unpack_from('<I', d, o + 2)[0]
                tam = struct.unpack_from('<I', d, o + 10)[0]
                nome = d[o + 33:o + 33 + d[o + 32]]
                if nome not in (b'\0', b'\1'):
                    q = pasta + '/' + nome.decode('latin1').split(';')[0]
                    if d[o + 25] & 2:
                        andar(ini, tam, q)
                    else:
                        saida[q] = (tam, ini * 2048)
                o += r

        andar(struct.unpack_from('<I', vol, 158)[0], struct.unpack_from('<I', vol, 166)[0], '')
        return saida

    def pacote(self, q):
        """Itens de um .HOG: (nome, posicao, tamanho comprimido ou 0, tamanho real)."""
        tam, o = self.arquivos[q]
        f = self.f
        f.seek(o)
        n, dados, _, pastas = struct.unpack_from('<4I', f.read(24), 8)
        tabela = f.read(24 * n)
        f.seek(o + dados)
        nomes = f.read(tam - dados)
        texto = lambda i: nomes[i:nomes.index(b'\0', i)].decode('latin1')
        return [(texto(r[5]) + texto(pastas + r[4]), o + r[0], r[1], r[2])
                for r in struct.iter_unpack('<6I', tabela)]

    def ler(self, item):
        self.f.seek(item[1])
        return self.f.read(item[2] or item[3])


def _refpack(b):
    out = bytearray()
    i = 4

    def copiar(dist, n):
        s = len(out) - dist
        if dist >= n:
            out.extend(out[s:s + n])
        else:
            for k in range(n):
                out.append(out[s + k])

    while True:
        c = b[i]
        i += 1
        if c < 0x80:
            b1 = b[i]
            i += 1
            n = c & 3
            out.extend(b[i:i + n])
            i += n
            copiar(((c & 0x60) << 3 | b1) + 1, ((c >> 2) & 7) + 3)
        elif c < 0xC0:
            b1, b2 = b[i], b[i + 1]
            i += 2
            n = b1 >> 6
            out.extend(b[i:i + n])
            i += n
            copiar(((b1 & 63) << 8 | b2) + 1, (c & 63) + 4)
        elif c < 0xE0:
            b1, b2, b3 = b[i:i + 3]
            i += 3
            n = c & 3
            out.extend(b[i:i + n])
            i += n
            copiar(((c & 16) << 12 | b1 << 8 | b2) + 1, ((c & 12) << 6 | b3) + 5)
        else:
            n = ((c & 31) << 2) + 4
            if n <= 112:
                out.extend(b[i:i + n])
                i += n
            else:
                out.extend(b[i:i + (c & 3)])
                return bytes(out)


def descomprimir(b):
    """Os itens comprimidos sao blocos RefPack de ate 128 KB, cada um com o tamanho antes."""
    o = 0
    out = b''
    while o + 4 <= len(b):
        s = struct.unpack_from('<I', b, o)[0]
        out += _refpack(b[o:o + 4 + s])
        o += 4 + s
    return out
