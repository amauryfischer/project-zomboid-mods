require "TimedActions/ISBaseTimedAction"

ISDIYHomeAction = ISBaseTimedAction:derive("ISDIYHomeAction")

function ISDIYHomeAction:isValid() return self.check() end

function ISDIYHomeAction:start()
	if self.hammer then
		self:setActionAnim("Build")
		self:setOverrideHandModels(self.hammer, nil)
		self.sound = self.character:playSound("Hammering")
		addSound(self.character, self.character:getX(), self.character:getY(), self.character:getZ(), 15, 15)
	else
		self:setActionAnim("Loot")
		self.character:SetVariable("LootPosition", "Low")
	end
end

function ISDIYHomeAction:update() self.character:faceLocation(self.square:getX(), self.square:getY()) end

function ISDIYHomeAction:stopSound()
	if self.sound then self.character:stopOrTriggerSound(self.sound) end
end

function ISDIYHomeAction:stop()
	self:stopSound()
	ISBaseTimedAction.stop(self)
end

function ISDIYHomeAction:perform()
	self:stopSound()
	ISBaseTimedAction.perform(self)
end

function ISDIYHomeAction:complete()
	self.work()
	return true
end

function ISDIYHomeAction:new(character, square, duration, check, work, hammer)
	local o = ISBaseTimedAction.new(self, character)
	o.square, o.check, o.work, o.hammer = square, check, work, hammer
	o.maxTime = character:isTimedActionInstant() and 1 or duration
	return o
end
