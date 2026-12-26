package.path = arg[1] .. "/shared/?.lua;" .. package.path
local events = {}
Events = setmetatable({}, { __index = function(_, name) return { Add = function(fn) local before = events[name] events[name] = before and function(...) before(...) fn(...) end or fn end } end })
ItemBodyLocation = setmetatable({}, { __index = function(_, name) return name end })
ItemTag = { HAMMER = "hammer", SEWING_NEEDLE = "needle" }
Perks = {}
function getText(key) return key end
function addXp() end
function instanceof(object, class) return object.class == class end
package.loaded["TimedActions/ISBaseTimedAction"] = true
ISBaseTimedAction = { derive = function(parent) local c = setmetatable({}, { __index = parent }) c.__index = c return c end, new = function(c, chr) return setmetatable({ character = chr }, c) end }

local DEFAULTS = { BiteDefense = 20, ScratchDefense = 40, CombatSpeedModifier = 0.95, StompPower = 2, WaterResistance = 0.8, Windresistance = 0.1, Insulation = 0.3, ChanceToFall = 60 }
local function clothing(location, modData, name)
	local item, stats = { class = "Clothing" }, {}
	for stat, value in pairs(DEFAULTS) do
		stats[stat] = value
		item["get" .. stat] = function() return stats[stat] end
		item["set" .. stat] = function(_, new) stats[stat] = new end
	end
	item.stats, item.modData, item.name = stats, modData or {}, name or "Veste"
	function item:hasModData() return next(self.modData) ~= nil end
	function item:getModData() return self.modData end
	function item:getDisplayName() return self.name end
	function item:setName(new) self.name = new end
	function item:setCustomName() end
	function item:isBroken() return false end
	function item:getBodyLocation() return location end
	return item
end
local function near(a, b) assert(math.abs(a - b) < 1e-9, a .. " ~= " .. b) end

local worn, stock, updates, threadUses, hasNeedle, tailoring = {}, {}, 0, 0, true, 2
local inventory = {
	containsRecursive = function() return true end,
	AddItem = function(_, name) stock[name] = (stock[name] or 0) + 1 end,
	getItemFromType = function(_, name) if name == "Thread" then return { UseAndSync = function() threadUses = threadUses + 1 end } end end,
	getFirstTagRecurse = function() return hasNeedle and {} or nil end,
	getFirstTagEvalRecurse = function() return nil end,
	getCountTypeRecurse = function(_, name) return stock[name] or 0 end,
	getSomeTypeRecurse = function(_, name, count)
		return { size = function() return count end, get = function()
			return { getContainer = function() return { Remove = function() stock[name] = stock[name] - 1 end } end }
		end }
	end,
}
local player = {
	class = "IsoPlayer", getInventory = function() return inventory end, isTimedActionInstant = function() return true end,
	getWornItems = function() return { size = function() return #worn end, getItemByIndex = function(_, i) return worn[i + 1] end } end,
	getPrimaryHandItem = function() end, getSecondaryHandItem = function() end,
	getPerkLevel = function() return tailoring end,
	OnClothingUpdated = function() updates = updates + 1 end,
}

local Upgrades = require "DIYSurvivalCraft_GearUpgrades"
require "TimedActions/ISDIYUpgradeGear"
local by = {}
for _, upgrade in ipairs(Upgrades.LIST) do by[upgrade.id] = upgrade end

local jacket = clothing("JACKET")
worn = { jacket }
assert(not Upgrades.canInstall(player, jacket, by.Padding), "matériaux absents")
stock = { ["Base.LeatherStrips"] = 5, ["Base.DIY_ChitinFlake"] = 4, ["Base.DIY_PlantFiber"] = 4 }
hasNeedle = false assert(not Upgrades.canInstall(player, jacket, by.Padding), "aiguille absente") hasNeedle = true
assert(not Upgrades.canInstall(player, jacket, by.Padding), "Couture 3 requise") tailoring = 3
local action = ISDIYUpgradeGear:new(player, jacket, by.Padding)
assert(action:isValid()) action:complete()
assert(stock["Base.LeatherStrips"] == 2 and stock["Base.DIY_ChitinFlake"] == 0 and threadUses == 1 and updates == 1)
near(jacket.stats.BiteDefense, 35) near(jacket.stats.CombatSpeedModifier, 0.91)
events.OnClothingUpdated(player) near(jacket.stats.BiteDefense, 35)
stock["Base.LeatherStrips"], stock["Base.DIY_ChitinFlake"] = 9, 9
assert(not action:isValid(), "pas deux fois la même à qualité égale")
tailoring = 6 assert(action:isValid(), "refaire en mieux") action:complete()
near(jacket.stats.BiteDefense, 38.75) near(jacket.stats.CombatSpeedModifier, 0.91)
assert(jacket.name == "Veste (IGUI_DIY_Gear_Padding_Short+)", jacket.name)
tailoring = 10 assert(Upgrades.quality(player, by.Padding) == 2 and Upgrades.quality(player, by.Waxed) == 2) tailoring = 4

local reloaded = clothing("JACKET", jacket.modData, jacket.name)
worn = { reloaded } events.OnCreatePlayer(0, player)
near(reloaded.stats.BiteDefense, 38.75)

ISDIYUpgradeGear:new(player, reloaded, by.Fitted):complete()
near(reloaded.stats.BiteDefense, 10) near(reloaded.stats.CombatSpeedModifier, 0.98)
assert(reloaded.name == "Veste (IGUI_DIY_Gear_Fitted_Short)", reloaded.name)

Upgrades.install(reloaded, "Waxed", 0) near(reloaded.stats.WaterResistance, 1) near(reloaded.stats.BiteDefense, 20)
local shoes = clothing("SHOES") Upgrades.install(shoes, "SteelToes", 2) near(shoes.stats.StompPower, 3.5)
assert(Upgrades.fits(shoes, by.Waxed) and not Upgrades.fits(shoes, by.Padding))
local hat = clothing("HAT") assert(Upgrades.fits(hat, by.ChinStrap)) Upgrades.install(hat, "ChinStrap", 1) near(hat.stats.ChanceToFall, 0)
assert(Upgrades.fits(clothing("PANTS"), by.Fitted) and not Upgrades.fits(clothing("TSHIRT"), by.Fitted))
local gloves = clothing("HANDS") assert(Upgrades.fits(gloves, by.Gloves) and not Upgrades.fits(gloves, by.Padding))
Upgrades.install(gloves, "Gloves", 0) near(gloves.stats.BiteDefense, 40) near(gloves.stats.CombatSpeedModifier, 0.93)
assert(Upgrades.fits(clothing("PANTS"), by.Padding) and not Upgrades.fits(jacket, by.Gloves))
local plain = clothing("JACKET") assert(not Upgrades.apply(plain)) near(plain.stats.BiteDefense, 20)

local trousers = clothing("PANTS")
assert(not Upgrades.fits(shoes, by.Treads) and not Upgrades.fits(trousers, by.KneePads), "sans KnoxParkour")
KnoxParkour = {} events.OnInitGlobalModData()
assert(Upgrades.fits(shoes, by.Treads) and Upgrades.fits(trousers, by.KneePads) and not Upgrades.fits(jacket, by.KneePads))
worn = { shoes, nil, trousers, plain } near(KnoxParkour.gearBonus(player, "fatigue"), 0)
Upgrades.install(shoes, "Treads", 2) near(shoes.stats.StompPower, 1.5) near(KnoxParkour.gearBonus(player, "fatigue"), 0.225)
Upgrades.install(trousers, "KneePads", 0) near(KnoxParkour.gearBonus(player, "roll"), 0.4) near(KnoxParkour.gearBonus(player, "impact"), 0.1)

local function bag(slot)
	local b = clothing(nil, nil, "Sac")
	b.class, b.stats.Capacity, b.stats.WeightReduction = "InventoryContainer", 20, 85
	for _, stat in ipairs({ "Capacity", "WeightReduction" }) do
		b["get" .. stat] = function() return b.stats[stat] end
		b["set" .. stat] = function(_, new) b.stats[stat] = new end
	end
	b.getChanceToFall = nil
	function b:canBeEquipped() return slot end
	return b
end
local pack = bag("BACK")
for _, upgrade in ipairs(Upgrades.LIST) do assert(Upgrades.fits(pack, upgrade) == (upgrade.id == "Pockets" or upgrade.id == "Frame"), upgrade.id) end
assert(not Upgrades.fits(bag(nil), by.Frame), "sac à main non équipable")
function CCApplyContainerItemInstanceStats(item) item.stats.Capacity = 20 return true end
events.OnInitGlobalModData()
Upgrades.install(pack, "Pockets", 1) near(pack.stats.Capacity, 25) near(pack.stats.WeightReduction, 80)
assert(CCApplyContainerItemInstanceStats(pack)) near(pack.stats.Capacity, 25)
CCApplyContainerItemInstanceStats(bag("BACK"))
stock = {}
ISDIYUpgradeGear:new(player, pack):complete()
near(pack.stats.Capacity, 20) near(pack.stats.WeightReduction, 85)
assert(pack.name == "Sac" and not Upgrades.current(pack) and stock["Base.LeatherStrips"] == 1 and stock["Base.DIY_PlantFiber"] == 2)
assert(not ISDIYUpgradeGear:new(player, pack):isValid())
Upgrades.install(pack, "Frame", 2) near(pack.stats.WeightReduction, 92) near(pack.stats.Capacity, 18)
Upgrades.remove(player, reloaded) near(reloaded.stats.BiteDefense, 20) assert(not stock["Base.DIY_PlantWax"], "cire perdue")

WeaponCategory = setmetatable({}, { __index = function(_, name) return name end })
local function weapon(category, modData)
	local w = clothing(nil, modData, "Batte")
	w.class, w.stats = "HandWeapon", {}
	for stat, value in pairs({ MinDamage = 1, MaxDamage = 2, BaseSpeed = 1, PushBackMod = 0.5, EnduranceMod = 1, ConditionLowerChance = 10 }) do
		w.stats[stat] = value
		w["get" .. stat] = function() return w.stats[stat] end
		w["set" .. stat] = function(_, new) w.stats[stat] = new end
	end
	w.sharpness = 1
	function w:getSharpnessMultiplier() return (self.sharpness + 1) / 2 end
	function w:getMaxDamage() return self.stats.MinDamage + (self.stats.MaxDamage - self.stats.MinDamage) * self:getSharpnessMultiplier() end
	function w:isRanged() return category == "GUN" end
	function w:getScriptItem() return { containsWeaponCategory = function(_, name) return name == category end } end
	return w
end
KnoxForge = { TreatData = { Coats = {}, Perms = { { id = "Gem", name = "Gem", params = { damage = 2 } } } } }
dofile("../KnoxForge/Contents/mods/KnoxForge/42/media/lua/shared/KnoxForge_Treatments.lua")
tailoring = 2
local bat = weapon("BLUNT")
assert(not Upgrades.supports(weapon("GUN")) and Upgrades.supports(bat))
assert(Upgrades.fits(bat, by.Grip) and Upgrades.fits(bat, by.Weighted) and not Upgrades.fits(bat, by.Serrated) and not Upgrades.fits(bat, by.Waxed))
assert(not Upgrades.fits(weapon("UNARMED"), by.Grip) and not Upgrades.fits(jacket, by.Grip))
stock = { ["Base.ScrapMetal"] = 2, ["Base.LeatherStrips"] = 1 }
inventory.getFirstTagEvalRecurse = function() return {} end
local lest = ISDIYUpgradeGear:new(player, bat, by.Weighted)
assert(lest:isValid()) lest:complete()
near(bat.stats.MaxDamage, 2.3) near(bat.stats.PushBackMod, 0.75) near(bat.stats.BaseSpeed, 0.92) near(bat.stats.EnduranceMod, 1.2)

local dull = weapon("AXE") dull.sharpness = 0
near(dull:getMaxDamage(), 1.5)
Upgrades.install(dull, "Grip", 0) near(dull.stats.MaxDamage, 2)
Upgrades.remove(player, dull) near(dull.stats.MaxDamage, 2)

local gemmed = weapon("AXE") gemmed.sharpness = 0
gemmed.modData.KF_Perm = { Gem = true }
assert(KnoxForge.Treatments.reapplyPerms(gemmed)) near(gemmed.stats.MaxDamage, 4) near(gemmed.stats.MinDamage, 2)
KnoxForge.Treatments.reapplyPerms(gemmed) near(gemmed.stats.MaxDamage, 4)

local offhand = weapon("BLUNT", bat.modData)
events.OnEquipSecondary(player, offhand) near(offhand.stats.PushBackMod, 0.75)
local loaded = weapon("BLUNT", bat.modData)
events.OnEquipPrimary(player, loaded) near(loaded.stats.PushBackMod, 0.75) near(loaded.stats.MaxDamage, 2.3)
events.OnEquipPrimary(player, nil)
loaded.modData.KF_PermBase = { dmgMax = 2.3 }
loaded.stats.MaxDamage = 2.645 Upgrades.apply(loaded)
near(loaded.stats.MaxDamage, 2.645) near(loaded.stats.PushBackMod, 0.75)
stock["Base.LeatherStrips"], stock["Base.DIY_PlantFiber"] = 9, 9
assert(not Upgrades.canInstall(player, loaded, by.Grip) and not ISDIYUpgradeGear:new(player, loaded):isValid(), "arme forgée")

local knife, refreshed = weapon("SMALL_BLADE", { KF_TreatBaseName = "Couteau" }), 0
KnoxForge.Treatments.refresh = function() refreshed = refreshed + 1 end
knife.stats.ConditionLowerChance = 1
Upgrades.install(knife, "Serrated", 0) near(knife.stats.MaxDamage, 2.4) near(knife.stats.ConditionLowerChance, 1)
assert(knife.modData.KF_TreatBaseName == "Couteau (IGUI_DIY_Gear_Serrated_Short)" and refreshed == 1)
Upgrades.remove(player, knife) assert(knife.modData.KF_TreatBaseName == "Couteau") near(knife.stats.MaxDamage, 2)

local Repair = require "DIYSurvivalCraft_MakeshiftRepair"
require "TimedActions/ISDIYMakeshiftRepair"
HaloTextHelper = { addGoodText = function() end, addBadText = function() end }
ItemTag.REPAIR_WITH_GLUE, ItemTag.REPAIR_WITH_TAPE, ItemTag.REPAIR_WITH_EPOXY = "colle", "ruban", "epoxy"
local glue, roll = 5, 99
function ZombRand() return roll end
inventory.getUsesTypeRecurse = function() return glue end
inventory.getFirstTypeRecurse = function() return { UseAndSync = function() glue = glue - 1 end } end
local function worn10(item, condition, tag)
	item.condition, item.times = condition, 0
	function item:getCondition() return self.condition end
	function item:getConditionMax() return 10 end
	function item:setConditionNoSound(value) self.condition = value end
	function item:getHaveBeenRepaired() return self.times end
	function item:setHaveBeenRepaired(value) self.times = value end
	function item:hasTag(other) return other == tag end
	return item
end
assert(not Repair.methodFor(worn10(clothing("SHOES"), 10)), "déjà en bon état")
assert(not Repair.methodFor(worn10(clothing("JACKET"), 2)), "les vestes se rapiècent déjà")
assert(not Repair.methodFor(worn10(weapon("BLUNT"), 2, "ruban")), "le jeu répare déjà cette arme")
assert(not Repair.methodFor(worn10(weapon("GUN"), 2)))
tailoring = 2
local boots = worn10(clothing("SHOES"), 0)
stock = { ["Base.LeatherStrips"] = 2, ["Base.ScrapMetal"] = 1 }
local fix = ISDIYMakeshiftRepair:new(player, boots, Repair.methodFor(boots))
assert(fix:isValid()) fix:complete()
assert(boots.condition == 5 and boots.times == 1 and glue == 3 and stock["Base.LeatherStrips"] == 1)
local axe = worn10(weapon("AXE"), 1) roll = 0
local brace = ISDIYMakeshiftRepair:new(player, axe, Repair.methodFor(axe))
assert(brace:isValid()) brace:complete()
assert(axe.condition == 1 and axe.times == 0 and glue == 1, "un raté ne détruit pas")
assert(not brace:isValid(), "plus assez de colle")
axe.times = 1 local recovered = Repair.odds(player, axe, Repair.methodFor(axe)) near(recovered, 25)
print("améliorations OK")
