require "TimedActions/ISDIYUpgradeGear"
local Upgrades = require "DIYSurvivalCraft_GearUpgrades"
local Repair = require "DIYSurvivalCraft_MakeshiftRepair"

ISDIYMakeshiftRepair = ISDIYUpgradeGear:derive("ISDIYMakeshiftRepair")

function ISDIYMakeshiftRepair:isValid()
	return Repair.methodFor(self.item) == self.upgrade and Repair.canRepair(self.character, self.item, self.upgrade)
end

function ISDIYMakeshiftRepair:complete()
	if Repair.perform(self.character, self.item, self.upgrade) then
		HaloTextHelper.addGoodText(self.character, getText("IGUI_DIY_Repair_Done"))
	else
		HaloTextHelper.addBadText(self.character, getText("IGUI_DIY_Repair_Failed"))
	end
	Upgrades.refreshWorn(self.character)
	addXp(self.character, Perks[self.upgrade.perk], 5)
	return true
end
