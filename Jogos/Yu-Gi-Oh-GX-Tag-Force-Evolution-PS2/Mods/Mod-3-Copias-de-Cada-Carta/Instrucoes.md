# Mod 3 Cópias de Cada Carta

Mod para **Yu-Gi-Oh! GX Tag Force Evolution** (PS2, versão europeia, PAL, SLES-55017) que deixa **3 cópias de todas as 2.451 cartas** prontas para usar no deck, sem precisar comprar ou ganhar.

[Como instalar](#como-colocar-o-mod-no-jogo) · [Como remover](#como-remover) · [Arquivos do mod](#arquivos-do-mod)

## O que muda

- **Todas as cartas no editor de deck:** cada uma aparece com 3 cópias livres, desde o começo do jogo.
- **As suas continuam contando:** se você tem mais de 3 de uma carta, vale o número que você tem.
- **O save não é alterado:** o mod muda só a conta que o jogo faz. Sem ele, a coleção volta a ser a de antes.

A lista de cartas proibidas e limitadas do jogo continua valendo. As fichas (tokens) ficam de fora, porque não entram em deck.

## Requisitos

- ISO da versão europeia (PAL, **SLES-55017**), original ou com os outros mods desta página de jogo.
- [Python 3](https://www.python.org/downloads/), para aplicar o mod (testado no Windows).
- Cerca de 1,5 GB livres, se for criar uma cópia da ISO.

## O que foi testado

| Teste | Situação |
|---|---|
| Conta de cópias, no código do jogo rodado fora do emulador | Funcionou |
| Aplicar e remover, sozinho e com os outros dois mods | Funcionou; a remoção devolve a ISO idêntica |
| Montar deck, duelar e salvar no PCSX2 | Ainda não testado |
| PlayStation 2 real | Não testado |

## Como colocar o mod no jogo

### 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo. Na instalação do Python no Windows, marque **Add python.exe to PATH**.

### 2. Escolha como aplicar

Abra a pasta `Jogos/Yu-Gi-Oh-GX-Tag-Force-Evolution-PS2/Mods/Mod-3-Copias-de-Cada-Carta/Arquivos/ferramentas`, clique na barra de endereço, digite `cmd` e aperte Enter. Feche o emulador antes de continuar.

#### Opção A: criar um clone (recomendado)

A ISO de entrada fica intacta:

```bat
python aplicar_mod.py "C:\Jogos\Tag Force.iso" "C:\Jogos\Tag Force - 3 Copias.iso"
```

#### Opção B: alterar a própria ISO

Não cria outro arquivo:

```bat
python aplicar_mod.py "C:\Jogos\Tag Force.iso"
```

Nas duas opções, a linha `ok mod aplicado` indica que deu certo. Para juntar mods, use a opção B na ISO que já tem o primeiro. A ordem só importa com o [Exame de Admissão](../Mod-Exame-de-Admissao/Instrucoes.md), que deve ser o último.

### 3. Abra no emulador

Abra a ISO no PCSX2 e carregue o seu save pelo menu do jogo. **Não use savestates** feitos sem o mod: eles trazem de volta o código antigo.

### 4. Monte o deck

Abra o editor de deck e use os filtros para achar as cartas: agora a lista tem todas elas.

### Problemas comuns

| Problema | O que fazer |
|---|---|
| `python` não é reconhecido | Reinstale o Python com **Add python.exe to PATH** marcado |
| "Esta ISO nao e a versao esperada" | A ISO é de outra região ou tem outro mod no mesmo lugar |
| "Este arquivo nao e uma ISO comum" | A ISO está comprimida (CHD, CSO ou GZ). Converta para ISO antes |
| "sem permissao para abrir o arquivo" | Feche o emulador e tente de novo |
| Uma carta aceita menos de 3 no deck | Ela está na lista de limitadas ou proibidas do jogo |
| Os decks usam cartas que você não tem mais | O mod foi removido. Troque essas cartas antes de duelar |

### Como remover

Antes de remover, deixe os seus decks só com cartas que você tem de verdade e salve.

Feche o emulador e rode:

```bat
python aplicar_mod.py --remover "C:\Jogos\Tag Force.iso"
```

## Arquivos do mod

| Arquivo | O que é |
|---|---|
| [`Arquivos/remendos.json`](Arquivos/remendos.json) | Trechos trocados no jogo: original, novo e uma nota de cada um |
| [`Arquivos/ferramentas/aplicar_mod.py`](Arquivos/ferramentas/aplicar_mod.py) | Aplica e remove o mod |

<details>
<summary>Como funciona por dentro</summary>

- O executável tem uma função que diz quantas cópias de uma carta você possui. O mod troca essa função por outra que devolve no mínimo 3 para toda carta que existe e não é ficha.
- O editor de deck fazia a mesma conta por conta própria, em dois lugares. Agora ele usa a função.
- Um evento da história pergunta se você tem uma carta específica. Para não disparar antes da hora, essa pergunta passou a usar o registro de cartas já obtidas.

</details>

[Voltar à página do jogo](../../README.md)
