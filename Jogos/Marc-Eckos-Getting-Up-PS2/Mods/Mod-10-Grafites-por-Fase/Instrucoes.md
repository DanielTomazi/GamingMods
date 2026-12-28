# Mod 10 Grafites por Fase

Mod para **Marc Ecko's Getting Up: Contents Under Pressure** (PS2, versão americana, SLUS-21032) que libera o grafite travado pela missão e deixa o Trane levar **até 10 Pieces por fase**, em vez de 4.

[Como instalar](#como-colocar-o-mod-no-jogo) · [Como usar](#4-escolha-os-10-grafites) · [Arquivos do mod](#arquivos-do-mod)

## Imagens

| Espaços 1 a 4 | Espaços 5 a 8 | Espaços 9 e 10 |
|---|---|---|
| ![Blackbook com os espaços 1 a 4](Galeria/pagina-1.jpg) | ![Blackbook com os espaços 5 a 8](Galeria/pagina-2.jpg) | ![Blackbook com os espaços 9 e 10](Galeria/pagina-3.jpg) |

Dez grafites diferentes pintados no jogo, com o mod [Grafites Novos](../Mod-Grafites-Novos/Instrucoes.md) junto:

![Dez grafites diferentes pintados no jogo](Galeria/dez-grafites-no-jogo.jpg)

## O que muda

- **Nenhum espaço travado:** o primeiro grafite, que várias missões bloqueiam, pode ser trocado como os outros. Vale também para os itens de Freeform que a missão travava.
- **10 espaços de Pieces:** a cartela do blackbook ganhou mais duas páginas, com os espaços 5 a 10.
- **Junto com o Grafites Novos ou sozinho:** funciona na ISO original e na que já tem o mod [Grafites Novos](../Mod-Grafites-Novos/Instrucoes.md).

O Freeform (spray, marcador, estêncil etc.) continua com 4 espaços por tipo.

## Requisitos

- ISO da versão americana (NTSC-U, **SLUS-21032**), original ou com o mod Grafites Novos.
- [Python 3](https://www.python.org/downloads/), para aplicar o mod (testado no Windows).
- Cerca de 4,4 GB livres, se for criar uma cópia da ISO.

## O que foi testado

| Teste | Situação |
|---|---|
| Trocar o primeiro grafite na segunda missão (PCSX2) | Funcionou |
| Encher os 10 espaços, sair do blackbook e voltar (PCSX2) | Funcionou |
| Aplicar e remover na ISO original e na do Grafites Novos | Funcionou; a remoção devolve a ISO idêntica |
| Pintar com os 10 dentro de uma fase (PCSX2) | Funcionou |
| Salvar, desligar e carregar com os espaços 5 a 10 cheios | Ainda não testado |
| Terminar uma missão sem o grafite que ela travava | Ainda não testado |
| PlayStation 2 real | Não testado |

## Como colocar o mod no jogo

### 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo. Na instalação do Python no Windows, marque **Add python.exe to PATH**.

Se também quiser o Grafites Novos, **aplique ele primeiro**: o instalador dele só aceita a ISO original.

### 2. Escolha como aplicar

Abra a pasta `Jogos/Marc-Eckos-Getting-Up-PS2/Mods/Mod-10-Grafites-por-Fase/Arquivos/ferramentas`, clique na barra de endereço, digite `cmd` e aperte Enter. Feche o emulador antes de continuar.

#### Opção A: criar um clone (recomendado)

A ISO de entrada fica intacta:

```bat
python aplicar_mod.py "C:\Jogos\Getting Up.iso" "C:\Jogos\Getting Up - 10 Grafites.iso"
```

#### Opção B: alterar a própria ISO

Não cria outro arquivo:

```bat
python aplicar_mod.py "C:\Jogos\Getting Up.iso"
```

Nas duas opções, a linha `ok mod aplicado` indica que deu certo.

### 3. Abra no emulador

Abra a ISO no PCSX2. O save do memory card continua valendo, mas **não use savestates** feitos sem o mod: eles trazem de volta o código antigo.

### 4. Escolha os 10 grafites

1. Em **Mission Select**, escolha a missão e confirme. O jogo volta os espaços 1 a 4 para o padrão nesse momento; os espaços 5 a 10 ficam como estavam.
2. Aperte **○ (Black Book)** e entre em **Pieces**.
3. Desça com o direcional. **Depois do 4º espaço, a cartela vira a página**: primeiro os espaços 5 a 8, depois 9 e 10. Subir a partir do 1º leva direto ao 10º.
4. Aperte **✕** em um espaço, vazio ou não, escolha o tipo e o grafite.
5. Volte e comece a fase. Lá dentro, troque de grafite do mesmo jeito de sempre.

Na terceira página, só os dois primeiros quadros são usados. O jogo avisa quando um grafite se repete na mesma página, mas não entre páginas diferentes.

### Problemas comuns

| Problema | O que fazer |
|---|---|
| `python` não é reconhecido | Reinstale o Python com **Add python.exe to PATH** marcado |
| "Esta ISO nao e a versao esperada" | A ISO é de outra versão, está comprimida ou tem outro mod no executável |
| "PermissionError" | Feche o emulador e tente de novo |
| O jogo continua com 4 espaços | Você abriu um savestate antigo. Inicie o jogo pelo disco |
| A missão não avança | Coloque de volta no 1º espaço o grafite padrão da missão: algumas podem depender dele |

### Como remover

Feche o emulador e rode:

```bat
python aplicar_mod.py --remover "C:\Jogos\Getting Up.iso"
```

O save continua no mesmo formato. Sem o mod, o jogo ignora os espaços 5 a 10.

## Arquivos do mod

| Arquivo | O que é |
|---|---|
| [`Arquivos/codigo.s`](Arquivos/codigo.s) | Código do mod, em assembly do PS2, comentado |
| [`Arquivos/original.json`](Arquivos/original.json) | Instruções originais trocadas pelo mod, usadas para conferir a ISO e para remover |
| [`Arquivos/ferramentas/aplicar_mod.py`](Arquivos/ferramentas/aplicar_mod.py) | Aplica e remove o mod |
| [`Arquivos/ferramentas/asm.py`](Arquivos/ferramentas/asm.py) | Montador que transforma o `codigo.s` em instruções |

<details>
<summary>Como funciona por dentro</summary>

- O mod troca 265 instruções do executável principal (`REINITC.BIN`). O tamanho da ISO não muda.
- O save guarda cada nome de grafite em 25 bytes, e os nomes usam no máximo 18 com o terminador. Os espaços 5 a 10 ficam em bytes que sobram no fim desses campos, como um código de 2 bytes calculado a partir do nome.
- Ao carregar a fase, o jogo lia até 6 grafites para uma lista sem tamanho fixo. O mod aumenta esse limite para 10.

</details>

[Voltar à página do jogo](../../README.md)
