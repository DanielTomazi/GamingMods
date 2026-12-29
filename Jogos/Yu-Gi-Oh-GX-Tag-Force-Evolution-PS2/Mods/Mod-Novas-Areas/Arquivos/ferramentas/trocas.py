"""Troca das texturas antigas pelas proprias: nome antigo -> (nova, cor).

A cor multiplica a textura nova, que quase sempre e clara justamente para isso."""
B = (1, 1, 1)
TROCA = {
    # madeira
    '01_01_wood01': ('madeira', B), '02_06_wood_01': ('madeira_escura', B), '02_06_wood_02': ('madeira', (.95, .9, .82)), '02_08_wood01': ('madeira', B),
    '03_01wood01': ('madeira', (.8, .74, .7)), '03_01wood02': ('madeira', (.86, .82, .76)), '09_01_wood01': ('madeira', B), '11_01_desk01': ('madeira_escura', (1, .82, .78)),
    '16_01_desk1': ('madeira_velha', B), '16_01_wall_wood': ('madeira_velha', B), '16_01_wall_wood2': ('par_tabua_velha', B), '16_01_wood_damage': ('madeira_velha', (.85, .85, .85)),
    '16_01_jimen_wood': ('piso_tabua_velha', B), '16_01_jimen_wood_damage': ('piso_tabua_velha', (.85, .85, .85)), '20_01_uminoyeah_table': ('madeira_clara', B),
    # pano e papel
    '02_06_wall_01': ('par_papel', (.95, .87, .7)), '02_03_box01': ('tecido', (.86, .66, .4)), '02_03_box02': ('tecido', (.74, .48, .33)),
    '02_04_carpet01': ('tapete_vermelho', B), '02_08_carpet': ('tapete_ouro', B), '11_01_carpet02': ('tapete_azul', B), '02_06__bookside01': ('paginas', B),
    '02_06_book02': ('capa', (.55, .45, .28)), '02_06_book03': ('capa', (.68, .16, .1)), '02_06_book04': ('capa', (.45, .28, .16)), '02_06_book05': ('capa', (.55, .5, .75)),
    '02_06_book06': ('capa', (.25, .42, .72)), '02_06_book07': ('capa', (.7, .22, .28)), '02_06_book08': ('capa', (.75, .58, .2)),
    '02_06_carten_02': ('cortina', (.6, .92, .78)), '02_06_chair01': ('couro', (.36, .52, .78)), '02_07_bed_shits': ('lencol', B), '02_07_ramp01': ('tecido', (.95, .8, .55)),
    '02_07_sofa01': ('estofado', (.3, .62, .64)), '02_08__zabuton': ('tecido', (.85, .3, .28)), '03_01_norenn01': ('cortina', (.3, .62, .3)),
    '20_01_uminoyeah_yane': ('cortina', B), '09_01_chair01': ('estofado', (.3, .45, .85)), '11_01_carpet01': ('carpete', (.72, .64, .6)), '11_01_chair01': ('couro', (.36, .34, .36)),
    '02_06_floor_01': ('carpete', (1, .86, .8)),
    # metal, aparelhos
    '03_01_freezer': ('metal', (1, 1, 1)), '08_01_desk01': ('gaveta_aco', (.9, .95, 1)), '08_01_door01': ('porta_tec', B), '08_01_monitor01': ('codigo', B), '08_01_monitor02': ('tela', B),
    '09_01_bottan01': ('metal', B), '09_01_desk01': ('gaveta_aco', B), '09_01_freezer01': ('armario', B), '09_01_freezer02': ('metal', B), '09_01_keyboard01': ('teclado', B),
    '09_01_rooker01': ('armario', B), '09_01_wall02': ('metal', B), '09_01_wall03': ('metal_escuro', (1, 1, 1)), '01_01_rokata00': ('metal', (.9, .92, .95)), '01_01_teppan01': ('piso_metal', B),
    '21_01_monitor_eff01': ('monitor', B), '21_01_pipe01': ('metal_escuro', (.95, 1, .95)), '21_01_floor01': ('piso_metal', B), '21_01_floor02': ('piso_metal', (.9, .95, .95)),
    '21_01_floor04': ('par_laboratorio', B), '21_01_wall02': ('par_metal', B), '21_01_wall03': ('par_laboratorio', B), '22_01_ami2': ('grade_ferro', B), '22_01_pulp': ('metal', (.8, .25, .22)),
    '22_01_wall1_m': ('par_laboratorio', B), '22_01_wall_door2': ('porta_ferro', B), 'f_002': ('grelha', B), 'f_004': ('grelha', B), 'f_008': ('metal', (.72, .75, .8)), '15_01_hport1': ('concreto', B),
    # paredes e pisos
    '04_01_wall01': ('par_listra', (1, .86, .52)), '04_01_wall02': ('lambri', B), '04_01_wall04': ('par_reboco', (.72, .9, .74)), '04_01_yane01': ('telhado', (.3, .66, .62)), '05_01_yane01': ('telhado', (.2, .42, .85)),
    '05_01_wall01': ('tijolo_claro', B), '05_01_wall02': ('par_reboco', B), '06_01_ground01': ('pedra_irregular', B), '06_01_wall01': ('pedra_lisa', B), '06_01_wall03': ('bloco_castelo', (.95, 1, 1)),
    '06_01_wall04': ('bloco_castelo', B), '07_01_wall01': ('marmore_branco', B), '07_01_wall02': ('tijolo_claro', (.95, .72, .5)), '08_01_ground02': ('piso_tec', (.88, .95, 1)),
    '08_01_wall01': ('piso_tec', (.92, .97, 1)), '09_01_wall01': ('par_tec', B), '11_01_wall01': ('par_tec', (.98, .97, .95)), '11_01_cray01': ('terra', (.75, .55, .45)),
    '15_01_jimen': ('concreto', B), '15_01_wall': ('rocha', B), '16_01_danro1': ('pedra_lisa', B), '16_01_danro2': ('pedra_lisa', (.95, .95, .95)), '16_01_jimen': ('laje', B), '16_01_jimen2': ('laje', (.92, .92, .92)),
    '16_01_wall1_damage': ('par_ruina', B), '16_01_wall_door': ('porta_castelo', B), '16_01_wall_renga': ('bloco_castelo', B), '16_01_wall_renga2': ('bloco_castelo', (.92, .92, .92)),
    '16_01_wall_wood_window2': ('janela_quebrada', B), '20_01_uminoyeah_window': ('janela_dia', B), '22_02_wall1': ('marmore_branco', B),
    # natureza
    '01_01_ground01': ('concreto', B), '01_01_ground02': ('grama', (.95, .85, .7)), '01_01_sibaf01': ('grama', B), 'grass_003': ('grama', (.86, .92, .84)), 'ground_03': ('terra', B), 'ground_under_02': ('terra', B),
    '19_01_imen': ('rocha_vulcao', B), '19_01_wall': ('rocha', B), '19_01_wall_b': ('rocha', (.9, .9, .9)), '19_01_wall_k': ('rocha_vulcao', (.75, .7, 1)), 'criff_07': ('rocha', (1, .8, .6)), '20_01_jimen': ('areia', B),
    '04_01_wood01': ('copa', B), 'wave_001': ('agua', B), '06_01_water01': ('caustica', B), '19_01_wave_02': ('lava', B), '19_01_wave_04': ('caustica', B), '22_01_energy': ('halo', B),
    'f_022': ('campo_duelo', B), 'f_020': ('tela', B),
}
# o que muda quando a textura esta no chao
PISO = {
    '03_01wood02': ('piso_tabua', (.92, .88, .84)), '03_01wood01': ('piso_tabua', (.95, .9, .85)), '01_01_wood01': ('piso_tabua', B), '02_08_wood01': ('piso_tabua', B), '09_01_wood01': ('piso_taco', B),
    '02_06_wood_02': ('piso_tabua', B), '11_01_desk01': ('piso_taco', (.8, .66, .6)), '05_01_wall02': ('piso_marmore', B), '07_01_wall01': ('piso_marmore', B), '22_02_wall1': ('piso_marmore', B),
    '06_01_wall01': ('pedra_irregular', B), '16_01_wall_wood': ('piso_tabua_velha', B), '02_06_wood_01': ('piso_taco', (.62, .5, .45)),
}
# pecas do proprio jogo: so as texturas que repetem do mesmo jeito
PECA = {k: TROCA[k] for k in ('01_01_wood01', '02_06_wood_01', '02_08_wood01', '09_01_wood01', '11_01_desk01', '04_01_wood01', '16_01_desk1', '16_01_wall_wood', '16_01_wall_wood2', '11_01_chair01', '09_01_wall02')}


def troca(tex, piso=False):
    """(textura, cor) para um nome antigo ou novo"""
    if piso and tex in PISO:
        return PISO[tex]
    return TROCA.get(tex, (tex, B))
