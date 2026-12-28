"""Aplica o mod Menu de Personagens (Bully: Canis Canem Edit, PS2, SLUS-21269).

Uso: python aplicar_mod.py "original.iso" "saida.iso"
A ISO original so e lida. O resultado vai para o arquivo de saida, que nao pode existir ainda."""
import os
import shutil
import struct
import sys

SETOR = 2048
AQUI = os.path.dirname(os.path.abspath(__file__))
MENU = os.path.join(AQUI, '..', 'menu.lur')
VAGA = 'SObjTest.lur'      # script de teste dos criadores, que o jogo nunca carrega: vira o menu
GANCHO = 'STimeCycle.lur'  # script que fica sempre ativo durante o jogo: passa a chamar o menu
CABECALHO = bytes.fromhex('1b4c7561500104040406080909043bafef4b')


def achar(f, caminho):
    """Posicao e tamanho de um arquivo da ISO."""
    f.seek(16 * SETOR)
    vol = f.read(SETOR)
    if vol[1:6] != b'CD001':
        raise SystemExit('Este arquivo nao e uma ISO comum. Se estiver comprimida (CHD, CSO, GZ), converta para .iso.')
    setor, tam = struct.unpack_from('<I', vol, 158)[0], struct.unpack_from('<I', vol, 166)[0]
    for parte in caminho.split('/'):
        f.seek(setor * SETOR)
        d, o, achou = f.read(tam), 0, None
        while o < len(d):
            if d[o] == 0:
                o = (o // SETOR + 1) * SETOR
                continue
            nome = d[o + 33:o + 33 + d[o + 32]].decode('latin1').split(';')[0]
            if nome == parte:
                achou = struct.unpack_from('<I', d, o + 2)[0], struct.unpack_from('<I', d, o + 10)[0]
            o += d[o]
        if not achou:
            raise SystemExit('Esta ISO nao e a versao americana de Bully: Canis Canem Edit para PS2 (SLUS-21269).')
        setor, tam = achou
    return setor * SETOR, tam


def acrescentar_import(b, script):
    """Acrescenta ImportScript("script") ao fim do bloco principal de um script compilado (Lua 5.0)."""
    if b[:18] != CABECALHO:
        raise SystemExit('Script do jogo em formato inesperado.')
    o = 18

    def inteiro():
        nonlocal o
        o += 4
        return struct.unpack_from('<I', b, o - 4)[0]

    def texto():
        nonlocal o
        n = inteiro()
        o += n
        return b[o - n:o]

    def funcao():
        """Percorre uma funcao e devolve onde ficam pilha, constantes e codigo."""
        nonlocal o
        texto()
        o += 4 + 3
        pilha = o
        o += 1
        linhas = inteiro()
        o += 4 * linhas
        for _ in range(inteiro()):
            texto()
            o += 8
        for _ in range(inteiro()):
            texto()
        k0 = o
        n = inteiro()
        for _ in range(n):
            tipo = b[o]
            o += 1
            if tipo == 3:
                o += 4
            elif tipo == 4:
                texto()
            elif tipo != 0:
                raise SystemExit('Script do jogo em formato inesperado.')
        k1 = o
        for _ in range(inteiro()):
            funcao()
        c0 = o
        instrucoes = inteiro()
        o += 4 * instrucoes
        return pilha, k0, n, k1, c0, o

    pilha, k0, nk, k1, c0, c1 = funcao()
    const = b''.join(b'\4' + struct.pack('<I', len(t) + 1) + t + b'\0' for t in (b'ImportScript', script.encode()))
    op = lambda *i: struct.pack('<%dI' % len(i), *i)
    chamada = op(5 | nk << 6,                      # GETGLOBAL 0 "ImportScript"
                 1 | (nk + 1) << 6 | 1 << 24,      # LOADK     1 "script"
                 25 | 1 << 6 | 2 << 15)            # CALL      0 2 1
    nc = struct.unpack_from('<I', b, c0)[0]
    # a ultima instrucao e o RETURN, que continua por ultimo
    novo = (b[:k0] + struct.pack('<I', nk + 2) + b[k0 + 4:k1] + const + b[k1:c0]
            + struct.pack('<I', nc + 3) + b[c0 + 4:c1 - 4] + chamada + b[c1 - 4:c1])
    novo = bytearray(novo)
    novo[pilha] = max(novo[pilha], 2)
    return bytes(novo)


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    origem, saida = sys.argv[1:]
    if os.path.exists(saida):
        raise SystemExit('O arquivo de saida ja existe: ' + saida)
    menu = open(MENU, 'rb').read()

    with open(origem, 'rb') as f:
        achar(f, 'SLUS_212.69')
        pdir, tdir = achar(f, 'SCRIPTS/SCRIPTS.DIR')
        pimg, _ = achar(f, 'SCRIPTS/SCRIPTS.IMG')
        f.seek(pdir)
        tabela = f.read(tdir)
        itens = {}
        for i in range(0, tdir, 32):
            ini, n, nome = struct.unpack_from('<II24s', tabela, i)
            itens[nome.split(b'\0')[0].decode('latin1')] = (pimg + ini * SETOR, n * SETOR)
        if VAGA not in itens or GANCHO not in itens:
            raise SystemExit('Esta ISO nao e a versao americana de Bully: Canis Canem Edit para PS2 (SLUS-21269).')
        f.seek(itens[GANCHO][0])
        gancho = f.read(itens[GANCHO][1])
    if b'SObjTest.lua\0' in gancho:
        raise SystemExit('Esta ISO ja tem o mod. Use a original.')

    trocas = []
    for nome, dados in ((GANCHO, acrescentar_import(gancho, 'SObjTest.lua')), (VAGA, menu)):
        pos, espaco = itens[nome]
        if len(dados) > espaco:
            raise SystemExit('%s nao cabe: %d de %d bytes' % (nome, len(dados), espaco))
        trocas.append((pos, dados.ljust(espaco, b'\0')))

    print('Copiando a ISO, aguarde...')
    parcial = saida + '.parcial'
    shutil.copyfile(origem, parcial)
    with open(parcial, 'r+b') as g:
        for pos, dados in trocas:
            g.seek(pos)
            g.write(dados)
        for pos, dados in trocas:
            g.seek(pos)
            if g.read(len(dados)) != dados:
                raise SystemExit('Erro ao gravar a ISO.')
    os.rename(parcial, saida)
    print('ok:', saida)


if __name__ == '__main__':
    main()
