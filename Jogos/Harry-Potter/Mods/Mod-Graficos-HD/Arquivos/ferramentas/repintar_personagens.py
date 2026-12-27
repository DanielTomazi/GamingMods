"""Repinta roupas, cabelo e pele dos personagens. Rode depois do gerar_texturas.py e antes de apagar a _trabalho.

python repintar_personagens.py "jogo.iso" "pasta de saida" --texconv texconv.exe

Usa o Stable Diffusion 1.5 com ControlNet Tile, no seu computador. Rostos e maos nao passam pela IA.
"""
import argparse
import os
import re
import subprocess
import time

import cv2
import numpy as np
from PIL import Image

import gerar_texturas

OUTROS = set('''herm_body_plain herm_hair hgd_body_bike hgd_body_pp james_potter256 james_potter_hair128
lily_potter_body256 lily_potter_hair128 mcg_body_pp snp_body_pp spr_body_hn ollivanderbody ollivanderhead quirhaed2a
quirhaeda quira-scarf quira-body-stone quira-stone-half quirasvol1 quirasvol2 volun goblin gnm_body_pp hat
wizblackgloves chubbychops1 chubbychops2 mrs_body_pp georgemedface m_body_01 m_head_01 bowtruckle1 cloak-invisible
lodeyelid_asian lodeyelid_black lodeyelid_european lodeyelid_oriental'''.split())
# Olhos, distintivos, efeitos, objetos e o cabelo de 32x32 dos alunos distantes, em que a IA inventa formas.
FORA = re.compile(r'[fm]p2_hair|_mr\d|_mra_|eyelash|_eyes?(_|$)|lens|glasses|wand$|badge|prj_|spb_|stk_|q0\d_|ghost|mouth|'
                  r'wings|wispy|cloaktie|hch_broom|doxy|puf_|hor_|frg_|tvr_|flf_|hdw_')
PEDIDO = {
    'cabelo': 'close-up of realistic human hair strands, fine individual hairs, glossy, highly detailed photo',
    'calca': 'woven wool trousers fabric, visible fine weave, cloth folds and creases, stitching, leather shoes, highly detailed photo',
    'capa': 'heavy black wool robe cloth, visible fine woven twill, soft folds and creases, stitched red trim, highly detailed photo',
    'trico': 'knitted wool sweater, visible knit stitches, wool fibers, ribbed cuffs, leather shoes, highly detailed photo',
    'criatura': 'creature hide, rough wrinkled skin and fur, fine detail, highly detailed photo',
    'conjunto': 'clothing fabric, woven cloth with visible weave, folds, seams, stitched leather, buttons, highly detailed photo',
}
FORCA = dict(cabelo=.6, calca=.55, capa=.6, trico=.6, criatura=.45, conjunto=.45)
EVITAR = 'text, letters, watermark, blurry, lowres, deformed, cartoon outline, person, body'


def material(s):
    if not (s in OUTROS or s.startswith('at_')) or FORA.search(s):
        return None
    if 'hair' in s:
        return 'cabelo'
    if re.search(r'face|hands|fingers|lodeyelid', s):
        return 'pele'
    if 'trousers' in s:
        return 'calca'
    if re.search(r'mrs_body|gyt_|^m_body|^m_head|bowtr|gnm_', s):
        return 'criatura'
    if re.search(r'cloak(_|$)|cloak-|^hat$|tabard', re.sub('withcloak|nocloak', '', s)):
        return 'capa'
    if re.search(r'jumper|cardigan', s):
        return 'trico'
    return 'conjunto'


def borrar(x, s):
    return cv2.GaussianBlur(x, (0, 0), s)


def mascara_de_pele(x):
    """Rostos e maos dentro de uma textura com o corpo todo, com olhos e boca incluidos."""
    h = cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(float)
    m = ((h[:, :, 0] < 14) | (h[:, :, 0] > 174)) & (h[:, :, 1] > 40) & (h[:, :, 1] < 178) & (h[:, :, 2] > 105)
    k = max(3, x.shape[1] // 64 | 1)
    um, cinco = np.ones((k, k), np.uint8), np.ones((k * 5, k * 5), np.uint8)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, um)
    m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, cinco), um)
    contornos, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    m = np.zeros_like(m)
    cv2.drawContours(m, [c for c in contornos if cv2.contourArea(c) > m.size * .002], -1, 1, -1)
    return borrar(m.astype(np.float32), k)[:, :, None]


def pintar_pele(x, semente):
    """Poros e contraste, por calculo: o desenho do rosto nao muda."""
    r = np.random.default_rng(semente)
    k = x.shape[1] / 1024

    def ruido(s):
        v = borrar(r.normal(0, 1, x.shape[:2]).astype(np.float32), s)
        return v / v.std()
    poros = np.minimum(ruido(1.3 * k + .4) - ruido(3.2 * k + .4) * .7, .8)
    ganho = 1 + .020 * poros + .006 * ruido(7 * k + 1)
    y = (x + .45 * (x - borrar(x, 14 * k + 1))) * ganho[:, :, None]
    y[:, :, 0] += ruido(22 * k + 1) * .5
    return y


def mascara_de_brasao(s, x, mat):
    H, W = x.shape[:2]
    m = np.zeros((H, W), np.float32)
    if mat == 'capa' and re.search('gryff|huffle|rav|slyth|hry', s) and 'mq1' not in s and 'tabard' not in s:
        v = x.max(2)
        m[int(H * .15):, :int(W * .58)] = 1
        m *= borrar(v.astype(np.float32), W / 90) > min(38, .4 * np.percentile(v, 97))
        m = cv2.dilate(m, np.ones((W // 40,) * 2, np.uint8))
    if 'mq1_cloak' in s:
        m[:int(H * .55), :int(W * .45)] = 1
    if re.search('[fm]p2_body', s):
        m[int(H * .5):, :int(W * .3)] = 1
    return borrar(m, W / 170)[:, :, None]


class IA:
    def __init__(self):
        import torch
        from diffusers import ControlNetModel, StableDiffusionControlNetImg2ImgPipeline, UniPCMultistepScheduler
        from huggingface_hub import hf_hub_download
        if not torch.cuda.is_available():
            raise SystemExit('O PyTorch nao encontrou uma placa NVIDIA. Veja a instalacao no Instrucoes.md.')
        self.torch = torch
        peso = hf_hub_download('comfyanonymous/ControlNet-v1-1_fp16_safetensors', 'control_v11f1e_sd15_tile_fp16.safetensors')
        cn = ControlNetModel.from_single_file(peso, config='lllyasviel/control_v11f1e_sd15_tile', torch_dtype=torch.float16)
        self.p = StableDiffusionControlNetImg2ImgPipeline.from_pretrained(
            'stable-diffusion-v1-5/stable-diffusion-v1-5', controlnet=cn, torch_dtype=torch.float16, variant='fp16', use_safetensors=True)
        self.p.scheduler = UniPCMultistepScheduler.from_config(self.p.scheduler.config)
        self.p.to('cuda')
        self.p.vae.enable_tiling()
        self.p.set_progress_bar_config(disable=True)

    def __call__(self, x, mat, semente):
        """None se o filtro de seguranca do modelo barrar a imagem duas vezes."""
        im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
        for n in (0, 1):
            r = self.p(PEDIDO[mat], negative_prompt=EVITAR, image=im, control_image=im, strength=FORCA[mat],
                       controlnet_conditioning_scale=.9, guidance_scale=6, num_inference_steps=22,
                       generator=self.torch.Generator('cuda').manual_seed(semente + n))
            if not (r.nsfw_content_detected and r.nsfw_content_detected[0]):
                return np.array(r.images[0]).astype(np.float32)
        return None


def repintar(ia, s, q, arquivo):
    mat = material(s)
    a = Image.open(arquivo).convert('RGBA')
    menor = np.array(a.convert('RGB'))
    w, h = a.size
    f = min(2, 1024 // max(w, h)) or 1
    # Canal por canal: redimensionar RGBA direto apaga a cor onde o alfa e zero.
    a = np.dstack([np.array(c.resize((w * f, h * f), Image.LANCZOS)) for c in a.split()])
    x = a[:, :, :3].astype(np.float32)
    k = x.shape[1] / 1024
    semente = int(q.split('-')[0][:7], 16)
    if mat == 'pele':
        y = pintar_pele(x, semente)
    else:
        B = 64
        m = gerar_texturas.modos(menor)
        X = np.pad(np.pad(x, ((B, B), (0, 0), (0, 0)), m[0]), ((0, 0), (B, B), (0, 0)), m[1])
        y = ia(X, mat, semente)
        pintou = y is not None
        if pintou:
            y = cv2.resize(y, (X.shape[1], X.shape[0]))
            y = (y + borrar(X - y, (30 if mat == 'capa' else 14) * k + 2))[B:-B, B:-B]
        else:
            y = x + .4 * (x - borrar(x, 10 * k + 1))
        if mat == 'trico' and pintou:
            cor = np.clip((borrar(x.max(2) - x.min(2), 6 * k + 1)[:, :, None] - 35) / 30, 0, 1)
            d = y - x
            y = x + d * cor + 18 * np.tanh(d / 18) * (1 - cor)
        if mat in ('conjunto', 'criatura'):
            limite = 26 if mat == 'conjunto' else 40
            y = x + limite * np.tanh((y - x) / limite)
        if mat == 'conjunto':
            p = mascara_de_pele(x)
            y = y * (1 - p) + pintar_pele(x, semente) * p
        if mat in ('capa', 'conjunto', 'trico', 'calca') and pintou:
            # Tecido escuro: clareia um pouco e reforca as dobras, senao tudo vira preto liso.
            escuro = np.clip((70 - borrar(x.max(2), 10 * k + 1)) / 50, 0, 1)[:, :, None] * (.6 if mat == 'conjunto' else 1)
            capa = mat == 'capa'
            d = (y - borrar(y, 26 * k + 1)).mean(2, keepdims=True)
            y = (x + d) * escuro + y * (1 - escuro) + d * (.25 + (1.6 if capa else .7) * escuro)
            y += (12 if capa else 6) * escuro * (x.max(2)[:, :, None] > 1)
        b = mascara_de_brasao(s, x, mat)
        y = y * (1 - b) + x * b
    return np.dstack([np.clip(y + .5, 0, 255).astype(np.uint8), a[:, :, 3]])


def main():
    p = argparse.ArgumentParser(description='Repinta os personagens do pacote HD.')
    p.add_argument('iso')
    p.add_argument('saida', help='a mesma pasta usada no gerar_texturas.py')
    p.add_argument('--texconv', required=True)
    p.add_argument('--so', nargs='*', help='repinta so estas texturas, pelo nome')
    a = p.parse_args()
    pasta = os.path.abspath(os.path.join(a.saida, '_trabalho'))
    destino = os.path.abspath(os.path.join(a.saida, 'SLUS-20826', 'replacements'))
    if not os.path.isdir(pasta + '/png') or not os.path.isdir(destino):
        raise SystemExit('Rode o gerar_texturas.py antes e mantenha a pasta _trabalho.')
    tarefas = {}
    for _, nm, can, _, nome in gerar_texturas.extrair(a.iso)[0]:
        s = nome.split('/')[-1][:-5].lower()
        if nome.startswith('models/') and material(s) and not {0, 1, 2} & set(can) and (not a.so or s in a.so):
            tarefas.setdefault(nm[0], s)
    os.makedirs(pasta + '/personagens', exist_ok=True)
    print(len(tarefas), 'texturas de personagens', flush=True)
    ia, ini = IA(), time.time()
    for n, (q, s) in enumerate(sorted(tarefas.items(), key=lambda t: t[1]), 1):
        f = f'{pasta}/personagens/{q}.png'
        if not os.path.exists(f):
            Image.fromarray(repintar(ia, s, q, f'{pasta}/png/{q}.png')).save(f, compress_level=1)
        print(f'[{(time.time() - ini) / 60:5.1f} min] {n}/{len(tarefas)} {s}', flush=True)
    lista = pasta + '/personagens.txt'
    with open(lista, 'w', encoding='utf-8') as f:
        f.write('\n'.join(os.path.join(pasta, 'personagens', q + '.png') for q in tarefas))
    subprocess.run([os.path.abspath(a.texconv), '-flist', lista, '-f', 'BC7_UNORM', '-m', '0', '-sepalpha', '-y',
                    '-nologo', '-srgb', '-o', destino], check=True, stdout=subprocess.DEVNULL)
    print('ok: personagens repintados em', destino)


if __name__ == '__main__':
    main()
