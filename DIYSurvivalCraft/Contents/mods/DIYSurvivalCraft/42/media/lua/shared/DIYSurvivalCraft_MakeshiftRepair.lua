local Upgrades = require "DIYSurvivalCraft_GearUpgrades"

local Repair = {}

-- Seulement ce que le jeu ne sait pas réparer : le reste a déjà ses recettes à la colle et au ruban.
local SEW = {
	id = "Sew", perk = "Tailoring", tool = "needle", glue = 2, materials = { { "Base.LeatherStrips", 1 } },
}
local BRACE = {
	id = "Brace", perk = "Maintenance", tool = "hammer", glue = 2, materials = { { "Base.ScrapMetal", 1 }, { "Base.LeatherStrips", 1 } },
}
local SEWN_LOCATIONS = { "SHOES", "HAT", "FULL_HAT", "HANDS", "HANDS_LEFT", "HANDS_RIGHT" }

function Repair.methodFor(item)
	if item:getCondition() >= item:getConditionMax() then return nil end
	if instanceof(item, "Clothing") then
		for _, name in ipairs(SEWN_LOCATIONS) do
			if item:getBodyLocation() == ItemBodyLocation[name] then return SEW end
		end
	elseif instanceof(item, "HandWeapon") and not item:isRanged() and item:getConditionMax() > 1
		and not item:hasTag(ItemTag.REPAIR_WITH_GLUE) and not item:hasTag(ItemTag.REPAIR_WITH_TAPE)
		and not item:hasTag(ItemTag.REPAIR_WITH_EPOXY) then
		return BRACE
	end
	return nil
end

-- Rend la part de l'usure effacée et le risque d'échec, sur 100.
function Repair.odds(character, item, method)
	local skill, times = Upgrades.skill(character, method), item:getHaveBeenRepaired()
	return math.min(75, 40 + 5 * skill) / (times + 1), math.max(0, math.min(90, 25 - 5 * skill + 5 * times))
end

function Repair.canRepair(character, item, method)
	local inventory = character:getInventory()
	if not method or not inventory:containsRecursive(item) or not Upgrades.findTools(character, method)
		or inventory:getUsesTypeRecurse("Base.Glue") < method.glue then
		return false
	end
	for _, material in ipairs(method.materials) do
		if inventory:getCountTypeRecurse(material[1]) < material[2] then return false end
	end
	return true
end

function Repair.perform(character, item, method)
	local recovered, risk = Repair.odds(character, item, method)
	Upgrades.consume(character, method)
	for _ = 1, method.glue do
		character:getInventory():getFirstTypeRecurse("Base.Glue"):UseAndSync()
	end
	local condition = item:getCondition()
	if ZombRand(100) < risk then
		-- Un raté abîme l'objet mais ne le détruit jamais.
		if condition > 1 then item:setConditionNoSound(condition - 1) end
		return false
	end
	local missing = item:getConditionMax() - condition
	item:setConditionNoSound(condition + math.max(1, math.floor(missing * recovered / 100 + 0.5)))
	item:setHaveBeenRepaired(item:getHaveBeenRepaired() + 1)
	return true
end

return Repair
