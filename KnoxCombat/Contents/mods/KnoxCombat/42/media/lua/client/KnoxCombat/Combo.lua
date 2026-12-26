-- Un coup sur deux part en revers tant que les coups s'enchaînent.
-- KCRevers se pose à OnWeaponSwing : le moteur choisit l'animation juste après.
local LINK_MS = 600

local lastEnd = 0
local revers = false

local function onSwing(player)
    if player ~= getPlayer() then return end
    revers = not revers and getTimestampMs() - lastEnd <= LINK_MS
    player:setVariable("KCRevers", revers and "on" or "off")
end

local function onAttackFinished(player)
    if player == getPlayer() then lastEnd = getTimestampMs() end
end

Events.OnWeaponSwing.Add(onSwing)
Events.OnPlayerAttackFinished.Add(onAttackFinished)
