require "ISUI/ISInventoryPane"
require "TimedActions/ISDIYUpgradeGear"
require "TimedActions/ISDIYMakeshiftRepair"
local Upgrades = require "DIYSurvivalCraft_GearUpgrades"
local Repair = require "DIYSurvivalCraft_MakeshiftRepair"

local function colored(ok, text)
	return (ok and " <RGB:0.6,1,0.6> " or " <RGB:1,0.5,0.5> ") .. text .. " <LINE> "
end

local function describeNeeds(playerObj, needs)
	local text = ""
	for _, material in ipairs(needs.materials) do
		local owned = playerObj:getInventory():getCountTypeRecurse(material[1])
		text = text .. colored(owned >= material[2], getItemNameFromFullType(material[1]) .. " : " .. owned .. "/" .. material[2])
	end
	if needs.tool then
		text = text .. colored(Upgrades.findTools(playerObj, needs), getText("Tooltip_DIY_Gear_Tool_" .. needs.tool))
	end
	return text
end

local function setTooltip(option, label, description)
	local tooltip = ISToolTip:new()
	tooltip:initialise()
	tooltip:setVisible(false)
	tooltip:setName(label)
	tooltip.description = description
	option.toolTip = tooltip
end

local function describe(playerObj, item, upgrade)
	local text = getText("Tooltip_DIY_Gear_" .. upgrade.id) .. " <LINE> <LINE> "
	local skill = Upgrades.skill(playerObj, upgrade)
	text = text .. colored(skill >= upgrade.level, getText("Tooltip_DIY_Gear_Level_" .. (upgrade.perk or "Tailoring")) .. " : " .. skill .. "/" .. upgrade.level)
	if skill >= upgrade.level then
		text = text .. " <RGB:1,1,1> " .. getText("Tooltip_DIY_Gear_Quality" .. Upgrades.quality(playerObj, upgrade)) .. " <LINE> "
	end
	text = text .. describeNeeds(playerObj, upgrade)
	if Upgrades.isForged(item) then
		text = text .. colored(false, getText("Tooltip_DIY_Gear_Forged"))
	elseif Upgrades.current(item) then
		text = text .. " <RGB:1,1,1> <LINE> " .. getText("Tooltip_DIY_Gear_Replace")
	end
	return text
end

local function onUpgrade(playerObj, item, upgrade)
	ISTimedActionQueue.add(ISDIYUpgradeGear:new(playerObj, item, upgrade))
end

local function addRepairOption(playerObj, context, item)
	local method = Repair.methodFor(item)
	if not method then return end
	local label = getText("ContextMenu_DIY_Repair")
	local option = context:addOption(label, playerObj, function()
		ISTimedActionQueue.add(ISDIYMakeshiftRepair:new(playerObj, item, method))
	end)
	option.notAvailable = not Repair.canRepair(playerObj, item, method)
	local recovered, risk = Repair.odds(playerObj, item, method)
	local glue = playerObj:getInventory():getUsesTypeRecurse("Base.Glue")
	setTooltip(option, label, getText("Tooltip_DIY_Repair_Recovered") .. " : " .. math.floor(recovered) .. "/100 <LINE> "
		.. getText("Tooltip_DIY_Repair_Risk") .. " : " .. math.floor(risk) .. "/100 <LINE> <LINE> "
		.. colored(glue >= method.glue, getItemNameFromFullType("Base.Glue") .. " : " .. glue .. "/" .. method.glue)
		.. describeNeeds(playerObj, method))
end

Events.OnFillInventoryObjectContextMenu.Add(function(player, context, items)
	-- shortcut: solo seulement, les réglages ne sont pas envoyés aux autres joueurs
	if isClient() then return end
	local item = ISInventoryPane.getActualItems(items)[1]
	local playerObj = getSpecificPlayer(player)
	if not item or not Upgrades.supports(item)
		or not playerObj:getInventory():containsRecursive(item) then
		return
	end
	addRepairOption(playerObj, context, item)
	if item:isBroken() then return end
	local menu
	local function submenu()
		if not menu then
			local parent = context:addOption(getText("ContextMenu_DIY_Gear"))
			menu = ISContextMenu:getNew(context)
			context:addSubMenu(parent, menu)
		end
		return menu
	end
	for _, upgrade in ipairs(Upgrades.LIST) do
		if Upgrades.isImprovement(playerObj, item, upgrade) and Upgrades.fits(item, upgrade) then
			local label = getText("ContextMenu_DIY_Gear_" .. upgrade.id)
			local option = submenu():addOption(label, playerObj, onUpgrade, item, upgrade)
			option.notAvailable = not Upgrades.canInstall(playerObj, item, upgrade)
			setTooltip(option, label, describe(playerObj, item, upgrade))
		end
	end
	if Upgrades.current(item) and not Upgrades.isForged(item) then
		submenu():addOption(getText("ContextMenu_DIY_Gear_Remove"), playerObj, onUpgrade, item)
	end
end)

return { describeNeeds = describeNeeds, setTooltip = setTooltip }
