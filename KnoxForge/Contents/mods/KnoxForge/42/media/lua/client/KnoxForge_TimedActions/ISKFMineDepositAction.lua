--[[
    Knox Forge - Mine Deposit TimedAction (client)
    ----------------------------------------------
    ISBaseTimedAction subclass qui effectue un coup de pioche sur un gisement
    (objet ou case). A chaque coup : PV du gisement, drop du minerai
    principal, jet bonus, usure de l'outil ; le gisement est nettoye a PV <= 0.

    Constructor: ISKFMineDepositAction:new(character, object, pickaxe)
      character - IsoPlayer
      object    - l'IsoObject du gisement, ou un IsoGridSquare (repli sans
                  sprite : la ModData est alors posee directement sur la case).
      pickaxe   - InventoryItem (deja equipe en main principale).
]]

if KnoxForge == nil then KnoxForge = {} end

local C = KnoxForge.Constants

ISKFMineDepositAction = ISBaseTimedAction:derive("ISKFMineDepositAction")

----------------------------------------------------------------------
-- Constructor
----------------------------------------------------------------------
function ISKFMineDepositAction:new(character, object, pickaxe)
    local o = ISBaseTimedAction.new(self, character)
    o.character    = character
    o.pickaxe      = pickaxe
    o.stopOnWalk   = true
    o.stopOnRun    = true
    o.stopOnAim    = true
    o.caloriesModifier = 6

    -- Un gisement a plat n'a pas de rocher : l'action ne connait que sa case.
    if object and instanceof(object, "IsoGridSquare") then
        o.square = object
    elseif object then
        o.object = object
        o.square = object:getSquare()
    end

    local equipped = KnoxForge.Tags and KnoxForge.Tags.equippedPickaxeTier(character)
    o.bareHands = equipped == nil
    local tier = equipped or 0
    o.maxTime = C.MaxTimeByToolTier[tier] or 300
    if o.bareHands then o.maxTime = o.maxTime * C.BareHandsTimeFactor end
    if character:isTimedActionInstant() then o.maxTime = 1 end
    return o
end

----------------------------------------------------------------------
-- La ModData du gisement vit soit sur l'IsoObject pose, soit sur la case
-- (repli sans sprite).
----------------------------------------------------------------------
-- Les gisements poses avant le passage aux coups n'ont que l'ancienne cle de
-- points de vie : ils repartent a plein plutot que de rester bloques.
function ISKFMineDepositAction:remainingHits(md)
    local hits = md[C.ModDataKey_DepositHits]
    if hits == nil then
        local def = C.DepositById[md[C.ModDataKey_DepositType]]
        hits = def and def.hits or 100
        md[C.ModDataKey_DepositHits] = hits
    end
    return hits
end

function ISKFMineDepositAction:getDepositModData()
    if self.object and self.object.getModData then
        local md = self.object:getModData()
        if md and md[C.ModDataKey_DepositType] then return md end
    end
    if self.square and self.square.getModData then
        local md = self.square:getModData()
        if md and md[C.ModDataKey_DepositType] then return md end
    end
    return nil
end

----------------------------------------------------------------------
-- Validite (appelee en boucle par le systeme de TimedAction).
----------------------------------------------------------------------
function ISKFMineDepositAction:isValid()
    if not self.character or self.character:isDead() then return false end

    local md = self:getDepositModData()
    if not md then return false end
    if self:remainingHits(md) <= 0 then return false end

    -- Sans pioche, le joueur reste au palier 0 : il casse les gisements de
    -- surface a mains nues, rien de plus.
    local tier = KnoxForge.Tags.equippedPickaxeTier(self.character) or 0
    if tier < (md[C.ModDataKey_RequiredTier] or 0) then return false end

    return true
end

-- faceThisObject n'accepte qu'un IsoObject : une case se regarde par ses
-- coordonnees, sinon l'appel part en erreur cote Java.
function ISKFMineDepositAction:faceTarget()
    if self.object then
        self.character:faceThisObject(self.object)
    elseif self.square then
        self.character:faceLocation(self.square:getX(), self.square:getY())
    end
end

function ISKFMineDepositAction:waitToStart()
    if not self.character or not self.square then return false end
    self:faceTarget()
    return self.character:shouldBeTurning()
end

----------------------------------------------------------------------
-- Animation.
----------------------------------------------------------------------
function ISKFMineDepositAction:start()
    if not self.character then return end
    self:faceTarget()
    -- HammerOre est l'animation que le minage vanilla utilise sur un rocher
    -- (ISPickAxeGroundCoverItem) ; ShovelGrave creusait une tombe, pelle en main.
    self:setActionAnim("HammerOre")
end

function ISKFMineDepositAction:stop()
    ISBaseTimedAction.stop(self)
end

----------------------------------------------------------------------
-- Nettoyage du gisement : ModData a tous ses emplacements possibles, puis
-- retrait best-effort de l'IsoObject visible.
----------------------------------------------------------------------
function ISKFMineDepositAction:clearDeposit(depositId)
    if self.object and self.object.getModData then
        local md = self.object:getModData()
        if md then
            md[C.ModDataKey_DepositType]  = nil
            md[C.ModDataKey_DepositHits]  = nil
            md[C.ModDataKey_RequiredTier] = nil
        end
    end
    if self.square and self.square.getModData then
        local md = self.square:getModData()
        if md then
            md[C.ModDataKey_DepositType]  = nil
            md[C.ModDataKey_DepositHits]  = nil
            md[C.ModDataKey_RequiredTier] = nil
        end
    end

    -- removeFromSquare est une methode d'IsoObject, pas d'IsoGridSquare : la
    -- garde qui la cherchait sur la case etait toujours fausse et le rocher
    -- restait pose une fois epuise. Le vanilla n'appelle que
    -- transmitRemoveItemFromSquare (ISPickAxeGroundCoverItem:complete).
    if self.object and self.square then
        if self.square.transmitRemoveItemFromSquare then
            self.square:transmitRemoveItemFromSquare(self.object)
        elseif self.square.RemoveTileObject then
            self.square:RemoveTileObject(self.object)
        end
        self.character:playSound("CraftMineralDepositRemove")
    end
    -- Le spawner est du Lua serveur : present en solo, absent sur un client MP.
    if KnoxForge.DepositSpawner and KnoxForge.DepositSpawner.onExhausted then
        KnoxForge.DepositSpawner.onExhausted(self.square, depositId)
    end
end

----------------------------------------------------------------------
-- Un coup de pioche.
----------------------------------------------------------------------
function ISKFMineDepositAction:perform()
    local md = self:getDepositModData()
    if md then
        local depositId = md[C.ModDataKey_DepositType]
        local tier = KnoxForge.Tags.equippedPickaxeTier(self.character) or 0
        md[C.ModDataKey_DepositHits] = self:remainingHits(md) - 1

        KnoxForge.Mining.rollDrop(depositId, tier, self.square)
        addXp(self.character, Perks.Masonry, 3)

        local swing = self.pickaxe and self.pickaxe.getSwingSound and self.pickaxe:getSwingSound()
        if swing then self.character:playSound(swing) end
        self.character:playSound("CraftMineralDepositHit")
        addSound(self.character, self.character:getX(), self.character:getY(),
                 self.character:getZ(), 10, 10)

        local tool = self.character:getPrimaryHandItem()
        if tool and tool.damageCheck and not self.character:isBuildCheat() then
            tool:damageCheck(0, 2, false)
        end

        if md[C.ModDataKey_DepositHits] <= 0 then
            self:clearDeposit(depositId)
        else
            -- Un gisement demande plusieurs coups : on remet l'action en file
            -- pour que le joueur n'ait pas a recliquer entre chaque coup.
            ISTimedActionQueue.add(ISKFMineDepositAction:new(self.character, self.object or self.square,
                                                             self.character:getPrimaryHandItem()))
        end
    end

    ISBaseTimedAction.perform(self)
end

return ISKFMineDepositAction
