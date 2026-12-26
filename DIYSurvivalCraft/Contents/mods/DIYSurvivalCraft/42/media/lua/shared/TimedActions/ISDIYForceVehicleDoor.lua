require "TimedActions/ISBaseTimedAction"

ISDIYForceVehicleDoor = ISBaseTimedAction:derive("ISDIYForceVehicleDoor")

local function screwdriverUsable(character, screwdriver)
	return screwdriver ~= nil
		and not screwdriver:isBroken()
		and character:getInventory():containsRecursive(screwdriver)
end

local function successChance(character)
	local chance = 0.35 + 0.15 * character:getPerkLevel(Perks.Mechanics)
	if character:hasTrait(CharacterTrait.BURGLAR) then
		chance = chance + 0.2
	end
	return math.min(chance, 0.9)
end

function ISDIYForceVehicleDoor:isValid()
	local door = self.part and self.part:getDoor()
	return door ~= nil
		and door:isLocked()
		and not door:isLockBroken()
		and screwdriverUsable(self.character, self.screwdriver)
end

function ISDIYForceVehicleDoor:update()
	self.character:faceThisObject(self.vehicle)
	self.character:setMetabolicTarget(Metabolics.HeavyDomestic)
end

function ISDIYForceVehicleDoor:start()
	self.character:faceThisObject(self.vehicle)
	self.vehicle:playPartSound(self.part, self.character, "IsLocked")
	addSound(self.character, self.character:getX(), self.character:getY(), self.character:getZ(), 12, 8)
end

function ISDIYForceVehicleDoor:stop()
	ISBaseTimedAction.stop(self)
end

function ISDIYForceVehicleDoor:perform()
	ISBaseTimedAction.perform(self)
end

function ISDIYForceVehicleDoor:wearScrewdriver()
	local condition = self.screwdriver:getCondition()
	if condition > 0 then
		self.screwdriver:setCondition(condition - 1)
	end
end

function ISDIYForceVehicleDoor:complete()
	local door = self.part:getDoor()
	if ZombRandFloat(0, 1) < successChance(self.character) then
		door:setLocked(false)
		self.vehicle:transmitPartDoor(self.part)
		self.vehicle:playPartSound(self.part, self.character, "Unlock")
		HaloTextHelper.addGoodText(self.character, getText("IGUI_DIY_LockForced"))
		return true
	end

	self:wearScrewdriver()
	self.vehicle:playPartSound(self.part, self.character, "IsLocked")
	local roll = ZombRand(100)
	if roll < 25 then
		door:setLockBroken(true)
		self.vehicle:transmitPartDoor(self.part)
		HaloTextHelper.addBadText(self.character, getText("IGUI_PlayerText_VehicleLockIsBroken"))
	elseif roll < 50 and self.vehicle:isAlarmed() then
		self.vehicle:triggerAlarm()
		HaloTextHelper.addBadText(self.character, getText("IGUI_DIY_AlarmTriggered"))
	else
		HaloTextHelper.addBadText(self.character, getText("IGUI_DIY_LockResists"))
	end
	return true
end

function ISDIYForceVehicleDoor:getDuration()
	if self.character:isTimedActionInstant() then
		return 1
	end
	return math.max(120, 2 * (200 - 10 * self.character:getPerkLevel(Perks.Mechanics)))
end

function ISDIYForceVehicleDoor:new(character, vehicle, part, screwdriver)
	local o = ISBaseTimedAction.new(self, character)
	o.vehicle = vehicle
	o.part = part
	o.screwdriver = screwdriver
	o.maxTime = o:getDuration()
	return o
end
