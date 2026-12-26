package.path = arg[1] .. "/shared/?.lua;" .. package.path
Events = setmetatable({}, { __index = function() return { Add = function() end } end })
Perks, ItemTag, HaloTextHelper = {}, {}, { addBadText = function() end }
local store, noises, woken = {}, 0, 0
ModData = { getOrCreate = function() return store end }
function getText(key) return key end
function addXp() end
function addSound() noises = noises + 1 end
function instanceof(object, class) return object.class == class end
local function list(t) return { size = function() return #t end, get = function(_, i) return t[i + 1] end } end
local squares = {}
local function square(x, y)
	local s = { ground = {}, moving = {} }
	s.getX = function() return x end s.getY = function() return y end s.getZ = function() return 0 end
	s.getWorldObjects = function() return list(s.ground) end
	s.getMovingObjects = function() return list(s.moving) end
	s.playSound = function() end s.getFloor = function() return s end
	s.AddWorldInventoryItem = function(_, item) s.ground[1] = { getItem = function() return item end } end
	squares[x .. "," .. y] = s
	return s
end
function getCell() return { getGridSquare = function(_, x, y) return squares[x .. "," .. y] end } end
local stock = { ["Base.Plank"] = 2, ["Base.Nails"] = 6, ["Base.ScrapMetal"] = 2 }
local alarm = { getFullType = function() return "Base.DIY_CanAlarm" end, getContainer = function() return { Remove = function() stock.alarm = 0 end } end }
local distance = 5
local player = {
	getInventory = function() return {
		getFirstTypeRecurse = function() return alarm end, getFirstTagEvalRecurse = function() return {} end,
		getCountTypeRecurse = function(_, name) return stock[name] or 0 end,
		getSomeTypeRecurse = function(_, name, count) return { size = function() return count end, get = function()
			return { getContainer = function() return { Remove = function() stock[name] = stock[name] - 1 end } end } end } end,
	} end,
	getPerkLevel = function() return 5 end, isDead = function() return false end,
	DistTo = function() return distance end, forceAwake = function() woken = woken + 1 end,
}
function getNumActivePlayers() return 1 end
function getSpecificPlayer() return player end
local Home = require "DIYSurvivalCraft_Home"

local here, beside, away = square(10, 10), square(11, 10), square(13, 10)
Home.placeAlarm(player, here)
assert(stock.alarm == 0 and Home.hasAlarm(here) and Home.isArmed(here))
local dead = { class = "IsoZombie", isDead = function() return true end }
local zombie = { class = "IsoZombie", isDead = function() return false end }
away.moving[1], beside.moving[1], here.moving[1] = zombie, dead, player
Home.checkAlarms() assert(noises == 0 and Home.isArmed(here), "trop loin, cadavre ou joueur")
beside.moving[1] = zombie
Home.checkAlarms() assert(noises == 1 and woken == 1 and not Home.isArmed(here))
Home.checkAlarms() assert(noises == 1, "sonne une fois")
Home.arm(here) distance = 60 Home.checkAlarms() assert(noises == 2 and woken == 1, "trop loin pour l'entendre")
Home.arm(here) here.ground = {} Home.checkAlarms() assert(noises == 2 and not Home.isArmed(here), "alarme ramassée")
Home.arm(here) squares = {} Home.checkAlarms() assert(next(store), "zone non chargée : alarme gardée")

local health = 500
local door = { class = "IsoDoor", getSquare = function() return here end, getHealth = function() return health end,
	getMaxHealth = function() return 500 end, setHealth = function(_, value) health = value end }
assert(Home.isDoor(door) and Home.isDoor({ class = "IsoThumpable", isDoor = function() return true end }))
assert(not Home.isDoor({ class = "IsoThumpable", isDoor = function() return false end }) and not Home.isDoor({ class = "IsoWindow" }))
assert(Home.canReinforce(player, door)) Home.reinforce(player, door)
assert(health == 1000 and stock["Base.Nails"] == 0)
stock = { ["Base.Plank"] = 9, ["Base.Nails"] = 9, ["Base.ScrapMetal"] = 9 }
assert(not Home.canReinforce(player, door), "déjà renforcée") health = 700 assert(Home.canReinforce(player, door))
print("base OK")
