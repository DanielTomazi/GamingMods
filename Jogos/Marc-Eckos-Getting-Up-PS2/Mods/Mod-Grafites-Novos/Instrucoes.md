# Mod Grafites Novos

Mod para **Marc Ecko's Getting Up: Contents Under Pressure** (PS2, versão americana, SLUS-21032) que acrescenta **87 grafites inéditos** ao blackbook do Trane. Os originais continuam todos lá.

[Como instalar](#como-colocar-o-mod-no-jogo) · [Imagens](#imagens) · [Arquivos do mod](#arquivos-do-mod)

## Destaques no jogo

| Astronauta | Fênix SFC |
|---|---|
| ![Astronauta pintado na parede](Galeria/no-jogo/mural-astronauta.jpg) | ![Fênix SFC pintado na parede](Galeria/no-jogo/mural-fenix-sfc.jpg) |
| **Daniel lobo** | **Tomazi tricolor** |
| ![Daniel lobo pintado na parede](Galeria/no-jogo/mural-daniel-lobo.jpg) | ![Tomazi tricolor pintado na parede](Galeria/no-jogo/mural-tomazi-tricolor.jpg) |
| **Gorila rei** | **Magma** |
| ![Gorila rei pintado na parede](Galeria/no-jogo/mural-gorila-rei.jpg) | ![Magma pintado na parede](Galeria/no-jogo/wildstyle-magma.jpg) |
| **Synthwave** | **SFC coroa** |
| ![Synthwave pintado na parede](Galeria/no-jogo/wildstyle-synthwave.jpg) | ![SFC coroa pintado na parede](Galeria/no-jogo/wildstyle-sfc-coroa.jpg) |
| **Daniel Tomazi** | **Trane ácido** |
| ![Daniel Tomazi pintado na parede](Galeria/no-jogo/wildstyle-daniel-tomazi.jpg) | ![Trane ácido pintado na parede](Galeria/no-jogo/wildstyle-trane-acido.jpg) |

## O que vem no mod

- **87 Pieces**, os grafites principais das missões: 11 Throw-ups, 27 Wildstyles, 26 Murais e 23 Roll-ups.
- Na parede, os Pieces ocupam a mesma área dos originais, na versão normal e na grande (Go Big).
- Registrados em todas as fases. Os Pieces ficam liberados desde a missão 1.

## Requisitos

- ISO original da versão americana (NTSC-U, **SLUS-21032**), sem modificações.
- [Python 3](https://www.python.org/downloads/), para aplicar o mod (testado no Windows).
- Cerca de 2,1 GB livres.

## O que foi testado

| Teste | Situação |
|---|---|
| Conteúdo da ISO: texturas gravadas e listas das 47 fases | Conferido por script |
| Blackbook aberto e grafites equipados (PCSX2) | Funcionou |
| Pintar na parede, no tamanho certo (PCSX2) | Funcionou com 10 grafites: 5 Murais e 5 Wildstyles |
| PlayStation 2 real | Não testado |

## Como colocar o mod no jogo

Você precisa da **sua ISO original** (versão americana, SLUS-21032) e do [Python 3](https://www.python.org/downloads/). Na instalação do Python no Windows, marque **Add python.exe to PATH**.

### 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo.

### 2. Escolha como aplicar

#### Opção A: criar um clone (recomendado)

A ISO original fica intacta e você passa a ter duas versões do jogo.

1. Abra a pasta `Jogos/Marc-Eckos-Getting-Up-PS2/Mods/Mod-Grafites-Novos/Arquivos/ferramentas`.
2. No Windows, clique na barra de endereço da pasta, digite `cmd` e aperte Enter.
3. Rode o comando abaixo, trocando os caminhos pelos seus:

```bat
python aplicar_mod.py "C:\Jogos\Getting Up.iso" "C:\Jogos\Getting Up - Grafites Novos.iso"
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

### Problemas comuns

| Problema | O que fazer |
|---|---|
| `python` não é reconhecido | Reinstale o Python com **Add python.exe to PATH** marcado |
| "O arquivo de saida ja existe" | Escolha outro nome para a nova ISO |
| `AssertionError` ou outro erro | A ISO deve ser de outra versão, estar comprimida ou já modificada. Confira o código abaixo |
| "This graffiti discipline is not available" | É do próprio jogo: algumas missões não liberam todos os tipos (a missão 1 não aceita Roll-ups) |
| Um espaço do blackbook não muda | É do próprio jogo: algumas fases travam um espaço por causa da história. O mod [10 Grafites por Fase](../Mod-10-Grafites-por-Fase/Instrucoes.md) libera |

Para conferir se a sua ISO é a mesma usada no mod, rode `certutil -hashfile "sua.iso" SHA256`. O resultado deve ser:

```text
10861b40d02d726cc36a582b1b04fb318fd912aaf5b726873931cbc297a2b15a
```

### Como remover

Volte a usar a ISO original. Antes, troque os grafites novos equipados por originais e salve; a volta com eles equipados não foi testada.

Faça essa troca também se for atualizar de uma versão anterior do mod, porque alguns grafites mudaram de tipo ou saíram.

## Imagens

### Todos os Pieces

#### Throw-ups

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/throw-up-sfc-cromado.png" width="300" alt="SFC cromado"> | **SFC cromado**<br>A sigla SFC em metal, com reflexo de horizonte e contorno vermelho |
| <img src="Galeria/desenhos/throw-up-free-arame.png" width="300" alt="FREE no arame"> | **FREE no arame**<br>Letras coloridas rompendo um arame farpado |
| <img src="Galeria/desenhos/throw-up-free-colagem.png" width="300" alt="FREE em colagem"> | **FREE em colagem**<br>Recortes de jornal e revista sobre um fundo de quadrinhos |
| <img src="Galeria/desenhos/throw-up-getting-up-01-palmeiras.png" width="300" alt="Palmeiras"> | **Palmeiras**<br>Um porco de coroa ao lado do nome |
| <img src="Galeria/desenhos/throw-up-getting-up-02-palmeiras-mundial.png" width="300" alt="Cadê o Mundial?"> | **Cadê o Mundial?**<br>Um porquinho procurando a taça com uma lupa |
| <img src="Galeria/desenhos/throw-up-getting-up-03-corinthians.png" width="300" alt="Corinthians"> | **Corinthians**<br>Um mosqueteiro com a espada em punho |
| <img src="Galeria/desenhos/throw-up-getting-up-04-corinthians-conta.png" width="300" alt="Põe na conta"> | **Põe na conta**<br>O mosqueteiro de bolsos vazios |
| <img src="Galeria/desenhos/throw-up-getting-up-05-sao-paulo.png" width="300" alt="São Paulo"> | **São Paulo**<br>O santo com a bandeira tricolor |
| <img src="Galeria/desenhos/throw-up-getting-up-06-sao-paulo-vhs.png" width="300" alt="Só no VHS"> | **Só no VHS**<br>O santo entediado com uma fita antiga |
| <img src="Galeria/desenhos/throw-up-getting-up-07-santos.png" width="300" alt="Santos"> | **Santos**<br>Uma orca saltando das ondas |
| <img src="Galeria/desenhos/throw-up-getting-up-08-santos-peixe-frito.png" width="300" alt="Peixe frito"> | **Peixe frito**<br>Um peixe assustado na frigideira |

#### Wildstyle

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/wildstyle-bolhas.png" width="300" alt="Bolhas"> | **Bolhas**<br>Letras azuis com setas sobre bolhas laranja |
| <img src="Galeria/desenhos/wildstyle-magma.png" width="300" alt="Magma"> | **Magma**<br>Pedra rachada em meio ao fogo |
| <img src="Galeria/desenhos/wildstyle-espinhos.png" width="300" alt="Espinhos"> | **Espinhos**<br>Letras laranja entre folhas, espinhos e hibiscos |
| <img src="Galeria/desenhos/wildstyle-synthwave.png" width="300" alt="Synthwave"> | **Synthwave**<br>Letras roxas diante de um pôr do sol retrô |
| <img src="Galeria/desenhos/wildstyle-mutante.png" width="300" alt="Mutante"> | **Mutante**<br>Gosma verde com olhos e dentes |
| <img src="Galeria/desenhos/wildstyle-doce.png" width="300" alt="Doce"> | **Doce**<br>Cobertura rosa com granulado e uma boca cheia de dentes |
| <img src="Galeria/desenhos/wildstyle-gelo.png" width="300" alt="Gelo"> | **Gelo**<br>Letras congeladas com pingentes |
| <img src="Galeria/desenhos/wildstyle-getting-up-01-trane-acido.png" width="300" alt="Trane ácido"> | **Trane ácido**<br>Verde e azul com setas |
| <img src="Galeria/desenhos/wildstyle-getting-up-02-sfc-chamas.png" width="300" alt="SFC em chamas"> | **SFC em chamas**<br>Vermelho e amarelo com contorno branco |
| <img src="Galeria/desenhos/wildstyle-getting-up-03-free-metal.png" width="300" alt="Free metal"> | **Free metal**<br>Placas de aço e tubos |
| <img src="Galeria/desenhos/wildstyle-getting-up-04-trane-cobalto.png" width="300" alt="Trane cobalto"> | **Trane cobalto**<br>Azul e rosa |
| <img src="Galeria/desenhos/wildstyle-getting-up-05-sfc-coroa.png" width="300" alt="SFC coroa"> | **SFC coroa**<br>Ouro com ametistas |
| <img src="Galeria/desenhos/wildstyle-getting-up-06-trane-rubro.png" width="300" alt="Trane rubro"> | **Trane rubro**<br>Vermelho e branco |
| <img src="Galeria/desenhos/wildstyle-getting-up-07-still-free.png" width="300" alt="Still Free"> | **Still Free**<br>Prata com fitas azuis e roxas |
| <img src="Galeria/desenhos/wildstyle-getting-up-08-sfc-cobre.png" width="300" alt="SFC cobre"> | **SFC cobre**<br>Engrenagens e raios verdes |
| <img src="Galeria/desenhos/wildstyle-getting-up-09-trane-pixel.png" width="300" alt="Trane pixel"> | **Trane pixel**<br>Laranja se desfazendo em pixels |
| <img src="Galeria/desenhos/wildstyle-getting-up-10-free-arame.png" width="300" alt="Free no arame"> | **Free no arame**<br>Rosa enrolado em arame farpado |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-01-daniel-gelo.png" width="300" alt="Daniel gelo"> | **Daniel gelo**<br>Prata com cristais azuis |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-02-tomazi-tricolore.png" width="300" alt="Tomazi tricolore"> | **Tomazi tricolore**<br>Verde, branco e vermelho com setas |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-03-daniel-neon.png" width="300" alt="Daniel neon"> | **Daniel neon**<br>Roxo e rosa derretendo |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-04-tomazi-oro.png" width="300" alt="Tomazi oro"> | **Tomazi oro**<br>Ouro com rubis |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-05-daniel-glitch.png" width="300" alt="Daniel glitch"> | **Daniel glitch**<br>Preto e verde com falhas digitais |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-06-tomazi-onda.png" width="300" alt="Tomazi onda"> | **Tomazi onda**<br>Azul entre ondas |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-07-daniel-fogo.png" width="300" alt="Daniel fogo"> | **Daniel fogo**<br>Letras em chamas com fitas roxas |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-08-tomazi-gotico.png" width="300" alt="Tomazi gótico"> | **Tomazi gótico**<br>Vitrais e torres de catedral |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-09-daniel-cobre.png" width="300" alt="Daniel cobre"> | **Daniel cobre**<br>Cobre com raios turquesa |
| <img src="Galeria/desenhos/wildstyle-daniel-tomazi-10-daniel-tomazi.png" width="300" alt="Daniel Tomazi"> | **Daniel Tomazi**<br>Ouro com uma fita da Itália |

#### Murais

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/mural-dragao.png" width="300" alt="Dragão"> | **Dragão**<br>Um dragão enrolado nas letras, cuspindo fogo |
| <img src="Galeria/desenhos/mural-astronauta.png" width="300" alt="Astronauta"> | **Astronauta**<br>Pintando o nome Trane com uma lata de spray |
| <img src="Galeria/desenhos/mural-gorila-rei.png" width="300" alt="Gorila rei"> | **Gorila rei**<br>De coroa, fones e corrente, no lugar da letra A |
| <img src="Galeria/desenhos/mural-pantera-sfc.png" width="300" alt="Pantera SFC"> | **Pantera SFC**<br>Uma pantera rasgando a sigla da Still Free Crew |
| <img src="Galeria/desenhos/mural-trane.png" width="300" alt="Trane"> | **Trane**<br>Dois grafiteiros espiando por cima do nome |
| <img src="Galeria/desenhos/mural-getting-up-01-trane-tina.png" width="300" alt="Trane e Tina"> | **Trane e Tina**<br>O casal entre rosas |
| <img src="Galeria/desenhos/mural-getting-up-02-trane-kry-1.png" width="300" alt="Trane + Kry-1"> | **Trane + Kry-1**<br>Os dois parceiros e um circuito verde |
| <img src="Galeria/desenhos/mural-getting-up-03-gabe-toy.png" width="300" alt="Gabe's a Toy"> | **Gabe's a Toy**<br>Provocação ao Gabe, com tinta na cara |
| <img src="Galeria/desenhos/mural-getting-up-04-sfc-rolo.png" width="300" alt="SFC no rolo"> | **SFC no rolo**<br>VaNR riscado e SFC por cima |
| <img src="Galeria/desenhos/mural-getting-up-05-trane-cck.png" width="300" alt="Trane contra o CCK"> | **Trane contra o CCK**<br>Um capacete da polícia quebrado |
| <img src="Galeria/desenhos/mural-getting-up-06-trane-white-mike.png" width="300" alt="Trane + White Mike"> | **Trane + White Mike**<br>Um soco de amigos na frente de um boombox |
| <img src="Galeria/desenhos/mural-getting-up-07-fenix-sfc.png" width="300" alt="Fênix SFC"> | **Fênix SFC**<br>Uma fênix quebrando correntes |
| <img src="Galeria/desenhos/mural-getting-up-08-trane-metro.png" width="300" alt="Metrô"> | **Metrô**<br>Um trem saindo do nome Trane |
| <img src="Galeria/desenhos/mural-getting-up-09-trane-parkour.png" width="300" alt="Parkour"> | **Parkour**<br>Trane saltando sobre os telhados |
| <img src="Galeria/desenhos/mural-getting-up-10-sung-lies.png" width="300" alt="Sung Lies"> | **Sung Lies**<br>Uma máscara que esconde uma caveira |
| <img src="Galeria/desenhos/mural-daniel-tomazi-01-daniel-manhattan.png" width="300" alt="Daniel grafiteiro"> | **Daniel grafiteiro**<br>Pintando o próprio nome |
| <img src="Galeria/desenhos/mural-daniel-tomazi-02-tomazi-roma.png" width="300" alt="Tomazi em Roma"> | **Tomazi em Roma**<br>Letras de pedra com o Coliseu ao fundo |
| <img src="Galeria/desenhos/mural-daniel-tomazi-03-daniel-tomazi-metro.png" width="300" alt="Daniel Tomazi de costas"> | **Daniel Tomazi de costas**<br>Assinando com spray turquesa |
| <img src="Galeria/desenhos/mural-daniel-tomazi-04-tomazi-venezia.png" width="300" alt="Tomazi em Veneza"> | **Tomazi em Veneza**<br>Um lobo diante do canal |
| <img src="Galeria/desenhos/mural-daniel-tomazi-05-daniel-lobo.png" width="300" alt="Daniel lobo"> | **Daniel lobo**<br>Metade rosto, metade lobo |
| <img src="Galeria/desenhos/mural-daniel-tomazi-06-tomazi-italia.png" width="300" alt="Tomazi Itália"> | **Tomazi Itália**<br>Perfil sobre a bandeira italiana |
| <img src="Galeria/desenhos/mural-daniel-tomazi-07-daniel-noite.png" width="300" alt="Daniel à noite"> | **Daniel à noite**<br>Neon roxo na cidade com chuva |
| <img src="Galeria/desenhos/mural-daniel-tomazi-08-tomazi-lupo.png" width="300" alt="Tomazi Lupo"> | **Tomazi Lupo**<br>Os olhos de um lobo sobre letras douradas |
| <img src="Galeria/desenhos/mural-daniel-tomazi-09-daniel-olhar.png" width="300" alt="Daniel, o olhar"> | **Daniel, o olhar**<br>Um olhar fechado e um lobo |
| <img src="Galeria/desenhos/mural-daniel-tomazi-10-daniel-tomazi-ny.png" width="300" alt="Daniel Tomazi NY"> | **Daniel Tomazi NY**<br>Preparando as latas |
| <img src="Galeria/desenhos/mural-daniel-tomazi-11-tomazi-tricolore.png" width="300" alt="Tomazi tricolor"> | **Tomazi tricolor**<br>Dois dedos do meio e as cores da Itália |

#### Roll-ups

| Desenho | Descrição |
|---|---|
| <img src="Galeria/desenhos/roll-up-still-free.png" width="300" alt="STILL FREE"> | **STILL FREE**<br>Uma corrente se partindo entre as palavras |
| <img src="Galeria/desenhos/roll-up-new-radius.png" width="300" alt="NEW RADIUS"> | **NEW RADIUS**<br>A cidade do jogo contra as câmeras de vigilância |
| <img src="Galeria/desenhos/roll-up-bateria.png" width="300" alt="Bateria"> | **Bateria**<br>Uma pilha soltando raios, com tinta escorrendo |
| <img src="Galeria/desenhos/roll-up-getting-up-01-trane.png" width="300" alt="Trane"> | **Trane**<br>Branco no vermelho |
| <img src="Galeria/desenhos/roll-up-getting-up-02-still-free.png" width="300" alt="Still Free em bloco"> | **Still Free em bloco**<br>Uma corrente se partindo entre as palavras |
| <img src="Galeria/desenhos/roll-up-getting-up-03-sfc.png" width="300" alt="SFC estrelas"> | **SFC estrelas**<br>Duas estrelas sobre vermelho |
| <img src="Galeria/desenhos/roll-up-getting-up-04-no-cck.png" width="300" alt="No CCK"> | **No CCK**<br>CCK riscado de vermelho |
| <img src="Galeria/desenhos/roll-up-getting-up-05-sung-out.png" width="300" alt="Sung Out"> | **Sung Out**<br>Branco no azul-marinho |
| <img src="Galeria/desenhos/roll-up-getting-up-06-new-radius.png" width="300" alt="New Radius em faixas"> | **New Radius em faixas**<br>Amarelo e preto de sinalização |
| <img src="Galeria/desenhos/roll-up-getting-up-07-trane-rolo.png" width="300" alt="Trane no rolo"> | **Trane no rolo**<br>Um rolo rosa pintando letras azuis |
| <img src="Galeria/desenhos/roll-up-getting-up-08-sfc-raio.png" width="300" alt="SFC raio"> | **SFC raio**<br>Preto no verde, com raios |
| <img src="Galeria/desenhos/roll-up-getting-up-09-all-city.png" width="300" alt="All City"> | **All City**<br>Uma coroa sobre fundo vermelho |
| <img src="Galeria/desenhos/roll-up-getting-up-10-still-free-crew.png" width="300" alt="Still Free Crew"> | **Still Free Crew**<br>Branco e laranja no preto |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-01-daniel-rolo.png" width="300" alt="Daniel no rolo"> | **Daniel no rolo**<br>Branco no preto, com um rolo laranja |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-02-tomazi-italia.png" width="300" alt="Tomazi Itália"> | **Tomazi Itália**<br>Sobre a bandeira italiana |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-03-daniel-brooklyn.png" width="300" alt="Daniel Brooklyn"> | **Daniel Brooklyn**<br>Com a ponte do Brooklyn |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-04-tomazi-louros.png" width="300" alt="Tomazi louros"> | **Tomazi louros**<br>Creme e dourado no vinho |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-05-daniel-tomazi-lima.png" width="300" alt="Daniel Tomazi lima"> | **Daniel Tomazi lima**<br>Uma coroa sobre verde-limão |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-06-tomazi-louros.png" width="300" alt="Tomazi louros brancos"> | **Tomazi louros brancos**<br>Vermelho e verde no branco |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-07-daniel-liberty.png" width="300" alt="Daniel Liberty"> | **Daniel Liberty**<br>A Estátua da Liberdade e a cidade |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-08-tomazi-coliseu.png" width="300" alt="Tomazi Coliseu"> | **Tomazi Coliseu**<br>O Coliseu sobre azul |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-09-daniel-lobo.png" width="300" alt="Daniel lobo"> | **Daniel lobo**<br>Um lobo uivando no vermelho |
| <img src="Galeria/desenhos/roll-up-daniel-tomazi-10-daniel-tomazi.png" width="300" alt="Daniel Tomazi"> | **Daniel Tomazi**<br>Metade branco, metade preto |

## Arquivos do mod

| Item | O que é |
|---|---|
| `texturas/` | Os grafites no formato do jogo (`.st2`) |
| `pieces.json` | Lista dos Pieces e suas cores de tinta escorrida |
| `ferramentas/aplicar_mod.py` | Coloca os grafites na ISO |
| `ferramentas/pak.py`, `ferramentas/hdr.py` | Usados pelo script para ler e remontar os pacotes `.pak` |

Copiar só as texturas para a ISO não funciona: os grafites também precisam entrar no blackbook, no índice de arquivos e na lista de cada fase. O script faz essa parte.

### Tamanho dos desenhos

O jogo pinta em um quadro de proporção **2:1** (4×2 blocos no tamanho normal e 6×3 no grande), e os grafites originais preenchem quase todo ele. Um desenho mais largo que isso, encaixado sem esticar, fica pequeno na parede. Ao criar os seus, desenhe em 2:1 (por exemplo, 1024×512) e use o quadro inteiro.

### Nomes das texturas

O começo do nome indica o tipo: `at` Throw-up, `aw` Wildstyle, `am` Mural, `ru` Roll-up.

Nos Pieces, o final indica a camada: `_f` pintura final, `_u` base fraca, `_s` esboço branco.

[Voltar para Marc Ecko's Getting Up](../../README.md)
