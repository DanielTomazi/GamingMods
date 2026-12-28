"""Refaz as texturas de Marc Ecko's Getting Up (PS2, SLUS-21032) para o PCSX2.

python gerar_texturas.py "jogo.iso" "pasta de saida" --esrgan realesrgan-ncnn-vulkan.exe --texconv texconv.exe

Pode ser interrompido: ao rodar de novo, continua de onde parou. Tudo roda no seu computador.
"""
import argparse
import os
import re
import shutil
import subprocess
import time

import cv2
import numpy as np
from PIL import Image

import jogo
from materiais import ASPERO, IMPRESSO, METAL, PELE, material

MARGEM = 16
SD = 'stable-diffusion-v1-5/stable-diffusion-v1-5'
EVITAR = 'text, letters, watermark, logo, blurry, lowres, jpeg artifacts, cartoon, painting, drawing, smooth, flat, cgi, person, holes, bullet holes, extra rivets'

# Recortes de verdade. Nas outras texturas a transparencia marca brilho (janela acesa), e a cor embaixo dela aparece no jogo
RECORTE = re.compile(r'graf|_tu_?\d|_t_?\d|_p_?\d|legend|paintover|tree|leaf|leaves|ivy|fence|chainlink|wire|barb|weed|bush|plant|obey|tag|sticker')


def borrar(x, s):
    return cv2.GaussianBlur(x, (0, 0), s)


def modos(a):
    """'wrap' quando as beiradas opostas combinam e a textura se repete no jogo; se nao, 'edge'."""
    saida = []
    for eixo in (0, 1):
        f = np.moveaxis(a.astype(float), eixo, 0)
        repete = np.abs(f[0] - f[-1]).mean() < 2.2 * (np.abs(np.diff(f, axis=0)).mean() + 2)
        saida.append('wrap' if repete else 'edge')
    return saida


def com_margem(a, m):
    p, z = (MARGEM, MARGEM), (0, 0)
    return np.pad(np.pad(a, (p, z, z), m[0]), (z, p, z), m[1])


def separar(T, pasta):
    """Grava cor e transparencia de cada textura, com margem, para o Real-ESRGAN."""
    for k, (nome, d) in T.items():
        if os.path.exists(f'{pasta}/x4/{k}.png'):
            continue
        a = jogo.imagem(d)
        cor, alfa = a[:, :, :3], np.minimum(a[:, :, 3].astype(int) * 2, 255).astype(np.uint8)
        vazio = alfa == 0
        if vazio.any() and not vazio.all() and 'meshes' not in nome and ('levels' not in nome or RECORTE.search(nome)):   # evita halo escuro em volta dos recortes
            perto = cv2.dilate((~vazio).astype(np.uint8), np.ones((7, 7)))[:, :, None]
            cor = np.where(perto, cv2.inpaint(cor.copy(), vazio.astype(np.uint8), 3, cv2.INPAINT_TELEA), cor)
        m = modos(cor)
        Image.fromarray(com_margem(cor, m)).save(f'{pasta}/x1/{k}.png')
        if alfa.min() < 250:
            Image.fromarray(com_margem(np.repeat(alfa[:, :, None], 3, 2), m)).save(f'{pasta}/x1/{k}_a.png')


class IA:
    """Stable Diffusion 1.5 (Realistic Vision 5.1) guiado pela imagem original com ControlNet Tile."""
    def __init__(self):
        import torch
        from diffusers import AutoencoderKL, ControlNetModel, DPMSolverMultistepScheduler, StableDiffusionControlNetImg2ImgPipeline
        from huggingface_hub import hf_hub_download
        if not torch.cuda.is_available():
            raise SystemExit('O PyTorch nao encontrou uma placa NVIDIA. Veja a instalacao no Instrucoes.md.')
        self.torch, f16 = torch, torch.float16
        rede = ControlNetModel.from_single_file(
            hf_hub_download('comfyanonymous/ControlNet-v1-1_fp16_safetensors', 'control_v11f1e_sd15_tile_fp16.safetensors'),
            config='lllyasviel/control_v11f1e_sd15_tile', torch_dtype=f16)
        vae = AutoencoderKL.from_pretrained(SD, subfolder='vae', variant='fp16', torch_dtype=f16)
        self.p = StableDiffusionControlNetImg2ImgPipeline.from_single_file(
            hf_hub_download('SG161222/Realistic_Vision_V5.1_noVAE', 'Realistic_Vision_V5.1_fp16-no-ema.safetensors'),
            config=SD, controlnet=rede, vae=vae, torch_dtype=f16, safety_checker=None)
        self.p.scheduler = DPMSolverMultistepScheduler.from_config(self.p.scheduler.config, use_karras_sigmas=True)
        self.p.to('cuda')
        self.p.vae.enable_tiling()
        self.p.set_progress_bar_config(disable=True)

    def __call__(self, x, pedido, forca, fiel, semente):
        im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
        return np.array(self.p(pedido, negative_prompt=EVITAR, image=im, control_image=im, strength=forca, guidance_scale=6,
                               controlnet_conditioning_scale=fiel, num_inference_steps=24,
                               generator=self.torch.Generator('cuda').manual_seed(semente)).images[0])


def multiplo(v):
    return int(round(v / 8)) * 8


def letras(leitor, cor):
    """Mapa 0..1 de onde ha texto escrito e altura das letras, em pixels do original."""
    h, w = cor.shape[:2]
    g = max(2, min(6, 768 // max(h, w)))
    achados, _ = leitor(cv2.resize(cor, (w * g, h * g), interpolation=cv2.INTER_CUBIC)[:, :, ::-1].copy(), use_rec=True, use_cls=False)
    m, altura = np.zeros((h, w), np.float32), []
    for quad, texto, nota in achados or []:
        if nota < .5 or sum(c.isalnum() for c in texto) < 2:
            continue
        q = np.array(quad, np.float32) / g
        cv2.fillPoly(m, [np.round(q).astype(np.int32)], 1.)
        altura.append(min(np.linalg.norm(q[0] - q[3]), np.linalg.norm(q[0] - q[1])))
    return cv2.dilate(m, np.ones((3, 3))), min(altura, default=0)


def letra_nitida(cor, tam):
    """Amplia texto minusculo sem inventar forma: so deixa mais firme a passagem entre letra e fundo."""
    x = cv2.resize(cor, tam, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    f = tam[0] // cor.shape[1]
    n = np.ones((2 * f + 1,) * 2)
    lo, hi = borrar(cv2.erode(x, n), f), borrar(cv2.dilate(x, n), f)
    t = np.clip((x - lo) / (hi - lo + 1e-3), 0, 1)
    t = t * t * (3 - 2 * t)
    return np.clip(lo + (hi - lo) * t, 0, 255) * .7 + x * .3


def pintar(ia, x4, f, mat, semente):
    """Material novo em duas passadas, com as cores e o desenho do original. f = ampliacao final."""
    pedido, forca, fiel = mat
    h, w = x4.shape[0] // 4, x4.shape[1] // 4
    # 1a passada: troca o material, perto de 640 pixels, onde o modelo trabalha melhor
    g = max(1, min(4, 640 // max(h, w)), 320 / min(h, w))
    x = cv2.resize(x4, (multiplo(w * g), multiplo(h * g)), interpolation=cv2.INTER_AREA)
    y = ia(x, pedido + ', highly detailed photo, sharp focus, 8k texture', forca, fiel, semente).astype(np.float32)
    # 2a passada: detalhe fino no tamanho final
    y = cv2.resize(y, (multiplo(w * f), multiplo(h * f)), interpolation=cv2.INTER_LANCZOS4)
    y = ia(y + .5 * (y - borrar(y, 2)), pedido + ', macro photo, extremely detailed, sharp focus, 8k texture', .33, .75, semente)
    y = cv2.resize(y, (w * f, h * f)).astype(np.float32)
    o = cv2.resize(x4, (w * f, h * f), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    # Cor e claridade das areas grandes voltam a ser as do jogo
    A, B = cv2.cvtColor(y / 255, cv2.COLOR_RGB2YCrCb), cv2.cvtColor(o / 255, cv2.COLOR_RGB2YCrCb)
    r = max(6, (5 if forca > .7 else 3) * f / 2 + 1)
    z = A.copy()
    z[:, :, 0] += borrar(B[:, :, 0], r * 2.5) - borrar(A[:, :, 0], r * 2.5)
    for i in (1, 2):
        z[:, :, i] = (A[:, :, i] - borrar(A[:, :, i], r)) * .7 + borrar(B[:, :, i], r)
    y = np.clip(cv2.cvtColor(z, cv2.COLOR_YCrCb2RGB) * 255, 0, 255)
    if fiel >= .8:
        # Onde o original tem desenho forte (letra, logotipo, olho) e a IA nao o seguiu, volta o original ampliado
        b1 = borrar(z[:, :, 0], .35 * f + .5) - borrar(z[:, :, 0], 3 * f)
        b2 = borrar(B[:, :, 0], .35 * f + .5) - borrar(B[:, :, 0], 3 * f)
        v1, v2, cv = (borrar(v, 2.2 * f) for v in (b1 * b1, b2 * b2, b1 * b2))
        m = np.clip((np.sqrt(v2) - .035) / .04, 0, 1) * np.clip((.86 - cv / np.sqrt(v1 * v2 + 1e-8)) / .12, 0, 1)
        m = borrar(cv2.dilate(m, np.ones((f * 2 + 1,) * 2)), f)[:, :, None]
        y = y * (1 - m) + o * m
    return y


def aspereza(y, cor, f):
    o = cv2.resize(cor.mean(2).astype(np.float32), (y.shape[1], y.shape[0]), interpolation=cv2.INTER_CUBIC)
    return np.clip(y + .5 * (o - borrar(o, 1.3 * f))[:, :, None], 0, 255)



def graos(y, forca, semente):
    """Pedrinhas do asfalto e do concreto, em dois tamanhos."""
    r = np.random.default_rng(semente).normal(0, 1, y.shape[:2]).astype(np.float32)
    n = 0
    for a, b, peso in ((.8, 1.8, 1.), (1.8, 4., .8)):
        x = borrar(r, a) - borrar(r, b)
        n = n + peso * x / x.std()
    return np.clip(y * (1 + forca * np.clip(n, -2, 3))[:, :, None], 0, 255)


def refazer(ia, leitor, k, nome, d, pasta):
    mat = material(nome)
    a = jogo.imagem(d)
    h, w = a.shape[:2]
    cor = a[:, :, :3].astype(np.float32)
    if mat and 'meshes' in nome.lower() and np.abs(cor - borrar(cor, 3)).mean() < 1.5:
        mat = None   # peca lisa: a IA inventaria desenho onde nao ha nada
    if mat and mat[0] == METAL and max(h, w) <= 64:   # pouca informacao: a IA inventaria pecas
        mat = METAL, .4, 1.0
    f = (1024 if max(h, w) >= 128 else 512) // max(h, w) if mat else 4
    x4 = np.array(Image.open(f'{pasta}/x4/{k}.png').convert('RGB'))
    tam = (x4.shape[1] // 4 * f, x4.shape[0] // 4 * f)
    if 'stars' in nome.lower():   # o Real-ESRGAN apaga as estrelas, achando que sao ruido
        x4 = cv2.resize(np.array(Image.open(f'{pasta}/x1/{k}.png').convert('RGB')), tam, interpolation=cv2.INTER_CUBIC)
    y = pintar(ia, x4, f, mat, int(k[:6], 16)) if mat else cv2.resize(x4, tam, interpolation=cv2.INTER_CUBIC)
    if mat:
        margem = np.array(Image.open(f'{pasta}/x1/{k}.png').convert('RGB'))
        if mat[0] == IMPRESSO and max(h, w) <= 128:   # placa minuscula: a IA embaralha as letras
            y = letra_nitida(margem, tam)
        if ASPERO.search(mat[0]):
            y = aspereza(y, margem, f)
        if 'asphalt' in mat[0] or 'concrete' in mat[0]:
            y = graos(y, .11 if 'asphalt' in mat[0] else .035, int(k[:6], 16))
        texto, altura = letras(leitor, margem)
        if altura:
            volta = letra_nitida(margem, tam) if altura < 16 else cv2.resize(x4, tam, interpolation=cv2.INTER_CUBIC).astype(np.float32)
            m = borrar(cv2.resize(texto, tam), f)[:, :, None]
            y = y * (1 - m) + volta * m
        if mat[0] == PELE:   # poros
            r = np.random.default_rng(int(k[:6], 16)).normal(0, 1, y.shape[:2]).astype(np.float32)
            r = borrar(r, .9) - borrar(r, 2.2)
            y = np.clip(y * (1 + .03 * r / r.std())[:, :, None], 0, 255)
    alfa = np.full(y.shape[:2], 255.)
    if os.path.exists(f'{pasta}/x4/{k}_a.png'):
        alfa = cv2.resize(np.array(Image.open(f'{pasta}/x4/{k}_a.png').convert('L')), tam, interpolation=cv2.INTER_CUBIC).astype(float)
        if len(np.unique(a[:, :, 3])) <= 3:   # recorte de borda dura
            alfa = np.clip((alfa - 128) * 3 + 128, 0, 255)
    q = MARGEM * f
    return np.dstack([y, np.clip(alfa / 2 + .5, 0, 128)])[q:-q, q:-q].astype(np.uint8)   # no PS2, 128 e opaco


def main():
    p = argparse.ArgumentParser(description="Refaz as texturas de Marc Ecko's Getting Up para o PCSX2.")
    p.add_argument('iso')
    p.add_argument('saida')
    p.add_argument('--esrgan', required=True)
    p.add_argument('--texconv', required=True)
    p.add_argument('--so', help='refaz so as texturas com este trecho no nome (para testar)')
    a = p.parse_args()
    pasta = os.path.abspath(os.path.join(a.saida, '_trabalho'))
    destino = os.path.abspath(os.path.join(a.saida, 'SLUS-21032', 'replacements'))
    for d in (*(f'{pasta}/{s}' for s in ('x1', 'x4', 'png', 'dds')), destino):
        os.makedirs(d, exist_ok=True)
    T = jogo.texturas(a.iso)
    if a.so:
        T = {k: v for k, v in T.items() if a.so.lower() in v[0]}
    print(len(T), 'texturas na ISO. Ampliando...', flush=True)
    separar(T, pasta)
    novas = [f for f in os.listdir(f'{pasta}/x1') if not os.path.exists(f'{pasta}/x4/{f}')]
    if novas:
        shutil.rmtree(f'{pasta}/fila', ignore_errors=True)
        os.makedirs(f'{pasta}/fila')
        for f in novas:
            shutil.copyfile(f'{pasta}/x1/{f}', f'{pasta}/fila/{f}')
        subprocess.run([os.path.abspath(a.esrgan), '-i', f'{pasta}/fila', '-o', f'{pasta}/x4', '-n', 'realesrgan-x4plus'], check=True,
                       stderr=subprocess.DEVNULL)
    falta = sorted((k for k in T if not os.path.exists(f'{pasta}/png/{k}.png')), key=lambda k: (not T[k][0].lower().startswith('meshes\\chars'), T[k][0]))
    ia = IA() if any(material(T[k][0]) for k in falta) else None
    from rapidocr_onnxruntime import RapidOCR
    leitor = RapidOCR()
    inicio = time.time()
    for n, k in enumerate(falta, 1):
        t = f'{pasta}/png/{k}.tmp'
        Image.fromarray(refazer(ia, leitor, k, *T[k], pasta)).save(t, 'PNG', compress_level=1)
        os.replace(t, f'{pasta}/png/{k}.png')
        if n % 20 == 0 or n == len(falta):
            print(f'[{(time.time() - inicio) / 60:5.1f} min] {n}/{len(falta)} {T[k][0]}', flush=True)
    print('Convertendo...', flush=True)
    with open(f'{pasta}/lista.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(os.path.join(pasta, 'png', k + '.png') for k in T))
    subprocess.run([os.path.abspath(a.texconv), '-flist', f'{pasta}/lista.txt', '-f', 'BC7_UNORM', '-m', '0', '-sepalpha', '-srgb', '-y',
                    '-nologo', '-bc', 'q', '-o', f'{pasta}/dds'], check=True, stdout=subprocess.DEVNULL)
    total = 0
    for k, (_, d) in T.items():
        for n in jogo.nomes(d):
            shutil.copyfile(f'{pasta}/dds/{k}.dds', f'{destino}/{n}.dds')
            total += 1
    print('ok:', total, 'arquivos em', destino)


if __name__ == '__main__':
    main()
