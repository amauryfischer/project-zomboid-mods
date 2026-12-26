--[[
    Knox Forge - Fouille

    Multiplie les chances de trouver les matieres premieres de depart (pierre,
    argile, silex, branche, brindilles). Sans ca, l'amorce du mod depend d'une fouille
    vanilla ou la pierre pese 5 points de chance par zone, ce qui demande des
    dizaines de minutes avant la premiere pioche.

    Le systeme de fouille declenche « preAddItemDefs » juste avant de consommer
    forageSystem.forageDefinitions ; c'est le point d'accroche prevu pour les
    mods. S'il n'existe pas, on retombe sur une modification au chargement du
    fichier, faite avant forageSystem.init() qui tourne sur OnLoadedMapZones.
]]

require "Foraging/forageSystem"

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Foraging = {}

local STARTERS = {
    ["Base.Stone2"]      = true,
    ["Base.SharpedStone"] = true,
    ["Base.FlintNodule"] = true,
    ["Base.TreeBranch2"] = true,
    ["Base.Twigs"]       = true,
    ["Base.Clay"]        = true,
    ["Base.LargeStone"]  = true,
}

local MAX_ZONE_CHANCE = 60

local function boostFactor()
    if KnoxForge.Mining and KnoxForge.Mining.sandbox then
        return KnoxForge.Mining.sandbox("StarterForageBoost", 4.0)
    end
    return 4.0
end

local function applyBoost()
    local defs = forageSystem and forageSystem.forageDefinitions
    if defs == nil then return end

    local mult = boostFactor()
    if mult <= 1.0 then return end

    local touched = 0
    for _, def in pairs(defs) do
        if def.type and STARTERS[def.type] and def.zones then
            for zone, chance in pairs(def.zones) do
                def.zones[zone] = math.min(MAX_ZONE_CHANCE, math.ceil(chance * mult))
            end
            if def.maxCount then def.maxCount = def.maxCount + 1 end
            touched = touched + 1
        end
    end
    print(string.format("[KnoxForge] Fouille : %d definitions de depart multipliees par %.1f.", touched, mult))
end

KnoxForge.Foraging.applyBoost = applyBoost

if Events.preAddItemDefs then
    Events.preAddItemDefs.Add(applyBoost)
else
    applyBoost()
end

return KnoxForge.Foraging
