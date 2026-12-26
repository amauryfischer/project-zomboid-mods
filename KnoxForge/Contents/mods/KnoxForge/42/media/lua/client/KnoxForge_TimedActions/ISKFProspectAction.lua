--[[
    Knox Forge - Prospect TimedAction (client)
    ------------------------------------------
    ISBaseTimedAction qui sonde une case de sol nu : le personnage gratte,
    retourne les cailloux, puis lit ce que le secteur porte. Le sondage coute
    du temps, du souffle et de la soif ; il rapporte de la Maconnerie.

    Constructor: ISKFProspectAction:new(character, square)
      character - IsoPlayer
      square    - IsoGridSquare de sol nu (Prospect.isDiggableGround)
]]

if KnoxForge == nil then KnoxForge = {} end

local P = KnoxForge.ProspectConstants

ISKFProspectAction = ISBaseTimedAction:derive("ISKFProspectAction")

function ISKFProspectAction:new(character, square)
    local o = ISBaseTimedAction.new(self, character)
    o.character  = character
    o.square     = square
    o.stopOnWalk = true
    o.stopOnRun  = true
    o.stopOnAim  = true
    o.caloriesModifier = P.CaloriesModifier

    local reading = KnoxForge.Prospect.reading(character)
    o.reading = reading
    o.maxTime = P.BaseTime * reading.profile.time
    if character:isTimedActionInstant() then o.maxTime = 1 end
    return o
end

function ISKFProspectAction:isValid()
    if not self.character or self.character:isDead() then return false end
    if not KnoxForge.Prospect.enabled() then return false end
    return KnoxForge.Prospect.isDiggableGround(self.square)
end

-- faceThisObject attend un IsoObject : une case se regarde par ses
-- coordonnees, sinon l'appel part en erreur cote Java.
function ISKFProspectAction:faceSquare()
    if self.character and self.square then
        self.character:faceLocation(self.square:getX(), self.square:getY())
    end
end

function ISKFProspectAction:waitToStart()
    if not self.character or not self.square then return false end
    self:faceSquare()
    return self.character:shouldBeTurning()
end

function ISKFProspectAction:start()
    if not self.character then return end
    self:faceSquare()
    -- Loot est l'animation accroupie « les mains au sol » : elle marche que le
    -- personnage tienne un marteau ou rien du tout.
    self:setActionAnim("Loot")
end

function ISKFProspectAction:stop()
    ISBaseTimedAction.stop(self)
end

-- Le souffle et la soif se prennent une fois le sondage abouti : une action
-- interrompue n'a rien coute d'autre que du temps.
local function spendStamina(character)
    local stats = character.getStats and character:getStats() or nil
    if stats == nil then return end
    pcall(function()
        local endurance = stats:get(CharacterStat.ENDURANCE)
        stats:set(CharacterStat.ENDURANCE, math.max(0, endurance - P.EnduranceCost))
        stats:set(CharacterStat.THIRST, math.min(1, stats:get(CharacterStat.THIRST) + P.ThirstCost))
    end)
end

function ISKFProspectAction:perform()
    local player = self.character
    local reading = KnoxForge.Prospect.reading(player)
    local scan = KnoxForge.Prospect.scan(player, reading.radius)

    local dominant = KnoxForge.ProspectReport.dominantFamily(scan)
    local added = KnoxForge.Prospect.record(player, scan, reading, dominant)

    spendStamina(player)
    addXp(player, Perks.Masonry, P.Xp)
    -- Remuer la terre s'entend : le sondage n'est pas gratuit en zone chaude.
    addSound(player, player:getX(), player:getY(), player:getZ(), 6, 6)

    KnoxForge.ProspectReport.halo(player, scan)
    KnoxForge.ProspectReport.show(player, scan, reading, added)

    ISBaseTimedAction.perform(self)
end

return ISKFProspectAction
