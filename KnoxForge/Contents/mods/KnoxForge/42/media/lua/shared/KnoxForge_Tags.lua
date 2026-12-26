if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Tags = {}

local T = KnoxForge.Tags

-- InventoryItem:hasTag(String) existe en 42.20 mais le moteur normalise le path
-- des tags en minuscules sans namespace visible cote Lua : on compare donc aussi
-- la liste brute du script, avec et sans le prefixe « base: ».
function T.hasTag(item, tag)
    if item == nil or tag == nil then return false end
    if item.hasTag then
        local ok, res = pcall(function() return item:hasTag(tag) end)
        if ok and res then return true end
    end
    local short = tag:gsub("^base:", "")
    if item.hasTag then
        local ok, res = pcall(function() return item:hasTag(short) end)
        if ok and res then return true end
    end
    local script = item.getScriptItem and item:getScriptItem() or nil
    local tags = script and script.getTags and script:getTags() or nil
    if tags == nil then return false end
    for i = 0, tags:size() - 1 do
        local t = tostring(tags:get(i)):lower()
        if t == tag:lower() or t == short:lower() then return true end
    end
    return false
end

-- Les outils portent les tags de tous les tiers inferieurs : on cherche du haut
-- vers le bas pour obtenir le tier reel.
local function tierOf(item, prefix)
    if item == nil then return nil end
    for tier = 4, 0, -1 do
        if T.hasTag(item, prefix .. tier) then return tier end
    end
    return nil
end

function T.pickaxeTier(item) return tierOf(item, "base:kfpickaxet") end
function T.hammerTier(item) return tierOf(item, "base:kfhammert") end
function T.axeTier(item) return tierOf(item, "base:kfaxet") end

function T.equippedPickaxeTier(playerObj)
    if playerObj == nil then return nil end
    local best = nil
    for _, getter in ipairs({ "getPrimaryHandItem", "getSecondaryHandItem" }) do
        if playerObj[getter] then
            local tier = T.pickaxeTier(playerObj[getter](playerObj))
            if tier ~= nil and (best == nil or tier > best) then best = tier end
        end
    end
    return best
end

function T.findBestPickaxe(playerObj, requiredTier)
    if playerObj == nil then return nil, -1 end
    requiredTier = requiredTier or 0
    local inv = playerObj.getInventory and playerObj:getInventory() or nil
    if inv == nil then return nil, -1 end
    local items = inv.getItems and inv:getItems() or nil
    if items == nil then return nil, -1 end
    local bestItem, bestTier = nil, -1
    for i = 0, items:size() - 1 do
        local it = items:get(i)
        local tier = T.pickaxeTier(it)
        if tier ~= nil and tier >= requiredTier and tier > bestTier then
            bestItem, bestTier = it, tier
        end
    end
    return bestItem, bestTier
end

return KnoxForge.Tags
