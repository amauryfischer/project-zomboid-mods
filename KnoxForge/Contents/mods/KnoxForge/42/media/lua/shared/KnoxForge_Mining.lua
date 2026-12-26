if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Mining = {}

local Mining = KnoxForge.Mining
local C = KnoxForge.Constants

if C == nil then
    print("[KnoxForge] Mining: Constants absentes, chargement differe.")
    return
end

-- SandboxVars peut ne pas exister au chargement des scripts partages.
function Mining.sandbox(name, default)
    local ok, value = pcall(function() return SandboxVars.KnoxForge[name] end)
    if ok and value ~= nil then return value end
    return default
end

local function pickWeighted(weights)
    local total = 0
    for _, w in pairs(weights) do total = total + w end
    if total <= 0 then return nil end
    local roll = ZombRandFloat(0, total)
    for item, w in pairs(weights) do
        roll = roll - w
        if roll <= 0 then return item end
    end
    return nil
end

-- Un coup de pioche = un objet. Le minerai principal du gisement sort la
-- plupart du temps ; le reste va a la table de bonus, filtree par le palier de
-- la pioche : une pioche de pierre ne fera jamais tomber de titane.
function Mining.rollDrop(depositId, tier, square)
    if square == nil then return nil end
    tier = tier or 0

    local def = C.DepositById[depositId]
    local item = nil

    if def ~= nil and ZombRandFloat(0, 1) < C.PrimaryChance then
        item = def.primary
    else
        local source = C.BonusWeights
        if depositId == "KF_GemDeposit" then source = C.GemDepositBonus end
        local pool = {}
        for candidate, weight in pairs(source) do
            if (C.OreTiers[candidate] or 0) <= tier then pool[candidate] = weight end
        end
        item = pickWeighted(pool)
        -- Aucun minerai n'est atteignable a ce palier : le coup rend au moins
        -- de la pierre, jamais rien.
        if item == nil then item = def and def.primary or "Base.Stone2" end
    end

    if item ~= nil then square:AddWorldInventoryItem(item, 0.5, 0.5, 0.0) end
    return item
end

return KnoxForge.Mining
