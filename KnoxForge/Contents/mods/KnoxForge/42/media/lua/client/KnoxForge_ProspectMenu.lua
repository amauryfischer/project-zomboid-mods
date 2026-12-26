--[[
    Knox Forge - Prospection : entree de menu (client)

    Clic droit sur du sol nu -> « Sonder le sol ». L'entree reste visible sur
    un sol dur ou quand le souffle manque, grisee mais avec la raison ecrite
    dans l'infobulle : une option qui disparait sans rien dire, ou qui se grise
    sans expliquer, est la pire des reponses.

    Elle n'apparait pas du tout si la prospection est coupee dans le bac a
    sable : la, ce n'est plus un empechement, c'est une regle de la partie.
]]

if KnoxForge == nil then KnoxForge = {} end
if KnoxForge.ProspectMenu == nil then KnoxForge.ProspectMenu = {} end

local Menu = KnoxForge.ProspectMenu
local P = KnoxForge.ProspectConstants

local function findSquare(worldobjects)
    for i = 1, #worldobjects do
        local obj = worldobjects[i]
        if obj and obj.getSquare then
            local sq = obj:getSquare()
            if sq ~= nil then return sq end
        end
    end
    return nil
end

local function endurance(player)
    local ok, value = pcall(function()
        return player:getStats():get(CharacterStat.ENDURANCE)
    end)
    if ok and value ~= nil then return value end
    return 1.0
end

local function onProspect(worldobjects, player, square)
    if not player or not square then return end
    if ISKFProspectAction == nil then
        print("[KnoxForge] ISKFProspectAction not loaded yet.")
        return
    end
    if luautils and luautils.walkAdj then
        if not luautils.walkAdj(player, square, false) then return end
    end
    ISTimedActionQueue.add(ISKFProspectAction:new(player, square))
end

Menu.onProspect = onProspect

local function onFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if test then return end
    if not context or not worldobjects then return end
    if not KnoxForge.Prospect or not KnoxForge.Prospect.enabled() then return end

    local player = getSpecificPlayer(playerNum)
    if not player then return end

    local square = findSquare(worldobjects)
    -- Sous un toit ou en etage, le sondage n'a pas de sens : l'entree
    -- n'encombre le menu que la ou elle peut servir un jour.
    if square == nil or square:getZ() ~= 0 or square:getBuilding() ~= nil then return end

    local diggable = KnoxForge.Prospect.isDiggableGround(square)
    if not diggable and square:hasWater() then return end

    local reading = KnoxForge.Prospect.reading(player)
    -- Sur du bitume, l'entree grisee n'a de sens que pour qui prospecte deja :
    -- elle lui dit pourquoi ca ne marche pas ici. Pour les autres, ce ne serait
    -- qu'une ligne morte de plus a chaque clic droit sur une route.
    if not diggable and reading.toolTier < 0 then return end

    local option = context:addOption(getText("ContextMenu_KF_Prospect"), worldobjects,
                                     onProspect, player, square)

    option.toolTip = ISWorldObjectContextMenu.addToolTip()
    option.toolTip:setVisible(false)
    option.toolTip:setName(getText("ContextMenu_KF_Prospect"))

    local lines = {
        getText("IGUI_KF_Prospect_TT_Reading", reading.level,
                getText("IGUI_KF_Prospect_Rank_" .. reading.rankKey), reading.radius),
        getText("IGUI_KF_Prospect_TT_Cost"),
    }
    if reading.toolTier < 0 then
        lines[#lines + 1] = getText("IGUI_KF_Prospect_TT_Bare")
    end

    local sample = KnoxForge.Prospect.lastSample(player, square:getX(), square:getY())
    if sample ~= nil then
        local hours = math.floor(math.max(0, KnoxForge.Prospect.hours() - (sample.hour or 0)))
        lines[#lines + 1] = getText("IGUI_KF_Prospect_TT_Again", hours)
    end

    if not diggable then
        option.notAvailable = true
        table.insert(lines, 1, getText("IGUI_KF_Prospect_TT_Hard"))
    elseif endurance(player) < P.MinEndurance then
        option.notAvailable = true
        table.insert(lines, 1, getText("IGUI_KF_Prospect_TT_Tired"))
    end

    option.toolTip.description = table.concat(lines, " <LINE> ")
end

Events.OnFillWorldObjectContextMenu.Add(onFillWorldObjectContextMenu)

return KnoxForge.ProspectMenu
