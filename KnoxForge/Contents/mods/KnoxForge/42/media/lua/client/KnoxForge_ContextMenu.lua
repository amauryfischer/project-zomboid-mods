--[[
    Knox Forge - World Object Context Menu (client)
    -----------------------------------------------
    Ajoute l'entree clic-droit "Miner" pour les gisements Knox Forge.

    Detection : un objet (ou sa case) est un gisement ssi sa ModData porte
    la cle KF_DepositType.
]]

if KnoxForge == nil then KnoxForge = {} end

local C = KnoxForge.Constants

----------------------------------------------------------------------
-- Localise la ModData d'un gisement, sur l'IsoObject passe ou sur sa case
-- (repli sans sprite). Retourne modData, object, square (chacun nilable).
----------------------------------------------------------------------
local function getDepositInfo(worldobjects)
    if not worldobjects then return nil, nil, nil end
    for i = 1, #worldobjects do
        local obj = worldobjects[i]
        if obj and obj.getModData then
            local md = obj:getModData()
            if md and md[C.ModDataKey_DepositType] then
                local sq = obj.getSquare and obj:getSquare() or obj
                return md, obj, sq
            end
        end
        if obj and obj.getSquare then
            local sq = obj:getSquare()
            if sq and sq.getModData then
                local md = sq:getModData()
                if md and md[C.ModDataKey_DepositType] then
                    return md, nil, sq
                end
            end
        end
    end
    return nil, nil, nil
end

----------------------------------------------------------------------
-- Un gisement tient des dizaines de coups : sans indication d'usure le joueur
-- mine a l'aveugle, sans savoir s'il en a fait cinq ou cent quatre-vingt-dix.
----------------------------------------------------------------------
local function wearLabel(md)
    local hits = md[C.ModDataKey_DepositHits]
    local max = md[C.ModDataKey_DepositHitsMax]
    if max == nil or max <= 0 then
        local def = C.DepositById[md[C.ModDataKey_DepositType]]
        max = def and def.hits or 100
    end
    if hits == nil then hits = max end

    local ratio = hits / max
    for _, state in ipairs(C.WearStates) do
        if ratio >= state.ratio then
            return getText("IGUI_KF_Wear_" .. state.key), hits, max
        end
    end
    return getText("IGUI_KF_Wear_Spent"), hits, max
end

-- Ce que la pioche en main peut reellement faire tomber ici : le joueur doit
-- pouvoir decider d'aller chercher une meilleure pioche avant de s'installer.
local function reachableOres(tier)
    local names = {}
    for oreId, oreTier in pairs(C.OreTiers) do
        if oreTier <= tier then
            local script = getScriptManager():getItem(oreId)
            if script then names[#names + 1] = script:getDisplayName() end
        end
    end
    table.sort(names)
    return names
end

----------------------------------------------------------------------
-- Clic : equipe la pioche (best-effort) puis marche jusqu'a la case et
-- lance l'action de minage.
----------------------------------------------------------------------
local function onMineDeposit(worldobjects, player, object, square, pickaxe)
    if not player then return end
    if ISKFMineDepositAction == nil then
        print("[KnoxForge] ISKFMineDepositAction not loaded yet.")
        return
    end

    if pickaxe and player.getPrimaryHandItem and player:getPrimaryHandItem() ~= pickaxe then
        if ISInventoryPaneContextMenu and ISInventoryPaneContextMenu.equipWeapon then
            ISInventoryPaneContextMenu.equipWeapon(pickaxe, true, false, player:getPlayerNum())
        elseif player.setPrimaryHandItem then
            player:setPrimaryHandItem(pickaxe)
        end
    end

    local target = object or square
    if luautils and luautils.walkAdj and square then
        if luautils.walkAdj(player, square, false) then
            ISTimedActionQueue.add(ISKFMineDepositAction:new(player, target, pickaxe))
        end
    else
        ISTimedActionQueue.add(ISKFMineDepositAction:new(player, target, pickaxe))
    end
end

----------------------------------------------------------------------
-- Events.OnFillWorldObjectContextMenu
----------------------------------------------------------------------
local function onFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if test then return end
    if not context or not worldobjects then return end

    local player = getSpecificPlayer(playerNum)
    if not player then return end

    local md, obj, square = getDepositInfo(worldobjects)
    if not md or not square then return end

    local requiredTier = md[C.ModDataKey_RequiredTier] or 0

    -- Un gisement de palier 0 se casse a mains nues, plus lentement : c'est
    -- l'amorce du mod, exiger une pioche pour obtenir la pierre qui sert a la
    -- fabriquer bouclait la progression.
    local pickaxe = KnoxForge.Tags.findBestPickaxe(player, requiredTier)
    if not pickaxe and requiredTier > 0 then
        if not KnoxForge.Tags.findBestPickaxe(player, 0) then return end
    end

    -- Nom du gisement pose par KnoxForge_DepositSpawner via IsoObject:setName ;
    -- repli sur la cle de traduction pour le cas sans sprite (ModData sur la case).
    local depositId = md[C.ModDataKey_DepositType]
    local depositName = obj and obj.getName and obj:getName()
    if depositName == nil or depositName == "" then
        depositName = getText("IGUI_KF_Deposit_" .. tostring(depositId))
    end

    local wear, hits, maxHits = wearLabel(md)
    local label = getText("ContextMenu_KF_Mine_Wear", depositName, wear)
    local option = context:addOption(label, worldobjects, onMineDeposit,
                                     player, obj, square, pickaxe)

    option.toolTip = ISWorldObjectContextMenu.addToolTip()
    option.toolTip:setVisible(false)
    option.toolTip:setName(depositName)

    local tier = pickaxe and (KnoxForge.Tags.pickaxeTier(pickaxe) or 0) or 0
    local ores = reachableOres(tier)
    local lines = { getText("IGUI_KF_Wear_Remaining", hits, maxHits) }
    if #ores > 0 then
        lines[#lines + 1] = getText("IGUI_KF_Reachable", table.concat(ores, ", "))
    end

    if not pickaxe then
        if requiredTier > 0 then
            option.notAvailable = true
            table.insert(lines, 1, getText("IGUI_KF_TooHard"))
        else
            table.insert(lines, 1, getText("IGUI_KF_BareHands"))
        end
    end
    if hits <= 0 then
        option.notAvailable = true
        table.insert(lines, 1, getText("IGUI_KF_Wear_Spent"))
    end

    option.toolTip.description = table.concat(lines, " <LINE> ")
end

Events.OnFillWorldObjectContextMenu.Add(onFillWorldObjectContextMenu)
