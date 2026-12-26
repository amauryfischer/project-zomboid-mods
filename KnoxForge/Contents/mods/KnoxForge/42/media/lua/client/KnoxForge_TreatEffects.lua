--[[
    Knox Forge - Ce que les enduits font au zombie touche (client)
    ---------------------------------------------------------------
    Un seul point d'entree : Events.OnHitZombie, qui donne la cible, le porteur
    et l'arme. L'arme porte ses enduits dans sa ModData ; chaque enduit actif
    produit son effet puis consomme une charge.

    ⚠️ setOnFire s'ecrit SetOnFire sur un zombie (majuscule) et ne prend aucun
    argument : c'est la forme qu'utilise le Lua vanilla, la minuscule n'existe
    que sur les animaux.

    ⚠️ Le feu se propage au decor et au joueur. La probabilite par coup est
    volontairement basse et reglable en bac a sable : un enduit incendiaire a
    100 % transforme le premier corps a corps en incendie de base.

    Le poison est le seul effet differe. Il ne vit pas dans la ModData du
    zombie mais dans une table locale : un empoisonnement dure quelques minutes
    et n'a aucune raison de survivre a une sauvegarde.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.TreatEffects = {}

local Effects = KnoxForge.TreatEffects
local Treat = KnoxForge.Treatments

if Treat == nil then
    print("[KnoxForge] TreatEffects: Treatments absent, effets desactives.")
    return
end

-- Un tick du moteur vaut environ 1/60 s ; le poison agit toutes les secondes.
local POISON_PERIOD = 60

local poisoned = {}
local poisonedCount = 0
local tickCounter = 0

local function sandbox(name, default)
    local ok, value = pcall(function() return SandboxVars.KnoxForge[name] end)
    if ok and value ~= nil then return value end
    return default
end

function Effects.enabled() return sandbox("TreatmentsEnabled", true) == true end

local function roll(chance)
    return ZombRand(1000) < math.floor(chance * 1000)
end

local function hurt(zombie, amount)
    if zombie == nil or zombie.getHealth == nil or zombie.setHealth == nil then return end
    pcall(function()
        zombie:setHealth(math.max(0, zombie:getHealth() - amount))
    end)
end

----------------------------------------------------------------------
-- Effets immediats
----------------------------------------------------------------------
local HIT = {}

function HIT.Fire(zombie, params)
    -- Le reglage de bac a sable prime : c'est le seul effet qui peut couter
    -- une base entiere au joueur.
    local chance = tonumber(sandbox("FireOnHitPercent", params.chance * 100)) or 35
    if not roll(chance / 100) then return end
    pcall(function() zombie:SetOnFire() end)
end

function HIT.Poison(zombie, params)
    if zombie == nil then return end
    if poisoned[zombie] == nil then poisonedCount = poisonedCount + 1 end
    poisoned[zombie] = { left = params.ticks, damage = params.damage }
    Effects.startTicking()
end

function HIT.Shock(zombie, params)
    if roll(params.knockChance) and zombie.knockDown ~= nil then
        pcall(function() zombie:knockDown(false) end)
        return
    end
    if roll(params.staggerChance) and zombie.setStaggerBack ~= nil then
        pcall(function() zombie:setStaggerBack(true) end)
    end
end

function HIT.Frost(zombie, params)
    if not roll(params.crawlChance) then return end
    -- Les jambes cedent pour de bon : le zombie finit rampant. Irreversible,
    -- donc rien a restaurer si la partie se recharge en plein effet.
    pcall(function()
        zombie:setAlwaysKnockedDown(true)
        if zombie.knockDown ~= nil then zombie:knockDown(false) end
    end)
end

function HIT.Acid(zombie, params, weapon)
    hurt(zombie, params.bonusDamage)
    -- L'acide ne fait pas de difference entre la chair et l'acier.
    if weapon ~= nil and weapon.setCondition ~= nil and roll(params.selfWear) then
        pcall(function()
            weapon:setCondition(math.max(0, weapon:getCondition() - 1))
        end)
    end
end

----------------------------------------------------------------------
-- Poison : le seul effet qui court apres le coup
----------------------------------------------------------------------
local function tickPoison()
    if poisonedCount == 0 then return end
    local done = {}
    for zombie, state in pairs(poisoned) do
        local alive = false
        local ok = pcall(function() alive = not zombie:isDead() end)
        if ok and alive and state.left > 0 then
            hurt(zombie, state.damage)
            state.left = state.left - 1
        else
            done[#done + 1] = zombie
        end
        if state.left <= 0 then done[#done + 1] = zombie end
    end
    for _, zombie in ipairs(done) do
        if poisoned[zombie] ~= nil then
            poisoned[zombie] = nil
            poisonedCount = poisonedCount - 1
        end
    end
end

-- OnTick se declenche a chaque image. S'y abonner en permanence pour un effet
-- qui ne dure que quelques secondes ferait payer le poison a toute la partie :
-- l'abonnement suit donc la duree de vie du premier empoisonnement.
local ticking = false

local function onTick()
    tickCounter = tickCounter + 1
    if tickCounter < POISON_PERIOD then return end
    tickCounter = 0
    tickPoison()
    if poisonedCount == 0 then Effects.stopTicking() end
end

function Effects.startTicking()
    if ticking then return end
    Events.OnTick.Add(onTick)
    ticking = true
end

function Effects.stopTicking()
    if not ticking then return end
    Events.OnTick.Remove(onTick)
    ticking = false
    tickCounter = 0
end

----------------------------------------------------------------------
-- Point d'entree
----------------------------------------------------------------------
local function onHitZombie(zombie, wielder, bodyPart, weapon)
    if zombie == nil or weapon == nil or not Effects.enabled() then return end

    if not Treat.hasAnyCoat(weapon) then return end

    local actives = Treat.activeCoats(weapon)
    if #actives == 0 then return end

    for _, entry in ipairs(actives) do
        local fn = HIT[entry.def.id]
        if fn ~= nil then fn(zombie, entry.def.params, weapon) end
        if Treat.consumeCharge(weapon, entry.def.id) == nil and wielder ~= nil then
            -- Un enduit qui part sans le dire se remarque au pire moment.
            pcall(function()
                KnoxForge.Heat.notify(wielder, getText("IGUI_KF_Treat_Worn", weapon:getName()))
            end)
        end
    end
end

Events.OnHitZombie.Add(onHitZombie)

-- Les sept statistiques qu'un forgeage modifie ne sont pas sauvegardees par le
-- moteur : au rechargement l'arme retrouve les valeurs de son script alors que
-- sa ModData, elle, a survecu. On les recalcule au balancement, seul moment ou
-- l'arme est a coup sur en main. Un balayage au demarrage raterait celles qui
-- dorment dans un coffre ou au sol.
local function onWeaponSwing(_player, weapon)
    if weapon == nil then return end
    -- Le nom compose non plus ne revient pas du fichier de sauvegarde.
    if Treat.reapplyPerms(weapon) then Treat.refresh(weapon) end
end

Events.OnWeaponSwing.Add(onWeaponSwing)

return KnoxForge.TreatEffects
