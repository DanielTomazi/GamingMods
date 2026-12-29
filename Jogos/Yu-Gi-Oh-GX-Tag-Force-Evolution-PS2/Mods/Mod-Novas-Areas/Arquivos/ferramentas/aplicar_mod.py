"""Aplica ou remove o mod Novas Areas (Yu-Gi-Oh! GX Tag Force Evolution, PS2, SLES-55017). Precisa do numpy e do Pillow (10.1 ou mais novo).

  python aplicar_mod.py "entrada.iso" "saida.iso"   cria um clone com o mod
  python aplicar_mod.py "jogo.iso"                  altera a propria ISO
  python aplicar_mod.py --remover "jogo.iso"        desfaz
"""
import json
import os
import shutil
import struct
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SETOR = 2048


class Erro(Exception):
    pass


def arquivos_da_iso(f, onde=None):
    """caminho -> (setor, tamanho), lido do indice do disco; onde recebe a posicao do registro na ISO"""
    def pasta(lba, tam, pre):
        f.seek(lba * SETOR)
        d = f.read(tam)
        o = 0
        while o < len(d):
            n = d[o]
            if n == 0:
                o = (o // SETOR + 1) * SETOR
                continue
            l, = struct.unpack_from('<I', d, o + 2)
            t, = struct.unpack_from('<I', d, o + 10)
            nome = d[o + 33:o + 33 + d[o + 32]]
            if nome not in (b'\0', b'\1'):
                p = pre + '/' + nome.decode('latin1')
                if d[o + 25] & 2:
                    pasta(l, t, p)
                else:
                    r[p] = (l, t)
                    if onde is not None:
                        onde[p] = lba * SETOR + o
            o += n
    r = {}
    f.seek(16 * SETOR)
    d = f.read(SETOR)
    if d[1:6] != b'CD001':
        raise Erro('Este arquivo nao e uma ISO comum (talvez esteja comprimido em CHD, CSO ou GZ).')
    pasta(*struct.unpack_from('<I4xI', d, 158), '')
    return r


def carregar():
    with open(os.path.join(AQUI, '..', 'remendos.json'), encoding='utf-8') as a:
        return json.load(a)


def localizar(f, remendos):
    """posicao de cada remendo na ISO"""
    arqs = arquivos_da_iso(f)
    r = []
    for p in remendos:
        if p['arquivo'] not in arqs:
            raise Erro('Esta ISO nao e a versao esperada (PAL, SLES-55017).')
        r.append((arqs[p['arquivo']][0] * SETOR + p['offset'], bytes.fromhex(p['original']), bytes.fromhex(p['novo'])))
    return r


def estado(f, pos):
    """'original', 'mod' ou 'outro'"""
    a = b = True
    for o, velho, novo in pos:
        f.seek(o)
        d = f.read(len(velho))
        a &= d == velho
        b &= d == novo
    return 'original' if a else 'mod' if b else 'outro'


def gravar(f, pos, qual):
    for p in pos:
        f.seek(p[0])
        f.write(p[qual])
    f.flush()
    os.fsync(f.fileno())


MARCA = b'MOD-NOVAS-AREAS1'
JOGO = '/SLES_550.17;1'
ROTINAS = ('/UMD/SCRIPT/ST01T01B.EHP;1', '/UMD/SCRIPT/ST02T01B.EHP;1')


def trocas_de_arquivo(f, caminho, setor, tamanho):
    """aponta o arquivo para outro lugar da ISO: na tabela de arquivos do proprio jogo e no indice do disco.
    devolve [(posicao, bytes novos)]"""
    onde = {}
    arqs = arquivos_da_iso(f, onde)
    l, t = arqs[caminho]
    a, n = arqs[JOGO]
    f.seek(a * SETOR)
    d = f.read(n)
    chave = struct.pack('<3I', l, (t + SETOR - 1) // SETOR, t)
    if d.count(chave) != 1:
        raise Erro('Nao achei o arquivo de rotinas na tabela do jogo.')
    return [(a * SETOR + d.index(chave), struct.pack('<3I', setor, (tamanho + SETOR - 1) // SETOR, tamanho)),
            (onde[caminho] + 2, struct.pack('<I', setor) + struct.pack('>I', setor) + struct.pack('<I', tamanho) + struct.pack('>I', tamanho))]


def ler_tabela(tab, f):
    f.seek(arquivos_da_iso(f)[tab['arquivo']][0] * SETOR + tab['offset'])
    return f.read(8 * tab['n'])


def conferir(iso, quer='original'):
    """a tabela de arquivos fica em zero no json; na ISO com o mod ela tem os setores de verdade"""
    J = carregar()
    with open(iso, 'rb') as f:
        pos = localizar(f, J['remendos'])
        base = arquivos_da_iso(f)[J['tabela']['arquivo']][0] * SETOR + J['tabela']['offset']
        tab = ler_tabela(J['tabela'], f)
        com = []
        for o, velho, novo in pos:
            if o <= base < o + len(novo):
                novo = novo[:base - o] + tab + novo[base - o + len(tab):]
            com.append((o, velho, novo))
        e = estado(f, com)
    if e != quer:
        raise Erro({'mod': 'Esta ISO ja tem o mod.', 'original': 'Esta ISO nao tem o mod.',
                    'outro': 'Esta ISO nao e a versao esperada (PAL, SLES-55017) ou tem outro mod no mesmo lugar.'}[e])
    return J, com, base


def aplicar(iso):
    try:
        import areas
        import rotinas
        from kit import Acervo
        from PIL import Image
        from texturas import foto_gim
    except ImportError as e:
        raise Erro('Falta o numpy ou o Pillow. Rode: python -m pip install numpy pillow  (%s)' % e)
    J, pos, base = conferir(iso)
    if [a['nome'] for a in areas.AREAS] != J['areas']:
        raise Erro('areas.py e remendos.json nao combinam. Baixe os dois de novo.')
    # as fotos do canto do mapa: fotos/000-nome.jpg, na ordem das areas
    pasta = os.path.join(AQUI, '..', 'fotos')
    fotos = sorted(n for n in os.listdir(pasta) if n.endswith('.jpg')) if os.path.isdir(pasta) else []
    if [n[:3] for n in fotos] != ['%03d' % i for i in range(len(areas.AREAS))]:
        raise Erro('A pasta fotos esta incompleta. Baixe a pasta Arquivos inteira.')
    # 1. monta tudo na memoria antes de encostar na ISO
    with open(iso, 'rb') as f:
        arqs = arquivos_da_iso(f)

        def mapa(n):
            l, t = arqs['/UMD/FIELD/MAP/BG_%s.EHP;1' % n]
            f.seek(l * SETOR)
            return f.read(t)
        ac = Acervo(mapa)
        f.seek(16 * SETOR + 80)
        volume = f.read(8)

        def inteiro(c):
            f.seek(arqs[c][0] * SETOR)
            return f.read(arqs[c][1])
        scripts = [inteiro(c) for c in ROTINAS]
    tam = os.path.getsize(iso)
    if tam % SETOR:
        raise Erro('O tamanho da ISO nao e multiplo de 2048. A copia pode estar incompleta.')
    lba = tam // SETOR
    corpo = [b'']
    passos = []
    lba += 1
    tab = b''
    for n in fotos:                            # o jogo procura as fotos logo antes da primeira area
        with Image.open(os.path.join(pasta, n)) as im:
            d = foto_gim(im)
        if len(d) > J['tabela']['setores_foto'] * SETOR:
            raise Erro('Foto grande demais: ' + n)
        corpo.append(d + bytes(J['tabela']['setores_foto'] * SETOR - len(d)))
        lba += J['tabela']['setores_foto']
    for i, a in enumerate(areas.AREAS):
        print('\rmontando as areas: %d de %d' % (i + 1, len(areas.AREAS)), end='', flush=True)
        c = a['fn'](ac)
        if not c.alcance()[1]:
            raise Erro('A saida ficou bloqueada em ' + a['nome'])
        d = c.pacote('bg_' + a['luz'])
        passos.append(c.cel.copy())
        tab += struct.pack('<2I', lba, len(d))
        corpo.append(d + bytes(-len(d) % SETOR))
        lba += len(corpo[-1]) // SETOR
    print('\nmontando a rotina dos personagens')
    try:
        novos = rotinas.montar(scripts[0], scripts[1], passos)[:2]
    except (AssertionError, ValueError) as e:
        raise Erro('Nao consegui montar as rotinas: %s' % e)
    trocas = []
    with open(iso, 'rb') as f:
        for c, d in zip(ROTINAS, novos):
            trocas += trocas_de_arquivo(f, c, lba, len(d))
            corpo.append(d + bytes(-len(d) % SETOR))
            lba += len(corpo[-1]) // SETOR
        # o primeiro setor guarda o que e preciso para desfazer
        cab = MARCA + struct.pack('<Q', tam) + volume + struct.pack('<I', len(trocas))
        antes = []
        for o, d in trocas:
            f.seek(o)
            antes.append((o, f.read(len(d))))
            cab += struct.pack('<QI', o, len(d)) + antes[-1][1]
    corpo[0] = cab + bytes(SETOR - len(cab))
    corpo = b''.join(corpo)
    # 2. primeiro os mapas no fim da ISO, depois o codigo que os usa
    try:
        with open(iso, 'r+b') as f:
            f.seek(tam)
            f.write(corpo)
            f.flush()
            f.seek(tam)
            if f.read() != corpo:
                raise Erro('Os mapas nao foram gravados direito.')
            gravar(f, pos, 2)
            for o, d in trocas:
                f.seek(o)
                f.write(d)
            f.seek(base)
            f.write(tab)
            f.seek(16 * SETOR + 80)
            f.write(struct.pack('<I', lba) + struct.pack('>I', lba))
        conferir(iso, 'mod')
    except BaseException:
        with open(iso, 'r+b') as f:
            gravar(f, pos, 1)
            for o, d in antes:
                f.seek(o)
                f.write(d)
            f.seek(16 * SETOR + 80)
            f.write(volume)
            f.truncate(tam)
        raise
    print('%d areas com foto no mapa e rotinas novas, %.0f MB no fim da ISO' % (len(areas.AREAS), len(corpo) / 1e6))


def desfazer(iso):
    J, pos, base = conferir(iso, 'mod')
    with open(iso, 'r+b') as f:
        ini = struct.unpack('<I', ler_tabela(J['tabela'], f)[:4])[0] - 1 - J['tabela']['n'] * J['tabela']['setores_foto']
        f.seek(ini * SETOR)
        m = f.read(SETOR)
        if m[:16] != MARCA or struct.unpack_from('<Q', m, 16)[0] != ini * SETOR:
            raise Erro('Nao achei os mapas do mod no fim da ISO.')
        # o que veio depois deste mod se perderia no corte: o fim dos dados dele tem de ser o fim da ISO
        n, = struct.unpack_from('<I', m, 32)
        o = 36
        t = ler_tabela(J['tabela'], f)[-8:]
        for _ in range(n):
            onde, q = struct.unpack_from('<QI', m, o)
            o += 12 + q
            if q != 12:                        # o registro do disco: setor e tamanho do ultimo arquivo
                f.seek(onde)
                r = f.read(12)
                t = r[:4] + r[8:12]
        s, q = struct.unpack('<2I', t)
        if (s + (q + SETOR - 1) // SETOR) * SETOR != os.path.getsize(iso):
            raise Erro('Outro mod foi aplicado depois deste. Remova primeiro o ultimo que voce aplicou.')
        gravar(f, pos, 1)
        f.seek(16 * SETOR + 80)
        f.write(m[24:32])
        # versoes antigas do mod nao mexiam nas rotinas: ali o numero de trocas e zero
        n, = struct.unpack_from('<I', m, 32)
        o = 36
        for _ in range(n):
            onde, t = struct.unpack_from('<QI', m, o)
            f.seek(onde)
            f.write(m[o + 12:o + 12 + t])
            o += 12 + t
        f.truncate(ini * SETOR)
    conferir(iso)


def main():
    args = [a for a in sys.argv[1:] if a != '--remover']
    remover = '--remover' in sys.argv
    if not args or len(args) > 2 or (remover and len(args) != 1):
        print(__doc__)
        return 1
    entrada = args[0]
    if not os.path.isfile(entrada):
        raise Erro('Arquivo nao encontrado: ' + entrada)
    if remover:
        desfazer(entrada)
        print('ok mod removido')
        return 0
    if len(args) == 1:
        aplicar(entrada)
        print('ok mod aplicado')
        return 0
    saida = args[1]
    if os.path.exists(saida):
        raise Erro('O arquivo de saida ja existe: ' + saida)
    conferir(entrada)
    if shutil.disk_usage(os.path.dirname(os.path.abspath(saida))).free < os.path.getsize(entrada) + (256 << 20):
        raise Erro('Nao ha espaco livre para criar a copia.')
    tmp = saida + '.parcial'
    try:
        print('copiando a ISO...')
        shutil.copyfile(entrada, tmp)
        aplicar(tmp)
        os.rename(tmp, saida)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print('ok mod aplicado em ' + saida)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Erro as e:
        print('ERRO:', e)
        sys.exit(1)
    except PermissionError as e:
        print('ERRO: sem permissao para abrir o arquivo. Feche o emulador e tente de novo.', e)
        sys.exit(1)
