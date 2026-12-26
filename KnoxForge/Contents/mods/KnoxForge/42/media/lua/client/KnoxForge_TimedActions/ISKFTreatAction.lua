--[[
    Knox Forge - Appliquer un enduit ou un forgeage (client)
    ---------------------------------------------------------
    Constructor: ISKFTreatAction:new(character, weapon, kind, id, station)
      weapon  - InventoryItem a traiter
      kind    - "coat" ou "perm"
      id      - identifiant du traitement (voir KnoxForge_TreatData)
      station - IsoObject de l'enclume, nil pour un enduit

    ⚠️ Ce chemin existe parce qu'une craftRecipe ne peut pas faire le travail :
    OnCreate ne recoit que l'objet produit, jamais les entrees, donc l'arme
    ressortirait neuve et perdrait ses traitements precedents. Ici l'arme n'est
    jamais consommee, elle est modifiee sur place.

    La consommation des materiaux vit ici et pas dans KnoxForge_Treatments :
    le module partage decrit l'etat d'une arme, il n'a pas a connaitre
    l'inventaire du joueur.
]]

require "TimedActions/ISBaseTimedAction"

if KnoxForge == nil then KnoxForge = {} end

ISKFTreatAction = ISBaseTimedAction:derive("ISKFTreatAction")

----------------------------------------------------------------------
-- Materiaux
----------------------------------------------------------------------
-- Les objets qui satisfont une ligne d'ingredient, au plus « count ».
local function matching(inventory, need)
    local found = {}
    local items = inventory and inventory.getItems and inventory:getItems() or nil
    if items == nil then return found end
    for i = 0, items:size() - 1 do
        local it = items:get(i)
        local ok = false
        if need.tag ~= nil then
            ok = KnoxForge.Tags.hasTag(it, need.tag)
        elseif need.item ~= nil then
            ok = it.getFullType ~= nil and it:getFullType() == need.item
        end
        if ok then
            found[#found + 1] = it
            if #found >= need.count then break end
        end
    end
    return found
end

-- nil si tout est la, sinon la premiere ligne qui manque.
function ISKFTreatAction.missingFor(character, def)
    local inv = character and character:getInventory() or nil
    if inv == nil then return def.inputs and def.inputs[1] or nil end
    for _, need in ipairs(def.inputs or {}) do
        if #matching(inv, need) < need.count then return need end
    end
    return nil
end

local function consume(character, def)
    local inv = character:getInventory()
    for _, need in ipairs(def.inputs or {}) do
        if not need.keep then
            for _, it in ipairs(matching(inv, need)) do
                inv:Remove(it)
            end
        end
    end
end

----------------------------------------------------------------------
-- Action
----------------------------------------------------------------------
function ISKFTreatAction:new(character, weapon, kind, id, station)
    local o = ISBaseTimedAction.new(self, character)
    o.character = character
    o.weapon    = weapon
    o.kind      = kind
    o.id        = id
    o.station   = station
    o.stopOnWalk = true
    o.stopOnRun  = true
    o.stopOnAim  = true
    o.maxTime   = kind == "perm" and 300 or 150
    if character:isTimedActionInstant() then o.maxTime = 1 end
    return o
end

function ISKFTreatAction:isValid()
    if self.character == nil or self.weapon == nil then return false end
    local Treat = KnoxForge.Treatments
    if Treat == nil or not Treat.isTreatable(self.weapon) then return false end
    if self.kind == "perm" then
        local def = Treat.PermById[self.id]
        if def == nil or Treat.hasPerm(self.weapon, self.id) then return false end
        if Treat.slotsFree(self.weapon) < (def.cost or 1) then return false end
        return ISKFTreatAction.missingFor(self.character, def) == nil
    end
    local def = Treat.CoatById[self.id]
    return def ~= nil and self.character:getInventory():getFirstTypeRecurse(def.item) ~= nil
end

function ISKFTreatAction:waitToStart()
    if self.station ~= nil then
        self.character:faceThisObject(self.station)
        return self.character:shouldBeTurning()
    end
    return false
end

function ISKFTreatAction:update()
    self.weapon:setJobDelta(self:getJobDelta())
end

function ISKFTreatAction:start()
    local Treat = KnoxForge.Treatments
    local key = self.kind == "perm" and "IGUI_KF_Perm_" or "IGUI_KF_Coat_"
    self.weapon:setJobType(getText(key .. self.id))
    self.weapon:setJobDelta(0.0)
    if self.kind == "perm" then
        self:setActionAnim("HammerOre")
        self.sound = self.character:playSound("Hammering")
    else
        self.character:SetVariable("LootPosition", "Low")
        self:setActionAnim("Loot")
    end
end

function ISKFTreatAction:stop()
    self.weapon:setJobDelta(0.0)
    if self.sound and self.character:getEmitter():isPlaying(self.sound) then
        self.character:stopOrTriggerSound(self.sound)
    end
    ISBaseTimedAction.stop(self)
end

function ISKFTreatAction:perform()
    self.weapon:setJobDelta(0.0)

    local Treat = KnoxForge.Treatments
    local Heat = KnoxForge.Heat
    local done, label = false, self.id

    if self.kind == "perm" then
        local def = Treat.PermById[self.id]
        if def ~= nil then
            done = Treat.applyPerm(self.weapon, self.id)
            if done then
                consume(self.character, def)
                pcall(function() addXp(self.character, Perks.Blacksmith, 25) end)
            end
            label = getText("IGUI_KF_Perm_" .. self.id)
        end
    else
        local def = Treat.CoatById[self.id]
        if def ~= nil then
            local jar = self.character:getInventory():getFirstTypeRecurse(def.item)
            if jar ~= nil then
                done = Treat.applyCoat(self.weapon, self.id)
                if done then self.character:getInventory():Remove(jar) end
            end
            label = getText("IGUI_KF_Coat_" .. self.id)
        end
    end

    if Heat ~= nil then
        Heat.notify(self.character, getText(done and "IGUI_KF_Treat_Done" or "IGUI_KF_Treat_Missing",
                                            label))
    end

    ISBaseTimedAction.perform(self)
end

return ISKFTreatAction
