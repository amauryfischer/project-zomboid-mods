--[[
    Knox Forge - Menus de la chauffe et de la trempe (client)
    ---------------------------------------------------------
    Trois entrees :

      clic droit sur un foyer      -> alimenter en charbon, etat de la chauffe
      clic droit sur un point d'eau -> tremper les pieces encore chaudes
      clic droit sur une piece chaude (inventaire) -> tremper

    Une option indisponible reste affichee et grisee avec sa raison en
    infobulle : une entree qui disparait sans explication est ce qui perd le
    joueur.
]]

if KnoxForge == nil then KnoxForge = {} end

local FUEL_PER_CLICK = 4

----------------------------------------------------------------------
-- Outils communs
----------------------------------------------------------------------
local function heat() return KnoxForge.Heat end

-- Chaque menu a son pool d'infobulles : en piocher une dans celui du monde
-- depuis le menu de l'inventaire la laisserait retenue jusqu'au clic suivant.
local function tooltipFor(option, name, lines, inventory)
    local factory = ISWorldObjectContextMenu.addToolTip
    if inventory == true then factory = ISInventoryPaneContextMenu.addToolTip end
    option.toolTip = factory()
    option.toolTip:setVisible(false)
    option.toolTip:setName(name)
    option.toolTip.description = table.concat(lines, " <LINE> ")
    return option.toolTip
end

local function stationDisplayName(object)
    if object.getEntityDisplayName ~= nil then
        local ok, name = pcall(function() return object:getEntityDisplayName() end)
        if ok and name ~= nil and name ~= "" then return tostring(name) end
    end
    return KnoxForge.Heat.stationName(object)
end

local function heatLine(object)
    local Heat = heat()
    local left = Heat.minutesLeft(object)
    if left <= 0 then return getText("IGUI_KF_Forge_State_Cold") end
    return getText("IGUI_KF_Forge_State_Hot", Heat.formatMinutes(left))
end

----------------------------------------------------------------------
-- Alimenter le foyer
----------------------------------------------------------------------
local function onStoke(worldobjects, player, object, count)
    local Heat = heat()
    if player == nil or object == nil or Heat == nil then return end

    local units = math.min(count, Heat.roomForFuel(object))
    local fuel = Heat.findCharcoal(player, units)
    if #fuel == 0 then return end

    local square = object.getSquare and object:getSquare() or nil
    if square ~= nil and luautils ~= nil and luautils.walkAdj ~= nil then
        if not luautils.walkAdj(player, square, false) then return end
    end

    for _, item in ipairs(fuel) do
        ISInventoryPaneContextMenu.transferIfNeeded(player, item)
        ISTimedActionQueue.add(ISKFStokeForgeAction:new(player, object, item))
    end
end

local function addForgeOptions(context, worldobjects, player, object)
    local Heat = heat()
    -- Chauffe desactivee en bac a sable : plus rien n'exige de combustible,
    -- l'entree n'aurait plus de sens.
    if not Heat.required() then return end

    local name = stationDisplayName(object)
    local room = Heat.roomForFuel(object)
    local available = #Heat.findCharcoal(player, FUEL_PER_CLICK)

    local option = context:addOption(getText("ContextMenu_KF_Stoke"), worldobjects,
                                     onStoke, player, object, 1)
    local lines = { heatLine(object) }

    if available == 0 then
        option.notAvailable = true
        table.insert(lines, getText("IGUI_KF_Forge_NoFuel"))
    elseif room == 0 then
        option.notAvailable = true
        table.insert(lines, getText("IGUI_KF_Forge_Full"))
    else
        table.insert(lines, getText("IGUI_KF_Forge_FuelValue",
                                    Heat.formatMinutes(Heat.fuelMinutes(object)),
                                    Heat.formatMinutes(Heat.capMinutes(object))))
    end
    tooltipFor(option, name, lines)

    local batch = math.min(room, available, FUEL_PER_CLICK)
    if batch > 1 then
        local full = context:addOption(getText("ContextMenu_KF_StokeMany", batch), worldobjects,
                                       onStoke, player, object, batch)
        tooltipFor(full, name, { heatLine(object),
                                 getText("IGUI_KF_Forge_FuelValue",
                                         Heat.formatMinutes(Heat.fuelMinutes(object)),
                                         Heat.formatMinutes(Heat.capMinutes(object))) })
    end
end

----------------------------------------------------------------------
-- Tremper depuis un point d'eau du monde
----------------------------------------------------------------------
local function onQuenchFromObject(worldobjects, player, waterObject)
    local Heat = heat()
    if player == nil or Heat == nil then return end

    local hot = Heat.findHotItems(player)
    if #hot == 0 then return end

    local square = waterObject.getSquare and waterObject:getSquare() or nil
    if square ~= nil and luautils ~= nil and luautils.walkAdj ~= nil then
        if not luautils.walkAdj(player, square, false) then return end
    end

    for _, item in ipairs(hot) do
        ISInventoryPaneContextMenu.transferIfNeeded(player, item)
        ISTimedActionQueue.add(ISKFQuenchAction:new(player, item, waterObject))
    end
end

local function addWaterOptions(context, worldobjects, player, waterObject)
    local Heat = heat()
    local hot = Heat.findHotItems(player)
    if #hot == 0 then return end

    local option = context:addOption(getText("ContextMenu_KF_QuenchMany", #hot), worldobjects,
                                     onQuenchFromObject, player, waterObject)
    tooltipFor(option, getText("ContextMenu_KF_Quench"),
               { getText("IGUI_KF_Quench_Hint",
                         Heat.formatMinutes(Heat.hotMinutesLeft(hot[1]))) })
end

----------------------------------------------------------------------
-- Events.OnFillWorldObjectContextMenu
----------------------------------------------------------------------
local function onFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if test then return end
    if context == nil or worldobjects == nil then return end
    local Heat = heat()
    if Heat == nil then return end

    local player = getSpecificPlayer(playerNum)
    if player == nil then return end

    local station, water = nil, nil
    for i = 1, #worldobjects do
        local obj = worldobjects[i]
        local master = obj
        if obj ~= nil and obj.getMasterObject ~= nil then
            master = obj:getMasterObject() or obj
        end
        if station == nil and Heat.isHeatStation(master) then station = master end
        if water == nil and Heat.hasWater(obj) then water = obj end
    end

    if station ~= nil then addForgeOptions(context, worldobjects, player, station) end
    if water ~= nil then addWaterOptions(context, worldobjects, player, water) end
end

Events.OnFillWorldObjectContextMenu.Add(onFillWorldObjectContextMenu)

----------------------------------------------------------------------
-- Events.OnFillInventoryObjectContextMenu
----------------------------------------------------------------------
local function onQuenchFromInventory(player, item)
    local Heat = heat()
    if player == nil or Heat == nil then return end

    local owner = Heat.findWaterItem(player) or Heat.findWaterObject(player)
    if owner == nil then return end

    if instanceof(owner, "IsoObject") then
        local square = owner.getSquare and owner:getSquare() or nil
        if square ~= nil and luautils ~= nil and luautils.walkAdj ~= nil then
            if not luautils.walkAdj(player, square, false) then return end
        end
    end

    ISInventoryPaneContextMenu.transferIfNeeded(player, item)
    ISTimedActionQueue.add(ISKFQuenchAction:new(player, item, owner))
end

local function onFillInventoryContextMenu(playerNum, context, items)
    local Heat = heat()
    if Heat == nil or context == nil or items == nil then return end

    local player = getSpecificPlayer(playerNum)
    if player == nil then return end

    local hot = nil
    for _, entry in ipairs(items) do
        local item = entry
        if not instanceof(entry, "InventoryItem") then item = entry.items and entry.items[1] end
        if item ~= nil and Heat.canQuench(item) then
            hot = item
            break
        end
    end
    if hot == nil then return end

    local option = context:addOption(getText("ContextMenu_KF_Quench"), player,
                                     onQuenchFromInventory, hot)
    local lines = { getText("IGUI_KF_Quench_Hint", Heat.formatMinutes(Heat.hotMinutesLeft(hot))) }

    if Heat.findWaterItem(player) == nil and Heat.findWaterObject(player) == nil then
        option.notAvailable = true
        table.insert(lines, 1, getText("IGUI_KF_Quench_NoWater"))
    end

    tooltipFor(option, hot:getName(), lines, true)
end

Events.OnFillInventoryObjectContextMenu.Add(onFillInventoryContextMenu)

----------------------------------------------------------------------
-- Ouvrir un foyer froid previent tout de suite : la recette refusee plus tard
-- serait deja une surprise de trop.
----------------------------------------------------------------------
if ISEntityUI ~= nil and ISEntityUI.OpenWindow ~= nil then
    local openWindow = ISEntityUI.OpenWindow
    function ISEntityUI.OpenWindow(_player, _entity)
        local Heat = KnoxForge.Heat
        if Heat ~= nil and Heat.required() and Heat.isHeatStation(_entity) then
            if not Heat.isHot(_entity) then
                local target = _player
                if type(target) == "number" then target = getSpecificPlayer(target) end
                Heat.notify(target, getText("IGUI_KF_Forge_Cold"))
            end
        end
        return openWindow(_player, _entity)
    end
end
