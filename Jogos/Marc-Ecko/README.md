# Marc Ecko's Getting Up: Novos Grafites

Mod para **Marc Ecko's Getting Up: Contents Under Pressure** (PS2, versão americana, SLUS-21032) que acrescenta **39 grafites inéditos** ao blackbook do Trane. Os originais continuam todos lá.

[Sobre o jogo](#sobre-o-jogo) · [Como instalar](#como-colocar-o-mod-no-jogo) · [Imagens](#imagens) · [Arquivos do mod](#arquivos-do-mod)

## Sobre o jogo

<img src="Galeria/jogo/capa.jpg" width="260" alt="Capa de Marc Ecko's Getting Up para PS2">

**Marc Ecko's Getting Up: Contents Under Pressure** é um jogo de ação e aventura da The Collective, publicado pela Atari em fevereiro de 2006 para PlayStation 2, Xbox e PC.

Você é Trane, um jovem grafiteiro que quer deixar seu nome por toda a cidade de New Radius, governada por uma prefeitura corrupta que persegue os artistas de rua. O jogo mistura escalada, combate, furtividade e, claro, grafite: os desenhos ficam no blackbook, o caderno do Trane, e é ali que este mod entra.

| Grafite no trem | Escalada |
|---|---|
| ![Trane grafitando um vagão](Galeria/jogo/grafite-no-trem.jpg) | ![Trane pendurado em um prédio](Galeria/jogo/escalada.jpg) |

| Combate | Furtividade |
|---|---|
| ![Trane lutando na chuva](Galeria/jogo/combate.jpg) | ![Trane escondido de um guarda](Galeria/jogo/furtividade.jpg) |

*Imagens do jogo original: página na [Steam](https://store.steampowered.com/app/260190) (versão de PC) e capa do acervo [ps2-covers](https://github.com/xlenore/ps2-covers). Direitos dos respectivos titulares.*

## O mod no jogo

| Lava | Copacabana |
|---|---|
| ![Lava em uma parede de tijolos](Galeria/no-jogo/lava.jpg) | ![Copacabana em uma parede de tijolos](Galeria/no-jogo/copacabana.jpg) |

**Procurado**, colado em um muro:

![Cartaz WANTED TRANE em um muro do jogo](Galeria/no-jogo/procurado.jpg)

## O que vem no mod

- **27 Pieces**, os grafites principais das missões: 7 Throw-ups, 6 Wildstyles, 6 Murais, 4 Roll-ups e 4 Lambe-lambes (Wheat-paste).
- **12 Freeform**: 8 de spray e 4 pôsteres.
- Registrados em todas as fases. Os Pieces ficam liberados desde a missão 1.

## Requisitos

- ISO original da versão americana (NTSC-U, **SLUS-21032**), sem modificações.
- [Python 3](https://www.python.org/downloads/), para aplicar o mod (testado no Windows).
- Cerca de 2,1 GB livres.

## O que foi testado

| Teste | Situação |
|---|---|
| Blackbook: grafites novos aparecem e podem ser equipados (PCSX2) | Testado nos 5 tipos de Piece e no spray do Freeform |
| Pintar em uma fase (PCSX2) | Testado com Lava, Copacabana e Procurado |
| Pôsteres do Freeform | Não testados no jogo |
| PlayStation 2 real | Não testado |

## Como colocar o mod no jogo

Você precisa da **sua ISO original** (versão americana, SLUS-21032) e do [Python 3](https://www.python.org/downloads/). Na instalação do Python no Windows, marque **Add python.exe to PATH**.

### 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo.

### 2. Escolha como aplicar

#### Opção A: criar um clone (recomendado)

A ISO original fica intacta e você passa a ter duas versões do jogo.

1. Abra a pasta `Jogos/Marc-Ecko/Arquivos/ferramentas`.
2. No Windows, clique na barra de endereço da pasta, digite `cmd` e aperte Enter.
3. Rode o comando abaixo, trocando os caminhos pelos seus:

```bat
python aplicar_mod.py "C:\Jogos\Getting Up.iso" "C:\Jogos\Getting Up - Novos Grafites.iso"
```

Quando aparecer uma linha começando com `ok`, a nova ISO está pronta.

#### Opção B: usar no lugar da ISO original

Para ficar com uma ISO só, com o mesmo nome de antes:

1. Faça a **Opção A**.
2. Abra a nova ISO e confira se o jogo inicia.
3. Guarde a original em outro lugar, como backup.
4. Dê à nova ISO o nome que a original tinha e coloque-a na mesma pasta.

Sem o backup, não há como desfazer o mod.

### 3. Abra no emulador

Abra a ISO com o mod no PCSX2. O save do memory card continua valendo, mas **não use savestates** feitos sem o mod.

### 4. Use os grafites

1. Em **Mission Select**, escolha a missão e confirme. O jogo volta o blackbook para o padrão nesse momento.
2. **Depois disso**, aperte **○ (Black Book)** e entre em **Pieces**.
3. Escolha um dos quatro espaços, o tipo e o grafite. Os novos ficam **no fim de cada lista**.
4. Volte e comece a fase.

Os extras de Freeform ficam nas últimas páginas de **Aerosol** e **Posters**.

### Problemas comuns

| Problema | O que fazer |
|---|---|
| `python` não é reconhecido | Reinstale o Python com **Add python.exe to PATH** marcado |
| "O arquivo de saida ja existe" | Escolha outro nome para a nova ISO |
| `AssertionError` ou outro erro | A ISO deve ser de outra versão, estar comprimida ou já modificada. Confira o código abaixo |
| Um espaço do blackbook não muda | É do próprio jogo: algumas fases travam um espaço por causa da história |

Para conferir se a sua ISO é a mesma usada no mod, rode `certutil -hashfile "sua.iso" SHA256`. O resultado deve ser:

```text
10861b40d02d726cc36a582b1b04fb318fd912aaf5b726873931cbc297a2b15a
```

### Como remover

Volte a usar a ISO original. Antes, troque os grafites novos equipados por originais e salve; a volta com eles equipados não foi testada.

## Imagens

### No blackbook

As listas mostram o grafite selecionado em destaque e os vizinhos mais apagados.

**Murais**

![Murais no blackbook](Galeria/blackbook/murais.jpg)

**Throw-ups**

![Throw-ups no blackbook](Galeria/blackbook/throw-ups.jpg)

**Wildstyle**

![Wildstyle no blackbook](Galeria/blackbook/wildstyle.jpg)

**Roll-ups**

![Roll-ups no blackbook](Galeria/blackbook/roll-ups.jpg)

### Todos os Pieces

#### Throw-ups

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/throw-up-chiclete.png" width="300" alt="Chiclete"> | **Chiclete**<br>Letras-bolha rosa e laranja sobre uma nuvem azul |
| <img src="Galeria/desenhos/throw-up-sfc-cromado.png" width="300" alt="SFC cromado"> | **SFC cromado**<br>A sigla SFC em metal com reflexo de horizonte |
| <img src="Galeria/desenhos/throw-up-gosma.png" width="300" alt="Gosma"> | **Gosma**<br>Letras de gosma verde com olhos e dentes |
| <img src="Galeria/desenhos/throw-up-rosquinha.png" width="300" alt="Rosquinha"> | **Rosquinha**<br>Cobertura colorida com granulado |
| <img src="Galeria/desenhos/throw-up-gelo.png" width="300" alt="Gelo"> | **Gelo**<br>Letras congeladas com neve e pingentes |
| <img src="Galeria/desenhos/throw-up-free-baloes.png" width="300" alt="FREE em balões"> | **FREE em balões**<br>Balões metalizados presos por barbantes |
| <img src="Galeria/desenhos/throw-up-palmeiras.png" width="300" alt="O Palmeiras não tem Mundial"> | **O Palmeiras não tem Mundial**<br>Provocação de futebol com um porquinho e a vitrine vazia |

#### Wildstyle

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/wildstyle-setas.png" width="300" alt="Setas"> | **Setas**<br>Letras turquesa com setas sobre laranja |
| <img src="Galeria/desenhos/wildstyle-lava.png" width="300" alt="Lava"> | **Lava**<br>Pedra rachada em meio ao fogo |
| <img src="Galeria/desenhos/wildstyle-selva.png" width="300" alt="Selva"> | **Selva**<br>Letras quentes entre folhas e flores |
| <img src="Galeria/desenhos/wildstyle-neon.png" width="300" alt="Neon"> | **Neon**<br>Circuitos sobre um pôr do sol retrô |
| <img src="Galeria/desenhos/wildstyle-free-cristal.png" width="300" alt="FREE de cristal"> | **FREE de cristal**<br>Letras facetadas como pedras preciosas |
| <img src="Galeria/desenhos/wildstyle-copacabana.png" width="300" alt="Copacabana"> | **Copacabana**<br>As ondas do calçadão com as cores do Brasil |

#### Murais

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/mural-metro-dragao.png" width="300" alt="Metrô-dragão"> | **Metrô-dragão**<br>Um trem que virou dragão e cospe arco-íris |
| <img src="Galeria/desenhos/mural-astronauta.png" width="300" alt="Astronauta"> | **Astronauta**<br>Pintando a galáxia a partir da lua |
| <img src="Galeria/desenhos/mural-gorila-rei.png" width="300" alt="Gorila rei"> | **Gorila rei**<br>De coroa e fones, no lugar da letra A |
| <img src="Galeria/desenhos/mural-onca.png" width="300" alt="Onça-pintada"> | **Onça-pintada**<br>Rugindo entre folhas e flores |
| <img src="Galeria/desenhos/mural-baleia.png" width="300" alt="Baleia"> | **Baleia**<br>Voando sobre a cidade com uma constelação no corpo |
| <img src="Galeria/desenhos/mural-robo-boombox.png" width="300" alt="Robô boombox"> | **Robô boombox**<br>Um rádio gigante no meio dos prédios |

#### Roll-ups

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/roll-up-monstrinhos.png" width="300" alt="Monstrinhos"> | **Monstrinhos**<br>Dois curiosos espiando por cima das letras |
| <img src="Galeria/desenhos/roll-up-still-free.png" width="300" alt="STILL FREE"> | **STILL FREE**<br>Uma corrente se partindo entre as palavras |
| <img src="Galeria/desenhos/roll-up-a-rua-e-nossa.png" width="300" alt="A RUA É NOSSA"> | **A RUA É NOSSA**<br>Letras brancas em vermelho, com falhas de rolo |
| <img src="Galeria/desenhos/roll-up-lata.png" width="300" alt="Lata gigante"> | **Lata gigante**<br>Uma lata de spray deitada, escorrendo tinta |

#### Lambe-lambes

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/lambe-lambe-make-noise.png" width="300" alt="MAKE NOISE"> | **MAKE NOISE**<br>Megafone em vermelho, preto e creme |
| <img src="Galeria/desenhos/lambe-lambe-pombo-general.png" width="300" alt="OWN THE SKY"> | **OWN THE SKY**<br>Um pombo general cheio de medalhas |
| <img src="Galeria/desenhos/lambe-lambe-procurado.png" width="300" alt="WANTED TRANE"> | **WANTED TRANE**<br>Cartaz de procurado: "por pintar a verdade" |
| <img src="Galeria/desenhos/lambe-lambe-turn-it-off.png" width="300" alt="TURN IT OFF"> | **TURN IT OFF**<br>Um engravatado com cabeça de TV |

### Freeform

Grafites de spray (na prévia, com cores de exemplo) e pôsteres:

![Os 8 grafites de spray e os 4 pôsteres](Galeria/desenhos/freeform.png)

## Arquivos do mod

| Item | O que é |
|---|---|
| `texturas/` | Os grafites no formato do jogo (`.st2`) |
| `pieces.json` | Lista dos Pieces e suas cores de tinta escorrida |
| `ferramentas/aplicar_mod.py` | Coloca os grafites na ISO |
| `ferramentas/pak.py`, `ferramentas/hdr.py` | Usados pelo script para ler e remontar os pacotes `.pak` |

Copiar só as texturas para a ISO não funciona: os grafites também precisam entrar no blackbook, no índice de arquivos e na lista de cada fase. O script faz essa parte.

### Nomes das texturas

O começo do nome indica o tipo: `at` Throw-up, `aw` Wildstyle, `am` Mural, `ru` Roll-up, `wp` Lambe-lambe, `ff` Freeform.

Nos Pieces, o final indica a camada: `_f` pintura final, `_u` base fraca, `_s` esboço branco.

[Voltar à lista de jogos](../../README.md)
