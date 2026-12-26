require "TimedActions/ISDIYHomeAction"
local Home = require "DIYSurvivalCraft_Home"
local Menu = require "DIYSurvivalCraft_GearMenu"

local function queue(playerObj, square, duration, check, work, hammer)
	if luautils.walkAdj(playerObj, square) then
		ISTimedActionQueue.add(ISDIYHomeAction:new(playerObj, square, duration, check, work, hammer))
	end
end

local function addDoorOption(playerObj, context, door)
	if door:getHealth() >= Home.reinforcedHealth(playerObj, door) then return end
	local label = getText("ContextMenu_DIY_ReinforceDoor")
	local option = context:addOption(label, playerObj, function()
		local hammer = playerObj:getInventory():getFirstTagRecurse(ItemTag.HAMMER)
		queue(playerObj, door:getSquare(), 400,
			function() return Home.canReinforce(playerObj, door) end,
			function() Home.reinforce(playerObj, door) end, hammer)
	end)
	option.notAvailable = not Home.canReinforce(playerObj, door)
	Menu.setTooltip(option, label, getText("Tooltip_DIY_ReinforceDoor") .. " <LINE> " .. getText("Tooltip_DIY_DoorHealth") .. " : "
		.. door:getHealth() .. " > " .. Home.reinforcedHealth(playerObj, door) .. " <LINE> <LINE> "
		.. Menu.describeNeeds(playerObj, Home.DOOR))
end

local function addAlarmOption(playerObj, context, square)
	if Home.hasAlarm(square) then
		if Home.isArmed(square) then return end
		context:addOption(getText("ContextMenu_DIY_RearmAlarm"), playerObj, function()
			queue(playerObj, square, 60, function() return Home.hasAlarm(square) end, function() Home.arm(square) end)
		end)
	elseif playerObj:getInventory():getFirstTypeRecurse(Home.ALARM) then
		context:addOption(getText("ContextMenu_DIY_SetAlarm"), playerObj, function()
			queue(playerObj, square, 120,
				function() return playerObj:getInventory():getFirstTypeRecurse(Home.ALARM) ~= nil end,
				function() Home.placeAlarm(playerObj, square) end)
		end)
	end
end

Events.OnFillWorldObjectContextMenu.Add(function(player, context, worldobjects, test)
	-- shortcut: solo seulement, comme les améliorations d'équipement
	if isClient() or test then return end
	local playerObj = getSpecificPlayer(player)
	if not playerObj or playerObj:getVehicle() then return end
	local square, door
	for _, object in ipairs(worldobjects) do
		square = square or object:getSquare()
		if not door and Home.isDoor(object) then door = object end
	end
	if door then addDoorOption(playerObj, context, door) end
	if square and square:getFloor() then addAlarmOption(playerObj, context, square) end
end)

local ticks = 0
Events.OnTick.Add(function()
	if isClient() then return end
	ticks = ticks + 1
	local player = getSpecificPlayer(0)
	-- En sommeil le temps est accéléré : un zombie traverserait la zone entre deux contrôles espacés.
	if ticks % 10 == 0 or player and player:isAsleep() then Home.checkAlarms() end
end)
