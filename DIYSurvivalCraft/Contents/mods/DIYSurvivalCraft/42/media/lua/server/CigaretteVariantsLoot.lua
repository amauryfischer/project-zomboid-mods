local ENABLE_ZOMBIE_LOOT = true
local hasInjected = false

local PACK_VARIANTS = {
    { name = "Base.CigaretteLightPack",        weight = 4.8 },
    { name = "Base.CigaretteMentholPack",      weight = 3 },
    { name = "Base.CigaretteGoldPack",         weight = 0.6 },
    { name = "Base.CigaretteBlackPack",        weight = 0.18 },
    { name = "Base.CigaretteHavanaPack",       weight = 0.06 },
    { name = "Base.CigarettePresidentialPack", weight = 0.018 },
    { name = "Base.CigaretteLastPack",         weight = 0.0012 },
}

local SINGLE_VARIANTS = {
    { name = "Base.CigaretteLight",        weight = 4.8 },
    { name = "Base.CigaretteMenthol",      weight = 3 },
    { name = "Base.CigaretteGold",         weight = 0.6 },
    { name = "Base.CigaretteBlack",        weight = 0.18 },
    { name = "Base.CigaretteHavana",       weight = 0.06 },
    { name = "Base.CigarettePresidential", weight = 0.018 },
    { name = "Base.CigaretteLast",         weight = 0.006 },
}

-- ⚠️ ProceduralDistributions ecrit ses items sans prefixe (« CigarettePack »),
-- la table des variantes avec (« Base.CigarettePack ») : comparer les deux
-- formes, sinon aucune liste ne matche et les variantes ne spawnent jamais.
local function bareName(name)
    return (tostring(name):gsub("^Base%.", ""))
end

local function injectVariantInList(itemList, vanillaItem, variantsTable)
    if not itemList then return false end
    local target = bareName(vanillaItem)
    local n = #itemList
    for i = 1, n do
        if type(itemList[i]) == "string" and bareName(itemList[i]) == target then
            for _, v in ipairs(variantsTable) do
                table.insert(itemList, v.name)
                table.insert(itemList, v.weight)
            end
            return true
        end
    end
    return false
end

local function injectIntoProceduralDistributions()
    if not ProceduralDistributions or not ProceduralDistributions.list then return 0 end
    local count = 0
    for _, dist in pairs(ProceduralDistributions.list) do
        if dist.items then
            local p = injectVariantInList(dist.items, "Base.CigarettePack",   PACK_VARIANTS)
            local s = injectVariantInList(dist.items, "Base.CigaretteSingle", SINGLE_VARIANTS)
            if p or s then count = count + 1 end
        end
    end
    return count
end

local function injectIntoZombieDistributions()
    if not SuburbsDistributions then return 0 end
    local count = 0
    for outfitName, outfitTable in pairs(SuburbsDistributions) do
        if type(outfitTable) == "table" then
            for slotName, slotTable in pairs(outfitTable) do
                if type(slotTable) == "table" and slotTable.items then
                    local p = injectVariantInList(slotTable.items, "Base.CigarettePack",   PACK_VARIANTS)
                    local s = injectVariantInList(slotTable.items, "Base.CigaretteSingle", SINGLE_VARIANTS)
                    if p or s then count = count + 1 end
                end
            end
        end
    end
    return count
end

local function onPreDistributionMerge()
    if hasInjected then return end
    hasInjected = true
    local startTime = getTimestampMs and getTimestampMs() or 0

    local procCount = injectIntoProceduralDistributions()
    print("[DIYSurvivalCraft] Cigarettes : injected into " .. procCount .. " procedural lists")

    if ENABLE_ZOMBIE_LOOT then
        local zomCount = injectIntoZombieDistributions()
        print("[DIYSurvivalCraft] Cigarettes : injected into " .. zomCount .. " zombie outfit slots")
    end

    local elapsed = (getTimestampMs and getTimestampMs() or 0) - startTime
    if elapsed > 0 then
        print("[DIYSurvivalCraft] Cigarette injection took " .. elapsed .. " ms")
    end
end

Events.OnPreDistributionMerge.Add(onPreDistributionMerge)
