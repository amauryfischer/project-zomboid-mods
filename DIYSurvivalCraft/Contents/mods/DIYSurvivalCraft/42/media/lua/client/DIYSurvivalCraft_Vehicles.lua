require "Vehicles/ISUI/ISVehicleMenu"
require "TimedActions/ISDIYForceVehicleDoor"
require "TimedActions/ISDIYScrewdriverHotwire"

local MIN_MECHANICS = 1
local DOOR_TEXTURE = "media/ui/vehicles/vehicle_lockdoors.png"
local HOTWIRE_ON_TEXTURE = "media/ui/vehicles/vehicle_ignitionON.png"
local HOTWIRE_OFF_TEXTURE = "media/ui/vehicles/vehicle_ignitionOFF.png"

local function predicateNotBroken(item)
	return not item:isBroken()
end

local function usableScrewdriver(playerObj)
	if playerObj:getPerkLevel(Perks.Mechanics) < MIN_MECHANICS then
		return nil
	end
	return playerObj:getInventory():getFirstTagEvalRecurse(ItemTag.SCREWDRIVER, predicateNotBroken)
end

-- Avec la clé, le vanilla propose déjà le déverrouillage : rien à forcer
local function lockedDoorPart(playerObj, vehicle)
	local part = vehicle:getUseablePart(playerObj)
	if not part or not part:getDoor() or not part:getInventoryItem() then
		return nil
	end
	local door = part:getDoor()
	if not door:isLocked() or door:isLockBroken() then
		return nil
	end
	if vehicle:canUnlockDoor(part, playerObj) then
		return nil
	end
	return part
end

-- Conditions vanilla de « faire les fils » sans la compétence, plus le contact non grillé
local function canScrewdriverHotwire(playerObj, vehicle)
	return vehicle:isDriver(playerObj)
		and not vehicle:isHotwired()
		and not vehicle:isHotwiredBroken()
		and not vehicle:isEngineStarted()
		and not vehicle:isEngineRunning()
		and not SandboxVars.VehicleEasyUse
		and not vehicle:isKeysInIgnition()
		and not playerObj:getInventory():haveThisKeyId(vehicle:getKeyId())
end

local function onForceDoor(playerObj, vehicle, part, screwdriver)
	ISTimedActionQueue.add(ISDIYForceVehicleDoor:new(playerObj, vehicle, part, screwdriver))
end

local function onHotwire(playerObj, vehicle, screwdriver)
	ISTimedActionQueue.add(ISDIYScrewdriverHotwire:new(playerObj, vehicle, screwdriver))
end

-- showRadialMenu rend la main sans toucher au menu quand le jeu est en pause :
-- un menu déjà affiché porte alors déjà notre tranche
local function hasSlice(menu, text)
	for _, slice in ipairs(menu.slices) do
		if slice.text == text then
			return true
		end
	end
	return false
end

local function addDoorSlice(menu, playerObj)
	local vehicle = ISVehicleMenu.getVehicleToInteractWith(playerObj)
	if not vehicle then return end
	local part = lockedDoorPart(playerObj, vehicle)
	if not part then return end
	local label = getText("ContextMenu_DIY_ForceDoor")
	local needLabel = getText("ContextMenu_DIY_ForceDoorNeed")
	if hasSlice(menu, label) or hasSlice(menu, needLabel) then return end
	local screwdriver = usableScrewdriver(playerObj)
	if screwdriver then
		menu:addSlice(label, getTexture(DOOR_TEXTURE), onForceDoor, playerObj, vehicle, part, screwdriver)
	else
		menu:addSlice(needLabel, getTexture(DOOR_TEXTURE), nil, playerObj)
	end
end

local function addHotwireSlice(menu, playerObj, vehicle)
	if not canScrewdriverHotwire(playerObj, vehicle) then return end
	local label = getText("ContextMenu_DIY_Hotwire")
	local needLabel = getText("ContextMenu_DIY_HotwireNeed")
	if hasSlice(menu, label) or hasSlice(menu, needLabel) then return end
	local screwdriver = usableScrewdriver(playerObj)
	if screwdriver then
		menu:addSlice(label, getTexture(HOTWIRE_ON_TEXTURE), onHotwire, playerObj, vehicle, screwdriver)
	else
		menu:addSlice(needLabel, getTexture(HOTWIRE_OFF_TEXTURE), nil, playerObj)
	end
end

local showRadialMenuOutside = ISVehicleMenu.showRadialMenuOutside
function ISVehicleMenu.showRadialMenuOutside(playerObj)
	showRadialMenuOutside(playerObj)
	if playerObj:getVehicle() then return end
	local menu = getPlayerRadialMenu(playerObj:getPlayerNum())
	if not menu:isReallyVisible() then return end
	addDoorSlice(menu, playerObj)
end

local showRadialMenu = ISVehicleMenu.showRadialMenu
function ISVehicleMenu.showRadialMenu(playerObj)
	showRadialMenu(playerObj)
	-- hors du véhicule, l'original délègue à showRadialMenuOutside, déjà enveloppé
	local vehicle = playerObj:getVehicle()
	if not vehicle then return end
	local menu = getPlayerRadialMenu(playerObj:getPlayerNum())
	if not menu:isReallyVisible() then return end
	addHotwireSlice(menu, playerObj, vehicle)
end

local function pickVehicle(player, playerObj)
	if JoypadState.players[player + 1] then
		return ISVehicleMenu.getVehicleToInteractWith(playerObj)
	end
	return IsoObjectPicker.Instance:PickVehicle(getMouseXScaled(), getMouseYScaled())
end

local function onFillWorldObjectContextMenu(player, context, worldobjects, test)
	local playerObj = getSpecificPlayer(player)
	if not playerObj or playerObj:getVehicle() then return end
	local vehicle = pickVehicle(player, playerObj)
	if not vehicle then return end
	local part = lockedDoorPart(playerObj, vehicle)
	if not part then return end
	local screwdriver = usableScrewdriver(playerObj)
	local option = context:addOption(getText("ContextMenu_DIY_ForceDoor"), playerObj, onForceDoor, vehicle, part, screwdriver)
	if screwdriver then return end
	option.notAvailable = true
	local tooltip = ISToolTip:new()
	tooltip:initialise()
	tooltip:setVisible(false)
	tooltip:setName(getText("ContextMenu_DIY_ForceDoor"))
	tooltip.description = string.gsub(getText("ContextMenu_DIY_ForceDoorNeed"), "<br>", " <LINE> ")
	option.toolTip = tooltip
end

Events.OnFillWorldObjectContextMenu.Add(onFillWorldObjectContextMenu)
