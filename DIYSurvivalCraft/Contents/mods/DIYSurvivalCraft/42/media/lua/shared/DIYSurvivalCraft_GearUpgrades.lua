local Upgrades = {}

local KEY = "DIYGearUpgrade"

local OUTER = { "JACKET", "JACKET_BULKY", "JACKET_DOWN", "JACKET_HAT", "JACKET_HAT_BULKY", "JACKET_SUIT", "SWEATER", "SWEATER_HAT", "BOILERSUIT" }
local LEGS = { "PANTS", "PANTS_SKINNY" }
local HEAD = { "HAT", "FULL_HAT" }
local FEET = { "SHOES" }
local HANDS = { "HANDS", "HANDS_LEFT", "HANDS_RIGHT" }
local BAGS = { "BACK", "SATCHEL" }
local BLUNTS = { "BLUNT", "SMALL_BLUNT" }
local BLADES = { "AXE", "LONG_BLADE", "SMALL_BLADE" }

-- ⚠️ Pas de vitesse de course ici : en 42.23 le jeu affiche RunSpeedModifier des vêtements mais ne le lit jamais.
local STATS = { "BiteDefense", "ScratchDefense", "CombatSpeedModifier", "StompPower", "WaterResistance", "Windresistance", "Insulation", "ChanceToFall" }
local BAG_STATS = { "Capacity", "WeightReduction" }
local WEAPON_STATS = { "MinDamage", "MaxDamage", "BaseSpeed", "PushBackMod", "EnduranceMod", "ConditionLowerChance" }
-- Recalculées à chaque coup par Knox Forge dès qu'une arme est forgée, depuis une base qui contient déjà notre bonus.
local FORGE_STATS = { MinDamage = true, MaxDamage = true, EnduranceMod = true, ConditionLowerChance = true }
local INTEGER = { Capacity = true, WeightReduction = true, ConditionLowerChance = true }
local MINIMUM = { ConditionLowerChance = 1 }
local MAXIMUM = { BiteDefense = 100, ScratchDefense = 100, WaterResistance = 1, Windresistance = 1, Insulation = 1, Capacity = 50, WeightReduction = 95 }

-- level : niveau requis en Couture, ou en Entretien pour les armes. gain et gainRatio grandissent avec la qualité, cost jamais.
Upgrades.LIST = {
	{
		id = "SteelToes", level = 1, tool = "hammer", locations = { FEET },
		materials = { { "Base.ScrapMetal", 2 }, { "Base.LeatherStrips", 1 } },
		gainRatio = { StompPower = 0.5 }, cost = { CombatSpeedModifier = -0.02 },
	},
	{
		id = "Treads", level = 2, tool = "needle", locations = { FEET },
		materials = { { "Base.LeatherStrips", 2 }, { "Base.DIY_PlantFiber", 2 } },
		parkour = { fatigue = 0.15 }, costRatio = { StompPower = -0.25 },
	},
	{
		id = "KneePads", level = 3, tool = "needle", locations = { LEGS },
		materials = { { "Base.LeatherStrips", 3 }, { "Base.DIY_PlantDown", 3 } },
		parkour = { impact = 0.1, roll = 0.4 }, cost = { CombatSpeedModifier = -0.02 },
	},
	{
		id = "Padding", level = 3, tool = "needle", locations = { OUTER, LEGS },
		materials = { { "Base.LeatherStrips", 3 }, { "Base.DIY_ChitinFlake", 4 } },
		gain = { BiteDefense = 15, ScratchDefense = 25 }, cost = { CombatSpeedModifier = -0.04 },
	},
	{
		id = "Gloves", level = 2, tool = "needle", locations = { HANDS },
		materials = { { "Base.LeatherStrips", 1 }, { "Base.DIY_ChitinFlake", 2 } },
		gain = { BiteDefense = 20, ScratchDefense = 25 }, cost = { CombatSpeedModifier = -0.02 },
	},
	{
		id = "Fitted", level = 4, tool = "needle", locations = { OUTER, LEGS },
		materials = { { "Base.DIY_PlantFiber", 4 } },
		gain = { CombatSpeedModifier = 0.03 }, cost = { BiteDefense = -10, ScratchDefense = -10 },
	},
	{
		id = "Waxed", level = 0, lost = true, locations = { OUTER, LEGS, HEAD, FEET },
		materials = { { "Base.DIY_PlantWax", 2 } },
		gain = { WaterResistance = 0.4, Windresistance = 0.2 }, cost = { Insulation = 0.1 },
	},
	{
		id = "ChinStrap", level = 2, tool = "needle", locations = { HEAD },
		materials = { { "Base.LeatherStrips", 1 }, { "Base.DIY_PlantFiber", 2 } },
		gainRatio = { ChanceToFall = -1 }, cost = { CombatSpeedModifier = -0.01 },
	},
	{
		id = "Pockets", level = 2, tool = "needle", locations = { BAGS },
		materials = { { "Base.LeatherStrips", 2 }, { "Base.DIY_PlantFiber", 4 } },
		gainRatio = { Capacity = 0.2 }, cost = { WeightReduction = -5 },
	},
	{
		id = "Frame", level = 4, tool = "hammer", locations = { BAGS },
		materials = { { "Base.ScrapMetal", 2 }, { "Base.LeatherStrips", 2 } },
		gain = { WeightReduction = 5 }, cost = { Capacity = -2 },
	},
	{
		id = "Grip", level = 1, perk = "Maintenance", categories = { BLUNTS, BLADES, { "SPEAR" } },
		materials = { { "Base.LeatherStrips", 2 }, { "Base.DIY_PlantFiber", 2 } },
		gainRatio = { BaseSpeed = 0.06 }, costRatio = { PushBackMod = -0.2 },
	},
	{
		id = "Weighted", level = 2, perk = "Maintenance", tool = "hammer", categories = { BLUNTS },
		materials = { { "Base.ScrapMetal", 2 }, { "Base.LeatherStrips", 1 } },
		gainRatio = { MinDamage = 0.15, MaxDamage = 0.15, PushBackMod = 0.5 }, costRatio = { BaseSpeed = -0.08, EnduranceMod = 0.2 },
	},
	{
		id = "Serrated", level = 3, perk = "Maintenance", lost = true, categories = { BLADES },
		materials = { { "Base.DIY_AbrasivePaste", 2 } },
		gainRatio = { MinDamage = 0.2, MaxDamage = 0.2 }, costRatio = { ConditionLowerChance = -0.4 },
	},
}

local BY_ID = {}
for _, upgrade in ipairs(Upgrades.LIST) do BY_ID[upgrade.id] = upgrade end

local QUALITY_STEP = 3
local QUALITY_POWER = { [0] = 1, [1] = 1.25, [2] = 1.5 }
local QUALITY_MARK = { [0] = "", [1] = "+", [2] = "++" }

function Upgrades.skill(character, upgrade)
	return character:getPerkLevel(Perks[upgrade.perk or "Tailoring"])
end

function Upgrades.quality(character, upgrade)
	local above = Upgrades.skill(character, upgrade) - upgrade.level
	return math.max(0, math.min(2, math.floor(above / QUALITY_STEP)))
end

function Upgrades.current(item)
	local saved = item:hasModData() and item:getModData()[KEY]
	if saved then return saved.id, saved.quality end
end

function Upgrades.isImprovement(character, item, upgrade)
	local id, quality = Upgrades.current(item)
	return id ~= upgrade.id or Upgrades.quality(character, upgrade) > quality
end

local function isBag(item) return instanceof(item, "InventoryContainer") end

local function isWeapon(item) return instanceof(item, "HandWeapon") end

function Upgrades.supports(item)
	return instanceof(item, "Clothing") or isBag(item) or isWeapon(item) and not item:isRanged()
end

function Upgrades.isForged(item)
	return isWeapon(item) and item:getModData().KF_PermBase ~= nil
end

-- Knox Forge réécrit le nom des armes traitées à partir du sien : on lui passe le nôtre.
local function rename(item, name)
	local modData = item:getModData()
	if modData.KF_TreatBaseName then
		modData.KF_TreatBaseName = name
		KnoxForge.Treatments.refresh(item)
	else
		item:setName(name)
	end
end

function Upgrades.fits(item, upgrade)
	if upgrade.parkour and not KnoxParkour then return false end
	if isWeapon(item) then
		for _, group in ipairs(upgrade.categories or {}) do
			for _, name in ipairs(group) do
				if item:getScriptItem():containsWeaponCategory(WeaponCategory[name]) then return true end
			end
		end
		return false
	end
	if not upgrade.locations then return false end
	local slot = isBag(item) and item:canBeEquipped() or item:getBodyLocation()
	if upgrade.id == "ChinStrap" and instanceof(item, "Clothing") and item:getChanceToFall() <= 0 then return false end
	for _, group in ipairs(upgrade.locations) do
		for _, name in ipairs(group) do
			if slot == ItemBodyLocation[name] then return true end
		end
	end
	return false
end

-- Le jeu ne sauvegarde pas ces réglages : on repart toujours des valeurs d'origine gardées en ModData.
function Upgrades.apply(item)
	local saved = item:hasModData() and item:getModData()[KEY]
	local upgrade = saved and BY_ID[saved.id]
	if not upgrade then return false end
	local forged = Upgrades.isForged(item)
	for stat, base in pairs(saved.base) do
		local gain = (upgrade.gain and upgrade.gain[stat] or 0) + base * (upgrade.gainRatio and upgrade.gainRatio[stat] or 0)
		local value = base + gain * QUALITY_POWER[saved.quality] + (upgrade.cost and upgrade.cost[stat] or 0)
			+ base * (upgrade.costRatio and upgrade.costRatio[stat] or 0)
		if INTEGER[stat] then value = math.floor(value) end
		if not (forged and FORGE_STATS[stat]) then
			item["set" .. stat](item, math.max(MINIMUM[stat] or 0, math.min(value, math.max(MAXIMUM[stat] or value, base))))
		end
	end
	return true
end

function Upgrades.install(item, id, quality)
	local modData = item:getModData()
	local saved = modData[KEY]
	if not saved then
		saved = { name = modData.KF_TreatBaseName or item:getDisplayName(), base = {} }
		for _, stat in ipairs(isBag(item) and BAG_STATS or isWeapon(item) and WEAPON_STATS or STATS) do saved.base[stat] = item["get" .. stat](item) end
		if saved.base.MaxDamage then saved.base.MaxDamage = KnoxForge.Treatments.fullMaxDamage(item) end
		modData[KEY] = saved
	end
	saved.id, saved.quality = id, quality
	rename(item, saved.name .. " (" .. getText("IGUI_DIY_Gear_" .. id .. "_Short") .. QUALITY_MARK[quality] .. ")")
	item:setCustomName(true)
	Upgrades.apply(item)
end

function Upgrades.remove(character, item)
	local saved = item:getModData()[KEY]
	local upgrade = BY_ID[saved.id]
	for stat, base in pairs(saved.base) do item["set" .. stat](item, base) end
	rename(item, saved.name)
	item:getModData()[KEY] = nil
	if upgrade.lost then return end
	for _, material in ipairs(upgrade.materials) do
		for _ = 1, math.floor(material[2] / 2) do character:getInventory():AddItem(material[1]) end
	end
end

function Upgrades.refreshWorn(character)
	local worn = character:getWornItems()
	local changed = false
	for i = 0, worn:size() - 1 do
		local item = worn:getItemByIndex(i)
		if item and Upgrades.supports(item) and Upgrades.apply(item) then changed = true end
	end
	-- Le total de vitesse de combat est mis en cache par le moteur avant l'événement Lua.
	if changed then character:OnClothingUpdated() end
end

function Upgrades.parkourBonus(character, effect)
	local worn, bonus = character:getWornItems(), 0
	for i = 0, worn:size() - 1 do
		local item = worn:getItemByIndex(i)
		local id, quality
		if item then id, quality = Upgrades.current(item) end
		local parkour = id and BY_ID[id] and BY_ID[id].parkour
		if parkour and parkour[effect] then bonus = bonus + parkour[effect] * QUALITY_POWER[quality] end
	end
	return bonus
end

local function notBroken(item) return not item:isBroken() end

function Upgrades.findTools(character, upgrade)
	local inventory = character:getInventory()
	if upgrade.tool == "hammer" then
		local hammer = inventory:getFirstTagEvalRecurse(ItemTag.HAMMER, notBroken)
		return hammer ~= nil, nil
	elseif upgrade.tool == "needle" then
		local needle = inventory:getItemFromType("Needle", true, true) or inventory:getFirstTagRecurse(ItemTag.SEWING_NEEDLE)
		local thread = inventory:getItemFromType("Thread", true, true)
		return needle ~= nil and thread ~= nil, thread
	end
	return true, nil
end

function Upgrades.canInstall(character, item, upgrade)
	if not character:getInventory():containsRecursive(item) or item:isBroken()
		or Upgrades.skill(character, upgrade) < upgrade.level or Upgrades.isForged(item)
		or not Upgrades.isImprovement(character, item, upgrade) or not Upgrades.fits(item, upgrade)
		or not Upgrades.findTools(character, upgrade) then
		return false
	end
	for _, material in ipairs(upgrade.materials) do
		if character:getInventory():getCountTypeRecurse(material[1]) < material[2] then return false end
	end
	return true
end

function Upgrades.consume(character, upgrade)
	local _, thread = Upgrades.findTools(character, upgrade)
	if thread then thread:UseAndSync() end
	for _, material in ipairs(upgrade.materials) do
		local found = character:getInventory():getSomeTypeRecurse(material[1], material[2])
		for i = 0, found:size() - 1 do
			local item = found:get(i)
			item:getContainer():Remove(item)
		end
	end
end

Events.OnClothingUpdated.Add(function(character)
	if instanceof(character, "IsoPlayer") then Upgrades.refreshWorn(character) end
end)
local function refreshHeld(_, item)
	if item and Upgrades.supports(item) then Upgrades.apply(item) end
end

Events.OnEquipPrimary.Add(refreshHeld)
Events.OnEquipSecondary.Add(refreshHeld)
Events.OnCreatePlayer.Add(function(_, player)
	Upgrades.refreshWorn(player)
	refreshHeld(player, player:getPrimaryHandItem())
	refreshHeld(player, player:getSecondaryHandItem())
end)

Events.OnInitGlobalModData.Add(function()
	if KnoxParkour then KnoxParkour.gearBonus = Upgrades.parkourBonus end
end)

-- Customizable Containers remet la capacité des sacs à sa valeur à chaque mouvement d'inventaire.
Events.OnInitGlobalModData.Add(function()
	local original = CCApplyContainerItemInstanceStats
	if not original then return end
	function CCApplyContainerItemInstanceStats(item)
		local applied = original(item)
		if item and isBag(item) then Upgrades.apply(item) end
		return applied
	end
end)

return Upgrades
