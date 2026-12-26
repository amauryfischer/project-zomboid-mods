--[[
    Knox Forge - Prospection : reglages (shared)

    Tout ce qui se regle pour le sondage vit ici et pas dans
    KnoxForge_Constants.lua, qui appartient au minage. Les tables de gisements
    du mod y sont lues, jamais modifiees.
]]

if KnoxForge == nil then KnoxForge = {} end
-- La table est remplie sur place, jamais remplacee : le fichier peut etre
-- charge deux fois (require + chargeur du jeu) sans invalider les references
-- que les autres modules gardent dessus.
if KnoxForge.ProspectConstants == nil then KnoxForge.ProspectConstants = {} end

local P = KnoxForge.ProspectConstants

-- Ce que le personnage a appris vit sur SA ModData : deux personnages d'une
-- meme partie ne partagent pas leurs releves, et rien ne depend d'une table
-- Lua qui disparait au rechargement.
P.ModDataKey = "KF_Prospect"

-- Eloignement echantillonne par KnoxForge_DepositSpawner.lua, indexe par
-- cellule de 300 cases. Le spawner n'expose ni sa constante ni sa table : la
-- cle et la taille sont recopiees ici, en lecture seule.
P.SpawnerModDataKey = "KnoxForge_Deposits"
P.CellSize = 300

-- Granularite du carnet : un sondage occupe un carre de 30 cases, ce qui evite
-- qu'un joueur qui fait trois pas empile trois releves au meme endroit.
P.SectorSize = 30

P.DefaultRadius = 30
P.MinRadius = 10
-- Au-dela, les cases ne sont plus chargees autour du joueur : le balayage
-- lirait « rien » la ou il n'a en fait rien pu lire.
P.MaxRadius = 60

-- Palier d'outil -> ce qu'il change. -1 = mains nues : on gratte, on ne lit
-- pas. Le rang s'ajoute au niveau de Maconnerie pour donner la lecture.
P.BareHandsTier = -1
P.ToolTagPrefix = "base:kfprospectt"
P.MaxToolTier = 1
P.Tools = {
    [-1] = { rank = -3, radius = 0.5, time = 1.6 },
    [0]  = { rank = 0,  radius = 1.0, time = 1.0 },
    [1]  = { rank = 2,  radius = 1.5, time = 0.85 },
}

-- Quatre rangs de lecture, du plus vague au plus precis. Le seuil est le
-- niveau de lecture (Maconnerie + rang de l'outil).
P.Ranks = {
    { key = "Presence", min = -99 },
    { key = "Nature",   min = 3 },
    { key = "Survey",   min = 6 },
    { key = "Full",     min = 9 },
}

P.BaseTime = 320
P.CaloriesModifier = 5
P.EnduranceCost = 0.15
P.ThirstCost = 0.04
P.MinEndurance = 0.1
P.Xp = 15

-- Nombre de gisements trouves -> ce que le joueur ressent du secteur.
P.Abundance = {
    { key = "Rich",  min = 6 },
    { key = "Fair",  min = 3 },
    { key = "Trace", min = 1 },
    { key = "None",  min = 0 },
}

-- Familles annoncees au rang « Nature », avant que le detail des types ne
-- s'ouvre au rang « Releve ».
P.FamilyByDeposit = {
    KF_StoneDeposit  = "Stone",
    KF_CoalSeam      = "Fuel",
    KF_SulfurDeposit = "Fuel",
    KF_CopperVein    = "Common",
    KF_TinVein       = "Common",
    KF_IronVein      = "Common",
    KF_ZincVein      = "Common",
    KF_LeadVein      = "Common",
    KF_NickelVein    = "Common",
    KF_SilverVein    = "Precious",
    KF_GoldVein      = "Precious",
    KF_AluminumVein  = "Rare",
    KF_TitaniumVein  = "Rare",
    KF_TungstenVein  = "Rare",
    KF_GemDeposit    = "Gem",
}

-- Repli par palier de pioche pour un gisement ajoute apres coup : la
-- prospection ne devient pas muette parce qu'un type lui est inconnu.
P.FamilyByTier = { [0] = "Common", [1] = "Precious", [2] = "Rare", [3] = "Rare", [4] = "Rare" }
P.FamilyOrder = { "Gem", "Rare", "Precious", "Common", "Fuel", "Stone" }

P.FamilyColors = {
    Stone    = { 0.72, 0.72, 0.70 },
    Fuel     = { 0.45, 0.45, 0.52 },
    Common   = { 0.85, 0.55, 0.30 },
    Precious = { 0.92, 0.85, 0.45 },
    Rare     = { 0.55, 0.78, 0.95 },
    Gem      = { 0.88, 0.40, 0.68 },
}

-- Le carnet vit dans la sauvegarde du personnage : il se plafonne, sinon une
-- partie longue le fait grossir sans fin.
P.MaxSamples = 200
P.MaxSpots = 400

-- Longueur maximale d'une enumeration de noms dans le rapport : au-dela, la
-- ligne devient un mur de texte que personne ne lit.
P.MaxListed = 6

P.MapDotSize = 7
-- Distance en pixels sous laquelle deux libelles de carte se marchent dessus :
-- le second n'est alors pas ecrit.
P.MapLabelSpacing = 46

return KnoxForge.ProspectConstants
