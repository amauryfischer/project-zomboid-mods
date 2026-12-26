--[[
    Knox Forge - Ce qu'un foyer donne a voir et a entendre (client)
    ---------------------------------------------------------------
    KnoxForge_Heat.lua sait depuis quand un foyer brule ; ce fichier est la
    seule chose qui le montre. Sans lui l'etat de chauffe ne se lit qu'au clic
    droit, et une mecanique invisible n'existe pas.

      calque    entities_knox_forge.txt declare un style SpriteOverlayConfig
                KFHeat a deux paliers. On applique KFHeat_0 (braises noyees de
                cendre) ou KFHeat_100 (foyer vif) selon Heat.isHot(). La
                fonderie declare en plus un style KFMelt, que CraftLogic pose
                seul pendant une coulee : le balayage lui laisse la main.
      ronflement un emetteur positionnel tient le son Running en boucle tant que
                le foyer brule. Il appartient a l'IsoObject : il se tait tout
                seul quand la case se decharge.
      allumage  le passage froid -> chaud joue LightFire une fois.

    ⚠️ Les cles AddFuel / LightFire / Running de CraftBenchSounds ne sont lues
    par rien dans le jeu de base en B42 — les foyers vanilla les declarent sans
    effet. C'est ici qu'elles servent. AddInput / RemoveInput / StartCraft, au
    contraire, sont bien joues par le jeu, mais seulement par les stations a
    CraftLogic : sur un CraftBench, StartCraft ne part jamais tout seul, d'ou
    la greffe sur ISHandcraftAction en fin de fichier.

    Le style d'un SpriteOverlayConfig est sauvegarde avec l'objet : rien n'est
    a reappliquer au chargement, mais on le fait quand meme, la chaleur ayant
    pu retomber pendant que la case etait dechargee.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Hearth = {}

local Hearth = KnoxForge.Hearth
local C = KnoxForge.Constants

if C == nil then
    print("[KnoxForge] Hearth: Constants absentes, foyers muets et sans calque.")
    return KnoxForge.Hearth
end

-- Doit suivre HEAT_STYLE de tools/gen_kf_stations.py.
local STYLE_COLD = "KFHeat_0"
local STYLE_HOT = "KFHeat_100"

-- Les foyers charges, par coordonnees. Un foyer non charge n'a ni calque a
-- montrer ni son a emettre : la table reste de la taille de ce qui est a
-- l'ecran, pas de ce qui existe dans la partie.
local watched = {}

local function keyOf(isoObject)
    local square = isoObject.getSquare and isoObject:getSquare() or nil
    if square == nil then return nil end
    return square:getX() .. "," .. square:getY() .. "," .. square:getZ()
end

----------------------------------------------------------------------
-- Composants d'entite
----------------------------------------------------------------------
local function component(isoObject, componentType)
    if isoObject == nil or isoObject.getComponent == nil then return nil end
    local ok, comp = pcall(function() return isoObject:getComponent(componentType) end)
    if not ok then return nil end
    return comp
end

-- Le son declare par la station, ou celui du foyer ouvert a defaut : une
-- station qui oublie une cle doit rester audible.
function Hearth.soundName(isoObject, key, fallback)
    local sounds = component(isoObject, ComponentType.CraftBenchSounds)
    if sounds ~= nil and sounds.getSoundName ~= nil then
        local ok, name = pcall(function() return sounds:getSoundName(key, nil) end)
        if ok and name ~= nil and name ~= "" then return tostring(name) end
    end
    return fallback
end

----------------------------------------------------------------------
-- Calque de chauffe
----------------------------------------------------------------------
local function applyOverlay(isoObject, hot)
    local overlay = component(isoObject, ComponentType.SpriteOverlayConfig)
    if overlay == nil or overlay.setStyle == nil then return end
    -- Pendant une coulee chargee, c'est CraftLogic qui tient le calque, depuis
    -- l'overlayStyle de la recette : le balayage repeindrait le foyer par-dessus.
    if KnoxForge.Melt ~= nil and KnoxForge.Melt.isRunning(isoObject) then return end
    local style = hot and STYLE_HOT or STYLE_COLD
    -- setStyle journalise une erreur sur un style inconnu : l'enclume n'a pas
    -- de SpriteOverlayConfig, une station tierce peut en avoir un autre.
    pcall(function()
        if overlay:hasStyle(style) then overlay:setStyle(style) end
    end)
end

----------------------------------------------------------------------
-- Ronflement
----------------------------------------------------------------------
local function stopRunning(entry)
    if entry.emitter == nil then return end
    pcall(function()
        if entry.soundId ~= nil then entry.emitter:stopSound(entry.soundId) end
        entry.emitter:stopAll()
    end)
    entry.emitter, entry.soundId = nil, nil
end

local function startRunning(entry)
    if entry.emitter ~= nil then return end
    local isoObject = entry.object
    local name = Hearth.soundName(isoObject, "Running", nil)
    if name == nil then return end
    local square = isoObject.getSquare and isoObject:getSquare() or nil
    local world = getWorld()
    if square == nil or world == nil or world.getFreeEmitter == nil then return end

    pcall(function()
        local emitter = world:getFreeEmitter(square:getX() + 0.5, square:getY() + 0.5,
                                             square:getZ())
        if emitter == nil then return end
        -- L'emetteur suit l'objet : il se tait de lui-meme quand la case sort
        -- de la zone chargee, sans quoi le ronflement survivrait au foyer.
        if world.setEmitterOwner ~= nil then world:setEmitterOwner(emitter, isoObject) end
        entry.emitter = emitter
        entry.soundId = emitter:playSoundLooped(name)
    end)
end

----------------------------------------------------------------------
-- Mise a jour d'un foyer
----------------------------------------------------------------------
-- Rend true si le foyer est chaud. Appelable de l'exterieur : l'action de
-- chargement s'en sert pour rallumer le calque sans attendre le balayage.
function Hearth.refresh(isoObject)
    if isoObject == nil then return false end
    local Heat = KnoxForge.Heat
    if Heat == nil then return false end

    local key = keyOf(isoObject)
    if key == nil then return false end

    local entry = watched[key]
    if entry == nil then
        entry = { object = isoObject }
        watched[key] = entry
    else
        entry.object = isoObject
    end

    local hot = Heat.isHot(isoObject)
    applyOverlay(isoObject, hot)

    if hot then
        -- Un foyer deja chaud a la decouverte ne s'allume pas une seconde fois.
        if entry.wasHot == false then
            local light = Hearth.soundName(isoObject, "LightFire", nil)
            if light ~= nil and entry.emitter == nil then
                pcall(function()
                    local square = isoObject:getSquare()
                    local world = getWorld()
                    if square ~= nil and world ~= nil then
                        world:getFreeEmitter(square:getX() + 0.5, square:getY() + 0.5,
                                             square:getZ()):playSound(light)
                    end
                end)
            end
        end
        startRunning(entry)
    else
        stopRunning(entry)
    end

    entry.wasHot = hot
    return hot
end

----------------------------------------------------------------------
-- Decouverte et balayage
----------------------------------------------------------------------
-- LoadGridsquare passe sur chaque case chargee : le test doit rester une
-- lecture de table, jamais un appel au script d'entite.
local function isCandidate(isoObject)
    if isoObject == nil or isoObject.getSprite == nil then return false end
    local sprite = isoObject:getSprite()
    local name = sprite and sprite.getName and sprite:getName()
    return name ~= nil and C.HeatStationSprites[tostring(name)] == true
end

-- Une station posee sur plusieurs cases expose un sous-objet par case ; l'etat
-- de chauffe vit sur l'objet maitre et nulle part ailleurs.
local function master(isoObject)
    if isoObject ~= nil and isoObject.getMasterObject ~= nil then
        local ok, owner = pcall(function() return isoObject:getMasterObject() end)
        if ok and owner ~= nil then return owner end
    end
    return isoObject
end


local function onLoadGridsquare(square)
    if square == nil or square.getObjects == nil then return end
    local objects = square:getObjects()
    if objects == nil then return end
    for i = 0, objects:size() - 1 do
        local isoObject = objects:get(i)
        if isCandidate(isoObject) then Hearth.refresh(master(isoObject)) end
    end
end

-- La chaleur se compte en heures : dix minutes de jeu suffisent a voir le
-- foyer retomber, et le balayage ne porte que sur ce qui est charge.
local function sweep()
    for key, entry in pairs(watched) do
        local isoObject = entry.object
        local alive = isoObject ~= nil and isoObject.getSquare ~= nil
                      and isoObject:getSquare() ~= nil
        if not alive then
            stopRunning(entry)
            watched[key] = nil
        else
            Hearth.refresh(isoObject)
        end
    end
end

-- Un foyer neuf n'a pas encore de style applique, et le sprite vanilla montre
-- deja des braises : sans ce branchement il aurait l'air allume jusqu'au
-- rechargement de sa case.
local function onObjectAdded(isoObject)
    if isCandidate(isoObject) then Hearth.refresh(master(isoObject)) end
end

Events.LoadGridsquare.Add(onLoadGridsquare)
Events.OnObjectAdded.Add(onObjectAdded)
Events.EveryTenMinutes.Add(sweep)

----------------------------------------------------------------------
-- Le son propre a la station sur une recette faite a la main
----------------------------------------------------------------------
-- Un CraftBench ne joue jamais StartCraft de lui-meme : seul le chemin
-- CraftLogic le fait. Sans cette greffe, marteler a l'enclume ne s'entend pas.
pcall(require, "Entity/TimedActions/ISHandcraftAction")

if ISHandcraftAction ~= nil then
    local originalStart = ISHandcraftAction.start

    function ISHandcraftAction:start()
        originalStart(self)
        -- Une recette qui porte deja son propre son n'en veut pas un second.
        if self.sound ~= nil or self.isoObject == nil then return end
        -- ISHandcraftAction sert toutes les recettes du jeu : ne sonner que sur
        -- les stations du mod, quoi que le jeu de base declare plus tard.
        local Heat = KnoxForge.Heat
        if Heat == nil then return end
        local station = Heat.stationId(self.isoObject)
        if station == nil or station:sub(1, 3) ~= "KF_" then return end
        local name = Hearth.soundName(self.isoObject, "StartCraft", nil)
        if name ~= nil then self.sound = self.character:playSound(name) end
    end
end

return KnoxForge.Hearth
