--[[
    Knox Forge - Chaleur du foyer et trempe (partage)
    -------------------------------------------------
    Trois mecaniques tiennent ici :

      1. Un foyer pose (KF_Forge, KF_Foundry) est froid. On l'alimente en
         charbon (tag base:charcoal) depuis le menu contextuel ; chaque unite
         ajoute ForgeFuelMinutes minutes de jeu, plafonnees a ForgeHeatMaxHours.
      2. Une recette lancee sur un foyer froid est refusee avec un message
         (KnoxForge_HeatHook.lua).
      3. Une arme ou un outil sorti d'une recette de forge reste chaud pendant
         QuenchWindowMinutes : le tremper dans l'eau pendant ce delai lui donne
         un bonus de degats et de solidite permanent.

    L'etat vit sur la ModData de l'IsoObject (foyer) ou de l'InventoryItem
    (piece chaude), jamais dans une table Lua : il survit a la sauvegarde et
    reste transmissible en reseau.

    Les durees stockees sont des heures de jeu absolues
    (getGameTime():getWorldAgeHours()) : rien a faire tourner pendant que le
    joueur est ailleurs, la chaleur retombe seule.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Heat = {}

local Heat = KnoxForge.Heat
local C = KnoxForge.Constants

if C == nil then
    print("[KnoxForge] Heat: Constants absentes, chargement differe.")
    return
end

----------------------------------------------------------------------
-- Options bac a sable
----------------------------------------------------------------------
Heat.Defaults = {
    ForgeHeatRequired   = true,
    ForgeFuelMinutes    = 180,
    ForgeHeatMaxHours   = 12,
    QuenchEnabled       = true,
    QuenchWindowMinutes = 45,
    QuenchBonusPercent  = 20,
}

-- SandboxVars peut ne pas exister au chargement des scripts partages.
function Heat.sandbox(name, default)
    local ok, value = pcall(function() return SandboxVars.KnoxForge[name] end)
    if ok and value ~= nil then return value end
    return default
end

local function number(name)
    local value = tonumber(Heat.sandbox(name, Heat.Defaults[name]))
    if value == nil then value = Heat.Defaults[name] end
    return value
end

function Heat.required() return Heat.sandbox("ForgeHeatRequired", true) == true end
function Heat.quenchEnabled() return Heat.sandbox("QuenchEnabled", true) == true end
function Heat.quenchWindow() return math.max(1, number("QuenchWindowMinutes")) end

-- Une fonderie tire plus fort qu'une forge : la meme charge y dure moins.
function Heat.stationFuelFactor(isoObject)
    if isoObject == nil or C.HeatFuelFactor == nil then return 1 end
    local factor = C.HeatFuelFactor[Heat.stationId(isoObject)]
    if type(factor) ~= "number" or factor <= 0 then return 1 end
    return factor
end

-- Ce que vaut une unite de combustible : le coke brule plus longtemps que le
-- charbon. Un item qui porte plusieurs tags garde le meilleur.
function Heat.itemFuelFactor(item)
    if item == nil or C.HeatFuelBonus == nil or KnoxForge.Tags == nil then return 1 end
    local best = 1
    for tag, factor in pairs(C.HeatFuelBonus) do
        if type(factor) == "number" and factor > best and KnoxForge.Tags.hasTag(item, tag) then
            best = factor
        end
    end
    return best
end

-- Minutes de chaleur qu'une unite donne ici. Les deux arguments sont
-- facultatifs : sans eux, la valeur nominale du bac a sable.
function Heat.fuelMinutes(isoObject, item)
    local base = math.max(1, number("ForgeFuelMinutes"))
    return math.max(1, base * Heat.stationFuelFactor(isoObject) * Heat.itemFuelFactor(item))
end

-- Un plafond inferieur a une charge rendrait le charbon irrecevable. La
-- contenance est la meme pour tous les foyers, mais la charge, elle, suit la
-- station : au fumoir elle vaut double, et un reglage extreme du bac a sable
-- la porterait au-dessus du plafond.
function Heat.capMinutes(isoObject, item)
    return math.max(number("ForgeHeatMaxHours") * 60, Heat.fuelMinutes(isoObject, item))
end

----------------------------------------------------------------------
-- Temps
----------------------------------------------------------------------
function Heat.now()
    local gt = getGameTime()
    if gt == nil or gt.getWorldAgeHours == nil then return 0 end
    return gt:getWorldAgeHours()
end

function Heat.formatMinutes(minutes)
    minutes = math.floor((minutes or 0) + 0.5)
    if minutes >= 60 then
        return getText("IGUI_KF_Heat_Hours", math.floor(minutes / 60),
                       string.format("%02d", minutes % 60))
    end
    return getText("IGUI_KF_Heat_Minutes", minutes)
end

----------------------------------------------------------------------
-- Identification d'un foyer
----------------------------------------------------------------------
function Heat.stationId(isoObject)
    if isoObject == nil or isoObject.getEntityScript == nil then return nil end
    local ok, name = pcall(function()
        local script = isoObject:getEntityScript()
        if script == nil or script.getName == nil then return nil end
        return script:getName()
    end)
    if not ok or name == nil then return nil end
    return tostring(name):match("([^.]+)$")
end

function Heat.isHeatStation(isoObject)
    if isoObject == nil then return false end
    local id = Heat.stationId(isoObject)
    if id ~= nil then return C.HeatStations[id] == true end
    -- Repli quand le composant d'entite ne repond pas : le sprite pose.
    if isoObject.getSprite == nil then return false end
    local sprite = isoObject:getSprite()
    local name = sprite and sprite.getName and sprite:getName()
    return name ~= nil and C.HeatStationSprites[tostring(name)] == true
end

function Heat.stationName(isoObject)
    local id = Heat.stationId(isoObject)
    if id ~= nil then
        local text = getText("IGUI_KF_Station_" .. id)
        if text ~= nil and text ~= "" and text ~= ("IGUI_KF_Station_" .. id) then
            return text
        end
    end
    return getText("IGUI_KF_Station_Generic")
end

----------------------------------------------------------------------
-- Chaleur du foyer
----------------------------------------------------------------------
local function objectModData(isoObject)
    if isoObject == nil or isoObject.getModData == nil then return nil end
    local ok, md = pcall(function() return isoObject:getModData() end)
    if not ok then return nil end
    return md
end

function Heat.minutesLeft(isoObject)
    local md = objectModData(isoObject)
    if md == nil then return 0 end
    local deadline = md[C.ModDataKey_ForgeHeat]
    if type(deadline) ~= "number" then return 0 end
    local left = (deadline - Heat.now()) * 60
    if left <= 0 then return 0 end
    return left
end

function Heat.isHot(isoObject) return Heat.minutesLeft(isoObject) > 0 end

-- Combien de charbons entrent encore sous le plafond. Passer l'item mesure la
-- place pour ce combustible-la ; sans lui, pour une charge nominale.
function Heat.roomForFuel(isoObject, item)
    local room = Heat.capMinutes(isoObject, item) - Heat.minutesLeft(isoObject)
    local units = math.floor(room / Heat.fuelMinutes(isoObject, item) + 0.001)
    if units < 0 then units = 0 end
    return units
end

function Heat.addFuel(isoObject, units, item)
    local md = objectModData(isoObject)
    if md == nil then return 0 end
    local left = Heat.minutesLeft(isoObject)
    local added = math.min((units or 1) * Heat.fuelMinutes(isoObject, item),
                           Heat.capMinutes(isoObject, item) - left)
    if added <= 0 then return 0 end
    md[C.ModDataKey_ForgeHeat] = Heat.now() + (left + added) / 60
    if isoObject.transmitModData ~= nil then
        pcall(function() isoObject:transmitModData() end)
    end
    return added
end

----------------------------------------------------------------------
-- Combustible
----------------------------------------------------------------------
function Heat.isCharcoal(item)
    if item == nil or KnoxForge.Tags == nil then return false end
    return KnoxForge.Tags.hasTag(item, "base:charcoal")
end

-- Le combustible le moins bon part en premier : garder le coke pour la fonderie
-- est ce que le joueur ferait, et il ne choisit pas ce que l'action prend.
function Heat.findCharcoal(character, maxCount)
    local out = {}
    if character == nil or maxCount == nil or maxCount <= 0 then return out end
    local inv = character.getInventory and character:getInventory() or nil
    if inv == nil or inv.getAllEvalRecurse == nil then return out end
    local list = ArrayList.new()
    local ok = pcall(function()
        inv:getAllEvalRecurse(function(item) return Heat.isCharcoal(item) end, list)
    end)
    if not ok then return out end
    -- La valeur est calculee une fois par item : la lire depuis le comparateur
    -- rejouerait la recherche de tags a chaque comparaison, sur un menu qui se
    -- reconstruit a chaque clic droit.
    local ranked = {}
    for i = 0, list:size() - 1 do
        local item = list:get(i)
        ranked[#ranked + 1] = { item = item, value = Heat.itemFuelFactor(item) }
    end
    table.sort(ranked, function(a, b) return a.value < b.value end)
    for i = 1, math.min(#ranked, maxCount) do out[i] = ranked[i].item end
    return out
end

----------------------------------------------------------------------
-- Eau : contenant de l'inventaire, ou objet du monde a portee
----------------------------------------------------------------------
Heat.WaterPerQuench = 0.2

local function fluidAmount(container)
    if container == nil then return 0 end
    local ok, amount = pcall(function()
        if container:contains(Fluid.Water) or container:contains(Fluid.TaintedWater) then
            return container:getAmount()
        end
        return 0
    end)
    if not ok or type(amount) ~= "number" then return 0 end
    return amount
end

local function containerOf(owner)
    if owner == nil or owner.getFluidContainer == nil then return nil end
    local ok, container = pcall(function() return owner:getFluidContainer() end)
    if not ok then return nil end
    return container
end

function Heat.findWaterItem(character)
    if character == nil then return nil end
    local inv = character.getInventory and character:getInventory() or nil
    if inv == nil or inv.getAllEvalRecurse == nil then return nil end
    local list = ArrayList.new()
    local ok = pcall(function()
        inv:getAllEvalRecurse(function(item)
            return fluidAmount(containerOf(item)) >= Heat.WaterPerQuench
        end, list)
    end)
    if not ok or list:size() == 0 then return nil end
    return list:get(0)
end

-- Un porteur d'eau, objet du monde ou contenant de l'inventaire : conteneur
-- de fluide rempli (tonneau, evier B42) ou ancienne API hasWater().
function Heat.hasWater(owner)
    if owner == nil then return false end
    if fluidAmount(containerOf(owner)) >= Heat.WaterPerQuench then return true end
    if owner.hasWater == nil then return false end
    local ok, res = pcall(function() return owner:hasWater() end)
    return ok and res == true
end

function Heat.findWaterObject(character)
    if character == nil or character.getSquare == nil then return nil end
    local square = character:getSquare()
    local cell = getCell()
    if square == nil or cell == nil then return nil end
    for dx = -1, 1 do
        for dy = -1, 1 do
            local sq = cell:getGridSquare(square:getX() + dx, square:getY() + dy, square:getZ())
            local objects = sq and sq.getObjects and sq:getObjects() or nil
            if objects ~= nil then
                for i = 0, objects:size() - 1 do
                    local obj = objects:get(i)
                    if Heat.hasWater(obj) then return obj end
                end
            end
        end
    end
    return nil
end

function Heat.consumeWater(owner)
    if owner == nil then return end
    local container = containerOf(owner)
    if container ~= nil and fluidAmount(container) > 0 then
        pcall(function()
            container:adjustAmount(math.max(0, container:getAmount() - Heat.WaterPerQuench))
        end)
        if owner.transmitModData ~= nil then
            pcall(function() owner:transmitModData() end)
        end
        return
    end
    if owner.useFluid ~= nil then
        pcall(function() owner:useFluid(1) end)
    end
end

----------------------------------------------------------------------
-- Piece chaude et trempe
----------------------------------------------------------------------
local function itemModData(item)
    if item == nil or item.getModData == nil then return nil end
    local ok, md = pcall(function() return item:getModData() end)
    if not ok then return nil end
    return md
end

function Heat.isQuenched(item)
    local md = itemModData(item)
    return md ~= nil and md[C.ModDataKey_Quenched] ~= nil
end

function Heat.markHot(item)
    if not Heat.quenchEnabled() then return false end
    local md = itemModData(item)
    if md == nil or md[C.ModDataKey_Quenched] ~= nil then return false end
    md[C.ModDataKey_ItemHot] = Heat.now() + Heat.quenchWindow() / 60
    return true
end

function Heat.hotMinutesLeft(item)
    local md = itemModData(item)
    if md == nil then return 0 end
    local deadline = md[C.ModDataKey_ItemHot]
    if type(deadline) ~= "number" then return 0 end
    local left = (deadline - Heat.now()) * 60
    if left <= 0 then return 0 end
    return left
end

function Heat.canQuench(item)
    if not Heat.quenchEnabled() then return false end
    if Heat.isQuenched(item) then return false end
    return Heat.hotMinutesLeft(item) > 0
end

function Heat.findHotItems(character, maxCount)
    local out = {}
    if character == nil then return out end
    local inv = character.getInventory and character:getInventory() or nil
    if inv == nil or inv.getAllEvalRecurse == nil then return out end
    local list = ArrayList.new()
    local ok = pcall(function()
        inv:getAllEvalRecurse(function(item) return Heat.canQuench(item) end, list)
    end)
    if not ok then return out end
    for i = 0, list:size() - 1 do
        if maxCount ~= nil and #out >= maxCount then break end
        out[#out + 1] = list:get(i)
    end
    return out
end

-- Un forgeron debutant rate a moitie sa trempe : le bonus plein se merite.
function Heat.bonusRatio(character)
    local pct = math.max(0, number("QuenchBonusPercent"))
    local level = 0
    if character ~= nil and character.getPerkLevel ~= nil then
        local ok, value = pcall(function() return character:getPerkLevel(Perks.Blacksmith) end)
        if ok and type(value) == "number" then level = value end
    end
    return (pct / 100) * (0.4 + 0.06 * level)
end

-- Retourne le pourcentage applique, ou nil si rien n'a pu etre modifie.
function Heat.quench(character, item)
    local md = itemModData(item)
    if md == nil then return nil end
    local ratio = Heat.bonusRatio(character)
    local touched = false

    if instanceof(item, "HandWeapon") and item.setMaxDamage ~= nil then
        local ok = pcall(function()
            local high = KnoxForge.Treatments.fullMaxDamage(item)
            item:setMinDamage(item:getMinDamage() * (1 + ratio))
            item:setMaxDamage(high * (1 + ratio))
        end)
        if ok then touched = true end
    end

    if item.setConditionMax ~= nil and item.getConditionMax ~= nil then
        local ok = pcall(function()
            local current = item:getConditionMax()
            local raised = math.floor(current * (1 + ratio) + 0.5)
            -- Un bonus regle a zero ne doit rien donner du tout.
            if raised <= current and ratio > 0 then raised = current + 1 end
            item:setConditionMax(raised)
            if item.setCondition ~= nil then item:setCondition(raised) end
        end)
        if ok then touched = true end
    end

    if not touched then return nil end

    md[C.ModDataKey_Quenched] = ratio
    md[C.ModDataKey_ItemHot] = nil
    if item.setName ~= nil and item.getName ~= nil then
        pcall(function() item:setName(getText("IGUI_KF_QuenchedName", item:getName())) end)
    end
    return math.floor(ratio * 100 + 0.5)
end

----------------------------------------------------------------------
-- Messages
----------------------------------------------------------------------
function Heat.notify(character, text)
    if character == nil or text == nil then return end
    if character.setHaloNote ~= nil then
        pcall(function() character:setHaloNote(text, 255, 190, 90, 400) end)
    end
end

return KnoxForge.Heat
