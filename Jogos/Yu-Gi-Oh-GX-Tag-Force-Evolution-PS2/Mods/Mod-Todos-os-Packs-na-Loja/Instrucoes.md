# Mod Todos os Packs na Loja

Mod para **Yu-Gi-Oh! GX Tag Force Evolution** (PS2, versão europeia, PAL, SLES-55017) que coloca **os 48 packs de cartas à venda** na loja da Academia desde o começo.

[Como instalar](#como-colocar-o-mod-no-jogo) · [Como remover](#como-remover) · [Arquivos do mod](#arquivos-do-mod)

## O que muda

- **Todos os packs liberados:** não é preciso avançar na história nem cumprir condições para eles aparecerem.
- **Os preços continuam os mesmos:** você ainda paga cada pack com os DP que tem.
- **O save não é alterado:** sem o mod, a loja volta a mostrar só o que você já tinha liberado. As cartas compradas ficam.

## Requisitos

- ISO da versão europeia (PAL, **SLES-55017**), original ou com os outros mods desta página de jogo.
- [Python 3](https://www.python.org/downloads/), para aplicar o mod (testado no Windows).
- Cerca de 1,5 GB livres, se for criar uma cópia da ISO.

## O que foi testado

| Teste | Situação |
|---|---|
| Lista de packs, no código da loja rodado fora do emulador | Funcionou: os 48 saem à venda |
| Aplicar e remover, sozinho e com os outros dois mods | Funcionou; a remoção devolve a ISO idêntica |
| Comprar packs na loja no PCSX2 | Ainda não testado |
| PlayStation 2 real | Não testado |

## Como colocar o mod no jogo

### 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo. Na instalação do Python no Windows, marque **Add python.exe to PATH**.

### 2. Escolha como aplicar

Abra a pasta `Jogos/Yu-Gi-Oh-GX-Tag-Force-Evolution-PS2/Mods/Mod-Todos-os-Packs-na-Loja/Arquivos/ferramentas`, clique na barra de endereço, digite `cmd` e aperte Enter. Feche o emulador antes de continuar.

#### Opção A: criar um clone (recomendado)

A ISO de entrada fica intacta:

```bat
python aplicar_mod.py "C:\Jogos\Tag Force.iso" "C:\Jogos\Tag Force - Todos os Packs.iso"
```

#### Opção B: alterar a própria ISO

Não cria outro arquivo:

```bat
python aplicar_mod.py "C:\Jogos\Tag Force.iso"
```

Nas duas opções, a linha `ok mod aplicado` indica que deu certo. Para juntar mods, use a opção B na ISO que já tem o primeiro. A ordem só importa com o [Exame de Admissão](../Mod-Exame-de-Admissao/Instrucoes.md), que deve ser o último.

### 3. Abra no emulador

Abra a ISO no PCSX2 e carregue o seu save pelo menu do jogo. **Não use savestates** feitos sem o mod: eles trazem de volta o código antigo.

### Problemas comuns

| Problema | O que fazer |
|---|---|
| `python` não é reconhecido | Reinstale o Python com **Add python.exe to PATH** marcado |
| "Esta ISO nao e a versao esperada" | A ISO é de outra região ou tem outro mod no mesmo lugar |
| "Este arquivo nao e uma ISO comum" | A ISO está comprimida (CHD, CSO ou GZ). Converta para ISO antes |
| "sem permissao para abrir o arquivo" | Feche o emulador e tente de novo |
| A loja continua com poucos packs | Você abriu um savestate antigo. Inicie o jogo pelo disco |

### Como remover

Feche o emulador e rode:

```bat
python aplicar_mod.py --remover "C:\Jogos\Tag Force.iso"
```

## Arquivos do mod

| Arquivo | O que é |
|---|---|
| [`Arquivos/remendos.json`](Arquivos/remendos.json) | O trecho trocado no jogo: original e novo |
| [`Arquivos/ferramentas/aplicar_mod.py`](Arquivos/ferramentas/aplicar_mod.py) | Aplica e remove o mod |

<details>
<summary>Como funciona por dentro</summary>

Ao abrir a loja, o jogo pergunta ao save o estado de cada um dos 48 packs. O mod troca essa pergunta por uma resposta fixa, "à venda". São 8 bytes no `SHOP.BIN`.

</details>

[Voltar à página do jogo](../../README.md)
