"""Gera o pacote de texturas HD a partir da sua ISO.

python gerar_texturas.py "jogo.iso" "pasta de saida" --esrgan realesrgan-ncnn-vulkan.exe --texconv texconv.exe
"""
import argparse
import functools
import hashlib
import os
import re
import subprocess
import time
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image

import jogo
import textura

BORDA = 16
# Mapas de luz: ficam com o original. Ampliados, criam linhas nas paredes e no chao.
NUMERADA = re.compile(r'\d{3}\.btga$')
NAO_E_LUZ = re.compile(r'options_bg|james|lily|nimbus|dga_|fern_|crowdtest')


def mapa_de_luz(nome):
    s = nome.split('/')[-1]
    return 'lightmapped' in s or bool(NUMERADA.search(s)) and not NAO_E_LUZ.search(s)


def extrair(iso):
    """Uma tarefa por textura: (dados, nomes, canais, nomes a gravar, nome no jogo)."""
    j = jogo.Jogo(iso)
    if not any('SLUS_208.26' in q for q in j.arquivos):
        raise SystemExit('Esta ISO nao e a versao americana (SLUS-20826).')
    vistos, unicas, tarefas, feitos = set(), {}, [], set()
    for q in j.arquivos:
        if not q.endswith('.HOG'):
            continue
        for item in j.pacote(q):
            if not item[0].endswith('.btga'):
                continue
            b = j.ler(item)
            k = hashlib.md5(b).digest()
            if k in vistos:
                continue
            vistos.add(k)
            if item[2]:
                b = jogo.descomprimir(b)
            assert len(b) == item[3], item[0]
            unicas.setdefault(hashlib.md5(b[4:]).digest(), (item[0], b))
    for nome, b in unicas.values():
        i = textura.info(b)
        if not i['pixels'] or i['psm'] not in (textura.T8, textura.T4) or mapa_de_luz(nome):
            continue
        nm = textura.nomes(b)
        novos = set(nm) - feitos
        if novos:
            feitos |= novos
            tarefas.append((b, nm, textura.canais(textura.paletas(b)), novos, nome))
    return tarefas, feitos


def modos(a):
    """Por eixo: 'wrap' se a textura se repete sem emenda, 'edge' se nao."""
    def repete(eixo):
        v = np.moveaxis(a.astype(float), eixo, 0)
        return np.abs(v[0] - v[-1]).mean() <= 1.6 * max(1.5, np.abs(np.diff(v, axis=0)).mean())
    return ['wrap' if repete(e) else 'edge' for e in (0, 1)]


def margem(a, m):
    resto = ((0, 0),) * (a.ndim - 2)
    a = np.pad(a, ((BORDA, BORDA), (0, 0)) + resto, m[0])
    return np.pad(a, ((0, 0), (BORDA, BORDA)) + resto, m[1])


def ampliar(x):
    return cv2.resize(x, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)


def reduzir(x):
    return cv2.resize(x, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)


def preparar(pasta, t):
    b, nm, can, novos, _ = t
    P, ix = textura.paletas(b), textura.indices(b)
    for k, q in enumerate(nm):
        if can[k] is not None or q not in novos:
            continue
        a = sem_moldura(P[k][ix])
        cor, alfa = a[:, :, :3], a[:, :, 3]
        m = modos(cor)
        if (cor.max(axis=(0, 1)) != cor.min(axis=(0, 1))).any():
            Image.fromarray(margem(cor, m)).save(f'{pasta}/entrada/{q}_c.png', compress_level=1)
        if alfa.max() != alfa.min():
            x = np.clip(alfa.astype(float) * 255 / max(1, alfa.max()), 0, 255).astype(np.uint8)
            Image.fromarray(margem(np.dstack([x] * 3), m)).save(f'{pasta}/entrada/{q}_a.png', compress_level=1)


def corrigir(orig, hd, forca):
    """Devolve as cores e o detalhe do original que a IA alterou."""
    orig, hd = orig.astype(np.float32), hd.astype(np.float32)
    erro = orig - reduzir(hd).reshape(orig.shape)
    baixo = cv2.GaussianBlur(erro, (0, 0), 2).reshape(orig.shape)
    return hd + ampliar(baixo).reshape(hd.shape) + forca * ampliar(erro - baixo).reshape(hd.shape)


def granular(orig, hd, semente):
    """Grao fino, so onde o original ja tinha textura."""
    g = orig.astype(np.float32).mean(2)
    amp = ampliar(cv2.GaussianBlur(np.abs(g - cv2.GaussianBlur(g, (0, 0), 1.2)), (0, 0), 3))
    r = np.random.default_rng(semente).normal(0, 1, hd.shape[:2]).astype(np.float32)
    r = cv2.GaussianBlur(r, (0, 0), .8) * 2
    return hd + (r * np.minimum(amp * .45, 5))[:, :, None]


def sem_moldura(a):
    """Alguns icones tem uma moldura de 1 pixel quase invisivel, que em HD vira um retangulo."""
    alfa = a[:, :, 3]
    borda = np.concatenate([alfa[0], alfa[-1], alfa[:, 0], alfa[:, -1]])
    dentro = np.concatenate([alfa[1, 1:-1], alfa[-2, 1:-1], alfa[1:-1, 1], alfa[1:-1, -2]])
    if 4 <= np.median(borda) and borda.max() <= 20 and np.median(dentro) == 0:
        a = a.copy()
        a[0, :, 3] = a[-1, :, 3] = a[:, 0, 3] = a[:, -1, 3] = 0
    return a


def montar(pasta, q, a):
    a = sem_moldura(a)
    H, W = a.shape[:2]
    A = margem(a, modos(a[:, :, :3]))
    corte = lambda v: v[4 * BORDA:4 * (BORDA + H), 4 * BORDA:4 * (BORDA + W)]
    f = f'{pasta}/saida/{q}_c.png'
    if os.path.exists(f):
        s = corrigir(A[:, :, :3], np.array(Image.open(f).convert('RGB')), .75)
        s = granular(A[:, :, :3], s, int(q.split('-')[0], 16))
        cor = np.clip(corte(s) + .5, 0, 255).astype(np.uint8)
    else:
        cor = np.broadcast_to(a[0, 0, :3], (4 * H, 4 * W, 3))
    f = f'{pasta}/saida/{q}_a.png'
    mn, mx = int(a[:, :, 3].min()), int(a[:, :, 3].max())
    if os.path.exists(f):
        t = np.array(Image.open(f).convert('L')).astype(np.float32) * mx / 255
        alfa = np.clip(corte(corrigir(A[:, :, 3], t, .5)) + .5, mn, mx)
        alfa[alfa < 2] = 0
        alfa = alfa.astype(np.uint8)
    else:
        alfa = np.full((4 * H, 4 * W), mx, np.uint8)
    return np.dstack([cor, alfa])


def finalizar(pasta, t):
    b, nm, can, novos, _ = t
    P, ix = textura.paletas(b), textura.indices(b)
    base = None
    for k, q in enumerate(nm):
        if can[k] is None:
            if k and q not in novos:
                continue
            img = montar(pasta, q, P[k][ix])
            base = img if k == 0 else base
        elif q in novos:
            img = np.zeros_like(base)
            img[:, :, 3] = base[:, :, can[k]]
        if q in novos:
            Image.fromarray(img).save(f'{pasta}/png/{q}.png', compress_level=1)


def main():
    p = argparse.ArgumentParser(description='Gera as texturas HD a partir da sua ISO.')
    p.add_argument('iso')
    p.add_argument('saida')
    p.add_argument('--esrgan', required=True, help='caminho do realesrgan-ncnn-vulkan.exe')
    p.add_argument('--texconv', required=True, help='caminho do texconv.exe')
    a = p.parse_args()
    for f in (a.iso, a.esrgan, a.texconv):
        if not os.path.isfile(f):
            raise SystemExit('Arquivo nao encontrado: ' + f)
    pasta = os.path.abspath(os.path.join(a.saida, '_trabalho'))
    destino = os.path.abspath(os.path.join(a.saida, 'SLUS-20826', 'replacements'))
    if os.path.exists(pasta) or os.path.exists(destino):
        raise SystemExit('A pasta de saida ja tem um pacote. Escolha outra ou apague a anterior.')
    for d in ('entrada', 'saida', 'png'):
        os.makedirs(f'{pasta}/{d}')
    os.makedirs(destino)
    ini = time.time()
    diz = lambda *x: print(f'[{(time.time() - ini) / 60:5.1f} min]', *x, flush=True)

    diz('Lendo as texturas da ISO...')
    tarefas, todos = extrair(a.iso)
    diz(len(tarefas), 'texturas,', len(todos), 'arquivos a gerar')
    with Pool(min(10, os.cpu_count() or 1)) as pool:
        pool.map(functools.partial(preparar, pasta), tarefas, 8)
        diz('Ampliando com a IA (a parte mais demorada)...')
        subprocess.run([os.path.abspath(a.esrgan), '-i', f'{pasta}/entrada', '-o', f'{pasta}/saida',
                        '-n', 'realesrgan-x4plus', '-s', '4'], check=True, stderr=subprocess.DEVNULL)
        falta = set(os.listdir(f'{pasta}/entrada')) - set(os.listdir(f'{pasta}/saida'))
        if falta:
            raise SystemExit(f'A IA deixou de gerar {len(falta)} imagens. Verifique a placa de video.')
        diz('Ajustando cores e detalhes...')
        pool.map(functools.partial(finalizar, pasta), tarefas, 4)
    diz('Convertendo para DDS...')
    lista = f'{pasta}/lista.txt'
    with open(lista, 'w', encoding='utf-8') as f:
        f.write('\n'.join(os.path.join(pasta, 'png', q + '.png') for q in sorted(todos)))
    subprocess.run([os.path.abspath(a.texconv), '-flist', lista, '-f', 'BC7_UNORM', '-m', '0', '-sepalpha', '-y',
                    '-nologo', '-srgb', '-o', destino], check=True, stdout=subprocess.DEVNULL)
    prontos = {f[:-4] for f in os.listdir(destino)}
    if prontos != todos:
        raise SystemExit(f'Faltaram {len(todos - prontos)} arquivos na conversao.')
    diz('ok:', len(prontos), 'texturas em', destino)
    print('Para repintar os personagens, rode agora o repintar_personagens.py. Se nao for usar, pode apagar a _trabalho.')


if __name__ == '__main__':
    main()
