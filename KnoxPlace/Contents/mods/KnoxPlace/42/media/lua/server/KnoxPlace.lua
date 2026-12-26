-- Dans server/ : ISPlace3DItemCursor y est défini et écraserait une surcharge chargée depuis shared/.
require "Moveables/ISMoveableSpriteProps"
require "BuildingObjects/ISPlace3DItemCursor"

-- ⚠️ Sans mur ni sol, le jeu retire l'objet de l'inventaire sans rien poser : ces refus-là restent.
local function canStandOn(props, square, forceTypeObject)
    if not props.isMoveable or not square or not square:getFloor() then return false end
    if square:has(IsoFlagType.water) or square:isVehicleIntersecting() then return false end
    if props.type == "Window" or props.type == "WindowObject" then return false end
    if (props.type == "WallObject" or props.type == "WallOverlay") and not forceTypeObject then
        local wallType = props.allowDoorFrame and "WallAndDoor" or nil
        return props.facing ~= nil and props:getWallForFacing(square, props.facing, wallType) ~= nil
    end
    return not props:isSquareAtTopOfStairs(square)
end

-- L'original tourne d'abord : il calcule la hauteur du curseur sur les tables et comptoirs.
local originalCanPlaceInternal = ISMoveableSpriteProps.canPlaceMoveableInternal
function ISMoveableSpriteProps:canPlaceMoveableInternal(character, square, item, forceTypeObject)
    if originalCanPlaceInternal(self, character, square, item, forceTypeObject) then return true end
    return canStandOn(self, square, forceTypeObject)
end

-- Copie du vanilla 42.20 sans la vue ni la case pleine ; le reste, ISDropWorldItemAction le revérifie.
function ISPlace3DItemCursor:isValid(square)
    if not self.previousSq then
        self.previousSq = square;
    end
    if self.previousSq ~= square then
        self.previousSq = square;
        self.surfaceSelected = 1;
    end
    if self.chr:getCharacterActions():isEmpty() and not self.chr:isSittingOnFurniture() then
        self.chr:faceLocation(square:getX(), square:getY())
    end
    if not luautils.walkAdjTest(self.chr, square) then
        return false
    end
    local totalWeight = 0
    if self.placeAll then
        for _,item in ipairs(self.items) do
            totalWeight = totalWeight + item:getUnequippedWeight()
        end
    else
        totalWeight = self.items[1]:getUnequippedWeight()
    end
    -- Cette globale vient de « Nep More On Floor », qui lève la limite de poids.
    if not NepOGISPlace3DItemCursor_isValid and square:getTotalWeightOfItemsOnFloor() + totalWeight >= 50 then
        return false
    end
    if square:isWallTo(self.chr:getCurrentSquare()) or square:isWindowTo(self.chr:getCurrentSquare()) then
        return false
    end
    if self:getSurface(square) == 0 and not square:TreatAsSolidFloor() then
        return false
    end
    return true
end
