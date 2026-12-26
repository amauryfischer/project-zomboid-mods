-- ⚠️ Ce fichier doit rester chargeable hors du jeu : aucune API de PZ au niveau global,
-- c'est ce qui permet a tools/tidy/test_rules.lua de rejouer le parc entier.

DIYTidy = DIYTidy or {}

DIYTidy.VIEWS = {
    { id = "upkeep",  sentinel = "@upkeep",  labelKey = "Maintenance" },
    { id = "salvage", sentinel = "@salvage", labelKey = "Salvage" },
}

-- Les modeurs collent leur prefixe au nom : damnCraftDismantleHood, USMILDismantleCrate.
-- Ces termes-la se cherchent donc n'importe ou dans le nom.
local SALVAGE_ANYWHERE = { "Dismantle", "Disassemble", "Salvage", "Reclaim" }
-- ⚠️ Scrap reste ancre au debut : « scrap metal » est un materiau, le chercher en
-- sous-chaine emportait MakeScrapMetalWeapon et KF_Remelt_IronScrap.
local SALVAGE_PREFIX = { "Scrap" }
local HANDLE_PREFIX = { "Open", "Pack", "Unpack", "Stack", "Unstack" }
local UPKEEP_CATEGORY = { Repair = true, Packing = true }

DIYTidy.FORCE = {
    RefillBlowTorch = "upkeep",
    RefillHurricaneLantern = "upkeep",
    InsertPropaneBottleIntoLantern = "upkeep",
    FixFishingRod = "upkeep",
    GetLongStick = "salvage",
}

-- Ces recettes SapphCooking ont un bloc outputs vide : leur sortie reelle est un
-- fluide declare en entree (+fluid), que outputCount ne compte pas.
DIYTidy.EXCLUDE = {
    ["SapphCooking Brew Coffee on French Press"] = true,
    ["SapphCooking Brew Coffee2"] = true,
    ["SapphCooking Churn Wine"] = true,
    ["SapphCooking Make Cotton Candy"] = true,
    ["SapphCooking Make Protein Shake"] = true,
    ["SapphCooking MakeAmericanoMugSapph"] = true,
    ["SapphCooking MakeCappuccinoMugSapph"] = true,
    ["SapphCooking MakeCoffeeMugSapph"] = true,
    ["SapphCooking MakeFrappeMugSapph"] = true,
    ["SapphCooking MakeIrishCoffeeMugSapph"] = true,
    ["SapphCooking MakeLatteMugSapph"] = true,
    ["SapphCooking MakeMochaMugSapph"] = true,
}
-- Clés = l'id= du mod.info, pas le numero de dossier Workshop : c'est ce que rend
-- getModID(). Par exemple KnoxForge, DIYSurvivalCraft.
DIYTidy.EXCLUDE_MODS = {}

local function bareName(name)
    return name:match("([^.]+)$") or name
end

local function containsAny(s, list)
    for i = 1, #list do
        if s:find(list[i], 1, true) then return true end
    end
    return false
end

local function startsWithAny(s, list)
    for i = 1, #list do
        if s:sub(1, #list[i]) == list[i] then return true end
    end
    return false
end

function DIYTidy.classify(name, category, modID, outputCount)
    local bare = bareName(name)

    if DIYTidy.EXCLUDE[bare] or (modID and DIYTidy.EXCLUDE_MODS[modID]) then return nil end
    if DIYTidy.FORCE[bare] then return DIYTidy.FORCE[bare] end

    if containsAny(bare, SALVAGE_ANYWHERE) or startsWithAny(bare, SALVAGE_PREFIX) then
        return "salvage"
    end

    local produces = (outputCount or 0) > 0
    if not produces then return "upkeep" end
    if UPKEEP_CATEGORY[category] then return "upkeep" end
    if startsWithAny(bare, HANDLE_PREFIX) then return "upkeep" end
    return nil
end

local cache = {}

function DIYTidy.viewOf(recipe)
    local name = recipe:getName()
    local hit = cache[name]
    if hit == nil then
        hit = DIYTidy.classify(name, recipe:getCategory(), recipe:getModID(),
                               recipe:getOutputCount()) or false
        cache[name] = hit
    end
    return hit or nil
end
