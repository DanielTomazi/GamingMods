"""Aplica ou remove o mod Todos os Packs na Loja (Yu-Gi-Oh! GX Tag Force Evolution, PS2, SLES-55017).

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


def arquivos_da_iso(f):
    """caminho -> (setor, tamanho), lido do indice do disco"""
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


def conferir(iso, quer='original'):
    with open(iso, 'rb') as f:
        pos = localizar(f, carregar())
        e = estado(f, pos)
    if e != quer:
        raise Erro({'mod': 'Esta ISO ja tem o mod.', 'original': 'Esta ISO nao tem o mod.',
                    'outro': 'Esta ISO nao e a versao esperada (PAL, SLES-55017) ou tem outro mod no mesmo lugar.'}[e])
    return pos


def aplicar(iso):
    pos = conferir(iso)
    with open(iso, 'r+b') as f:
        gravar(f, pos, 2)
    conferir(iso, 'mod')


def desfazer(iso):
    pos = conferir(iso, 'mod')
    with open(iso, 'r+b') as f:
        gravar(f, pos, 1)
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
