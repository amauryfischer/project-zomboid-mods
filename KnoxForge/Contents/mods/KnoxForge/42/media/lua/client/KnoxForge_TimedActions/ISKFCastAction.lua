require "TimedActions/ISBaseTimedAction"

if KnoxForge == nil then KnoxForge = {} end

ISKFCastAction = ISBaseTimedAction:derive("ISKFCastAction")

local REACH = 3

function ISKFCastAction:new(character, station, mouldId, metalId)
    local o = ISBaseTimedAction.new(self, character)
    o.character  = character
    o.station    = station
    o.metal      = metalId
    o.mould, o.output = KnoxForge.Crucible.findMould(mouldId, metalId)
    o.stopOnWalk = true
    o.stopOnRun  = true
    o.stopOnAim  = true
    o.maxTime    = o.mould ~= nil and o.mould.time or 100
    if character:isTimedActionInstant() then o.maxTime = 1 end
    return o
end

function ISKFCastAction:extraItem()
    if self.mould.extra == nil then return nil end
    return self.character:getInventory():getFirstTypeRecurse(self.mould.extra)
end

function ISKFCastAction:isValid()
    local Crucible = KnoxForge.Crucible
    if self.mould == nil or not Crucible.ready(self.station) then return false end
    if self.character:DistToProper(self.station) > REACH then return false end
    if Crucible.level(self.character) < self.output.level then return false end
    if self.mould.extra ~= nil and self:extraItem() == nil then return false end
    return Crucible.canCast(Crucible.load(self.station), self.metal, self.mould.cost)
end

function ISKFCastAction:waitToStart()
    self.character:faceThisObject(self.station)
    return self.character:shouldBeTurning()
end

function ISKFCastAction:update()
    self.character:faceThisObject(self.station)
end

function ISKFCastAction:start()
    self.character:SetVariable("LootPosition", "Low")
    self:setActionAnim("Loot")
end

function ISKFCastAction:perform()
    local Crucible = KnoxForge.Crucible
    local bath = Crucible.load(self.station)
    local extra = self:extraItem()
    if (self.mould.extra == nil or extra ~= nil) and Crucible.cast(bath, self.metal, self.mould.cost) then
        local inv = self.character:getInventory()
        if extra ~= nil then
            local container = extra:getContainer() or inv
            self.character:removeFromHands(extra)
            container:Remove(extra)
            sendRemoveItemFromContainer(container, extra)
        end
        for _ = 1, (self.mould.count or 1) do
            local item = inv:AddItem(self.output.item)
            if item ~= nil then
                if sendAddItemToContainer ~= nil then pcall(function() sendAddItemToContainer(inv, item) end) end
                KnoxForge.Heat.markHot(item)
            end
        end
        Crucible.save(self.station, bath)
        pcall(function() addXp(self.character, Perks.Blacksmith, Crucible.castXp(self.mould, self.output)) end)
    end
    ISBaseTimedAction.perform(self)
end

return ISKFCastAction
