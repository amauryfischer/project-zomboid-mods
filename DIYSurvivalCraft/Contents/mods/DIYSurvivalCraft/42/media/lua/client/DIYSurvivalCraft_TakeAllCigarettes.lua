--[[
    DIY Survival Craft - Take All Cigarettes
    -----------------------------------------
    Right-click a cigarette pack in inventory -> "Take all cigarettes".
    Reads the pack's remaining drainable charges and gives the player
    that exact number of single cigarettes (variant-aware).

    Why context menu instead of craftRecipe ?
    The OnCreate Lua hook fires after the input is destroyed, so we
    cannot read the pack's charge count at that point. Doing it via a
    direct context-menu action lets us inspect the pack BEFORE removal
    and produce the exact number of cigarettes that were inside.
]]

-- Le single se deduit du nom du paquet (XPack -> X) : une table a tenir a jour
-- oubliait chaque nouveau palier. Seul le paquet vanilla fait exception.
local function singleForPack(fullType)
    if fullType == "Base.CigarettePack" then return "Base.CigaretteSingle" end
    local single = fullType:match("^(Base%.Cigarette%w+)Pack$")
    if single and getScriptManager():FindItem(single) then return single end
    return nil
end

local PACK_CAPACITY = 20

local function readPackCharges(pack)
    if not pack then return 0 end
    if pack.getCurrentUses then
        local n = pack:getCurrentUses()
        if n and n >= 0 then return n end
    end
    if pack.getDrainableUsesInt then
        local n = pack:getDrainableUsesInt()
        if n and n >= 0 then return n end
    end
    if pack.getUsedDelta and pack.getUseDelta then
        local used = pack:getUsedDelta()
        local step = pack:getUseDelta()
        if step and step > 0 then
            return math.floor((1.0 - used) / step + 0.001)
        end
    end
    return PACK_CAPACITY
end

local function onTakeAll(target, player, pack)
    if not player or not pack then return end
    local inv = player:getInventory()
    if not inv then return end

    local singleType = singleForPack(pack:getFullType())
    if not singleType then return end

    local cigs = readPackCharges(pack)
    if cigs < 1 then return end

    local worldItem = pack:getWorldItem()
    if worldItem then
        local square = worldItem:getSquare()
        square:transmitRemoveItemFromSquare(worldItem)
        square:removeWorldObject(worldItem)
        pack:setWorldItem(nil)
    end
    local container = pack:getContainer()
    if container then container:Remove(pack) end

    for i = 1, cigs do
        inv:AddItem(singleType)
    end

    if player.getEmitter then
        local em = player:getEmitter()
        if em then em:playSound("TakeCigarette") end
    end
end

local function checkPack(item)
    if not item or not item.getFullType then return nil end
    if not singleForPack(item:getFullType()) then return nil end
    local charges = readPackCharges(item)
    if charges and charges > 0 then return item end
    return nil
end

local function findPackInClicked(items)
    if not items then return nil end
    for i = 1, #items do
        local entry = items[i]
        if type(entry) == "table" and entry.items then
            for j = 1, #entry.items do
                local p = checkPack(entry.items[j])
                if p then return p end
            end
        else
            local p = checkPack(entry)
            if p then return p end
        end
    end
    return nil
end

local function onFillInventoryObjectContextMenu(playerNum, context, items)
    local player = getSpecificPlayer(playerNum)
    if not player then return end

    local pack = findPackInClicked(items)
    if not pack then return end

    local label = getText("IGUI_DIY_TakeAllCigarettes")

    context:addOption(label, items, onTakeAll, player, pack)
end

Events.OnFillInventoryObjectContextMenu.Add(onFillInventoryObjectContextMenu)
