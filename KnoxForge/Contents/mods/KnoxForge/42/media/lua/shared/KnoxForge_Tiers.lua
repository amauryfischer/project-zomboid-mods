if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Tiers = {}

local Tiers = KnoxForge.Tiers

Tiers.Order = { "stone", "copper", "bronze", "iron", "steel", "alloy", "titanium", "tungsten", "other" }

-- Motifs de tools/gen_crucible.py, lus a l'appel : l'ordre de chargement des fichiers partages n'est pas garanti.
local function patterns()
    local C = KnoxForge.Crucible
    return C ~= nil and C.TierPatterns or {}
end

function Tiers.ofName(name)
    if name == nil then return nil end
    name = tostring(name)
    for _, entry in ipairs(patterns()) do
        if name:find(entry[2]) ~= nil then return entry[1] end
    end
    if name:find("Stone") ~= nil then return "stone" end
    return nil
end

local function outputNames(craftRecipe)
    local names = {}
    pcall(function()
        local outputs = craftRecipe:getOutputs()
        for i = 0, outputs:size() - 1 do
            pcall(function()
                local items = outputs:get(i):getPossibleResultItems()
                for j = 0, items:size() - 1 do
                    names[#names + 1] = items:get(j):getFullName()
                end
            end)
        end
    end)
    return names
end

function Tiers.ofRecipe(craftRecipe)
    if craftRecipe == nil then return "other" end
    for _, name in ipairs(outputNames(craftRecipe)) do
        local tier = Tiers.ofName(name)
        if tier ~= nil then return tier end
    end
    local ok, name = pcall(function() return craftRecipe:getName() end)
    if ok then
        local tier = Tiers.ofName(name)
        if tier ~= nil then return tier end
    end
    return "other"
end

function Tiers.index(id)
    for i, tier in ipairs(Tiers.Order) do
        if tier == id then return i end
    end
    return #Tiers.Order
end

function Tiers.label(id)
    return getText("IGUI_KF_Tier_" .. tostring(id))
end

return KnoxForge.Tiers
