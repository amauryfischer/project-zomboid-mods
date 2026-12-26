KnoxCombat = KnoxCombat or {}

local AnimBridge = {}
KnoxCombat.AnimBridge = AnimBridge

-- 1.5 : au-delà, l'impact tombe moins de 6 images après le clic à 60 images/s et le geste paraît haché
AnimBridge.FACTORS = {
    ["1handed"] = 1.5,
    ["2handed"] = 1.5,
    knife = 1.5,
    spear = 1.4,
    heavy = 1.35,
    chainsaw = 1.0,
}
AnimBridge.suspended = false

local REQUIRED_METHODS = { "setVariable", "getVariableFloat", "getVariableString" }
local DUAL_WIELD_MOD = "RabenRabo_DualWieldingAttacks"

local enabled = false

local function log(message)
    print("[KnoxCombat] " .. message)
end

function AnimBridge.speedFor(combatSpeed, weapon)
    return combatSpeed * (AnimBridge.FACTORS[weapon] or 1)
end

local function sandboxEnabled()
    local vars = SandboxVars and SandboxVars.KnoxCombat
    return vars == nil or vars.Enabled ~= false
end

local function missingMethods(player)
    local missing = {}
    for _, name in ipairs(REQUIRED_METHODS) do
        local ok, method = pcall(function() return player[name] end)
        if not ok or method == nil then
            missing[#missing + 1] = name
        end
    end
    return missing
end

local function warnDualWield()
    local mods = getActivatedMods()
    for i = 0, mods:size() - 1 do
        if string.find(mods:get(i), DUAL_WIELD_MOD, 1, true) then
            log(DUAL_WIELD_MOD .. " est actif : ses attaques main gauche entrent en conflit avec KnoxCombat, désactive-le")
            return
        end
    end
end

local function onGameStart()
    if not sandboxEnabled() then
        log("désactivé par l'option de partie KnoxCombat.Enabled")
        return
    end
    local missing = missingMethods(getPlayer())
    if #missing > 0 then
        log("méthodes moteur absentes, combat vanilla conservé : " .. table.concat(missing, ", "))
        return
    end
    warnDualWield()
    enabled = true
    log("actif")
end

local function onPlayerUpdate(player)
    if not enabled then return end
    local active = AnimBridge.suspended and "off" or "on"
    if player:getVariableString("KCActive") ~= active then
        player:setVariable("KCActive", active)
    end
    local speed = AnimBridge.speedFor(player:getVariableFloat("CombatSpeed", 1), player:getVariableString("Weapon"))
    if math.abs(player:getVariableFloat("KCSpeed", 0) - speed) > 0.001 then
        player:setVariable("KCSpeed", speed)
    end
end

Events.OnGameStart.Add(onGameStart)
Events.OnPlayerUpdate.Add(onPlayerUpdate)
