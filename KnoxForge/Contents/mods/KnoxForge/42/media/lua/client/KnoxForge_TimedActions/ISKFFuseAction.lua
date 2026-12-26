require "TimedActions/ISBaseTimedAction"

if KnoxForge == nil then KnoxForge = {} end

ISKFFuseAction = ISBaseTimedAction:derive("ISKFFuseAction")

local REACH = 3

function ISKFFuseAction:new(character, station, alloyId, batches)
    local o = ISBaseTimedAction.new(self, character)
    o.character  = character
    o.station    = station
    o.alloy      = KnoxForge.Crucible.findAlloy(alloyId)
    o.batches    = math.max(1, math.floor(batches or 1))
    o.stopOnWalk = true
    o.stopOnRun  = true
    o.stopOnAim  = true
    o.maxTime    = 80 * o.batches
    if character:isTimedActionInstant() then o.maxTime = 1 end
    return o
end

function ISKFFuseAction:isValid()
    local Crucible = KnoxForge.Crucible
    if self.alloy == nil or not Crucible.ready(self.station) then return false end
    if self.character:DistToProper(self.station) > REACH then return false end
    if Crucible.level(self.character) < self.alloy.level then return false end
    return Crucible.canFuse(Crucible.load(self.station), self.alloy) >= 1
end

function ISKFFuseAction:waitToStart()
    self.character:faceThisObject(self.station)
    return self.character:shouldBeTurning()
end

function ISKFFuseAction:update()
    self.character:faceThisObject(self.station)
end

function ISKFFuseAction:start()
    self.character:SetVariable("LootPosition", "Low")
    self:setActionAnim("Loot")
end

function ISKFFuseAction:perform()
    local Crucible = KnoxForge.Crucible
    local bath = Crucible.load(self.station)
    local done = Crucible.fuse(bath, self.alloy, self.batches)
    if done > 0 then
        Crucible.save(self.station, bath)
        pcall(function() addXp(self.character, Perks.Blacksmith, self.alloy.xp * done) end)
    end
    ISBaseTimedAction.perform(self)
end

return ISKFFuseAction
