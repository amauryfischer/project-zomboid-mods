if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Constants = {}

local C = KnoxForge.Constants

C.ModDataKey_DepositType  = "KF_DepositType"
C.ModDataKey_DepositHits  = "KF_Hits"
C.ModDataKey_DepositHitsMax = "KF_HitsMax"
C.ModDataKey_RequiredTier = "KF_RequiredTier"
C.ModDataKey_CellSpawned  = "KF_DepositSpawned"

-- Chaleur du foyer et trempe (KnoxForge_Heat.lua). Les deux durees sont des
-- heures de jeu absolues : la chaleur retombe seule, sans rien faire tourner.
C.ModDataKey_ForgeHeat = "KF_ForgeHeatUntil"
C.ModDataKey_ItemHot   = "KF_HotUntil"
C.ModDataKey_Quenched  = "KF_Quenched"

-- Stations qui brulent du combustible. L'enclume n'en fait pas partie : elle
-- ne porte que des recettes de martelage, jamais de fusion.
C.HeatStations = { KF_Forge = true, KF_Foundry = true, KF_Smokehouse = true }

-- Ce que devient une charge de combustible selon le foyer. La fonderie tire
-- plus fort pour monter plus haut : la meme charge y tient moitie moins
-- longtemps. Une station absente de la table brule au rythme nominal.
C.HeatFuelFactor = { KF_Foundry = 0.5, KF_Smokehouse = 2.0 }

-- Ce que vaut un combustible, par tag d'item. Le coke brule deux fois plus
-- longtemps que le charbon : c'est ce qui rend la fonderie tenable, et le
-- coke se cuit a la forge. Le meilleur tag porte gagne.
C.HeatFuelBonus = { ["base:kfcoke"] = 2.0 }

-- Repli d'identification quand getEntityScript() ne repond pas : les faces
-- declarees par les scripts d'entites pour ces memes stations.
C.HeatStationSprites = {
    -- La forge occupe quatre cases : chacune porte son propre sprite, et
    -- n'importe laquelle doit suffire a reconnaitre la station.
    ["crafted_02_12"] = true, ["crafted_02_13"] = true,
    ["crafted_02_14"] = true, ["crafted_02_15"] = true,
    ["crafted_02_31"] = true, ["crafted_02_28"] = true,
    ["crafted_05_58"] = true,
}

-- Tags de recette qui font passer la piece par le feu : ce qui en sort est
-- encore chaud, donc trempable. Compares en minuscules.
C.HotWorkTags = {
    knoxforgefurnace = true, knoxforgefoundry = true, knoxforgeanvil = true,
    primitivefurnace = true, furnace = true,
    primitiveforge = true, forge = true, advancedforge = true,
}

-- Un gisement au plus par chunk de 10x10. La case tiree tombe sur du sol naturel
-- environ six fois sur dix : un tiers donne un chunk servi sur cinq, soit deux ou
-- trois gisements a l'ecran en foret.
C.ChunkDepositChance = 0.33

-- Une case ne porte un gisement que si son sol est du terrain. La liste couvre
-- l'herbe de base B42 autant que les melanges : se limiter a blends_natural_01
-- ne laissait passer presque aucune case, et plus rien ne se posait.
C.NaturalFloorPrefixes = {
    "blends_natural_01", "blends_natural_02", "blends_grassoverlays_01",
    "floors_exterior_natural_01", "e_newgrassbase", "d_generic_1",
}

-- Rochers vanilla sans CustomName : le minage vanilla B42 les ignore, seul le
-- menu Knox Forge les propose. Voir docs/research/2026-09-03-worldgen-b42.md §a :
-- toute tuile crafting_ore_*/boulders_8+ porte un CustomName qui la fait
-- reconnaitre par square:getOre() vanilla en parallele de notre propre menu.
C.SpritesCommonRock = {
    "boulders_0", "boulders_1", "boulders_2", "boulders_3",
    "boulders_4", "boulders_5", "boulders_6", "boulders_7",
}
C.SpritesRareRock = {
    "boulders_40", "boulders_41", "boulders_42", "boulders_43",
    "boulders_44", "boulders_45", "boulders_46", "boulders_47",
}

-- remoteness : 0 = partout, 1 = evite le voisinage immediat d'une ville,
-- 2 = evite les villes, prefere la foret, 3 = foret profonde uniquement.
-- Voir KnoxForge_DepositSpawner.lua (sampleCell / pickDepositDef).
C.Deposits = {
    { id = "KF_StoneDeposit",  weight = 18,  tier = 0, hits = 200, remoteness = 0, sprites = C.SpritesCommonRock, primary = "Base.Stone2" },
    { id = "KF_CoalSeam",      weight = 18,  tier = 0, hits = 150, remoteness = 0, sprites = C.SpritesCommonRock, primary = "Base.KF_Coal" },
    { id = "KF_CopperVein",    weight = 12,  tier = 0, hits = 120, remoteness = 0, sprites = C.SpritesCommonRock, primary = "Base.KF_CopperOre" },
    { id = "KF_TinVein",       weight = 8,   tier = 0, hits = 120, remoteness = 0, sprites = C.SpritesCommonRock, primary = "Base.KF_TinOre" },
    { id = "KF_IronVein",      weight = 10,  tier = 0, hits = 120, remoteness = 0, sprites = C.SpritesCommonRock, primary = "Base.KF_IronOre" },
    { id = "KF_SulfurDeposit", weight = 5,   tier = 0, hits = 100, remoteness = 0, sprites = C.SpritesCommonRock, primary = "Base.KF_SulfurChunk" },
    { id = "KF_SaltVein",      weight = 6,   tier = 0, hits = 100, remoteness = 1, sprites = C.SpritesCommonRock, primary = "Base.KF_RockSalt" },
    { id = "KF_ZincVein",      weight = 4,   tier = 1, hits = 80,  remoteness = 1, sprites = C.SpritesCommonRock, primary = "Base.KF_ZincOre" },
    { id = "KF_LeadVein",      weight = 3,   tier = 1, hits = 80,  remoteness = 1, sprites = C.SpritesCommonRock, primary = "Base.KF_LeadOre" },
    { id = "KF_NickelVein",    weight = 3,   tier = 1, hits = 80,  remoteness = 1, sprites = C.SpritesCommonRock, primary = "Base.KF_NickelOre" },
    { id = "KF_SilverVein",    weight = 2,   tier = 1, hits = 70,  remoteness = 1, sprites = C.SpritesCommonRock, primary = "Base.KF_SilverOre" },
    { id = "KF_AluminumVein",  weight = 3,   tier = 2, hits = 60,  remoteness = 2, sprites = C.SpritesRareRock,   primary = "Base.KF_AluminumOre" },
    { id = "KF_GoldVein",      weight = 1.5, tier = 2, hits = 50,  remoteness = 2, sprites = C.SpritesRareRock,   primary = "Base.KF_GoldOre" },
    { id = "KF_GemDeposit",    weight = 0.5, tier = 2, hits = 50,  remoteness = 3, sprites = C.SpritesRareRock,   primary = "Base.Stone2" },
    { id = "KF_TitaniumVein",  weight = 2,   tier = 3, hits = 25,  remoteness = 3, sprites = C.SpritesRareRock,   primary = "Base.KF_TitaniumOre" },
    { id = "KF_TungstenVein",  weight = 1,   tier = 4, hits = 20,  remoteness = 3, sprites = C.SpritesRareRock,   primary = "Base.KF_TungstenOre" },
}
C.MaxRemoteness = 3

C.DepositById = {}
for _, d in ipairs(C.Deposits) do C.DepositById[d.id] = d end

-- Rochers teintes par minerai (tools/gen_kf_tiles.py). Si la tilesheet du mod
-- n'est pas chargee, chaque gisement garde les rochers gris du jeu de base :
-- moins lisible, mais jamais invisible.
require "KnoxForge_OreSprites"
if KnoxForge.OreSprites then
    for _, d in ipairs(C.Deposits) do
        local custom = KnoxForge.OreSprites[d.id]
        if custom and #custom > 0 then d.sprites = custom end
    end
end

-- Tier de pioche minimal pour qu'un minerai puisse sortir d'un coup.
C.OreTiers = {
    ["Base.KF_Coal"] = 0, ["Base.KF_CopperOre"] = 0, ["Base.KF_TinOre"] = 0,
    ["Base.KF_IronOre"] = 0, ["Base.KF_SulfurChunk"] = 0,
    ["Base.KF_RockSalt"] = 0,
    ["Base.KF_ZincOre"] = 1, ["Base.KF_LeadOre"] = 1, ["Base.KF_NickelOre"] = 1,
    ["Base.KF_SilverOre"] = 1,
    ["Base.KF_GoldOre"] = 2, ["Base.KF_AluminumOre"] = 2, ["Base.KF_RawRuby"] = 2,
    ["Base.KF_RawSapphire"] = 2, ["Base.KF_RawEmerald"] = 2,
    ["Base.KF_TitaniumOre"] = 3, ["Base.KF_RawDiamond"] = 3,
    ["Base.KF_TungstenOre"] = 4,
}

C.BonusWeights = {
    ["Base.KF_Coal"] = 30, ["Base.KF_CopperOre"] = 20, ["Base.KF_TinOre"] = 16,
    ["Base.KF_IronOre"] = 14, ["Base.KF_SulfurChunk"] = 8,
    ["Base.KF_RockSalt"] = 10,
    ["Base.KF_ZincOre"] = 8, ["Base.KF_LeadOre"] = 7, ["Base.KF_NickelOre"] = 6,
    ["Base.KF_SilverOre"] = 4,
    ["Base.KF_GoldOre"] = 2, ["Base.KF_AluminumOre"] = 5, ["Base.KF_RawRuby"] = 1.5,
    ["Base.KF_RawSapphire"] = 1.5, ["Base.KF_RawEmerald"] = 1.5,
    ["Base.KF_TitaniumOre"] = 1.5, ["Base.KF_RawDiamond"] = 0.6,
    ["Base.KF_TungstenOre"] = 0.6,
}

C.GemDepositBonus = {
    ["Base.KF_RawRuby"] = 4, ["Base.KF_RawSapphire"] = 4,
    ["Base.KF_RawEmerald"] = 3, ["Base.KF_RawDiamond"] = 1,
}

-- Ce qu'un gisement laisse au sol autour de lui.
C.DepositScatter = {
    { item = "Base.Stone2",      min = 2, max = 4 },
    { item = "Base.TreeBranch2", min = 1, max = 2 },
    { item = "Base.Clay",        min = 1, max = 2 },
}

-- Un coup = une barre de progression = un objet. Un gisement n'est pas un
-- obstacle a casser mais une source qu'on exploite : il tient des dizaines de
-- coups, et c'est le palier de la pioche qui decide de la vitesse et du butin.
C.PrimaryChance = 0.7

-- Casser un rocher vanilla avec une pioche Knox Forge : ce n'est pas un
-- gisement, le minerai n'y tombe qu'une fois sur trois.
C.VanillaBonusChance = 0.35

-- Seuils d'usure affiches au survol, du plus entame au plus intact.
C.WearStates = {
    { ratio = 0.75, key = "Intact" },
    { ratio = 0.40, key = "Worked" },
    { ratio = 0.10, key = "Deep" },
    { ratio = 0.00, key = "Spent" },
}

-- Mains nues : seulement plus lent. Sans cela il faudrait une pioche pour
-- obtenir la pierre qui sert a la fabriquer.
C.BareHandsTimeFactor = 1.8
C.MaxTimeByToolTier = { [0] = 400, [1] = 300, [2] = 240, [3] = 200, [4] = 160 }

return KnoxForge.Constants
