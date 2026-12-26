require "TimedActions/ISBaseTimedAction"

if KnoxForge == nil then KnoxForge = {} end

ISKFMeltAction = ISBaseTimedAction:derive("ISKFMeltAction")

local REACH = 3

function ISKFMeltAction:new(character, station, item)
    local o = ISBaseTimedAction.new(self, character)
    o.character  = character
    o.station    = station
    o.item       = item
    o.entry      = KnoxForge.Crucible.Meltables[item:getFullType()]
    o.stopOnWalk = true
    o.stopOnRun  = true
    o.stopOnAim  = true
    local twelfths = o.entry ~= nil and o.entry.twelfths or KnoxForge.Crucible.Ingot
    o.maxTime = math.max(20, math.floor(40 * twelfths / KnoxForge.Crucible.Ingot))
    if character:isTimedActionInstant() then o.maxTime = 1 end
    return o
end

function ISKFMeltAction:isValid()
    local Crucible = KnoxForge.Crucible
    if self.entry == nil or self.item == nil or not Crucible.ready(self.station) then return false end
    if self.character:DistToProper(self.station) > REACH then return false end
    if Crucible.level(self.character) < self.entry.level then return false end
    -- L'objet peut encore etre dans un sac quand le transfert est en file.
    if not self.character:getInventory():contains(self.item) and self.item:getContainer() == nil then return false end
    return Crucible.room(Crucible.load(self.station)) >= self.entry.twelfths
end

function ISKFMeltAction:waitToStart()
    self.character:faceThisObject(self.station)
    return self.character:shouldBeTurning()
end

function ISKFMeltAction:update()
    self.character:faceThisObject(self.station)
    self.item:setJobDelta(self:getJobDelta())
end

function ISKFMeltAction:start()
    self.item:setJobType(getText("ContextMenu_KF_Melt"))
    self.item:setJobDelta(0.0)
    self.character:SetVariable("LootPosition", "Low")
    self:setActionAnim("Loot")
end

function ISKFMeltAction:stop()
    self.item:setJobDelta(0.0)
    ISBaseTimedAction.stop(self)
end

function ISKFMeltAction:perform()
    self.item:setJobDelta(0.0)
    local Crucible = KnoxForge.Crucible
    local bath = Crucible.load(self.station)
    if Crucible.add(bath, self.entry.metal, self.entry.twelfths) then
        local container = self.item:getContainer() or self.character:getInventory()
        self.character:removeFromHands(self.item)
        container:Remove(self.item)
        sendRemoveItemFromContainer(container, self.item)
        Crucible.save(self.station, bath)
        pcall(function() addXp(self.character, Perks.Blacksmith, 2 * self.entry.twelfths / Crucible.Ingot) end)
    end
    ISBaseTimedAction.perform(self)
end

return ISKFMeltAction
