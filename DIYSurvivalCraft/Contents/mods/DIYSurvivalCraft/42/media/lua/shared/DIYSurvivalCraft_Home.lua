local Upgrades = require "DIYSurvivalCraft_GearUpgrades"

local Home = {}

Home.ALARM = "Base.DIY_CanAlarm"
local HEARING = 40
local NOISE = 12

Home.DOOR = { tool = "hammer", materials = { { "Base.Plank", 2 }, { "Base.Nails", 6 }, { "Base.ScrapMetal", 2 } } }

function Home.isDoor(object)
	return instanceof(object, "IsoDoor") or instanceof(object, "IsoThumpable") and object:isDoor()
end

-- La solidité courante peut dépasser le maximum, et le jeu la sauvegarde : pas besoin d'état à part.
function Home.reinforcedHealth(character, door)
	return math.floor(door:getMaxHealth() * (1.5 + 0.1 * character:getPerkLevel(Perks.Woodwork)))
end

function Home.canReinforce(character, door)
	if door:getSquare() == nil or door:getHealth() >= Home.reinforcedHealth(character, door)
		or not Upgrades.findTools(character, Home.DOOR) then
		return false
	end
	for _, material in ipairs(Home.DOOR.materials) do
		if character:getInventory():getCountTypeRecurse(material[1]) < material[2] then return false end
	end
	return true
end

function Home.reinforce(character, door)
	Upgrades.consume(character, Home.DOOR)
	door:setHealth(Home.reinforcedHealth(character, door))
	addXp(character, Perks.Woodwork, 5)
end

local function alarms() return ModData.getOrCreate("DIYCanAlarms") end
local function keyOf(square) return square:getX() .. "," .. square:getY() .. "," .. square:getZ() end

function Home.hasAlarm(square)
	local objects = square:getWorldObjects()
	for i = 0, objects:size() - 1 do
		local item = objects:get(i):getItem()
		if item and item:getFullType() == Home.ALARM then return true end
	end
	return false
end

function Home.isArmed(square) return alarms()[keyOf(square)] ~= nil end

function Home.arm(square)
	alarms()[keyOf(square)] = { x = square:getX(), y = square:getY(), z = square:getZ() }
end

function Home.placeAlarm(character, square)
	local item = character:getInventory():getFirstTypeRecurse(Home.ALARM)
	if not item then return end
	item:getContainer():Remove(item)
	square:AddWorldInventoryItem(item, 0.5, 0.5, 0)
	Home.arm(square)
end

local function zombieNear(alarm)
	for x = alarm.x - 1, alarm.x + 1 do
		for y = alarm.y - 1, alarm.y + 1 do
			local square = getCell():getGridSquare(x, y, alarm.z)
			local moving = square and square:getMovingObjects()
			for i = 0, moving and moving:size() - 1 or -1 do
				local object = moving:get(i)
				if instanceof(object, "IsoZombie") and not object:isDead() then return true end
			end
		end
	end
	return false
end

local function ring(square)
	square:playSound("SaucepanDrop")
	addSound(square:getFloor(), square:getX(), square:getY(), square:getZ(), NOISE, NOISE)
	for i = 0, getNumActivePlayers() - 1 do
		local player = getSpecificPlayer(i)
		if player and not player:isDead() and player:DistTo(square:getX(), square:getY()) <= HEARING then
			player:forceAwake()
			HaloTextHelper.addBadText(player, getText("IGUI_DIY_AlarmRang"))
		end
	end
end

function Home.checkAlarms()
	local finished = {}
	for key, alarm in pairs(alarms()) do
		local square = getCell():getGridSquare(alarm.x, alarm.y, alarm.z)
		if square then
			if not Home.hasAlarm(square) then
				finished[#finished + 1] = key
			elseif zombieNear(alarm) then
				finished[#finished + 1] = key
				ring(square)
			end
		end
	end
	for _, key in ipairs(finished) do alarms()[key] = nil end
end

return Home
