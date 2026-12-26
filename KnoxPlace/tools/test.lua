-- lua tools/test.lua : la limite de 50 kg au sol tient, sauf si « Nep More On Floor » l'a levée.
require = function() end
ISMoveableSpriteProps = {}
ISPlace3DItemCursor = { getSurface = function() return 0 end }
luautils = { walkAdjTest = function() return true end }
dofile("Contents/mods/KnoxPlace/42/media/lua/server/KnoxPlace.lua")
local square = {
    getX = function() end, getY = function() end, isWallTo = function() return false end, isWindowTo = function() return false end,
    TreatAsSolidFloor = function() return true end, getTotalWeightOfItemsOnFloor = function() return 49 end,
}
local cursor = setmetatable({
    chr = {
        getCharacterActions = function() return { isEmpty = function() return false end } end,
        getCurrentSquare = function() end,
    },
    items = { { getUnequippedWeight = function() return 5 end } },
}, { __index = ISPlace3DItemCursor })
assert(cursor:isValid(square) == false)
NepOGISPlace3DItemCursor_isValid = function() end
assert(cursor:isValid(square) == true)
print("pose OK")
