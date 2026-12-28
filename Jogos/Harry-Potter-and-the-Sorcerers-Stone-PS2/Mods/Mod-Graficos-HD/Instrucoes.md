# Mod Gráficos HD

Mod para **Harry Potter and the Sorcerer's Stone** (PS2, versão americana, SLUS-20826) que refaz as texturas do jogo com **4 vezes mais resolução** em cada direção: personagens, Hogwarts, objetos, feitiços, quadribol, retratos e menus. São **5.263 arquivos**.

Os personagens recebem ainda um **repinte**: tecido com trama e dobras, cabelo com fios, tricô nos suéteres e pele com mais textura.

Funciona no emulador **PCSX2**. A ISO não é modificada, e o save continua valendo.

[Como instalar](#como-colocar-o-mod-no-jogo) · [Imagens](#o-mod-no-jogo) · [Arquivos do mod](#arquivos-do-mod)

## O mod no jogo

As duas versões estão na mesma resolução (6x). O que muda são as texturas e os filtros.

**Personagens**

![Harry de frente, antes e depois](Galeria/personagem-frente.jpg)

![Harry de costas, antes e depois](Galeria/personagem-costas.jpg)

**Dormitório da Grifinória**

![Dormitório antes e depois](Galeria/dormitorio.jpg)

![Detalhe do dormitório antes e depois](Galeria/detalhe-dormitorio.jpg)

**Escadaria**

![Escadaria antes e depois](Galeria/escada.jpg)

![Detalhe da escadaria antes e depois](Galeria/detalhe-escada.jpg)

**Loja do Olivaras**

![Loja do Olivaras antes e depois](Galeria/olivaras.jpg)

![Detalhe da loja do Olivaras antes e depois](Galeria/detalhe-olivaras.jpg)

## O que não muda

- **Os modelos 3D.** O rosto e as roupas ganham detalhe, mas os rostos mantêm o desenho original e o contorno dos personagens continua com os mesmos polígonos do PS2.
- **Os mapas de luz.** Ampliados, eles criavam linhas nas paredes, então o mod usa os originais.
- **Os vídeos** do jogo.

## O que foi testado

| Teste | Situação |
|---|---|
| Menus, prólogo, loja do Olivaras, dormitório e escadaria | Testado no PCSX2 2.9.268, sem defeitos visíveis |
| Personagens repintados | Harry e Olivaras testados no jogo; os outros, só conferidos nas imagens |
| Velocidade | 100% nas cenas do dormitório, em 6x, com uma RTX 4060 |
| Resto de Hogwarts, demais feitiços, quadribol e chefes | Texturas geradas, mas não conferidas no jogo |
| Outras placas de vídeo | Não testado |
| PlayStation 2 real | Não funciona |

## Como colocar o mod no jogo

As texturas vêm da arte do jogo, por isso não estão neste repositório. Um programa as cria a partir da **sua** ISO.

### 1. Baixe o que é preciso

- Sua ISO da versão americana (NTSC-U, **SLUS-20826**), em `.iso`.
- [Python 3](https://www.python.org/downloads/). Na instalação, marque **Add python.exe to PATH**.
- [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0), arquivo `realesrgan-ncnn-vulkan-20220424-windows.zip`. Extraia tudo.
- [texconv.exe](https://github.com/microsoft/DirectXTex/releases), da Microsoft.
- Este repositório: na página inicial, **Code > Download ZIP**, e extraia.

É preciso Windows, uma placa de vídeo com Vulkan e cerca de 15 GB livres durante a criação. O pacote pronto ocupa 2,4 GB.

### 2. Crie as texturas

1. Abra a pasta `Jogos/Harry-Potter-and-the-Sorcerers-Stone-PS2/Mods/Mod-Graficos-HD/Arquivos/ferramentas`.
2. Clique na barra de endereço, digite `cmd` e aperte Enter.
3. Rode os comandos, trocando os caminhos pelos seus:

```bat
python -m pip install -r requirements.txt
python gerar_texturas.py "C:\Jogos\Harry Potter.iso" "C:\Jogos\HP-HD" --esrgan "C:\Jogos\realesrgan\realesrgan-ncnn-vulkan.exe" --texconv "C:\Jogos\texconv.exe"
```

Levou 17 minutos com uma RTX 4060; em placas mais fracas demora mais. No fim aparece uma linha com `ok`. Guarde a pasta `_trabalho` se for fazer o passo seguinte.

### 3. Repinte os personagens (opcional)

Sem este passo, os personagens ficam em HD, mas sem os tecidos e cabelos novos. Ele exige uma placa **NVIDIA** com 8 GB e cerca de 10 GB livres, porque baixa um modelo de IA (Stable Diffusion 1.5) na primeira vez. Tudo roda no seu computador.

```bat
python -m pip install torch --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r requirements-personagens.txt
python repintar_personagens.py "C:\Jogos\Harry Potter.iso" "C:\Jogos\HP-HD" --texconv "C:\Jogos\texconv.exe"
```

Levou cerca de 35 minutos com uma RTX 4060. No fim aparece uma linha com `ok`. Depois disso, a pasta `_trabalho` pode ser apagada.

### 4. Copie para o PCSX2

Copie a pasta `SLUS-20826` criada para dentro da pasta `textures` do PCSX2, normalmente `Documentos\PCSX2\textures`. O resultado deve ser:

```text
Documentos\PCSX2\textures\SLUS-20826\replacements\*.dds
```

### 5. Ative

1. Feche o PCSX2.
2. Abra `Documentos\PCSX2\gamesettings\SLUS-20826_C71A6146.ini` no Bloco de Notas. Se não existir, crie.
3. Acrescente o bloco abaixo e salve. Se já houver uma seção `[EmuCore/GS]`, junte as linhas a ela.

```ini
[EmuCore/GS]
LoadTextureReplacements = true
PrecacheTextureReplacements = true
upscale_multiplier = 6
MaxAnisotropy = 16
TriFilter = 2
dithering_ps2 = 3
accurate_blending_unit = 2
```

Isso vale só para este jogo.

### Compare com o original

Nas teclas de atalho do PCSX2, escolha uma tecla livre, como F7, para **Toggle Texture Replacements**. Durante o jogo, ela liga e desliga as texturas HD na hora.

### Problemas comuns

| Problema | O que fazer |
|---|---|
| Nada mudou no jogo | Confira o caminho das texturas e se o jogo é o SLUS-20826 |
| O jogo ficou lento | Troque `upscale_multiplier` para 4 ou 3 |
| O computador fica sem memória ao abrir | Troque `PrecacheTextureReplacements` para `false` |
| "Esta ISO nao e a versao americana" | O mod só foi feito para a SLUS-20826 |

Para conferir a sua ISO, rode `certutil -hashfile "sua.iso" SHA256`. O resultado deve ser:

```text
3eef56919a53d0d4ee9b6c2080fc63ed596665b46f1ebd4fd8b363cede603f24
```

### Como remover

Apague o bloco do arquivo `.ini`, ou troque `LoadTextureReplacements` para `false`. Para liberar espaço, apague a pasta `SLUS-20826` de `textures`.

## Arquivos do mod

| Item | O que é |
|---|---|
| `ferramentas/gerar_texturas.py` | Cria o pacote de texturas |
| `ferramentas/repintar_personagens.py` | Repinta roupas, cabelo e pele dos personagens |
| `ferramentas/jogo.py` | Lê a ISO e os pacotes `.HOG` do jogo |
| `ferramentas/textura.py` | Lê as texturas e calcula o nome que o PCSX2 procura |
| `ferramentas/requirements.txt`, `ferramentas/requirements-personagens.txt` | Bibliotecas do Python usadas pelos programas |

[Voltar para Harry Potter and the Sorcerer's Stone](../../README.md)
