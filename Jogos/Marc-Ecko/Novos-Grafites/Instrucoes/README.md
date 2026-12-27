# Como colocar o mod no jogo

Você precisa da **sua ISO original** (versão americana, SLUS-21032) e do [Python 3](https://www.python.org/downloads/). Na instalação do Python no Windows, marque **Add python.exe to PATH**.

## 1. Baixe os arquivos

Na página inicial do repositório, clique em **Code > Download ZIP** e extraia tudo.

## 2. Escolha como aplicar

### Opção A: criar um clone (recomendado)

A ISO original fica intacta e você passa a ter duas versões do jogo.

1. Abra a pasta `Jogos/Marc-Ecko/Novos-Grafites/Arquivos/ferramentas`.
2. No Windows, clique na barra de endereço da pasta, digite `cmd` e aperte Enter.
3. Rode o comando abaixo, trocando os caminhos pelos seus:

```bat
python aplicar_mod.py "C:\Jogos\Getting Up.iso" "C:\Jogos\Getting Up - Novos Grafites.iso"
```

Quando aparecer uma linha começando com `ok`, a nova ISO está pronta.

### Opção B: usar no lugar da ISO original

Para ficar com uma ISO só, com o mesmo nome de antes:

1. Faça a **Opção A**.
2. Abra a nova ISO e confira se o jogo inicia.
3. Guarde a original em outro lugar, como backup.
4. Dê à nova ISO o nome que a original tinha e coloque-a na mesma pasta.

Sem o backup, não há como desfazer o mod.

## 3. Abra no emulador

Abra a ISO com o mod no PCSX2. O save do memory card continua valendo, mas **não use savestates** feitos sem o mod.

## 4. Use os grafites

1. Em **Mission Select**, escolha a missão e confirme. O jogo volta o blackbook para o padrão nesse momento.
2. **Depois disso**, aperte **○ (Black Book)** e entre em **Pieces**.
3. Escolha um dos quatro espaços, o tipo e o grafite. Os novos ficam **no fim de cada lista**.
4. Volte e comece a fase.

Os extras de Freeform ficam nas últimas páginas de **Aerosol** e **Posters**.

## Problemas comuns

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

## Como remover

Volte a usar a ISO original. Antes, troque os grafites novos equipados por originais e salve; a volta com eles equipados não foi testada.

[Voltar para o mod](../README.md)
