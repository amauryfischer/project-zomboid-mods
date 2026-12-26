require "TimedActions/ISBaseTimedAction"

ISDIYScrewdriverHotwire = ISBaseTimedAction:derive("ISDIYScrewdriverHotwire")

local function screwdriverUsable(character, screwdriver)
	return screwdriver ~= nil
		and not screwdriver:isBroken()
		and character:getInventory():containsRecursive(screwdriver)
end

local function successChance(character)
	local chance = 0.3
		+ 0.15 * character:getPerkLevel(Perks.Mechanics)
		+ 0.1 * character:getPerkLevel(Perks.Electricity)
	if character:hasTrait(CharacterTrait.BURGLAR) then
		chance = chance + 0.2
	end
	return math.min(chance, 0.9)
end

function ISDIYScrewdriverHotwire:isValid()
	local vehicle = self.character:getVehicle()
	return vehicle ~= nil
		and vehicle == self.vehicle
		and vehicle:isDriver(self.character)
		and not vehicle:isHotwired()
		and not vehicle:isHotwiredBroken()
		and screwdriverUsable(self.character, self.screwdriver)
end

function ISDIYScrewdriverHotwire:update()
	self.character:setMetabolicTarget(Metabolics.HeavyDomestic)
end

function ISDIYScrewdriverHotwire:start()
	self.sound = self.character:getEmitter():playSound("VehicleHotwireStart")
end

function ISDIYScrewdriverHotwire:stop()
	self:stopSound()
	ISBaseTimedAction.stop(self)
end

function ISDIYScrewdriverHotwire:perform()
	self:stopSound()
	ISBaseTimedAction.perform(self)
end

function ISDIYScrewdriverHotwire:stopSound()
	if self.sound and self.character:getEmitter():isPlaying(self.sound) then
		self.character:stopOrTriggerSound(self.sound)
	end
end

function ISDIYScrewdriverHotwire:wearScrewdriver()
	local condition = self.screwdriver:getCondition()
	if condition > 0 then
		self.screwdriver:setCondition(condition - 1)
	end
end

function ISDIYScrewdriverHotwire:complete()
	local vehicle = self.vehicle
	if ZombRandFloat(0, 1) < successChance(self.character) then
		-- setHotwired n'est appelé nulle part en Lua vanilla : repli sur le jet Java à niveau 10
		pcall(vehicle.setHotwired, vehicle, true)
		if not vehicle:isHotwired() then
			vehicle:tryHotwire(10)
		end
		if vehicle:isHotwired() then
			HaloTextHelper.addGoodText(self.character, getText("IGUI_DIY_HotwireDone"))
		else
			HaloTextHelper.addBadText(self.character, getText("IGUI_DIY_HotwireSlip"))
		end
		return true
	end

	self:wearScrewdriver()
	local roll = ZombRand(100)
	if roll < 30 and vehicle:isAlarmed() then
		vehicle:triggerAlarm()
		HaloTextHelper.addBadText(self.character, getText("IGUI_DIY_AlarmTriggered"))
		return true
	end
	if roll >= 30 and roll < 40 then
		pcall(vehicle.setHotwiredBroken, vehicle, true)
		if vehicle:isHotwiredBroken() then
			HaloTextHelper.addBadText(self.character, getText("IGUI_DIY_HotwireBurnt"))
			return true
		end
	end
	HaloTextHelper.addBadText(self.character, getText("IGUI_DIY_HotwireSlip"))
	return true
end

function ISDIYScrewdriverHotwire:getDuration()
	if self.character:isTimedActionInstant() then
		return 1
	end
	return 2 * (200 - 3 * self.character:getPerkLevel(Perks.Electricity))
end

function ISDIYScrewdriverHotwire:new(character, vehicle, screwdriver)
	local o = ISBaseTimedAction.new(self, character)
	o.vehicle = vehicle
	o.screwdriver = screwdriver
	o.stopOnWalk = false
	o.stopOnRun = false
	o.maxTime = o:getDuration()
	return o
end
