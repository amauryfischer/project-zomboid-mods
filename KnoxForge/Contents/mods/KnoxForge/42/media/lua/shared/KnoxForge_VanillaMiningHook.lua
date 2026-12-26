require "TimedActions/ISPickAxeGroundCoverItem"

if KnoxForge == nil then KnoxForge = {} end

local originalComplete = ISPickAxeGroundCoverItem.complete

-- Miner un rocher vanilla avec une pioche Knox Forge tente un jet bonus.
function ISPickAxeGroundCoverItem:complete()
    -- Capture avant l'appel original : celui-ci retire l'objet du monde,
    -- self.item:getSquare() n'est plus utilisable ensuite.
    local square = self.item and self.item:getSquare() or nil
    local result = originalComplete(self)

    if KnoxForge.Mining == nil then return result end
    if self.item == nil or self.item:isStump() or self.objectType == nil then return result end
    if square == nil then return result end
    if not KnoxForge.Mining.sandbox("EnableVanillaMiningHook", true) then return result end

    local tier = KnoxForge.Tags and KnoxForge.Tags.equippedPickaxeTier(self.character)
    local C = KnoxForge.Constants
    if tier ~= nil and ZombRandFloat(0, 1) < C.VanillaBonusChance then
        KnoxForge.Mining.rollDrop(nil, tier, square)
    end

    return result
end

return ISPickAxeGroundCoverItem
