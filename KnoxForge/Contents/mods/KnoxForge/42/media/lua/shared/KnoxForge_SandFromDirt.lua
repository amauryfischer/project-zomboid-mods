--[[
    Knox Forge - Une pelletee de terre rend parfois du sable (partage)
    -------------------------------------------------------------------
    Le sable est la seule matiere du jeu qu'on ne trouve qu'au bord de l'eau :
    une base posee dans les terres n'a aucun moyen d'en avoir, donc pas de
    creuset, donc pas de fonte. Creuser de la terre en rend maintenant de temps
    en temps, ce qui suffit a debloquer la chaine sans rendre le sable banal.

    ⚠️ Le type de sac est fige a la construction de l'action, pas au moment ou
    la terre sort du sol : c'est donc ISShovelGround:new qu'on greffe, et pas
    son perform. Le libelle de l'action annonce alors « prendre du sable », ce
    qui est exact.
]]

require "BuildingObjects/TimedActions/ISShovelGround"

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.SandFromDirt = {}

local DEFAULT_PERCENT = 15

if ISShovelGround == nil then
    print("[KnoxForge] SandFromDirt: ISShovelGround absent, greffe abandonnee.")
    return KnoxForge.SandFromDirt
end

local function percent()
    local ok, value = pcall(function() return SandboxVars.KnoxForge.SandFromDirtPercent end)
    if ok and tonumber(value) ~= nil then return tonumber(value) end
    return DEFAULT_PERCENT
end

local originalNew = ISShovelGround.new

function ISShovelGround:new(character, emptyBag, sandTile, sandSprite, newBag)
    local o = originalNew(self, character, emptyBag, sandTile, sandSprite, newBag)
    if o ~= nil and o.newBag == "Base.Dirtbag" then
        local chance = percent()
        if chance > 0 and ZombRand(100) < chance then
            o.newBag = "Base.Sandbag"
        end
    end
    return o
end

return KnoxForge.SandFromDirt
