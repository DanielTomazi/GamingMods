# Mod Gráficos Remasterizados

Mod para **Marc Ecko's Getting Up: Contents Under Pressure** (PS2, versão americana, SLUS-21032) que refaz o visual do jogo em duas frentes:

- **Texturas novas.** São 5.543 texturas em resolução maior. Em cerca de 1.700 delas (paredes, ruas, prédios, veículos, objetos, armas, roupas e rostos), uma IA repinta o material: tijolo com relevo, concreto rachado, ferrugem, tecido e pele. As outras, como menus, luzes e grafites, são só ampliadas, para manter o desenho.
- **Luz nova.** Sombra de contato, luz rebatida, relevo nas superfícies, reflexo no chão, névoa ao longe e brilho nas lâmpadas, calculados a partir da profundidade da cena.

O jogo também passa a rodar em **16:9** e em resolução 4 vezes maior.

Funciona no emulador **PCSX2**, no Windows. A ISO não é modificada, o save continua valendo, e o mod funciona junto com o [Grafites Novos](../Mod-Grafites-Novos/Instrucoes.md).

[Como instalar](#como-colocar-o-mod-no-jogo) · [Imagens](#o-mod-no-jogo) · [Arquivos do mod](#arquivos-do-mod)

## O mod no jogo

O lado "Original" está na resolução do PS2, também em 16:9.

**Telhado**

![Telhado, antes e depois](Galeria/telhado.jpg)

![Detalhe da parede, antes e depois](Galeria/detalhe-parede.jpg)

**Pátio**

![Pátio, antes e depois](Galeria/patio.jpg)

![Detalhe do muro, antes e depois](Galeria/detalhe-muro.jpg)

**Passarela na neve**

![Passarela, antes e depois](Galeria/passarela.jpg)

**Tela cheia**

![Passarela em tela cheia, com o mod](Galeria/tela-cheia.jpg)

## O que não muda

- **Os modelos 3D.** Personagens e cenários continuam com os mesmos polígonos do PS2.
- **As animações e os vídeos** do jogo.
- **Letras muito pequenas.** O que já era ilegível no original continua ilegível.

## O que foi testado

| Teste | Situação |
|---|---|
| Menus, seleção de missão, pausa e trechos parados de três fases | Testado no PCSX2 2.9.268 |
| Velocidade | 100% em duas cenas, em 2560x1440, com uma RTX 4060 (placa em torno de 50%) |
| Texturas das demais fases | Conferidas por amostragem nas imagens, não no jogo |
| Combate, chefes, pintura de grafites e fases completas | Não testado |
| Outras placas de vídeo | Não testado |
| PlayStation 2 real | Não funciona |

## Como colocar o mod no jogo

As texturas vêm da arte do jogo, por isso não estão neste repositório. Um programa as cria a partir da **sua** ISO.

### 1. Baixe o que é preciso

- Sua ISO da versão americana (NTSC-U, **SLUS-21032**), em `.iso`. Pode ser a original ou uma com o Grafites Novos.
- [Python 3.12](https://www.python.org/downloads/). Na instalação, marque **Add python.exe to PATH**.
- [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0), arquivo `realesrgan-ncnn-vulkan-20220424-windows.zip`. Extraia tudo.
- [texconv.exe](https://github.com/microsoft/DirectXTex/releases), da Microsoft.
- [ReShade](https://reshade.me), versão comum.
- Este repositório: na página inicial, **Code > Download ZIP**, e extraia.

É preciso uma placa **NVIDIA** com 8 GB e cerca de 30 GB livres durante a criação. O pacote pronto ocupa 5,1 GB.

### 2. Crie as texturas

1. Abra a pasta `Jogos/Marc-Eckos-Getting-Up-PS2/Mods/Mod-Graficos-Remasterizados/Arquivos/ferramentas`.
2. Clique na barra de endereço, digite `cmd` e aperte Enter.
3. Rode os comandos, trocando os caminhos pelos seus:

```bat
python -m pip install torch --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r requirements.txt
python gerar_texturas.py "C:\Jogos\Getting Up.iso" "C:\Jogos\GU-HD" --esrgan "C:\Jogos\realesrgan\realesrgan-ncnn-vulkan.exe" --texconv "C:\Jogos\texconv.exe"
```

**Demora várias horas**, mesmo com uma RTX 4060. Você pode fechar e rodar de novo: ele continua de onde parou. Na primeira vez, baixa cerca de 5 GB de modelos de IA (Stable Diffusion 1.5). Tudo roda no seu computador. No fim aparece uma linha com `ok`, e a pasta `_trabalho` pode ser apagada.

### 3. Copie as texturas

Copie a pasta `SLUS-21032` criada para dentro da pasta `textures` do PCSX2, normalmente `Documentos\PCSX2\textures`. O resultado deve ser:

```text
Documentos\PCSX2\textures\SLUS-21032\replacements\*.dds
```

### 4. Copie a configuração

Com o PCSX2 fechado, copie `Arquivos/SLUS-21032_1CF99B88.ini` para `Documentos\PCSX2\gamesettings`. Se já houver um arquivo com esse nome, junte as linhas em vez de substituir. Ela vale só para este jogo.

### 5. Instale a luz

O ReShade age em todos os jogos abertos pelo mesmo emulador. Por isso, faça uma **cópia da pasta do programa PCSX2** e use a cópia só para o Getting Up. Os saves são os mesmos, desde que o seu PCSX2 guarde os dados em `Documentos\PCSX2`.

1. Abra o instalador do ReShade e escolha o `pcsx2-qt.exe` da cópia.
2. Escolha **DirectX 10/11/12**.
3. Na lista de efeitos, marque **SweetFX**, que traz o SMAA, e conclua.
4. Copie `Arquivos/luz/GettingUp_Luz.fx` para `reshade-shaders\Shaders`, dentro da cópia.
5. Copie `ReShade.ini` e `GettingUp.ini`, também de `Arquivos/luz`, para a pasta do `pcsx2-qt.exe`, substituindo o que houver.

Abra o jogo por essa cópia e jogue em **tela cheia** num monitor 16:9. Em janela, a sombra e o reflexo podem sair do lugar.

### Teclas

| Tecla | O que faz |
|---|---|
| **End** | Liga e desliga a luz nova |
| **Home** | Abre o painel do ReShade, para ajustar sombra, reflexo, brilho e cor |

### Problemas comuns

| Problema | O que fazer |
|---|---|
| As texturas não mudaram | Confira o caminho e se o jogo é o SLUS-21032 |
| A luz não mudou | Confira se abriu a cópia do PCSX2 e se o renderizador é o Direct3D 11 |
| Sombras fora do lugar | Use tela cheia, em 16:9 |
| O jogo ficou lento | Troque `upscale_multiplier` para 3, ou desligue a luz com End |
| Texturas antigas por um instante | É o carregamento. Para evitar, use `LoadTextureReplacementsAsync = false`, com pequenas travadas em troca |
| Imagem escura ou clara demais | Aperte Home e ajuste **Exposição** |

### Como remover

Apague a cópia do PCSX2, o arquivo `SLUS-21032_1CF99B88.ini` de `gamesettings` e a pasta `SLUS-21032` de `textures`.

## Arquivos do mod

| Item | O que é |
|---|---|
| `SLUS-21032_1CF99B88.ini` | Configuração do PCSX2 para este jogo |
| `luz/GettingUp_Luz.fx` | O efeito de luz e atmosfera |
| `luz/GettingUp.ini`, `luz/ReShade.ini` | Ajustes prontos do ReShade |
| `ferramentas/gerar_texturas.py` | Cria o pacote de texturas |
| `ferramentas/materiais.py` | Diz qual material a IA pinta em cada textura |
| `ferramentas/jogo.py` | Lê a ISO e calcula o nome que o PCSX2 procura |
| `ferramentas/requirements.txt` | Bibliotecas do Python usadas pelo programa |

[Voltar para Marc Ecko's Getting Up](../../README.md)
