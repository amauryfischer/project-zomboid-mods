--[[
    Knox Forge - Tremper une piece chaude (client)
    ----------------------------------------------
    Plonge dans l'eau une arme ou un outil encore chaud, dans le delai ouvert
    par la recette de forge. Le bonus est definitif et ne s'applique qu'une
    fois par objet (ModData KF_Quenched).

    Constructor: ISKFQuenchAction:new(character, item, waterOwner)
      item       - InventoryItem chaud
      waterOwner - InventoryItem ou IsoObject qui porte l'eau
]]

require "TimedActions/ISBaseTimedAction"

if KnoxForge == nil then KnoxForge = {} end

ISKFQuenchAction = ISBaseTimedAction:derive("ISKFQuenchAction")

function ISKFQuenchAction:new(character, item, waterOwner)
    local o = ISBaseTimedAction.new(self, character)
    o.character   = character
    o.item        = item
    o.waterOwner  = waterOwner
    o.stopOnWalk  = true
    o.stopOnRun   = true
    o.stopOnAim   = true
    o.maxTime     = 150
    if character:isTimedActionInstant() then o.maxTime = 1 end
    return o
end

function ISKFQuenchAction:isWorldWater()
    return self.waterOwner ~= nil and instanceof(self.waterOwner, "IsoObject")
end

function ISKFQuenchAction:isValid()
    if self.character == nil or self.item == nil then return false end
    local Heat = KnoxForge.Heat
    if Heat == nil or not Heat.canQuench(self.item) then return false end
    return Heat.hasWater(self.waterOwner)
end

function ISKFQuenchAction:waitToStart()
    if self:isWorldWater() then
        self.character:faceThisObject(self.waterOwner)
        return self.character:shouldBeTurning()
    end
    return false
end

function ISKFQuenchAction:update()
    self.item:setJobDelta(self:getJobDelta())
end

function ISKFQuenchAction:start()
    self.item:setJobType(getText("ContextMenu_KF_Quench"))
    self.item:setJobDelta(0.0)
    self.character:SetVariable("LootPosition", "Low")
    self:setActionAnim("Loot")
    self.sound = self.character:playSound("PourWaterIntoObject")
end

function ISKFQuenchAction:stop()
    self.item:setJobDelta(0.0)
    if self.sound and self.character:getEmitter():isPlaying(self.sound) then
        self.character:stopOrTriggerSound(self.sound)
    end
    ISBaseTimedAction.stop(self)
end

function ISKFQuenchAction:perform()
    self.item:setJobDelta(0.0)

    local Heat = KnoxForge.Heat
    if Heat ~= nil then
        local percent = Heat.quench(self.character, self.item)
        if percent ~= nil then
            Heat.consumeWater(self.waterOwner)
            Heat.notify(self.character, getText("IGUI_KF_Quench_Done", tostring(percent) .. " %"))
            pcall(function() addXp(self.character, Perks.Blacksmith, 10) end)
        else
            -- Rien n'a pu etre modifie : ne pas gacher l'eau, et le dire.
            Heat.notify(self.character, getText("IGUI_KF_Quench_Failed"))
        end
    end

    ISBaseTimedAction.perform(self)
end

return ISKFQuenchAction
