--[[
    DIY Survival Craft — Lipstick Wall Marking
    --------------------------------------------------
    Adds a "Marquer au rouge à lèvres" world-object context menu entry
    when the player has a Lipstick in their inventory and right-clicks a
    paintable wall / window frame / door frame / pillar.

    Implementation: piggybacks on the vanilla painting system. We invoke
    ISPaintAction directly with the Lipstick as the "paintPot" — vanilla
    handles sprite swap (or color tint fallback) and depletes the lipstick
    via UseAndSync(). No paintbrush required because we bypass the cursor.

    Requires: Lipstick override in items_diy_survival_craft.txt (gives it
    base:write tag for paper notes — this Lua adds the wall mechanic).
]]

require "BuildingObjects/TimedActions/ISPaintAction"
require "BuildingObjects/ISPaintMenu"

local LIPSTICK_PAINT = "PaintRed"

local function findLipstick(player)
    return player:getInventory():getFirstTypeRecurse("Base.Lipstick")
end

local function getPaintableWall(obj)
    if not obj or not obj:getSprite() then return nil end

    if instanceof(obj, "IsoThumpable") and obj:isPaintable() then
        local wallType = ISPaintMenu.getWallType(obj)
        if wallType and Painting and Painting[wallType] then
            return obj
        end
    end

    local props = obj:getProperties()
    if props and props:has("IsPaintable") then
        local pt = props:get("PaintingType")
        if pt and ((Painting and Painting[pt]) or (OtherPainting and OtherPainting[pt])) then
            return obj
        end
    end

    return nil
end

local function onMarkWithLipstick(worldobjects, player, wallObj, lipstick)
    if not lipstick or not wallObj or not wallObj:getSquare() then return end
    ISWorldObjectContextMenu.transferIfNeeded(player, lipstick)
    if luautils.walkAdj(player, wallObj:getSquare()) then
        ISTimedActionQueue.add(ISPaintAction:new(player, wallObj, lipstick, LIPSTICK_PAINT, 100))
    end
end

local function onFillWorldObjectContextMenu(playerNum, context, worldobjects, test)
    if test then return end
    local player = getSpecificPlayer(playerNum)
    if not player then return end

    local lipstick = findLipstick(player)
    if not lipstick then return end

    local wall = nil
    for i = 1, #worldobjects do
        local found = getPaintableWall(worldobjects[i])
        if found then wall = found; break end
    end
    if not wall then return end

    context:addOption(
        "Marquer au rouge à lèvres",
        worldobjects,
        onMarkWithLipstick,
        player, wall, lipstick
    )
end

Events.OnFillWorldObjectContextMenu.Add(onFillWorldObjectContextMenu)
