require "TimedActions/ISBaseTimedAction"
local Upgrades = require "DIYSurvivalCraft_GearUpgrades"

ISDIYUpgradeGear = ISBaseTimedAction:derive("ISDIYUpgradeGear")

function ISDIYUpgradeGear:isValid()
	if not self.upgrade then
		return Upgrades.current(self.item) ~= nil and not Upgrades.isForged(self.item) and self.character:getInventory():containsRecursive(self.item)
	end
	return Upgrades.canInstall(self.character, self.item, self.upgrade)
end

function ISDIYUpgradeGear:start()
	if not self.upgrade or self.upgrade.tool == "needle" then
		self:setActionAnim("SewingCloth")
		self.sound = self.character:playSound("Sewing")
	else
		self:setActionAnim("Craft")
	end
end

function ISDIYUpgradeGear:stopSound()
	if self.sound and self.character:getEmitter():isPlaying(self.sound) then
		self.character:stopOrTriggerSound(self.sound)
	end
end

function ISDIYUpgradeGear:stop()
	self:stopSound()
	ISBaseTimedAction.stop(self)
end

function ISDIYUpgradeGear:perform()
	self:stopSound()
	ISBaseTimedAction.perform(self)
end

function ISDIYUpgradeGear:complete()
	if not self.upgrade then
		Upgrades.remove(self.character, self.item)
		self.character:OnClothingUpdated()
		return true
	end
	Upgrades.consume(self.character, self.upgrade)
	Upgrades.install(self.item, self.upgrade.id, Upgrades.quality(self.character, self.upgrade))
	Upgrades.refreshWorn(self.character)
	addXp(self.character, Perks[self.upgrade.perk or "Tailoring"], 5)
	return true
end

function ISDIYUpgradeGear:getDuration()
	if self.character:isTimedActionInstant() then return 1 end
	return 300 - 12 * (self.upgrade and Upgrades.skill(self.character, self.upgrade) or 0)
end

-- Sans upgrade, l'action retire l'amélioration en place.
function ISDIYUpgradeGear:new(character, item, upgrade)
	local o = ISBaseTimedAction.new(self, character)
	o.item = item
	o.upgrade = upgrade
	o.maxTime = o:getDuration()
	return o
end
