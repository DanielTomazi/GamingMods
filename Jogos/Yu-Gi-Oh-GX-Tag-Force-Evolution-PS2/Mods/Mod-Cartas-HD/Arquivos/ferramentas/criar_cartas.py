"""Cria as texturas do mod Cartas HD (Yu-Gi-Oh! GX Tag Force Evolution, PS2, SLES-55017).

  python criar_cartas.py --ps2 "Tag Force Evolution.iso" --pacote "ULUS10136" --pesos "RealESRGAN_x4plus_anime_6B.pth" --saida "pasta"
"""
from tfhd import cfg

if __name__ == "__main__":
    cfg.ler(__doc__)
    from tfhd import gera_cartas, saida
    print("ok", len(saida.FEITO), "texturas em", cfg.SAIDA)
