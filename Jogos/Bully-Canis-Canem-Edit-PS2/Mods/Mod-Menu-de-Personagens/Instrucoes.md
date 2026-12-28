# Mod Menu de Personagens

Mod para **Bully: Canis Canem Edit** (PS2, versão americana, SLUS-21269; não é a *Scholarship Edition*) que abre um menu dentro do jogo para você jogar com **234 personagens**: alunos, professores, moradores da cidade e até animais.

[Como instalar](#como-colocar-o-mod-no-jogo) · [Como usar](#como-usar) · [Personagens](#personagens) · [Arquivos do mod](#arquivos-do-mod)

## O mod no jogo

| Menu com o Gary | Menu com a Miss Peabody |
|---|---|
| ![Menu de personagens com o Gary em uso](Galeria/menu-gary.jpg) | ![Menu de personagens com a Miss Peabody em uso](Galeria/menu-miss-peabody.jpg) |

| Gary | Peanut |
|---|---|
| ![Gary no lugar do Jimmy](Galeria/gary.jpg) | ![Peanut no lugar do Jimmy](Galeria/peanut.jpg) |

| Pedro vestido de múmia | Pitbull |
|---|---|
| ![Pedro com a fantasia de múmia](Galeria/mumia.jpg) | ![Menu com o pitbull em uso](Galeria/menu-pitbull.jpg) |

## Requisitos

- ISO original da versão americana (NTSC-U, **SLUS-21269**), sem modificações.
- [Python 3](https://www.python.org/downloads/), para aplicar o mod (testado no Windows).
- Cerca de 4,7 GB livres.

## O que foi testado

Tudo no emulador PCSX2, no começo do jogo.

| Teste | Situação |
|---|---|
| Trocar para cada um dos 234 personagens | Testado |
| Andar, correr, brigar e entrar na escola e no dormitório | Testado com alguns personagens |
| Andar de bicicleta | Testado com Gary, Hector, Edna e Pitbull |
| Terminar a primeira missão e começar a segunda | Testado com Gary, Freeley e Dr. Bambillo |
| Falhar em uma missão e tentar de novo | Testado com Gary |
| Demais missões, aulas e minijogos | Não testados |
| Salvar e carregar no memory card | Não testado |
| PlayStation 2 real | Não testado |

## Como colocar o mod no jogo

Você precisa da **sua ISO original** (versão americana, SLUS-21269) e do [Python 3](https://www.python.org/downloads/). Na instalação do Python no Windows, marque **Add python.exe to PATH**.

### 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo.

### 2. Escolha como aplicar

#### Opção A: criar um clone (recomendado)

A ISO original fica intacta e você passa a ter duas versões do jogo.

1. Abra a pasta `Jogos/Bully-Canis-Canem-Edit-PS2/Mods/Mod-Menu-de-Personagens/Arquivos/ferramentas`.
2. No Windows, clique na barra de endereço da pasta, digite `cmd` e aperte Enter.
3. Rode o comando abaixo, trocando os caminhos pelos seus:

```bat
python aplicar_mod.py "C:\Jogos\Bully.iso" "C:\Jogos\Bully - Menu de Personagens.iso"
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

Abra a ISO com o mod no PCSX2. **Não use savestates** feitos sem o mod: neles o menu não aparece. Antes de usar um save importante do memory card, faça uma cópia dele.

## Como usar

Com o controle do Jimmy na mão, segure **L1** e aperte **↑** no direcional.

| Botão | O que faz |
|---|---|
| ← → | Muda de categoria |
| ↑ ↓ | Muda de personagem |
| ✕ | Usa o personagem |
| △ | Volta a ser o Jimmy |
| ○ | Fecha o menu |

O que esperar:

- O menu não abre durante cenas e minijogos.
- As cenas do jogo continuam mostrando o Jimmy.
- Nas narrações (começo da segunda missão e trocas de capítulo), você vira o Jimmy por alguns segundos. O personagem volta sozinho.
- Quando o jogo troca a roupa do Jimmy, ele aparece de novo. Abra o menu e escolha outra vez.
- Animais são baixos e ficam no canto de baixo da tela ou fora dela.

## Personagens

| Categoria | Quantidade |
|---|---|
| Principais | 9 |
| Halloween | 13 |
| Educação física | 20 |
| Boxe | 15 |
| Circo | 12 |
| Nerds | 13 |
| Mauricinhos | 11 |
| Greasers | 10 |
| Atletas | 17 |
| Excluídos | 11 |
| Valentões | 8 |
| Monitores | 4 |
| Alunos | 21 |
| Escola | 17 |
| Polícia e hospício | 7 |
| Animais | 4 |
| Cidade | 42 |

Os nomes estão em [menu.lua](Arquivos/menu.lua). Ficaram de fora os modelos sem uso como personagem e as versões de alunos em roupa íntima, de toalha ou de banho.

## Problemas comuns

| Problema | O que fazer |
|---|---|
| `python` não é reconhecido | Reinstale o Python com **Add python.exe to PATH** marcado |
| O script diz que a saída já existe | Escolha outro nome para a nova ISO |
| O script recusa a ISO | Ela deve ser de outra versão, estar comprimida ou já modificada. Confira o código abaixo |
| O menu não abre | Segure L1 **antes** de apertar ↑ e confira se não abriu um savestate antigo |

Para conferir se a sua ISO é a mesma usada no mod, rode `certutil -hashfile "sua.iso" SHA256`. O resultado deve ser:

```text
6c95edf7803aa79fdc816295cf2e03066599a6693f7d543fbcdb78d1d1128d5e
```

## Como remover

Volte a usar a ISO original.

## Arquivos do mod

| Item | O que é |
|---|---|
| `menu.lua` | Código do menu, com a lista de personagens |
| `menu.lur` | O mesmo código compilado, que vai para a ISO |
| `ferramentas/aplicar_mod.py` | Coloca o menu na ISO |

Para mudar a lista, edite `menu.lua` em codificação Latin-1 e compile com o `luac` do **Lua 5.0** para 32 bits: `luac -s -o menu.lur menu.lua`. O resultado precisa ter até 20.480 bytes.

[Voltar para Bully: Canis Canem Edit](../../README.md)
