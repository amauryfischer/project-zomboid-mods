require "KnoxForge_StationUI/KFUI_Window"

if KnoxForge == nil then KnoxForge = {} end

local function stationOf(worldobjects)
    local Heat = KnoxForge.Heat
    for i = 1, #worldobjects do
        local obj = worldobjects[i]
        if obj ~= nil and obj.getMasterObject ~= nil then obj = obj:getMasterObject() or obj end
        local id = Heat.stationId(obj)
        if id ~= nil and KFUI.Stations[id] ~= nil then return obj end
    end
    return nil
end

local function onOpen(worldobjects, player, entity)
    if NIVirtualScrollView == nil then
        KnoxForge.Heat.notify(player, getText("IGUI_KF_UI_NeedNeatUI"))
        ISEntityUI.OpenWindow(player, entity)
        return
    end
    KFUI.open(player, entity)
end

local function onFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if test or context == nil or worldobjects == nil or KnoxForge.Heat == nil then return end
    local player = getSpecificPlayer(playerNum)
    local entity = stationOf(worldobjects)
    if player == nil or entity == nil then return end
    local option = context:addOptionOnTop(getText("ContextMenu_KF_OpenStation"), worldobjects,
                                          onOpen, player, entity)
    option.iconTexture = KFUI.stationIcon(entity)
end

Events.OnFillWorldObjectContextMenu.Add(onFillWorldObjectContextMenu)
