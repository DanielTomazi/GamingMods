"""Aplica ou remove o mod Exame de Admissao (Yu-Gi-Oh! GX Tag Force Evolution, PS2, SLES-55017). Precisa do numpy e do Pillow (10.1 ou mais novo).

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
MARCA = b'MOD-EXAME-ADMIS1'
JOGO = '/SLES_550.17;1'
PASTA = '/UMD/SCRIPT/ST01T01%s.EHP;1'
RETRATOS = '/UMD/DUEL/CUTIN.EHP;1'
RA, OBELISCO = 1, 2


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


def ler(f, o, n):
    f.seek(o)
    return f.read(n)


def situacao(iso):
    """le os remendos da ISO. Devolve (estado, json, [(posicao, bytes de agora, bytes do mod)], posicao da tabela, com_cartas)
    estado: 'original', 'mod' ou 'outro'; com_cartas: os mods de cartas ou de packs ja estavam na ISO"""
    J = carregar()
    with open(iso, 'rb') as f:
        arqs = arquivos_da_iso(f)
        for p in J['remendos'] + J['cartas']:
            if p['arquivo'] not in arqs:
                raise Erro('Esta ISO nao e a versao esperada (PAL, SLES-55017).')
        base = arqs[JOGO][0] * SETOR + J['trocas']['offset']
        n = J['padrao'] - J['trocas']['offset'] + 1
        pos, livre, posto, cartas = [], True, True, False
        for p in J['remendos'] + J['cartas']:
            o = arqs[p['arquivo']][0] * SETOR + p['offset']
            velho, novo = bytes.fromhex(p['original']), bytes.fromhex(p['novo'])
            d = ler(f, o, len(velho))
            livre &= d == velho or d.hex() == p.get('outro')
            cartas |= d != velho and d.hex() == p.get('outro')
            if o <= base < o + len(novo):
                novo = novo[:base - o] + d[base - o:base - o + n] + novo[base - o + n:]
            posto &= d == novo
            pos.append((o, d, novo))
    return 'original' if livre else 'mod' if posto else 'outro', J, pos, base, cartas


def conferir(iso, quer='original'):
    s = situacao(iso)
    if s[0] != quer:
        raise Erro({'mod': 'Esta ISO ja tem o mod.', 'original': 'Esta ISO nao tem o mod.',
                    'outro': 'Esta ISO nao e a versao esperada (PAL, SLES-55017) ou tem outro mod no mesmo lugar.'}[s[0]])
    return s


def dentro(d, nome):
    """(posicao, tamanho) de um arquivo dentro de um pacote EHP"""
    n, = struct.unpack_from('<I', d, 12)
    for i in range(n):
        a, b = struct.unpack_from('<2I', d, 16 + 8 * i)
        e = d.index(b'\0', a)
        if d[a:e].decode('latin1') == nome:
            return b, struct.unpack_from('<I', d, e + 1)[0]
    raise Erro('Nao achei %s dentro do pacote do jogo.' % nome)


def trocar(d, nome, novo):
    o, t = dentro(d, nome)
    if len(novo) != t:
        raise Erro('A imagem %s saiu com o tamanho errado.' % nome)
    return d[:o] + novo + d[o + t:]


def criar(f, arqs, J):
    """tudo o que o mod desenha, a partir dos arquivos da propria ISO"""
    import quartos
    import roteiro
    import uniforme as u
    from formatos import ehp_gravar, ehp_ler
    from kit import Acervo

    def inteiro(c):
        l, t = arqs[c]
        return ler(f, l * SETOR, t)

    def imagem(d, nome):
        o, t = dentro(d, nome)
        return d[o:o + t]
    print('montando os quartos')
    ac = Acervo(lambda n: inteiro('/UMD/FIELD/MAP/BG_%s.EHP;1' % n))
    versoes = {}
    for dorm, fn in quartos.QUARTOS.items():
        c = fn(ac)
        d = c.pacote('bg_02_08')
        if not c.alcance()[1] or not all(c.cel[p] for p in quartos.LIVRES):
            raise Erro('Um movel ficou no caminho dentro do quarto.')
        versoes['/UMD/FIELD/MAP/BG_02_08.EHP;1', dorm] = d
    print('vestindo o jogador')
    for v in ('sla', 'ver'):
        c = '/UMD/FIELD/SC_%s.EHP;1' % v.upper()
        d = inteiro(c)
        g = imagem(d, 'sd_play_%s.gim' % v)
        # RA: o uniforme do proprio jogador, que serve ao Slifer e ao Ra. OBELISCO: o casaco comprido
        for dorm, aluno in ((RA, None), (OBELISCO, u.ler(imagem(d, 'sd_mjm_b_%s.gim' % v))[0])):
            x, rec, _ = u.quadros(u.ler(g)[0], aluno)
            versoes[c, dorm] = trocar(d, 'sd_play_%s.gim' % v, u.gravar_tinta(g, x, rec))
    for c in J['trocas']['arquivos']:
        if (c, RA) in versoes:
            continue
        d = inteiro(c)
        g = imagem(d, 'mdl_bup01.gim')
        for dorm in (RA, OBELISCO):
            versoes[c, dorm] = trocar(d, 'mdl_bup01.gim', u.folha_retratos(g, dorm == OBELISCO))
    # o retrato pequeno do duelo fica no lugar das cores 2 e 3 do bone, que so o duelo em grupo usa
    pac = arqs[RETRATOS][0] * SETOR
    cab = ler(f, pac, 1 << 16)
    o, t = dentro(cab, 'cutin_player01.ehp')
    pl = ler(f, pac + o, t)
    rosto = imagem(pl, 'mini_bu_001.gim')
    direto = []
    for dorm, nome in ((RA, 'mini_bu_049.gim'), (OBELISCO, 'mini_bu_050.gim')):
        a, t = dentro(pl, nome)
        d = u.mini(rosto, dorm == OBELISCO)
        if len(d) != t:
            raise Erro('O retrato %s saiu com o tamanho errado.' % nome)
        direto.append((pac + o + a, d))
    print('escrevendo o roteiro nos cinco idiomas')
    P = [ehp_ler(inteiro(PASTA % l)) for l in 'BEFGIS']
    try:
        roteiro.editar(P[0], P[1:])
    except (AssertionError, ValueError, StopIteration, KeyError) as e:
        raise Erro('O roteiro desta ISO nao e o esperado: %r' % e)
    textos = [(PASTA % l, ehp_gravar(p, list(p))) for l, p in zip('BEFGIS', P)]
    return versoes, direto, textos


def trocas_de_arquivo(f, caminho, setor, tamanho):
    """aponta o arquivo para outro lugar da ISO: na tabela de arquivos do proprio jogo e no indice do disco"""
    onde = {}
    arqs = arquivos_da_iso(f, onde)
    l, t = arqs[caminho]
    a, n = arqs[JOGO]
    d = ler(f, a * SETOR, n)
    chave = struct.pack('<3I', l, (t + SETOR - 1) // SETOR, t)
    if d.count(chave) != 1:
        raise Erro('Nao achei o roteiro na tabela do jogo.')
    return [(a * SETOR + d.index(chave), struct.pack('<3I', setor, (tamanho + SETOR - 1) // SETOR, tamanho)),
            (onde[caminho] + 2, struct.pack('<I', setor) + struct.pack('>I', setor) + struct.pack('<I', tamanho) + struct.pack('>I', tamanho))]


def escrever(f, L):
    for o, d in L:
        f.seek(o)
        f.write(d)


def aplicar(iso):
    try:
        import numpy  # noqa: F401
        import PIL  # noqa: F401
    except ImportError as e:
        raise Erro('Falta o numpy ou o Pillow. Rode: python -m pip install numpy pillow  (%s)' % e)
    _, J, pos, base, cartas = conferir(iso)
    tam = os.path.getsize(iso)
    if tam % SETOR:
        raise Erro('O tamanho da ISO nao e multiplo de 2048. A copia pode estar incompleta.')
    # 1. monta tudo na memoria antes de encostar na ISO
    with open(iso, 'rb') as f:
        arqs = arquivos_da_iso(f)
        versoes, direto, textos = criar(f, arqs, J)
        corpo, lba = [], tam // SETOR

        def guarda(d):
            nonlocal lba
            r = (lba, (len(d) + SETOR - 1) // SETOR, len(d))
            corpo.append(d + bytes(-len(d) % SETOR))
            lba += r[1]
            return r
        novas = [(o, novo) for o, _, novo in pos]
        # dois setores no comeco guardam o que e preciso para desfazer
        guarda(bytes(2 * SETOR))
        tab = b''
        for i, c in zip(J['trocas']['indices'], J['trocas']['arquivos']):
            tab += struct.pack('<7I', i, *guarda(versoes[c, RA]), *guarda(versoes[c, OBELISCO]))
        novas.append((base, tab + bytes([cartas]) + bytes(3)))
        novas += direto
        for c, d in textos:
            novas += trocas_de_arquivo(f, c, guarda(d)[0], len(d))
        novas.append((16 * SETOR + 80, struct.pack('<I', lba) + struct.pack('>I', lba)))
        # os originais, na ordem de gravar. Desfaz-se de tras para a frente
        antes = [(o, d, ler(f, o, len(d))) for o, d in novas]
        cont = b''.join(struct.pack('<QI', o, len(a)) + a for o, _, a in antes)
        cab = MARCA + struct.pack('<QQII', tam, lba * SETOR, len(antes), len(cont))
        if len(cab) + len(cont) > 2 * SETOR:
            corpo.append(cont + bytes(-len(cont) % SETOR))
            onde = lba * SETOR
            lba += len(corpo[-1]) // SETOR
            novas[-1] = (16 * SETOR + 80, struct.pack('<I', lba) + struct.pack('>I', lba))
        else:
            onde = tam + 256
        cab = MARCA + struct.pack('<QQQII', tam, lba * SETOR, onde, len(antes), len(cont))
        x = bytearray(corpo[0])
        x[:len(cab)] = cab
        if onde == tam + 256:
            x[256:256 + len(cont)] = cont
        corpo[0] = bytes(x)
    corpo = b''.join(corpo)
    # 2. primeiro o conteudo novo no fim da ISO, depois o codigo que o usa
    try:
        with open(iso, 'r+b') as f:
            f.seek(tam)
            f.write(corpo)
            f.flush()
            if ler(f, tam, len(corpo) + 1) != corpo:
                raise Erro('O conteudo novo nao foi gravado direito.')
            escrever(f, novas)
            f.flush()
            os.fsync(f.fileno())
        conferir(iso, 'mod')
    except BaseException:
        with open(iso, 'r+b') as f:
            escrever(f, [(o, a) for o, _, a in reversed(antes)])
            f.truncate(tam)
        raise
    print('quartos, uniformes e roteiro novos, %.0f MB no fim da ISO' % (len(corpo) / 1e6))
    if cartas:
        print('os mods de cartas e de packs continuam valendo nas partidas antigas; nas novas vale a escolha feita no comeco')


def desfazer(iso):
    _, J, pos, base, _ = conferir(iso, 'mod')
    with open(iso, 'r+b') as f:
        l, = struct.unpack('<I', ler(f, base + 4, 4))
        ini = (l - 2) * SETOR
        m = ler(f, ini, 256)
        if m[:16] != MARCA or struct.unpack_from('<Q', m, 16)[0] != ini:
            raise Erro('Nao achei os dados do mod no fim da ISO.')
        fim, onde, n, t = struct.unpack_from('<QQII', m, 24)
        if os.path.getsize(iso) != fim:
            raise Erro('Outro mod foi aplicado depois deste. Remova primeiro o ultimo que voce aplicou.')
        d = ler(f, onde, t)
        L, o = [], 0
        for _ in range(n):
            a, k = struct.unpack_from('<QI', d, o)
            L.append((a, d[o + 12:o + 12 + k]))
            o += 12 + k
        escrever(f, reversed(L))
        f.flush()
        f.truncate(ini)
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
