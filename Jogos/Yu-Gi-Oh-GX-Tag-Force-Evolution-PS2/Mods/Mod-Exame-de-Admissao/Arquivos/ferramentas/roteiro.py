"""O exame de admissao no roteiro do jogo, nos cinco idiomas.

Um roteiro e uma lista de linhas (comando, a, b, c, texto). Uma linha (chave, 0, 0, 0, 0) abre cada trecho e
uma linha de zeros fecha. As falas que o jogo ja tem sao lidas da ISO; aqui ficam so as novas."""
import struct
import zlib

DIZ, SIST, ESCOLHA, CASO, SORTE = 50001, 50008, 50011, 50012, 50013
FECHA, ESPERA = 50007, 50010
SE, FIM_SE = 50023, 50056                      # se a marca `a` esta ligada (1) ou apagada (2)
SE_LP, FIM_LP = 50038, 50071                   # pontos de vida do jogador no fim do duelo
MARCA, NOME, CONHECE, CARTA = 50090, 50135, 50095, 50097
RA, OBELISCO, TUDO, ESCOLHEU, DECK, VESTE = 185, 186, 187, 188, 189, 190
CHAVE = 36001
PRESENTES = 36100                              # trecho 36100 + dia: as cartas da aula, para quem faltou
DIRETOR = 38
OPONENTES = (49, 50, 52, 53, 55, 56, 58, 60, 61, 63, 65, 69, 71, 73, 76, 78, 81, 83, 86, 87)
VIDA = 8000

# cada fala: ingles, frances, alemao, italiano, espanhol
F = dict(
    todas=("In this world, will you\nown every card?",
           "Dans cette partie, veux-tu\navoir toutes les cartes ?",
           "Möchtest du in diesem Spiel\nalle Karten besitzen?",
           "In questa partita vuoi\navere tutte le carte?",
           "¿Quieres tener todas\nlas cartas en esta partida?"),
    todas2=("Yes: 3 copies of each card\nand all the packs right away.",
            "Oui : 3 copies de chaque carte\net tous les packs dès le début.",
            "Ja: 3 Kopien jeder Karte und\nalle Packs von Anfang an.",
            "Sì: 3 copie di ogni carta e\ntutti i pacchetti dall'inizio.",
            "Sí: 3 copias de cada carta y\ntodos los sobres desde el inicio."),
    nao_sim=("No\nYes\n", "Non\nOui\n", "Nein\nJa\n", "No\nSì\n", "No\nSí\n"),
    exame=("Before class, you must take\nyour entrance duel.",
           "Avant les cours, tu dois passer\nton duel d'admission.",
           "Vor dem Unterricht musst du dein\nAufnahmeduell bestehen.",
           "Prima delle lezioni devi\naffrontare il duello di ammissione.",
           "Antes de la clase, debes\nhacer tu duelo de ingreso."),
    aluno=("You'll face a student\nchosen at random.",
           "Ton adversaire sera un élève\nchoisi au hasard.",
           "Dein Gegner ist ein zufällig\ngewählter Schüler.",
           "Il tuo avversario sarà uno\nstudente scelto a caso.",
           "Tu rival será un estudiante\nelegido al azar."),
    regra_o=("Win and lose no more than\n25% of your Life Points...",
             "Gagne sans perdre plus de 25 %\nde tes Points de Vie...",
             "Gewinne und verliere höchstens\n25 % deiner Life Points ...",
             "Vinci perdendo al massimo il\n25% dei tuoi Life Point...",
             "Gana sin perder más del 25%\nde tus Puntos de Vida..."),
    regra_o2=("...and you may enter\nObelisk Blue.",
              "...et tu pourras entrer\nà Obelisk Bleu.",
              "... dann darfst du nach\nObelisk Blau.",
              "...e potrai entrare\nnell'Obelisk Blu.",
              "...y podrás entrar\nen Obelisco Azul."),
    regra_r=("Lose no more than 50%,\nand it's Ra Yellow.",
             "Avec 50 % de pertes au plus,\nce sera Ra Jaune.",
             "Bei höchstens 50 % Verlust\nist es Ra Gelb.",
             "Se perdi al massimo il 50%,\nsarà il Ra Giallo.",
             "Si pierdes como mucho el 50%,\nserá Ra Amarillo."),
    regra_s=("In any other case, you'll\nstart in Slifer Red.",
             "Dans les autres cas, tu\ncommenceras à Slifer Rouge.",
             "In allen anderen Fällen\nbeginnst du in Slifer Rot.",
             "In tutti gli altri casi\ninizierai nello Slifer Rosso.",
             "En cualquier otro caso,\nempezarás en Slifer Rojo."),
    deck=("First, organize your deck\nfor the duel.",
          "D'abord, prépare ton deck\npour le duel.",
          "Stelle zuerst dein Deck\nfür das Duell zusammen.",
          "Prima di tutto, prepara il\ntuo deck per il duello.",
          "Primero, organiza tu deck\npara el duelo."),
    deck2=("Come back to me when\nyou're done.",
           "Reviens me voir quand\ntu auras fini.",
           "Komm zu mir zurück, wenn\ndu fertig bist.",
           "Torna da me quando\navrai finito.",
           "Vuelve conmigo cuando\nhayas terminado."),
    pronto=("Is your deck ready?", "Ton deck est-il prêt ?", "Ist dein Deck bereit?", "Il tuo deck è pronto?", "¿Está listo tu deck?"),
    sim_ainda=("Yes\nNot yet\n", "Oui\nPas encore\n", "Ja\nNoch nicht\n", "Sì\nNon ancora\n", "Sí\nTodavía no\n"),
    calma=("Take your time. A good deck\nis half the battle.",
           "Prends ton temps. Un bon deck,\nc'est la moitié du duel.",
           "Lass dir Zeit. Ein gutes Deck\nist der halbe Sieg.",
           "Fai con calma. Un buon deck\nè metà della vittoria.",
           "Tómate tu tiempo. Un buen deck\nes media victoria."),
    contra=("Very well! Your opponent is\n《C0%02d_1》.",
            "Très bien ! Ton adversaire est\n《C0%02d_1》.",
            "Sehr gut! Dein Gegner ist\n《C0%02d_1》.",
            "Molto bene! Il tuo avversario è\n《C0%02d_1》.",
            "¡Muy bien! Tu rival es\n《C0%02d_1》."),
    comeca=("Show me what you can do!", "Montre-moi ce que tu sais faire !", "Zeig mir, was du kannst!", "Fammi vedere cosa sai fare!", "¡Muéstrame lo que sabes hacer!"),
    otimo=("Magnificent! You hardly\nlost any Life Points.",
           "Magnifique ! Tu n'as presque\npas perdu de Points de Vie.",
           "Großartig! Du hast kaum\nLife Points verloren.",
           "Magnifico! Non hai perso\nquasi nessun Life Point.",
           "¡Magnífico! Apenas has\nperdido Puntos de Vida."),
    qual_o=("You qualify for Obelisk Blue.\nWhich dorm do you want?",
            "Tu peux entrer à Obelisk Bleu.\nQuel dortoir veux-tu ?",
            "Du darfst nach Obelisk Blau.\nWelchen Schlafsaal willst du?",
            "Puoi entrare nell'Obelisk Blu.\nQuale dormitorio vuoi?",
            "Puedes entrar en Obelisco Azul.\n¿Qué residencia quieres?"),
    bom=("Well done! That was\na solid duel.", "Bien joué ! C'était\nun bon duel.", "Gut gemacht! Das war\nein starkes Duell.",
         "Ben fatto! È stato\nun buon duello.", "¡Bien hecho! Ha sido\nun buen duelo."),
    qual_r=("You qualify for Ra Yellow.\nWhich dorm do you want?",
            "Tu peux entrer à Ra Jaune.\nQuel dortoir veux-tu ?",
            "Du darfst nach Ra Gelb.\nWelchen Schlafsaal willst du?",
            "Puoi entrare nel Ra Giallo.\nQuale dormitorio vuoi?",
            "Puedes entrar en Ra Amarillo.\n¿Qué residencia quieres?"),
    tres=("Obelisk Blue\nRa Yellow\nSlifer Red\n", "Obelisk Bleu\nRa Jaune\nSlifer Rouge\n", "Obelisk Blau\nRa Gelb\nSlifer Rot\n",
          "Obelisk Blu\nRa Giallo\nSlifer Rosso\n", "Obelisco Azul\nRa Amarillo\nSlifer Rojo\n"),
    dois=("Ra Yellow\nSlifer Red\n", "Ra Jaune\nSlifer Rouge\n", "Ra Gelb\nSlifer Rot\n", "Ra Giallo\nSlifer Rosso\n", "Ra Amarillo\nSlifer Rojo\n"),
    suado=("You won, but it was\na very close call.", "Tu as gagné, mais\nc'était de justesse.", "Du hast gewonnen, aber\nes war sehr knapp.",
           "Hai vinto, ma per\nun soffio.", "Has ganado, pero\npor muy poco."),
    perdeu=("You lost, but every duelist\nstarts somewhere.", "Tu as perdu, mais il faut bien\ncommencer quelque part.",
            "Du hast verloren, aber jeder\nfängt einmal klein an.", "Hai perso, ma tutti devono\ncominciare da qualche parte.",
            "Has perdido, pero todos\nempiezan por algún sitio."),
    empate=("A draw! That is not\nenough for a higher dorm.", "Égalité ! Ce n'est pas assez\npour un meilleur dortoir.",
            "Unentschieden! Das reicht nicht\nfür einen höheren Schlafsaal.", "Pareggio! Non basta per\nun dormitorio migliore.",
            "¡Empate! No basta para\nuna residencia mejor."),
    vai_o=("Welcome to Obelisk Blue!\nHere is your blue uniform.", "Bienvenue à Obelisk Bleu !\nVoici ton uniforme bleu.",
           "Willkommen in Obelisk Blau!\nHier ist deine blaue Uniform.", "Ti do il benvenuto nell'Obelisk Blu!\nEcco la tua uniforme blu.",
           "¡Bienvenido a Obelisco Azul!\nAquí tienes tu uniforme azul."),
    vai_r=("Welcome to Ra Yellow!\nHere is your yellow uniform.", "Bienvenue à Ra Jaune !\nVoici ton uniforme jaune.",
           "Willkommen in Ra Gelb!\nHier ist deine gelbe Uniform.", "Ti do il benvenuto nel Ra Giallo!\nEcco la tua uniforme gialla.",
           "¡Bienvenido a Ra Amarillo!\nAquí tienes tu uniforme amarillo."),
    vai_s=("Your dorm is Slifer Red.\nThe red uniform suits you!", "Ton dortoir est Slifer Rouge.\nL'uniforme rouge te va bien !",
           "Dein Schlafsaal ist Slifer Rot.\nDie rote Uniform steht dir!", "Il tuo dormitorio è lo Slifer Rosso.\nL'uniforme rossa ti sta bene!",
           "Tu residencia es Slifer Rojo.\n¡El uniforme rojo te sienta bien!"),
    # fim da primeira aula
    alquimia=("I teach alchemy here\nat the Academy.", "J'enseigne l'alchimie\nà l'Académie.", "Ich unterrichte Alchemie\nan der Akademie.",
              "Insegno alchimia\nall'Accademia.", "Enseño alquimia\nen la Academia."),
    guia_r=("I'm in Ra Yellow too.\nI'll show you the way.", "Je suis aussi à Ra Jaune.\nJe vais te montrer le chemin.",
            "Ich bin auch in Ra Gelb.\nIch zeige dir den Weg.", "Anch'io sono nel Ra Giallo.\nTi mostro la strada.",
            "Yo también estoy en Ra Amarillo.\nTe enseñaré el camino."),
    guia_o=("The Obelisk dorm is mine!\nFollow me, 《PLAYER》.", "Le dortoir Obelisk est le mien !\nSuis-moi, 《PLAYER》.",
            "Der Obelisk-Schlafsaal gehört mir!\nFolge mir, 《PLAYER》.", "Il dormitorio Obelisk è il mio!\nSeguimi, 《PLAYER》.",
            "¡La residencia Obelisco es mía!\nSígueme, 《PLAYER》."),
    # chegada no Ra
    ra1=("This is your new home.\nThe Ra Yellow dorm.", "Voici ta nouvelle maison :\nle dortoir Ra Jaune.", "Das ist dein neues Zuhause.\nDer Ra Gelb-Schlafsaal.",
         "Questa è la tua nuova casa.\nIl dormitorio Ra Giallo.", "Éste es tu nuevo hogar.\nResidencia Ra Amarillo."),
    ra2=("Your room is just past\nthat door.", "Ta chambre est juste\nderrière cette porte.", "Dein Zimmer ist gleich\nhinter dieser Tür.",
         "La tua stanza è subito\ndopo quella porta.", "Tu habitación está justo\ntras esa puerta."),
    ra3=("Here everyone studies hard\nto reach the top.", "Ici, tout le monde étudie dur\npour atteindre le sommet.", "Hier lernen alle fleißig,\num ganz nach oben zu kommen.",
         "Qui studiano tutti sodo\nper arrivare in cima.", "Aquí todos estudian mucho\npara llegar a lo más alto."),
    novato=("Hey, a new face!\nWelcome to Ra!", "Tiens, une nouvelle tête !\nBienvenue à Ra !", "Hey, ein neues Gesicht!\nWillkommen bei Ra!",
            "Ehi, una faccia nuova!\nTi diamo il benvenuto nel Ra!", "¡Anda, una cara nueva!\n¡Bienvenido a Ra!"),
    jantar=("Dinner's ready. Let's eat,\nthen I'll show you your room.", "Le dîner est prêt. Mangeons,\npuis je te montrerai ta chambre.",
            "Das Essen ist fertig. Danach\nzeige ich dir dein Zimmer.", "La cena è pronta. Mangiamo,\npoi ti mostro la tua stanza.",
            "La cena está lista. Comamos\ny luego te enseño tu habitación."),
    # quarto do Ra
    q_r1=("This is your room,\n《PLAYER》.", "Voici ta chambre,\n《PLAYER》.", "Das ist dein Zimmer,\n《PLAYER》.", "Questa è la tua stanza,\n《PLAYER》.", "Esta es tu habitación,\n《PLAYER》."),
    q_r2=("A desk, a computer and\nquiet nights to study.", "Un bureau, un ordinateur et\ndes nuits calmes pour étudier.", "Ein Schreibtisch, ein Computer\nund ruhige Nächte zum Lernen.",
          "Una scrivania, un computer e\nnotti tranquille per studiare.", "Un escritorio, un ordenador y\nnoches tranquilas para estudiar."),
    q_j1=("Whoa! This is way nicer\nthan our room!", "Ouah ! C'est bien mieux\nque notre chambre !", "Wow! Das ist viel schöner\nals unser Zimmer!",
          "Wow! È molto più bella\ndella nostra stanza!", "¡Vaya! ¡Es mucho mejor\nque nuestra habitación!"),
    q_s1=("《C001_4》, we can't just\nbarge in like this!", "《C001_4》, on ne peut pas\nentrer comme ça !", "《C001_4》, wir können doch\nnicht einfach reinplatzen!",
          "《C001_4》, non possiamo\nentrare così!", "¡《C001_4》, no podemos\nentrar así sin más!"),
    q_j2=("We came to say hi!\nLet's duel sometime!", "On est venus dire bonjour !\nIl faudra qu'on duelle !", "Wir wollten Hallo sagen!\nLass uns mal duellieren!",
          "Siamo venuti a salutarti!\nFacciamo un duello, prima o poi!", "¡Hemos venido a saludarte!\n¡A ver si tenemos un duelo!"),
    # chegada no Obelisco
    ob1=("Behold! The Obelisk Blue dorm,\nthe finest on the island.", "Admire ! Le dortoir Obelisk Bleu,\nle plus beau de l'île.", "Sieh nur! Obelisk Blau, der\nschönste Schlafsaal der Insel.",
         "Ammira! Il dormitorio Obelisk Blu,\nil più bello dell'isola.", "¡Admira! La residencia Obelisco\nAzul, la mejor de la isla."),
    ob2=("Only the elite may live here.\nDon't disgrace us!", "Seule l'élite vit ici.\nNe nous fais pas honte !", "Hier wohnt nur die Elite.\nMach uns keine Schande!",
         "Qui vive solo l'élite.\nNon farci fare brutta figura!", "Aquí sólo vive la élite.\n¡No nos avergüences!"),
    ob3=("Your room is behind\nthe orange door.", "Ta chambre est derrière\nla porte orange.", "Dein Zimmer ist hinter\nder orangefarbenen Tür.",
         "La tua stanza è dietro\nla porta arancione.", "Tu habitación está detrás\nde la puerta naranja."),
    ob4=("Now, dinner is served.\nMind your manners!", "Maintenant, le dîner est servi.\nTiens-toi bien !", "Das Abendessen ist serviert.\nBenimm dich!",
         "Ora la cena è servita.\nComportati bene!", "La cena está servida.\n¡Cuida tus modales!"),
    q_o1=("...So this is your room.", "...Voici donc ta chambre.", "... Das ist also dein Zimmer.", "...Quindi questa è la tua stanza.", "...Así que ésta es tu habitación."),
    q_o2=("You earned it in a duel.\nNow live up to it.", "Tu l'as gagnée en duel.\nMontre-t'en digne.", "Du hast es dir im Duell verdient.\nZeig, dass du es wert bist.",
          "L'hai ottenuta in duello.\nOra dimostra di meritarla.", "Te la has ganado en un duelo.\nDemuestra que la mereces."),
    q_oj=("Whoa! It's like a palace!\nLook at that bed!", "Ouah ! On dirait un palais !\nRegarde ce lit !", "Wow! Wie in einem Palast!\nSieh dir das Bett an!",
          "Wow! Sembra un palazzo!\nGuarda che letto!", "¡Vaya! ¡Parece un palacio!\n¡Mira esa cama!"),
    q_os=("H-hi, 《C007_3》... We only\ncame to say hello.", "S-salut, 《C007_3》... On est juste\nvenus dire bonjour.", "H-hallo, 《C007_3》 ... Wir wollten\nnur Hallo sagen.",
          "C-ciao, 《C007_3》... Siamo venuti\nsolo per salutare.", "H-hola, 《C007_3》... Sólo hemos\nvenido a saludar."),
    q_o3=("It's late. Go back to\nyour dorm.", "Il est tard. Retournez\nà votre dortoir.", "Es ist spät. Geht zurück\nin euren Schlafsaal.",
          "È tardi. Tornate\nal vostro dormitorio.", "Es tarde. Volved\na vuestra residencia."),
    tchau=("See ya tomorrow!", "À demain !", "Bis morgen!", "Ci vediamo domani!", "¡Hasta mañana!"),
    # Chazz no primeiro dia
    chazz_r=("A Ra talks to\nthe 《C005_1》? What nerve!", "Un Ra qui parle au\n《C005_1》 ? Quel culot !", "Ein Ra spricht mit dem\n《C005_1》? Was für eine Frechheit!",
             "Uno del Ra che parla col\n《C005_1》? Che faccia tosta!", "¿Uno de Ra habla con\nel 《C005_1》? ¡Qué cara!"),
    chazz_o=("So you're the new Obelisk.\nDon't get cocky around me!", "C'est toi, le nouvel Obelisk.\nNe fais pas le malin avec moi !", "Du bist also neu in Obelisk.\nBilde dir bloß nichts ein!",
             "E così sei dell'Obelisk.\nNon darti delle arie con me!", "Así que eres de Obelisco.\n¡No te creas gran cosa!"),
)


# ---------------------------------------------------------------- arquivos
class Textos:
    """as falas de um roteiro num idioma"""

    def __init__(s, idx, txt):
        s.pos = list(struct.unpack('<%dI' % (len(idx) // 4), idx[:len(idx) // 4 * 4]))
        s.u = txt[:len(txt) // 2 * 2].decode('utf-16-le')
        if s.pos and s.pos[-1] == len(s.u) or s.u and s.u[-1] != '\0':
            s.u += '\0'

    def ler(s, i):
        return s.u[s.pos[i]:s.u.index('\0', s.pos[i])]

    def novo(s, t):
        s.pos.append(len(s.u))
        s.u += t + '\0'
        return len(s.pos) - 1

    def gravar(s):
        return struct.pack('<%dI' % len(s.pos), *s.pos), s.u.encode('utf-16-le')


def abre_gz(v):
    p = v.index(b'\0', 10) + 1
    return v[:p], zlib.decompress(v[p:], -15)


def fecha_gz(cab, d):
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return cab + c.compress(d) + c.flush() + struct.pack('<2I', zlib.crc32(d), len(d))


def linhas(d):
    assert len(d) % 10 == 0
    return [tuple(struct.unpack_from('<5H', d, i)) for i in range(0, len(d), 10)]


def bytes_de(L):
    return b''.join(struct.pack('<5H', *(tuple(x) + (0,) * (5 - len(x)))) for x in L)


class Pacote:
    """um roteiro (linhas) com as falas nos cinco idiomas"""

    def __init__(s, base, idiomas, nome):
        s.base, s.idiomas, s.nome = base, idiomas, nome
        s.z = nome + 'ESM.bin.gz' in base
        s.fe = '.gz' if s.z else ''
        s.cab = {}
        s.L = linhas(s._abre(base, nome + 'ESM.bin'))
        s.t = [Textos(s._abre(p, f'{nome}EI{l}.bin'), s._abre(p, f'{nome}EL{l}.bin')) for l, p in zip('efgis', idiomas)]
        s.usados = {}

    def _abre(s, p, n):
        v = p[n + s.fe]
        if not s.z:
            return v
        s.cab[n], d = abre_gz(v)
        return d

    def zera(s):
        """joga fora o conteudo (os capitulos vazios do jogo)"""
        s.L = []
        for t in s.t:
            t.pos, t.u = [], ''

    def fala(s, k, *v):
        """numero da fala nova `k`"""
        if (k, v) not in s.usados:
            n = {t.novo(F[k][i] % v if v else F[k][i]) for i, t in enumerate(s.t)}
            assert len(n) == 1, (s.nome, k, n)
            s.usados[k, v] = n.pop()
        return s.usados[k, v]

    def copia(s, outro, i):
        """traz a fala i de outro roteiro"""
        k = (outro.nome, i)
        if k not in s.usados:
            n = {t.novo(o.ler(i)) for t, o in zip(s.t, outro.t)}
            assert len(n) == 1
            s.usados[k] = n.pop()
        return s.usados[k]

    def diz(s, quem, rosto, k, *v, op=DIZ):
        return (op, quem, rosto, 0, s.fala(k, *v))

    def grava(s):
        def g(p, n, d):
            p[n + s.fe] = fecha_gz(s.cab[n], d) if s.z else d
        g(s.base, s.nome + 'ESM.bin', bytes_de(s.L))
        for l, p, t in zip('efgis', s.idiomas, s.t):
            a, b = t.gravar()
            g(p, f'{s.nome}EI{l}.bin', a)
            g(p, f'{s.nome}EL{l}.bin', b)


# ---------------------------------------------------------------- trechos
def conhece(c, nome=True):
    return ([(NOME, c)] if nome else []) + [(CONHECE, c)]


def se(marca, corpo, ligada=1):
    return [(SE, marca, ligada)] + corpo + [(FIM_SE,)]


def escolha(p, k, *casos):
    r = [(ESCOLHA, 0, 0, 0, p.fala(k))]
    for i, c in enumerate(casos):
        r += [(CASO, i + 1)] + c
    return r + [(CASO, 11)]


def lp(v, modo, corpo):
    """modo 3: pelo menos v; 4: menos de v"""
    return [(SE_LP, v, modo)] + corpo + [(FIM_LP,)]


def manha(p):
    """primeira manha: as regras do exame e a hora de arrumar o deck. Devolve as falas originais que vao depois"""
    a = p.L.index((3, 0, 0, 0, 0))
    i = next(k for k in range(len(p.L) - 1) if k > a and p.L[k][:3] == (SE, 170, 1) and p.L[k + 1][0] == 50138)
    j = next(k for k in range(i, len(p.L)) if p.L[k][0] == 50134)
    m = next(k for k in range(i, j) if p.L[k][:3] == (SE, 170, 2))
    velho, normal = p.L[i:m], p.L[m:j]
    d = lambda k: p.diz(DIRETOR, 1, k)
    n = normal[1:5]                            # as boas-vindas e o nome do diretor
    assert [x[0] for x in n] == [DIZ, DIZ, NOME, CONHECE]
    n += [d('todas'), (SIST, 0, 0, 0, p.fala('todas2'))]
    n += escolha(p, 'nao_sim', [(MARCA, TUDO, 2)], [(MARCA, TUDO, 1)]) + [(MARCA, ESCOLHEU, 1)]
    n += [d(k) for k in ('exame', 'aluno', 'regra_o', 'regra_o2', 'regra_r', 'regra_s', 'deck', 'deck2')]
    n += [(FECHA,), (ESPERA,), (MARCA, DECK, 1)]
    p.L[i:j] = n
    return velho, normal[5:-1]


def exame(p, man, velho, normal):
    """os trechos do diretor depois que o deck esta pronto"""
    d = lambda k, r=1: p.diz(DIRETOR, r, k)
    # a pergunta de quem ja jogou e as instrucoes sao as do jogo
    def traz(L):
        return [x[:4] + (p.copia(man, x[4]),) if x[0] in (DIZ, SIST, ESCOLHA) else x for x in L]
    meio = next(i for i, x in enumerate(velho) if x[:2] == (CASO, 2))
    fim = [(MARCA, VESTE, 1)]
    normal = traz(normal)
    rabo = se(OBELISCO, [d('vai_o', 2)]) + se(RA, [d('vai_r', 2)]) + se(OBELISCO, se(RA, [d('vai_s', 2)], 2), 2)
    rabo += traz(velho[:meio + 1]) + normal + fim + [(CASO, 11), (FIM_SE,)]
    rabo += se(170, normal + fim, 2)
    def fica(m):
        return [(MARCA, RA, 1 if m == RA else 2), (MARCA, OBELISCO, 1 if m == OBELISCO else 2)]
    k = [(CHAVE,), (MARCA, DECK, 2), d('pronto')]
    sorteio = []
    m = len(OPONENTES) // 2
    for b in range(2):
        sorteio += [(SORTE, 1, 2) if not b else (SORTE, 2)]
        for i, c in enumerate(OPONENTES[b * m:(b + 1) * m]):
            sorteio += [(SORTE, 1, m) if not i else (SORTE, i + 1), p.diz(DIRETOR, 1, 'contra', c), d('comeca', 2), (50117, c)]
        sorteio += [(SORTE, 11)]
    sorteio += [(SORTE, 11), (50124, 2, 1, 1), (50126, CHAVE + 1, CHAVE + 2, CHAVE + 3)]
    k += escolha(p, 'sim_ainda', sorteio, [d('calma'), (FECHA,), (ESPERA,), (MARCA, DECK, 1)]) + [(0,)]
    a, b = VIDA * 3 // 4, VIDA // 2
    k += [(CHAVE + 1,)]
    k += lp(a, 3, [d('otimo', 2), d('qual_o')] + escolha(p, 'tres', fica(OBELISCO), fica(RA), fica(0)))
    k += lp(a, 4, lp(b, 3, [d('bom', 2), d('qual_r')] + escolha(p, 'dois', fica(RA), fica(0))))
    k += lp(b, 4, [d('suado')] + fica(0))
    k += rabo + [(0,)]
    for q, t in ((2, 'perdeu'), (3, 'empate')):
        k += [(CHAVE + q,), d(t)] + fica(0) + rabo + [(0,)]
    assert all(x[0] < CHAVE or x[0] > CHAVE + 3 for x in p.L)
    p.L += [tuple(x) + (0,) * (5 - len(x)) for x in k]


def aula(p):
    """fim da primeira aula: quem leva o jogador para o dormitorio"""
    n, i = 0, 0
    while i < len(p.L):
        if p.L[i][:2] == (50131, 151):
            a = next(k for k in range(i, 0, -1) if p.L[k][:3] == (DIZ, 9, 1) and p.L[k + 1][0] == DIZ and p.L[k + 2][:2] == (NOME, 9))
            b = next(k for k in range(a, i) if p.L[k][0] == 50111)
            prof = [p.L[a + 1]] + conhece(9) + [p.diz(9, 1, 'alquimia')]
            com = p.L[b:i]
            r = se(RA, prof + [p.diz(6, 1, 'guia_r')] + com + [(50131, 154)])
            o = se(OBELISCO, prof + [p.diz(8, 5, 'guia_o')] + com + [(50131, 157)])
            s = se(RA, se(OBELISCO, p.L[a:i + 1], 2), 2)
            p.L[a:i + 1] = novo = r + o + s
            i = a + len(novo)
            n += 1
        else:
            i += 1
    assert n == 2, n
    # as cartas que o professor da em cada dia, copiadas da propria aula. O codigo do mod as entrega a quem falta
    dia, cartas = 0, {}
    for x in p.L[:next(k for k, x in enumerate(p.L) if x[0] == 0)]:
        if x[0] == 50034:
            dia = x[1]
        elif x[0] == 50067:
            dia = 0
        elif x[0] == CARTA:
            cartas.setdefault(dia, []).append(x)
    assert sorted(cartas) == [2, 3, 4, 5, 6, 7], cartas
    for k, v in cartas.items():
        p.L += [(PRESENTES + k,)] + v + [(0,)]


def ator(c, x, z, d):
    return [(50158, c, x, z), (50159, c, d), (50160, c, 0), (50161, c, 2, 2), (50162, c, 2, 2), (50156, c, 2), (50153, c, 2)]


LESTE, OESTE, NORTE, SUL = 8, 9, 10, 11
LIMPA = [(MARCA, k, 2) for k in range(1, 9)]


def chegada(P):
    """as cenas do primeiro dia no Ra (154, 155) e no Obelisco (157, 158), em capitulos vazios do jogo"""
    def monta(n, sala, jogador, atores, falas, fim):
        p = P(n)
        p.zera()
        k = [(1,), (50148, sala), (50149,) + jogador]
        for a in atores:
            k += ator(*a)
        k += [(0,), (2,)] + LIMPA
        for f in falas:
            k += [p.diz(*f, op=50002)] if isinstance(f, tuple) else f
        p.L = k + fim + [(0,)]
        p.grava()
    monta('Iso154', 16, (OESTE, 17, 16), ((6, 15, 16, LESTE), (72, 15, 19, NORTE), (77, 17, 19, OESTE)),
          [(6, 2, 'ra1'), (72, 2, 'novato'), (6, 1, 'ra3'), (6, 1, 'ra2'), (6, 1, 'jantar')] + [conhece(145)],
          [(50111, 30), (50103, 62), (FECHA,), (ESPERA,), (50131, 155)])
    monta('Iso155', 14, (OESTE, 7, 5), ((6, 5, 5, LESTE), (1, 7, 3, SUL), (2, 8, 7, NORTE)),
          [(6, 2, 'q_r1'), (6, 1, 'q_r2'), (1, 2, 'q_j1'), (2, 4, 'q_s1'), (1, 1, 'q_j2'), (1, 2, 'tchau')], [(50106,)])
    monta('Iso157', 17, (OESTE, 21, 27), ((8, 19, 27, LESTE),),
          [(8, 2, 'ob1'), (8, 5, 'ob2'), (8, 1, 'ob3'), (8, 5, 'ob4')] + [conhece(145)],
          [(50111, 30), (50103, 62), (FECHA,), (ESPERA,), (50131, 158)])
    monta('Iso158', 14, (OESTE, 7, 5), ((7, 5, 5, LESTE), (1, 7, 3, SUL), (2, 8, 7, NORTE)),
          [(7, 1, 'q_o1'), (7, 1, 'q_o2'), (1, 2, 'q_oj'), (2, 9, 'q_os'), (7, 1, 'q_o3'), (1, 2, 'tchau')], [(50106,)])


def primeiro_dia(p):
    """o Chazz chama o jogador de Slifer; aqui ele acerta o dormitorio"""
    i = next(k for k, x in enumerate(p.L) if x == (DIZ + 1, 5, 6, 0, 55))
    p.L[i:i + 1] = se(RA, [p.diz(5, 6, 'chazz_r', op=DIZ + 1)]) + se(OBELISCO, [p.diz(5, 6, 'chazz_o', op=DIZ + 1)]) + se(RA, se(OBELISCO, [p.L[i]], 2), 2)


def editar(base, idiomas):
    """base: arquivos de ST01T01B; idiomas: os de E, F, G, I, S. Altera os dois no lugar"""
    P = lambda n: Pacote(base, idiomas, n)
    man, dire, lic, dia = P('Morning'), P('Scr038'), P('Lesson'), P('Iso150')
    velho, normal = manha(man)
    exame(dire, man, velho, normal)
    aula(lic)
    primeiro_dia(dia)
    for p in (man, dire, lic, dia):
        p.L = [tuple(x) + (0,) * (5 - len(x)) for x in p.L]
        p.grava()
    chegada(P)
