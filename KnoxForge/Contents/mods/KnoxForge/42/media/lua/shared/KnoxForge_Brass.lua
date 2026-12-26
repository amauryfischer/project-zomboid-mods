--[[
    Knox Forge - Ramasser les douilles au tir (partage)
    ----------------------------------------------------
    Une cartouche tiree laisse une douille au sol. Le jeu de base n'en garde
    rien : sa seule recette de munitions detruit la cartouche entiere pour un
    dixieme de pot de poudre. Ici la douille revient dans le sac, et la chaine
    de rechargement tourne sans dependre du laiton de la fonderie.

    ⚠️ Trois pieges, etablis par decompilation de CombatManager (voir
    docs/research/2026-09-06-api-munitions-et-tir.md) :

    1. OnWeaponSwingHitPoint part AUSSI pour la melee. Le jeu de base lui-meme
       commence son gestionnaire par un test isRanged().
    2. L'evenement est declenche depuis deux endroits, le combat local et le
       reseau. Sans garde de cote, un client cree la douille deux fois. C'est
       aussi pourquoi ce fichier vit dans shared/ : en multijoueur, seul le
       serveur passe la garde, et il ne charge pas le Lua client.
    3. Le Lua d'un mod se charge apres celui du jeu : quand ce gestionnaire
       tourne, ISReloadWeaponAction a deja remis l'etat de la douille a zero.
       On ne lit donc pas l'etat, on se contente du calibre de l'arme.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Brass = {}

local Brass = KnoxForge.Brass
local Data = KnoxForge.AmmoData

if Data == nil then
    print("[KnoxForge] Brass: AmmoData absente, ramassage des douilles desactive.")
    return
end

local function sandbox(name, default)
    local ok, value = pcall(function() return SandboxVars.KnoxForge[name] end)
    if ok and value ~= nil then return value end
    return default
end

-- La proportion de douilles retrouvees. Toutes ne sont pas recuperables : une
-- douille part sous un meuble, s'ecrase, ou se perd dans l'herbe.
function Brass.chance()
    return sandbox("BrassRecoveryChance", 65) / 100
end

function Brass.enabled()
    return sandbox("BrassRecovery", true) == true
end

-- Le calibre vient de l'arme, pas de la munition consommee : au moment ou
-- l'evenement arrive, la cartouche n'existe plus.
local function caseFor(weapon)
    if weapon.getAmmoType == nil then return nil end
    local ok, ammo = pcall(function() return weapon:getAmmoType() end)
    if not ok or ammo == nil then return nil end
    local ok2, key = pcall(function() return ammo:getItemKey() end)
    if not ok2 or type(key) ~= "string" then return nil end
    return Data.CaseFor[key]
end

local function onShot(character, weapon)
    if character == nil or weapon == nil or not Brass.enabled() then return end

    -- (1) L'evenement couvre aussi la melee.
    if weapon.isRanged == nil then return end
    local ok, ranged = pcall(function() return weapon:isRanged() end)
    if not ok or not ranged then return end

    -- (2) Le serveur fait autorite sur l'inventaire en multijoueur.
    if isClient() then return end

    -- Un joueur seulement : un PNJ qui tire ne remplit pas nos poches.
    if not instanceof(character, "IsoPlayer") then return end

    local caseId = caseFor(weapon)
    if caseId == nil then return end

    local count = 1
    if weapon.getAmmoPerShoot ~= nil then
        local ok3, per = pcall(function() return weapon:getAmmoPerShoot() end)
        if ok3 and type(per) == "number" and per > 1 then count = per end
    end

    local inv = character:getInventory()
    if inv == nil then return end

    local kept = 0
    for _ = 1, count do
        if ZombRand(100) < Brass.chance() * 100 then kept = kept + 1 end
    end
    if kept == 0 then return end
    for _ = 1, kept do
        inv:AddItem(caseId)
    end
end

Events.OnWeaponSwingHitPoint.Add(onShot)

return KnoxForge.Brass
