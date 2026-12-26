--[[
    Knox Forge - Alimenter le foyer (client)
    ----------------------------------------
    Une action par unite de charbon, sur le modele d'ISBBQAddFuel : le joueur
    peut interrompre un chargement en cours et garder ce qui est deja brule.

    Constructor: ISKFStokeForgeAction:new(character, object, item)
      object - l'IsoObject du foyer (KF_Forge ou KF_Foundry)
      item   - une unite de combustible taguee base:charcoal
]]

require "TimedActions/ISBaseTimedAction"

if KnoxForge == nil then KnoxForge = {} end

ISKFStokeForgeAction = ISBaseTimedAction:derive("ISKFStokeForgeAction")

function ISKFStokeForgeAction:new(character, object, item)
    local o = ISBaseTimedAction.new(self, character)
    o.character  = character
    o.object     = object
    o.item       = item
    o.stopOnWalk = true
    o.stopOnRun  = true
    o.stopOnAim  = true
    o.maxTime    = 120
    if character:isTimedActionInstant() then o.maxTime = 1 end
    return o
end

function ISKFStokeForgeAction:isValid()
    if self.character == nil or self.item == nil or self.object == nil then return false end
    local Heat = KnoxForge.Heat
    if Heat == nil then return false end
    local inv = self.character:getInventory()
    if inv == nil then return false end
    -- Le charbon peut encore etre dans un sac quand le transfert est en file.
    if not inv:contains(self.item) and self.item:getContainer() == nil then return false end
    return Heat.roomForFuel(self.object, self.item) > 0
end

function ISKFStokeForgeAction:waitToStart()
    self.character:faceThisObject(self.object)
    return self.character:shouldBeTurning()
end

function ISKFStokeForgeAction:update()
    self.character:faceThisObject(self.object)
    self.item:setJobDelta(self:getJobDelta())
end

function ISKFStokeForgeAction:start()
    self.item:setJobType(getText("ContextMenu_KF_Stoke"))
    self.item:setJobDelta(0.0)
    self.character:SetVariable("LootPosition", "Low")
    self:setActionAnim("Loot")
    -- La forge craque, la fonderie ronfle : le son vient de la station.
    local fuelSound = "FireplaceAddFuel"
    if KnoxForge.Hearth ~= nil and KnoxForge.Hearth.soundName ~= nil then
        fuelSound = KnoxForge.Hearth.soundName(self.object, "AddFuel", fuelSound)
    end
    self.sound = self.character:playSound(fuelSound)
end

function ISKFStokeForgeAction:stop()
    self.item:setJobDelta(0.0)
    if self.sound and self.character:getEmitter():isPlaying(self.sound) then
        self.character:stopOrTriggerSound(self.sound)
    end
    ISBaseTimedAction.stop(self)
end

function ISKFStokeForgeAction:perform()
    self.item:setJobDelta(0.0)

    local Heat = KnoxForge.Heat
    if Heat ~= nil then
        -- Le charbon peut vivre dans un sac : retirer depuis son propre
        -- conteneur, sinon l'inventaire principal ne le trouve pas.
        local container = self.item:getContainer() or self.character:getInventory()
        self.character:removeFromHands(self.item)
        container:Remove(self.item)
        sendRemoveItemFromContainer(container, self.item)

        Heat.addFuel(self.object, 1, self.item)
        -- Rallumer le calque et le ronflement sans attendre le balayage.
        if KnoxForge.Hearth ~= nil then KnoxForge.Hearth.refresh(self.object) end
        Heat.notify(self.character,
                    getText("IGUI_KF_Forge_Lit", Heat.formatMinutes(Heat.minutesLeft(self.object))))
        addSound(self.character, self.character:getX(), self.character:getY(),
                 self.character:getZ(), 5, 5)
    end

    ISBaseTimedAction.perform(self)
end

return ISKFStokeForgeAction
