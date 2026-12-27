# Arquivos do mod

| Item | O que é |
|---|---|
| `texturas/` | Os grafites no formato do jogo (`.st2`) |
| `pieces.json` | Lista dos Pieces e suas cores de tinta escorrida |
| `ferramentas/aplicar_mod.py` | Coloca os grafites na ISO |
| `ferramentas/pak.py`, `ferramentas/hdr.py` | Usados pelo script para ler e remontar os pacotes `.pak` |

Copiar só as texturas para a ISO não funciona: os grafites também precisam entrar no blackbook, no índice de arquivos e na lista de cada fase. O script faz essa parte. Veja [como colocar o mod no jogo](../Instrucoes/README.md).

## Nomes das texturas

O começo do nome indica o tipo: `at` Throw-up, `aw` Wildstyle, `am` Mural, `ru` Roll-up, `wp` Lambe-lambe, `ff` Freeform.

Nos Pieces, o final indica a camada: `_f` pintura final, `_u` base fraca, `_s` esboço branco.

[Voltar para o mod](../README.md)
