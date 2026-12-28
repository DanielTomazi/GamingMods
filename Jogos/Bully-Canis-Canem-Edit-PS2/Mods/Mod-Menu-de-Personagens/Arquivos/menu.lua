-- Menu de Personagens para Bully: Canis Canem Edit (PS2, SLUS-21269).
-- Compilado em menu.lur com o luac 5.0.2 usando float como tipo numerico, como o jogo exige.
-- Os textos usam codigos para os acentos: \227 = a com til, \237 = i agudo, \245 = o com til,
-- \225 = a agudo, \231 = c cedilha.

-- Cada categoria: nome, depois pares de modelo do jogo e nome mostrado no menu.
local LISTA = {
  { "Principais",
    "Nemesis_Gary", "Gary",
    "Peter", "Peter",
    "DOlead_Russell", "Russell",
    "DOGirl_Zoe", "Zoe",
    "TE_Principal", "Dr. Crabblesnitch",
    "Player_Mascot", "Mascote",
    "Player_OWres", "Jimmy (luta livre)",
    "Nemesis_Ween", "Gary (Halloween)",
    "Peter_Ween", "Peter (Halloween)",
  },
  { "Halloween",
    "GN_Hboy_Ween", "Pedro (Halloween)",
    "GRH3_Lucky_Ween", "Lucky (Halloween)",
    "NDH3a_Donald_ween", "Donald (Halloween)",
    "PRH3a_Parker_Ween", "Parker (Halloween)",
    "JKH3_Casey_Ween", "Casey (Halloween)",
    "GN_AsianGirl_Ween", "Angie (Halloween)",
    "PRGirl_Pinky_Ween", "Pinky (Halloween)",
    "JKH1_Damon_ween", "Damon (Halloween)",
    "GN_WhiteBoy_Ween", "Gordon (Halloween)",
    "GN_Bully01_Ween", "Ivan (Halloween)",
    "GN_Boy02_Ween", "Trevor (Halloween)",
    "GRH1a_Vance_Ween", "Vance (Halloween)",
    "NDH2_Thad_Ween", "Thad (Halloween)",
  },
  { "Educa\231\227o f\237sica",
    "NDH1_Fatty_DM", "Fatty (mestre)",
    "DOLead_Edgar_GS", "Edgar (gin\225stica)",
    "DOH3a_Gurney_GS", "Gurney (gin\225stica)",
    "DOH2_Jerry_GS", "Jerry (gin\225stica)",
    "DOH2a_Leon_GS", "Leon (gin\225stica)",
    "GRH2a_Hal_GS", "Hal (gin\225stica)",
    "GRH2_Norton_GS", "Norton (gin\225stica)",
    "GR2nd_Peanut_GS", "Peanut (gin\225stica)",
    "GRH1a_Vance_GS", "Vance (gin\225stica)",
    "JKH3a_Bo_GS", "Bo (gin\225stica)",
    "JKH1_Damon_GS", "Damon (gin\225stica)",
    "JK2nd_Juri_GS", "Juri (gin\225stica)",
    "JKH1a_Kirby_GS", "Kirby (gin\225stica)",
    "NDH1a_Algernon_GS", "Algernon (gin\225stica)",
    "NDH3_Bucky_GS", "Bucky (gin\225stica)",
    "NDH2_Thad_GS", "Thad (gin\225stica)",
    "PRH3a_Parker_GS", "Parker (gin\225stica)",
    "PRH3_Justin_GS", "Justin (gin\225stica)",
    "PRH1a_Tad_GS", "Tad (gin\225stica)",
    "PRH1_Gord_GS", "Gord (gin\225stica)",
  },
  { "Boxe",
    "PRH2_Bryce_OBOX", "Bryce (boxe)",
    "PRH2A_Chad_OBOX", "Chad (boxe)",
    "PRH3_Justin_OBOX", "Justin (boxe)",
    "PRH3a_Parker_OBOX", "Parker (boxe)",
    "PR2nd_Bif_OBOX", "Bif (boxe)",
    "PR2nd_Bif_OBOX_D1", "Bif (boxe, machucado)",
    "PRH2_Bryce_OBOX_D1", "Bryce (boxe, machucado)",
    "PRH2_Bryce_OBOX_D2", "Bryce (boxe, muito machucado)",
    "PRH2A_Chad_OBOX_D1", "Chad (boxe, machucado)",
    "PRH2A_Chad_OBOX_D2", "Chad (boxe, muito machucado)",
    "PR2nd_Bif_OBOX_D2", "Bif (boxe, muito machucado)",
    "PRH3_Justin_OBOX_D1", "Justin (boxe, machucado)",
    "PRH3_Justin_OBOX_D2", "Justin (boxe, muito machucado)",
    "PRH3a_Prkr_OBOX_D1", "Parker (boxe, machucado)",
    "PRH3a_Prkr_OBOX_D2", "Parker (boxe, muito machucado)",
  },
  { "Circo",
    "TO_Carny02", "Freeley",
    "TO_Carny01", "Dorsey",
    "TO_CarnyMidget", "Hector",
    "TO_FMidget", "Brandy",
    "TO_Carnie_female", "Crystal",
    "FightingMidget_01", "Lightning",
    "FightingMidget_02", "Zeke",
    "TO_Skeletonman", "Alfred",
    "TO_Beardedwoman", "Paris",
    "TO_CarnieMermaid", "Courtney",
    "TO_Siamesetwin2", "Delilah",
    "TO_Paintedman", "Drew",
  },
  { "Nerds",
    "NDGirl_Beatrice", "Beatrice",
    "NDH1a_Algernon", "Algernon",
    "NDH1_Fatty", "Fatty",
    "ND2nd_Melvin", "Melvin",
    "NDH2_Thad", "Thad",
    "NDH3_Bucky", "Bucky",
    "NDH2a_Cornelius", "Cornelius",
    "NDLead_Earnest", "Earnest",
    "NDH3a_Donald", "Donald",
    "ND_FattyWrestle", "Fatty (luta livre)",
    "NDH1_FattyChocolate", "Fatty (chocolate)",
    "NDLead_Earnest_EG", "Earnest (outra roupa)",
    "NDH2_Thad_PJ", "Thad (pijama)",
  },
  { "Mauricinhos",
    "PRH1_Gord", "Gord",
    "PRH1a_Tad", "Tad",
    "PRH2a_Chad", "Chad",
    "PR2nd_Bif", "Bif",
    "PRH3_Justin", "Justin",
    "PRH2_Bryce", "Bryce",
    "PRlead_Darby", "Darby",
    "PRGirl_Pinky", "Pinky",
    "PRH3a_Parker", "Parker",
    "PRGirl_Pinky_CH", "Pinky (torcida)",
    "PRlead_Darby_EG", "Darby (outra roupa)",
  },
  { "Greasers",
    "GR2nd_Peanut", "Peanut",
    "GRH2A_Hal", "Hal",
    "GRlead_Johnny", "Johnny",
    "GRH1_Lefty", "Lefty",
    "GRGirl_Lola", "Lola",
    "GRH3_Lucky", "Lucky",
    "GRH1a_Vance", "Vance",
    "GRH3a_Ricky", "Ricky",
    "GRH2_Norton", "Norton",
    "GRlead_Johnny_EG", "Johnny (outra roupa)",
  },
  { "Atletas",
    "JKH1_Damon", "Damon",
    "JKH1a_Kirby", "Kirby",
    "JKGirl_Mandy", "Mandy",
    "JKH2_Dan", "Dan",
    "JKH2a_Luis", "Luis",
    "JKH3_Casey", "Casey",
    "JKH3a_Bo", "Bo",
    "JKlead_Ted", "Ted",
    "JK2nd_Juri", "Juri",
    "JK_LuisWrestle", "Luis (luta livre)",
    "JKKirby_FB", "Kirby (futebol)",
    "JKTed_FB", "Ted (futebol)",
    "JKDan_FB", "Dan (futebol)",
    "JKDamon_FB", "Damon (futebol)",
    "JKlead_Ted_EG", "Ted (outra roupa)",
    "JK_Bo_FB", "Bo (futebol)",
    "JK_Casey_FB", "Casey (futebol)",
  },
  { "Exclu\237dos",
    "DOH2_Jerry", "Jerry",
    "DOH1a_Otto", "Otto",
    "DOH2a_Leon", "Leon",
    "DOH1_Duncan", "Duncan",
    "DOH3_Henry", "Henry",
    "DOH3a_Gurney", "Gurney",
    "DO2nd_Omar", "Omar",
    "DOLead_Edgar", "Edgar",
    "DO_Otto_asylum", "Otto (hosp\237cio)",
    "DO_Leon_Assylum", "Leon (hosp\237cio)",
    "DO_Henry_Assylum", "Henry (hosp\237cio)",
  },
  { "Valent\245es",
    "GN_Bully03", "Trent",
    "GN_Bully02", "Davis",
    "GN_Bully01", "Troy",
    "GenericWrestler", "Bob",
    "GN_Bully04", "Ethan",
    "GN_Bully05", "Wade",
    "GN_Bully06", "Tom",
    "DOlead_Russell_BU", "Russell (valent\227o)",
  },
  { "Monitores",
    "PF2nd_Max", "Max",
    "PFH1_Seth", "Seth",
    "PFH2_Edward", "Edward",
    "PFlead_Karl", "Karl",
  },
  { "Alunos",
    "DOgirl_Zoe_EG", "Zoe (outra roupa)",
    "GN_Asiangirl", "Angie",
    "GN_Littleblkboy", "Sheldon",
    "GN_SexyGirl", "Christy",
    "GN_Littleblkgirl", "Gloria",
    "GN_Hispanicboy", "Pedro",
    "GN_Greekboy", "Constantinos",
    "GN_Fatboy", "Ray",
    "GN_Boy01", "Ivan",
    "GN_Boy02", "Trevor",
    "GN_Fatgirl", "Eunice",
    "GN_LittleGirl_2", "Melody",
    "GN_LittleGirl_3", "Karen",
    "GN_WhiteBoy", "Gordon",
    "GN_SkinnyBboy", "Lance",
    "GN_Asiangirl_CH", "Angie (torcida)",
    "GN_Sexygirl_CH", "Christy (torcida)",
    "GN_Lblkboy_PJ", "Sheldon (pijama)",
    "GN_Hboy_PJ", "Pedro (pijama)",
    "GN_Boy01_PJ", "Ivan (pijama)",
    "GN_Boy02_PJ", "Trevor (pijama)",
  },
  { "Escola",
    "TE_HallMonitor", "Miss Peabody",
    "TE_GymTeacher", "Mr. Burton",
    "TE_Janitor", "Mr. Luntz",
    "TE_English", "Mr. Galloway",
    "TE_Cafeteria", "Edna",
    "TE_Secretary", "Miss Winston",
    "TE_Nurse", "Mrs. McRae",
    "TE_MathTeacher", "Mr. Huntingdon",
    "TE_Librarian", "Mrs. Carvin",
    "TE_Art", "Ms. Phillips",
    "TE_Biology", "Mr. Slawter",
    "TE_Chemistry", "Mr. Watts",
    "TE_Autoshop", "Neil",
    "TE_Assylum", "Mr. Galloway (hosp\237cio)",
    "TE_History", "Mr. Wiggins",
    "TE_CafeMU_W", "Edna (maquiada)",
    "TE_Gym_Incog", "Mr. Burton (disfarce)",
  },
  { "Pol\237cia e hosp\237cio",
    "TO_Orderly", "Theo",
    "TO_Cop", "Officer Monson",
    "TO_Cop2", "Officer Williams",
    "TO_Asylumpatient", "Fenwick",
    "TO_Orderly2", "Gregory",
    "TO_Cop3", "Officer Monson 2",
    "TO_Cop4", "Officer Williams 2",
  },
  { "Animais",
    "Rat_Ped", "Rato",
    "Dog_Pitbull", "Pitbull",
    "Dog_Pitbull2", "Pitbull 2",
    "Dog_Pitbull3", "Pitbull 3",
  },
  { "Cidade",
    "TO_Business1", "Dr. Bambillo",
    "TO_Business2", "Mr. Sullivan",
    "TO_BusinessW1", "Ms. Kopke",
    "TO_BusinessW2", "Ms. Rushinski",
    "TO_RichW1", "Ms. Isaacs",
    "TO_RichW2", "Bethany Jones",
    "TO_Fireman", "O'Rourke",
    "TO_Comic", "Zack Owens",
    "TO_Bikeowner", "Tobias Mason",
    "TO_Hobo", "Mr. Grant",
    "TO_GroceryOwner", "Mr. Oh",
    "TO_RichM1", "Mr. Breckindale",
    "TO_RichM2", "Mr. Doolin",
    "TO_FireOwner", "Nate",
    "TO_CSOwner_2", "Mr. Carmichael",
    "TO_CSOwner_3", "Nicky Charles",
    "TO_Poorwoman", "Miss Abby",
    "TO_MotelOwner", "Mihailovich",
    "TO_Poorman2", "Osbourne",
    "TO_BarberRich", "Maria Theresa",
    "TO_Industrial", "Chuck",
    "TO_Associate", "Ian",
    "TO_Mailman", "Mr. Svenson",
    "TO_Tattooist", "Denny",
    "TO_Oldman2", "Krakauer",
    "TO_BarberPoor", "Mr. Moratti",
    "TO_RichM3", "Mr. Smith",
    "TO_Business3", "Mr. Martin",
    "TO_Business4", "Mr. Ramirez",
    "TO_Business5", "Mr. Huntingdon",
    "TO_Record", "Floyd",
    "TO_GroceryClerk", "Stan",
    "TO_Handy", "Handy",
    "TO_NH_Res_01", "Mr. Buba",
    "TO_NH_Res_02", "Mr. Gordon",
    "TO_NH_Res_03", "Mrs. Lisburn",
    "TO_PunkBarber", "Betty",
    "TO_GN_Workman", "Castillo",
    "TO_Millworker", "McInnis",
    "TO_Dockworker", "Johnson",
    "TO_Construct01", "McInnis 2",
    "TO_Construct02", "McInnis 3",
  },
}

-- Botoes do controle, na numeracao do jogo
local ESQUERDA, DIREITA, CIMA, BAIXO = 0, 1, 2, 3
local X, BOLA, TRIANGULO = 7, 8, 9
local L1 = 10

local cat, pos = 1, 1
local atual = "player"

-- Devolve modelo, nome e total de personagens da posicao atual do menu
local function Atual()
  local lista = LISTA[cat]
  return lista[pos * 2], lista[pos * 2 + 1], (table.getn(lista) - 1) / 2
end

local function Desenhar()
  local modelo, nome, total = Atual()
  if modelo == atual then
    nome = nome .. " (em uso)"
  end
  TextPrintString("< " .. LISTA[cat][1] .. "  " .. pos .. "/" .. total .. " >", 1, 1)
  TextPrintString(nome .. "\n~x~ Usar   ~t~ Jimmy   ~o~ Sair", 1, 2)
end

local function Trocar(modelo)
  PlayerSwapModel(modelo)
  atual = modelo
  if modelo == "player" then
    ClothingBuildPlayer()
  end
end

local function Menu()
  PlayerSetControl(0)
  Wait(0)
  while true do
    if IsButtonBeingPressed(BOLA, 0) then
      break
    elseif IsButtonBeingPressed(X, 0) then
      Trocar((Atual()))
    elseif IsButtonBeingPressed(TRIANGULO, 0) then
      Trocar("player")
    elseif IsButtonBeingPressed(DIREITA, 0) then
      cat, pos = math.mod(cat, table.getn(LISTA)) + 1, 1
    elseif IsButtonBeingPressed(ESQUERDA, 0) then
      cat, pos = math.mod(cat - 2 + table.getn(LISTA), table.getn(LISTA)) + 1, 1
    elseif IsButtonBeingPressed(BAIXO, 0) then
      local _, _, total = Atual()
      pos = math.mod(pos, total) + 1
    elseif IsButtonBeingPressed(CIMA, 0) then
      local _, _, total = Atual()
      pos = math.mod(pos - 2 + total, total) + 1
    end
    Desenhar()
    Wait(0)
  end
  TextPrintString("", 0, 1)
  TextPrintString("", 0, 2)
  PlayerSetControl(1)
end

-- As narracoes do Jimmy (missao 1_02 e trocas de capitulo) so carregam com o
-- modelo dele: com outro personagem o jogo espera a fala para sempre. Por isso o
-- mod envolve as funcoes de fala do jogo, vira o Jimmy antes de cada narracao e
-- devolve o personagem escolhido quando elas acabam.
local voltar, evento, numero
local pedido = nil

local function Instalar()
  local carregar, tocar, vestir = SoundPreloadSpeech, SoundPlayPreloadedSpeech, ClothingBuildPlayer
  _G.SoundPreloadSpeech = function(quem, ev, num, tamanho, extra)
    if quem == gPlayer then
      if atual ~= "player" then
        voltar = atual
        Trocar("player")
      end
      evento, numero, pedido = ev, num, GetTimer()
    end
    return carregar(quem, ev, num, tamanho, extra)
  end
  _G.SoundPlayPreloadedSpeech = function()
    pedido = nil
    return tocar()
  end
  -- O jogo refaz o Jimmy quando troca a roupa dele
  _G.ClothingBuildPlayer = function()
    atual = "player"
    return vestir()
  end
end

local function Narrando()
  return pedido and GetTimer() - pedido < 30000 or SoundSpeechPlaying(gPlayer, evento, numero)
    or MinigameIsShowingCompletion() or GetCutsceneRunning() ~= 0 or AreaIsLoading() or IsStreamingBusy()
end

-- Espera 2 segundos sem narracao nem carregamento e devolve o personagem
local function Voltar()
  local parado = GetTimer()
  while GetTimer() - parado < 2000 do
    Wait(0)
    if Narrando() then
      parado = GetTimer()
    end
  end
  Trocar(voltar)
  voltar = nil
end

function main()
  Instalar()
  while true do
    Wait(0)
    if voltar then
      Voltar()
    end
    if IsButtonPressed(L1, 0) and IsButtonBeingPressed(CIMA, 0) and GetCutsceneRunning() == 0
      and not MinigameIsActive() then
      Menu()
    end
  end
end
