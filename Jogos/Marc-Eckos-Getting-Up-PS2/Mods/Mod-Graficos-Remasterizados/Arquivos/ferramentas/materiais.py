"""Escolhe, pelo nome e pela pasta da textura, qual material a IA deve pintar e com quanta liberdade."""
import re

PELE = 'close-up photo of realistic human skin and hair, skin pores, natural skin texture, sharp facial features'
ROUPA = 'photo of real clothes, fabric weave, wrinkles and folds, stitched seams, hands, shoes'
PESSOA = 'photo of a real person, natural skin, hair, realistic clothes, fabric weave, denim, stitched seams'
BICHO = 'photo of a real animal, natural fur and feathers, fine hair detail'
IMPRESSO = 'weathered printed surface, spray paint on rough wall, grime, scratches'
METAL = 'worn painted steel, scratches, dents, rust stains, dirt'
GROSSO = 'weathered concrete, cracks, pits, stains, chipped edges'
curto = r'(?<![a-z])(?:%s)s?(?![a-z])'

# (padrao no nome, pedido em ingles, forca da pintura, fidelidade ao desenho original)
MATERIAIS = [
    ('head(?!l)|(?<!sur)face(?!d)|_fc_', PELE, .32, 1.0),
    ('wallpaper', 'old wallpaper on a wall, faded pattern, stains, peeling edges', .45, .97),
    (r'sticker|poster|sign(?!al)|billboard|bboard|banner|logo|label|flyer|obey|newspaper|magaz|energydrink|number|arrow|tag|stencil|'
     r'legend|brand|card(?!board|table)|(?<!tar)paper|book(?!shelf)|liquor|cottoncandy|beer|arcade|_menu|astro|awning03|donotent|loitering|caution|warn_|emblem|'
     r'lottery|streetname|chalkboard|clipboard|' + curto % 'ad|art|tu|p',
     IMPRESSO, .38, 1.0),
    ('body|jacket|pants|shirt|cloth(?!esl)|curtain|fabric|messbag|glove|hoody|tarp(?!aper)|awning|couch|leather|mattress|(?<!cor)rug|carpet|scarf',
     'photo of real fabric, visible weave, wrinkles and folds, stitched seams', .42, 1.0),
    ('monitor|vcr|camera|video|remotecontrol|widescreen|computer|phone(?!pole)|nokia|speaker|radio|keyboard|printer|screen(?!door)|dj_?booth|'
     + curto % 'tv|cam|uav',
     'photo of real electronic equipment, plastic casing, buttons and knobs, clean sharp edges, slight dust', .42, 1.0),
    ('propn|propd|fwn|truck(?!wall)|citybus|junkcar|subcar(?!win)|taxi|coupe|cruiser|ambulance|heli_|blimp_p|forklift|backhoe|' + curto % 'van|car|bus|boat',
     'photo of a real used vehicle, painted body panels, headlights, windows, tires, light dirt', .48, .95),
    ('light(?!pole|ning)|lamp|fluor|flour|bulb|flicker',
     'photo of a real industrial light fixture, glass and metal, slight dirt', .4, 1.0),
    ('(?<!car)grass|weed', 'photo of a real lawn, thin grass blades, weeds, natural light', .45, .95),
    ('floortile|bathroom.*tile|_tile', 'old ceramic floor tiles, clean grout lines, light dirt, cracks', .45, .97),
    ('trash0|debris', 'litter and small debris, sharp details', .35, 1.0),
    ('cobble', 'old cobblestone street, irregular worn stones', .6, .88),
    ('crumblebrick', GROSSO, .7, .72),
    ('roofing.*wall', GROSSO, .8, .64),
    ('brick', 'old brick wall, rough bricks, crumbling mortar joints, chipped edges, deep relief', .82, .62),
    ('roofing|tarpaper|shingle|gravel', 'tar and gravel roofing surface, small stones, patches', .8, .6),
    ('plaster|drywall|wallpaper|paintpeel|stucco|kwall', 'peeling plaster wall, cracks, flaking paint, stains, grime', .82, .62),
    ('corrug|crgtd|rooftin|ribbed|rolldoor|garagedoor', 'corrugated metal sheet, scratches, rust streaks, dents', .8, .62),
    ('fence|chainlink|grate|grating|grid|mesh|grill|wire|cable|barb', 'metal wire, worn galvanized steel, rust', .5, .9),
    ('rust', 'rusted painted metal, flaking paint, corrosion, rust texture', .8, .65),
    ('asphalt|ashpalt|road|street', 'top-down flat photo of worn asphalt road surface, coarse aggregate, tar stains, fine cracks', .55, .88),
    ('concrete|cement|cwall|sidewalk|curb|barrier|ledge|pillar|column|median|tunnel|cinderblock|cblock',
     GROSSO, .82, .62),
    ('metal|steel|ibeam|xbeam|scaffold|girder|gird0|maintower|strut|supportbeam', METAL, .6, .85),
    ('wood|plank|crate|pallet|beam|telephonepole|table|desk|shelf|shelves|cabinet|timber|2x4|scafwood',
     'weathered wood planks, visible wood grain, knots, splinters, nails', .78, .65),
    ('bldg|bldng|bidng|building|city|kowloon|far_|storefr|store_|strfr|shop|apt_|docks|vista|facade|playground|scrapyard',
     'photo of old New York building facade, bricks, concrete, windows with frames, grime, realistic', .6, .85),
    ('window|win|glass', 'dirty window, metal frame, dusty glass panes, grime, realistic building facade', .6, .82),
    ('door|gate|entrance|elevator', 'old metal door, scratched paint, dents, hinges, grime', .62, .8),
    ('dumpster|trashcan|barrel|fridge|train|pipe|bolt|vent|duct|rail|tank|lock|machine|gun|weapon|eagle|tram|crane|spraycan|paintcan|compress|'
     'conditi|aircond|radiator|fusebox|electr|pann?el|track|ladder|pole|hydrant|machinery|stairs|' + curto % 'can|bat|sub|bar',
     'worn painted metal, scratches, dents, rust stains, dirt', .66, .78),
    ('ivy|tree|leaf|leaves|plants|bush', 'plant leaves, detailed foliage, veins, natural light', .45, .95),
    ('trash(?!can)|debris|garbage|ground|dirt|earth|mud|sand|rubble|rock|coal', 'top-down flat photo of dirty ground, packed dirt, fine gravel, small stones',
     .5, .9),
    ('tile|floor|ceiling|marble|linoleum', 'worn tiles, clean grout lines, light dirt', .5, .93),
    ('wall|trim', 'old dirty wall, cracks, flaking paint, stains, grime', .78, .66),
]
# Luzes, sombras, fogo, fumaca, ceu, reflexos e telas: so ampliacao, porque a IA inventaria desenho onde nao pode
FORA = re.compile(r'specmap|specular|spotlight|halo|glow|flare|particlesynth|shadow|mblack|hud_|fonts?\\|lensfl|skybox(?!.*(?:bldg|city0|factory))|skystrip|sky(?!light)|gradient|'
                  r'\\gui\\|puddle|cloud|envmap|reflect|\\fire\\|smoke|lightbeam|lightcard|_blur|haze|swatch|screens0|facescramble|overlay[^\\]*$|moon|'
                  r'cityscape.*(?:road|parkover|rooftop)|blood|drip|water(?!cool)|stars|freecell|sirully|streetline|yellow_line|contrast|flash|'
                  r'graf|paintover|wen_p_|labelshad|_floortracks|_tracks|(?<!train)tracks0|'
                  # casos em que a IA trocou o desenho
                  r'street01_m7|bathroomfloor|burnttimber(?:_s|02)|bulletinbrd|carpet|interiorwall01|electrial02|bridgerail01|firedamage|glassmirror|tableframe|fl?oorplate|foorplate|m09_bench|pann?el02_m05|shop_panel02|lowres_|elmetal04')
GENERICA = re.compile(r'^(meshes|textures|levels|props|static|street|industrial|detail|tiling|ground|chars|m\d\d.*|weapons|newnavigationstuff)$')
RESTO = 'worn realistic surface, light scratches, dirt, fine detail', .58, .82


# Superficies asperas recebem de volta o relevo fino do original, que a ampliacao confunde com ruido
ASPERO = re.compile('concrete|plaster|asphalt|roofing|old dirty wall')


def material(nome):
    """None = so ampliacao. Senao (pedido, forca, fidelidade)."""
    nome = nome.lower().removesuffix('.st2')
    if not nome.startswith(('textures\\levels', 'meshes')) or FORA.search(nome):
        return None
    partes = nome.split('\\')
    if partes[:2] == ['meshes', 'chars']:
        if 'animals' in partes:
            return BICHO, .34, 1.0
        # Rosto e roupa na mesma imagem: pouca forca, senao a IA inventa cicatriz e botao
        if 'head' in partes[-1] or 'hair' in partes[-1]:
            return PELE, .32, 1.0
        return (ROUPA, .4, 1.0) if re.search('body|cloth|jacket|shirt', partes[-1]) else (PESSOA, .28, 1.0)
    for alvo in (partes[-1], '\\'.join(p for p in partes[:-1] if not GENERICA.search(p))):
        for padrao, pedido, forca, fiel in MATERIAIS:
            if re.search(padrao, alvo):
                break
        else:
            continue
        break
    else:
        pedido, forca, fiel = RESTO
    if 'metal' in partes[:-1] and re.search('wood|facade', pedido):   # viga, mesa e painel de metal
        pedido, forca, fiel = METAL, .6, .85
    if 'brick' in partes[:-1] and 'old dirty wall' in pedido:
        pedido, forca, fiel = 'old brick wall, small rough bricks, mortar joints, stains, grime', .5, .95
    # Objetos tem varias pecas na mesma imagem: ali a IA fica mais presa ao desenho
    return (pedido, min(forca, .55), max(fiel, .9)) if partes[0] == 'meshes' and forca > .5 else (pedido, forca, fiel)
