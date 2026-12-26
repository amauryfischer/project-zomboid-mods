-- Mesure passive : aucune bulle, aucun spawn, rien qui touche la partie. Seulement en mode debug, pour ne rien coûter en jeu normal.
if not getDebug() then return end

local swingAt = nil
local touched = false

local function str(value)
    return tostring(value == nil and "" or value)
end

local function onSwing(player)
    if player ~= getPlayer() then return end
    swingAt = getTimestampMs()
    touched = false
end

local function onHitZombie(zombie, wielder)
    if wielder == getPlayer() then touched = true end
end

local function onAttackFinished(player)
    if player ~= getPlayer() or not swingAt then return end
    local weapon = player:getPrimaryHandItem()
    print("[KnoxCombat] mesure t=" .. swingAt ..
        " arme=" .. (weapon and weapon:getFullType() or "mains-nues") ..
        " weapon=" .. str(player:getVariableString("Weapon")) ..
        " kc=" .. str(player:getVariableString("KCActive")) ..
        " dur=" .. (getTimestampMs() - swingAt) ..
        " node=" .. str(player:getVariableString("KCNode")) ..
        " speed=" .. player:getVariableFloat("KCSpeed", 0) ..
        " combat=" .. player:getVariableFloat("CombatSpeed", 0) ..
        " type=" .. str(player:getVariableString("attackType")) ..
        " crit=" .. tostring(player:getVariableBoolean("CriticalHit")) ..
        " touche=" .. tostring(touched) ..
        " ls=" .. str(player:getVariableString("LSCombatSpeed")))
    player:setVariable("KCNode", "")
    swingAt = nil
end

Events.OnWeaponSwing.Add(function(player) onSwing(player) end)
Events.OnHitZombie.Add(function(zombie, wielder) onHitZombie(zombie, wielder) end)
Events.OnPlayerAttackFinished.Add(function(player) onAttackFinished(player) end)
