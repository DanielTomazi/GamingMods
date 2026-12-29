"""Cria as texturas do mod Graficos HD (Yu-Gi-Oh! GX Tag Force Evolution, PS2, SLES-55017).

  python criar_graficos.py --ps2 "Tag Force Evolution.iso" --psp "GX Tag Force.iso" --pacote "ULUS10136" --pesos "RealESRGAN_x4plus_anime_6B.pth" --saida "pasta"
"""
from tfhd import cfg

if __name__ == "__main__":
    cfg.ler(__doc__)
    from tfhd import retratos, especiais, geral, uniformes, novas, saida
    retratos.retratos()
    especiais.especiais()
    geral.geral()
    uniformes.uniformes(cfg.PS2, saida.pronta)
    novas.novas()
    print("ok", len(saida.FEITO), "texturas em", cfg.SAIDA)
