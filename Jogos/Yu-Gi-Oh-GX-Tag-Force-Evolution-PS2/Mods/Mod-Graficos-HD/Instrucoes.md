# Mod Gráficos HD

Mod para **Yu-Gi-Oh! GX Tag Force Evolution** (PS2, versão europeia, PAL, SLES-55017) que troca as texturas do jogo por versões em alta resolução: personagens, mapa da ilha, cenários, cenas da história, campos de duelo, menus e loja. É a adaptação, para o PS2, de um pacote feito por fãs para a versão de PSP.

Funciona no emulador **PCSX2**. A ISO não é modificada, e o save continua valendo.

[Como instalar](#como-colocar-o-mod-no-jogo) · [Como remover](#como-remover) · [Arquivos do mod](#arquivos-do-mod) · [Créditos](#créditos)

## O que muda

| Parte do jogo | De onde vem |
|---|---|
| Retratos dos 49 personagens nas conversas, com todas as expressões | Pacote, remontado no formato do PS2 |
| Mapa da ilha de dia, à tarde e à noite, e fotos dos locais | Pacote |
| Cenas ilustradas da história | Pacote; duas foram só ampliadas, porque a cena do PS2 é diferente |
| Rostos nos duelos, modelos 3D e bonecos que andam pela Academia | Pacote, com o que faltava ampliado |
| Zonas do campo, ícones de ação, números e contadores | Pacote |
| Packs, caixas e atendentes da loja | Pacote |
| Tela de título, janelas, letreiros e os demais cenários | Ampliação da arte do PS2, que não existe ou é outra no PSP |
| Uniformes do [Exame de Admissão](../Mod-Exame-de-Admissao/Instrucoes.md), nas 15 combinações de cores | Pacote, recolorido; a cauda do casaco do Obelisco, em parte das direções, é redesenhada a partir da arte do PS2 |
| Áreas do mod [Novas Áreas](../Mod-Novas-Areas/Instrucoes.md) e quartos do Exame de Admissão | Ampliação, se a sua ISO tiver esses mods; as fotos das áreas no mapa vêm do próprio mod, já em alta resolução |

As cartas ficam no mod [Cartas HD](../Mod-Cartas-HD/Instrucoes.md). Um não depende do outro.

## O que não muda

- **Os modelos 3D**, que mantêm a forma original.
- **Os textos do jogo**, que são escritos com a fonte original e no idioma escolhido.
- **Os vídeos.**

## Requisitos

- **PCSX2** 2.0 ou mais novo. No PlayStation 2 real, as texturas em HD não funcionam.
- Sua ISO de Tag Force Evolution da versão europeia (PAL, **SLES-55017**), original ou com os outros mods desta página de jogo.
- Sua ISO de *Yu-Gi-Oh! GX Tag Force* do PSP, versão americana (**ULUS-10136**), de onde o programa lê a posição das peças dos retratos.
- O pacote de texturas de *GX Tag Force* para PPSSPP descrito em [Créditos](#créditos), com as pastas `cards`, `characters`, `ui` e as demais.
- [Python 3](https://www.python.org/downloads/), com **Add python.exe to PATH** marcado na instalação.
- O arquivo [RealESRGAN_x4plus_anime_6B.pth](https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth), usado para ampliar o que o pacote não tem.
- Placa de vídeo **NVIDIA** e cerca de 4 GB livres.

## O que foi testado

| Teste | Situação |
|---|---|
| Nome das texturas, comparado com um cálculo já confirmado no PCSX2 | Funcionou |
| Encaixe dos retratos, do mapa e das cenas, conferido em imagens montadas | Funcionou |
| Texturas em HD no PCSX2 | Funcionou |
| Uniformes em alta resolução, no PCSX2 | Ainda não testado |
| Texturas refeitas das áreas novas e fotos do mapa, no PCSX2 | Ainda não testado |
| PlayStation 2 real | Não funciona |

## Como colocar o mod no jogo

As imagens vêm da arte do jogo e do trabalho de outras pessoas, por isso não estão neste repositório. Um programa as cria a partir dos **seus** arquivos.

### 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo.

### 2. Crie as texturas

Abra a pasta `Jogos/Yu-Gi-Oh-GX-Tag-Force-Evolution-PS2/Mods/Mod-Graficos-HD/Arquivos/ferramentas`, clique na barra de endereço, digite `cmd` e aperte Enter. Rode os comandos, trocando os caminhos pelos seus:

```bat
python -m pip install torch --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r requirements.txt
python criar_graficos.py --ps2 "C:\Jogos\Tag Force Evolution.iso" --psp "C:\Jogos\GX Tag Force.iso" --pacote "C:\Jogos\ULUS10136" --pesos "C:\Jogos\RealESRGAN_x4plus_anime_6B.pth" --saida "C:\Jogos\TagForce-HD"
```

Em `--pacote`, informe a pasta que contém `cards` diretamente dentro dela. Levou cerca de 27 minutos com uma RTX 4060. No fim aparece uma linha com `ok`.

Se você usa os outros mods, informe em `--ps2` a ISO já com eles, para incluir as áreas novas. Os uniformes usam um arquivo do mod Exame de Admissão: baixe o repositório inteiro, sem separar as pastas.

### 3. Copie para o PCSX2

Leve a pasta `graficos`, criada em `TagForce-HD`, para dentro de `replacements`, com o nome `Graficos-HD`. Crie as pastas que faltarem:

```text
Documentos\PCSX2\textures\SLES-55017\replacements\Graficos-HD\
```

### 4. Ative no emulador

1. Na lista de jogos do PCSX2, clique com o botão direito em Tag Force Evolution e abra **Properties**.
2. Em **Graphics**, na aba de substituição de texturas (**Texture Replacement**), marque **Load Textures** e **Asynchronous Texture Loading**.
3. Abra o jogo e carregue o save pelo menu do jogo.

O PCSX2 guarda essa opção para cada versão da ISO. Se você aplicar ou remover outro mod, a ISO muda e a opção precisa ser marcada de novo.

### Compare com o original

Nas teclas de atalho do PCSX2, escolha uma tecla livre para **Toggle Texture Replacements**. Durante o jogo, ela liga e desliga as texturas HD na hora.

### Problemas comuns

| Problema | O que fazer |
|---|---|
| Nada mudou no jogo | Confira se **Load Textures** está marcado para esta ISO e se o caminho das pastas está certo |
| A arte antiga aparece por um instante | É o carregamento em segundo plano. Desmarque **Asynchronous Texture Loading** se incomodar |
| Parou de funcionar depois de instalar outro mod | A ISO mudou: marque **Load Textures** de novo |
| "a pasta do pacote deve conter cards/large" | O pacote está um nível acima ou abaixo da pasta informada |
| Uma textura ficou estranha | Descubra o arquivo pela pasta da categoria e apague-o: o jogo volta a usar a original |

### Como remover

Apague a pasta `Graficos-HD` de `replacements`.

## Arquivos do mod

| Arquivo | O que é |
|---|---|
| [`Arquivos/ferramentas/criar_graficos.py`](Arquivos/ferramentas/criar_graficos.py) | Cria as texturas |
| [`Arquivos/ferramentas/tfhd`](Arquivos/ferramentas/tfhd) | Partes usadas pelo programa: leitura do jogo, montagem, ampliação e nomes das texturas |
| [`Arquivos/ferramentas/tfhd/tabelas.json`](Arquivos/ferramentas/tfhd/tabelas.json) | Qual imagem do pacote corresponde a cada textura do PS2 |

<details>
<summary>Como funciona por dentro</summary>

- O PCSX2 reconhece uma textura pelo conteúdo dela. O programa lê cada textura da ISO, calcula esse nome e grava a imagem nova com ele.
- Os dois jogos cortam os retratos em peças diferentes. O programa monta o personagem inteiro com a arte do pacote e o recorta de novo nas peças do PS2, usando as animações dos dois jogos para achar a posição certa.
- No mapa e nas cenas, o PS2 mostra mais imagem em cima e nos lados do que o PSP. Essa borda é ampliada da arte do PS2 e fundida com a do pacote.

</details>

## Créditos

A arte em HD é do pacote de texturas de *Yu-Gi-Oh! GX Tag Force* (PSP, ULUS-10136) para PPSSPP assinado por **MikeyMK**, com a interface refeita por **Filipe Ramos**. O pacote não é distribuído aqui: use a sua cópia. A versão usada foi a de novembro de 2025.

As ampliações usam o [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN), de Xintao Wang e colaboradores. Direitos do jogo e dos personagens: Konami e demais titulares.

[Voltar à página do jogo](../../README.md)
