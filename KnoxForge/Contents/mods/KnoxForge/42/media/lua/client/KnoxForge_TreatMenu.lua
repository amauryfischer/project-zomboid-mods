--[[
    Knox Forge - Menu des traitements d'armes (client)
    ---------------------------------------------------
    Clic droit sur une arme de melee dans l'inventaire :

      Appliquer un enduit        les cinq pots, grises quand on n'en a pas
      Retravailler a l'enclume   les cinq forgeages, grises avec leur raison

    Une entree indisponible reste affichee : c'est elle qui apprend au joueur
    qu'un forgeage existe, ce qu'il coute et pourquoi il ne l'a pas encore.
    La faire disparaitre reviendrait a cacher la moitie du systeme.
]]

if KnoxForge == nil then KnoxForge = {} end

local function treat() return KnoxForge.Treatments end

local function tooltipFor(option, name, lines)
    option.toolTip = ISInventoryPaneContextMenu.addToolTip()
    option.toolTip:setVisible(false)
    option.toolTip:setName(name)
    option.toolTip.description = table.concat(lines, " <LINE> ")
    return option.toolTip
end

-- L'enclume Knox Forge dans les huit cases autour du joueur.
local function findAnvil(character)
    if character == nil or character.getSquare == nil then return nil end
    local square = character:getSquare()
    local cell = getCell()
    if square == nil or cell == nil then return nil end
    local Heat = KnoxForge.Heat
    if Heat == nil then return nil end
    for dx = -1, 1 do
        for dy = -1, 1 do
            local sq = cell:getGridSquare(square:getX() + dx, square:getY() + dy, square:getZ())
            local objects = sq and sq.getObjects and sq:getObjects() or nil
            if objects ~= nil then
                for i = 0, objects:size() - 1 do
                    local obj = objects:get(i)
                    if Heat.stationId(obj) == "KF_Anvil" then return obj end
                end
            end
        end
    end
    return nil
end

local function perkLevel(character)
    if character == nil or character.getPerkLevel == nil then return 0 end
    local ok, value = pcall(function() return character:getPerkLevel(Perks.Blacksmith) end)
    if ok and type(value) == "number" then return value end
    return 0
end

----------------------------------------------------------------------
-- Enduits
----------------------------------------------------------------------
local function onCoat(character, weapon, id)
    ISInventoryPaneContextMenu.transferIfNeeded(character, weapon)
    ISTimedActionQueue.add(ISKFTreatAction:new(character, weapon, "coat", id, nil))
end

local function addCoatMenu(context, parent, character, weapon)
    local Treat = treat()
    local option = context:addOption(getText("ContextMenu_KF_Coat"), nil, nil)
    local sub = ISContextMenu:getNew(context)
    context:addSubMenu(option, sub)

    for _, def in ipairs(Treat.coats()) do
        local name = getText("IGUI_KF_Coat_" .. def.id)
        local entry = sub:addOption(name, character, onCoat, weapon, def.id)
        local lines = { getText("Tooltip_item_KF_Coat_" .. def.id) }

        local current = Treat.charges(weapon, def.id)
        if current > 0 then
            table.insert(lines, getText("IGUI_KF_Treat_Charges", name, tostring(current)))
        end

        if character:getInventory():getFirstTypeRecurse(def.item) == nil then
            entry.notAvailable = true
            table.insert(lines, 1, getText("IGUI_KF_Treat_NoCoat"))
        end
        tooltipFor(entry, name, lines)
    end
end

----------------------------------------------------------------------
-- Forgeages permanents
----------------------------------------------------------------------
local function onPerm(character, weapon, id, anvil)
    ISInventoryPaneContextMenu.transferIfNeeded(character, weapon)
    if anvil ~= nil and luautils ~= nil and luautils.walkAdj ~= nil then
        local square = anvil.getSquare and anvil:getSquare() or nil
        if square ~= nil and not luautils.walkAdj(character, square, false) then return end
    end
    ISTimedActionQueue.add(ISKFTreatAction:new(character, weapon, "perm", id, anvil))
end

local function permBlockedReason(character, weapon, def, anvil)
    local Treat = treat()
    if Treat.hasPerm(weapon, def.id) then return getText("IGUI_KF_Treat_Already") end
    if anvil == nil then return getText("IGUI_KF_Treat_NeedAnvil") end
    if perkLevel(character) < def.skill then
        return getText("IGUI_KF_Treat_Skill", tostring(def.skill))
    end
    if Treat.slotsFree(weapon) < (def.cost or 1) then return getText("IGUI_KF_Treat_NoSlot") end
    if ISKFTreatAction.missingFor(character, def) ~= nil then
        return getText("IGUI_KF_Treat_Missing")
    end
    return nil
end

local function addPermMenu(context, parent, character, weapon, defs, label)
    local Treat = treat()
    if #defs == 0 then return end
    local anvil = findAnvil(character)
    local option = context:addOption(getText(label), nil, nil)
    local sub = ISContextMenu:getNew(context)
    context:addSubMenu(option, sub)

    tooltipFor(option, weapon:getName(), {
        getText("IGUI_KF_Treat_Slots", tostring(Treat.slotsUsed(weapon)),
                tostring(Treat.slotsFor(weapon))),
    })

    for _, def in ipairs(defs) do
        local name = getText("IGUI_KF_Perm_" .. def.id)
        local entry = sub:addOption(name, character, onPerm, weapon, def.id, anvil)
        local lines = { getText("IGUI_KF_PermTip_" .. def.id) }

        local reason = permBlockedReason(character, weapon, def, anvil)
        if reason ~= nil then
            entry.notAvailable = true
            table.insert(lines, 1, reason)
        end
        tooltipFor(entry, name, lines)
    end
end

----------------------------------------------------------------------
-- Events.OnFillInventoryObjectContextMenu
----------------------------------------------------------------------
local function onFillInventoryContextMenu(playerNum, context, items)
    local Treat = treat()
    if Treat == nil or context == nil or items == nil then return end

    local character = getSpecificPlayer(playerNum)
    if character == nil then return end

    local weapon = nil
    for _, entry in ipairs(items) do
        local item = entry
        if not instanceof(entry, "InventoryItem") then item = entry.items and entry.items[1] end
        if item ~= nil and Treat.isTreatable(item) then
            weapon = item
            break
        end
    end
    if weapon == nil then return end

    addCoatMenu(context, nil, character, weapon)
    addPermMenu(context, nil, character, weapon,
                Treat.forgings(), "ContextMenu_KF_Perm")
    addPermMenu(context, nil, character, weapon,
                Treat.settings(), "ContextMenu_KF_Gem")
end

Events.OnFillInventoryObjectContextMenu.Add(onFillInventoryContextMenu)
