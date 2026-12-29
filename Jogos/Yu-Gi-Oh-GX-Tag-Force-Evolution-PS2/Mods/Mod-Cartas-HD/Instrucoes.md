# Mod Cartas HD

Mod para **Yu-Gi-Oh! GX Tag Force Evolution** (PS2, versão europeia, PAL, SLES-55017) que refaz o visual de **todas as 2.480 cartas do jogo**, com arte em alta resolução e molduras novas. É a adaptação, para o PS2, das cartas de um pacote feito por fãs para a versão de PSP.

Funciona no emulador **PCSX2** e usa dois itens: um pacote de texturas e uma pequena alteração na ISO. O save continua valendo.

[Como instalar](#como-colocar-o-mod-no-jogo) · [Como remover](#como-remover) · [Arquivos do mod](#arquivos-do-mod) · [Créditos](#créditos)

## O que muda

- **Carta grande:** arte em HD, nome nítido e moldura redesenhada para cada tipo (normal, efeito, fusão, ritual, magia, armadilha e ficha).
- **Miniaturas:** as cartas na mão, no campo e nas listas do editor de deck.
- **Ícones e verso:** atributos, estrelas, números de ATK e DEF, tipos de monstro, ícones de magia e armadilha e o verso da carta.

O texto, os pontos e as regras das cartas são os mesmos. Artes que o jogo guarda mas nunca mostra foram apenas ampliadas.

Para o resto do jogo, use também o [Gráficos HD](../Mod-Graficos-HD/Instrucoes.md). Um não depende do outro.

## Requisitos

- **PCSX2** 2.0 ou mais novo. No PlayStation 2 real, as texturas em HD não funcionam.
- Sua ISO de Tag Force Evolution da versão europeia (PAL, **SLES-55017**), original ou com os outros mods desta página de jogo.
- O pacote de texturas de *GX Tag Force* para PPSSPP descrito em [Créditos](#créditos), com as pastas `cards`, `characters`, `ui` e as demais.
- [Python 3](https://www.python.org/downloads/), com **Add python.exe to PATH** marcado na instalação.
- O arquivo [RealESRGAN_x4plus_anime_6B.pth](https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth), usado para ampliar o que o pacote não tem.
- Placa de vídeo **NVIDIA** e cerca de 4 GB livres.

## O que foi testado

| Teste | Situação |
|---|---|
| Nome das texturas, comparado com um cálculo já confirmado no PCSX2 | Funcionou |
| Alteração da ISO, no código do jogo rodado fora do emulador | Funcionou |
| Aplicar e remover na ISO com os outros quatro mods | Funcionou; a remoção devolve a ISO idêntica |
| Texturas em HD no PCSX2 | Funcionou; a carta grande tinha linhas pretas nas emendas |
| Correção das emendas, conferida em uma montagem com as medidas do jogo | Funcionou |
| Correção das emendas no PCSX2 | Ainda não testado |
| PlayStation 2 real | As texturas não funcionam |

## Como colocar o mod no jogo

As imagens vêm da arte do jogo e do trabalho de outras pessoas, por isso não estão neste repositório. Um programa as cria a partir dos **seus** arquivos.

### 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo.

### 2. Crie as texturas

Abra a pasta `Jogos/Yu-Gi-Oh-GX-Tag-Force-Evolution-PS2/Mods/Mod-Cartas-HD/Arquivos/ferramentas`, clique na barra de endereço, digite `cmd` e aperte Enter. Rode os comandos, trocando os caminhos pelos seus:

```bat
python -m pip install torch --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r requirements.txt
python criar_cartas.py --ps2 "C:\Jogos\Tag Force Evolution.iso" --pacote "C:\Jogos\ULUS10136" --pesos "C:\Jogos\RealESRGAN_x4plus_anime_6B.pth" --saida "C:\Jogos\TagForce-HD"
```

Em `--pacote`, informe a pasta que contém `cards` diretamente dentro dela. Levou cerca de 7 minutos com uma RTX 4060. No fim aparece uma linha com `ok`.

### 3. Aplique a alteração na ISO

Sem ela, as miniaturas ficam em HD, mas a carta grande continua com a arte antiga. Se a sua ISO tem uma versão anterior deste mod, remova-a com o programa daquela versão ou parta da ISO original. Feche o emulador e escolha uma opção.

**Criar um clone (recomendado).** A ISO de entrada fica intacta:

```bat
python aplicar_mod.py "C:\Jogos\Tag Force Evolution.iso" "C:\Jogos\Tag Force Evolution - Cartas HD.iso"
```

**Alterar a própria ISO.** Use esta para juntar com os outros mods:

```bat
python aplicar_mod.py "C:\Jogos\Tag Force Evolution.iso"
```

A linha `ok mod aplicado` indica que deu certo.

### 4. Copie para o PCSX2

Leve a pasta `cartas`, criada em `TagForce-HD`, para dentro de `replacements`, com o nome `Cartas-HD`. Crie as pastas que faltarem:

```text
Documentos\PCSX2\textures\SLES-55017\replacements\Cartas-HD\
```

### 5. Ative no emulador

1. Na lista de jogos do PCSX2, clique com o botão direito em Tag Force Evolution e abra **Properties**.
2. Em **Graphics**, na aba de substituição de texturas (**Texture Replacement**), marque **Load Textures** e **Asynchronous Texture Loading**.
3. Abra o jogo e carregue o save pelo menu do jogo. **Não use savestates** feitos antes da alteração na ISO: eles trazem de volta o código antigo.

O PCSX2 guarda essa opção para cada versão da ISO. Se você aplicar ou remover outro mod, a ISO muda e a opção precisa ser marcada de novo.

### Problemas comuns

| Problema | O que fazer |
|---|---|
| Nada mudou no jogo | Confira se **Load Textures** está marcado para esta ISO e se o caminho das pastas está certo |
| Só as miniaturas mudaram | Falta aplicar a alteração na ISO, ou o jogo veio de um savestate antigo |
| A arte antiga aparece por um instante | É o carregamento em segundo plano. Desmarque **Asynchronous Texture Loading** se incomodar |
| "a pasta do pacote deve conter cards/large" | O pacote está um nível acima ou abaixo da pasta informada |
| "Esta ISO nao e a versao esperada" | A ISO é de outra região ou tem outro mod no mesmo lugar |

### Como remover

Apague a pasta `Cartas-HD` de `replacements`. Para desfazer também a alteração na ISO, feche o emulador e rode:

```bat
python aplicar_mod.py --remover "C:\Jogos\Tag Force Evolution.iso"
```

## Arquivos do mod

| Arquivo | O que é |
|---|---|
| [`Arquivos/ferramentas/criar_cartas.py`](Arquivos/ferramentas/criar_cartas.py) | Cria as texturas das cartas |
| [`Arquivos/ferramentas/tfhd`](Arquivos/ferramentas/tfhd) | Partes usadas pelo programa: leitura do jogo, montagem e nomes das texturas |
| [`Arquivos/ferramentas/aplicar_mod.py`](Arquivos/ferramentas/aplicar_mod.py) | Aplica e remove a alteração na ISO |
| [`Arquivos/remendos.json`](Arquivos/remendos.json) | Trechos trocados no jogo: original, novo e uma nota de cada um |

<details>
<summary>Como funciona por dentro</summary>

- O PCSX2 reconhece uma textura pelo conteúdo dela. O programa lê cada carta da ISO, calcula esse nome e grava a imagem nova com ele.
- No PS2, uma carta grande tem o nome dobrado em três faixas ao lado da arte. O programa monta as imagens do pacote nesse mesmo formato.
- A carta grande tem 110 linhas, mas o jogo envia 128 à placa de vídeo. As 18 finais são restos da memória e mudam a cada vez, o que impede o reconhecimento. A alteração na ISO completa essas linhas com um trecho fixo.
- O jogo monta a carta com vários pedaços e lê cada um até um ponto além da borda. Na resolução do PS2 isso não aparece; ampliado, vira linha preta. As molduras novas cobrem esse ponto, e a alteração na ISO acerta a borda da arte, do nome e da carta inteira.

</details>

## Créditos

A arte em HD é do pacote de texturas de *Yu-Gi-Oh! GX Tag Force* (PSP, ULUS-10136) para PPSSPP assinado por **MikeyMK**, com a interface refeita por **Filipe Ramos**. O pacote não é distribuído aqui: use a sua cópia. A versão usada foi a de novembro de 2025.

As ampliações usam o [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN), de Xintao Wang e colaboradores. Direitos do jogo e dos personagens: Konami e demais titulares.

[Voltar à página do jogo](../../README.md)
