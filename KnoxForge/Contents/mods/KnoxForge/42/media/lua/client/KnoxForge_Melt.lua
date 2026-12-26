--[[
    Knox Forge - La coulee qu'on charge et qu'on vient chercher (client)
    --------------------------------------------------------------------
    La fonderie porte deux composants d'artisanat. Le CraftBench sert la
    fenetre classique, ou l'on reste devant la barre de progression ; le
    CraftLogic sert l'onglet Coulee chargee, ou l'on remplit deux tremies, on
    lance, on part, et on revient prendre les lingots dans le bac.

    Ce fichier tient les deux choses que le moteur ne fait pas tout seul :

      refus a froid   ISHandcraftAction porte deja le verrou pour la fenetre
                      classique (KnoxForge_HeatHook.lua). Le chemin CraftLogic
                      ne passe pas par elle : il faut refuser au bouton.
      coulee en cours KnoxForge_Hearth interroge isRunning() pour ne pas
                      repeindre le foyer par-dessus le calque de coulee.

    ⚠️ Le verrou tient au bouton Fabriquer, pas a ISEntityUI.GenericCraftStart :
    le bouton Annuler emprunte la meme fonction, et une coulee lancee doit
    pouvoir etre annulee meme si le foyer a refroidi entre-temps.

    ⚠️ Le decompte d'une coulee vit en Java, dans CraftLogicSystem, qui ne sait
    rien de la chaleur : un foyer qui s'eteint en pleine coulee la laisse
    avancer jusqu'au bout. Le refus ne porte donc que sur le depart.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Melt = {}

local Melt = KnoxForge.Melt

-- Le composant CraftLogic de l'objet, ou nil : l'enclume et la forge n'en ont
-- pas, et une station tierce peut n'en avoir aucun.
local function craftLogic(isoObject)
    if isoObject == nil or isoObject.getComponent == nil then return nil end
    local ok, comp = pcall(function()
        return isoObject:getComponent(ComponentType.CraftLogic)
    end)
    if not ok then return nil end
    return comp
end

function Melt.isRunning(isoObject)
    local comp = craftLogic(isoObject)
    if comp == nil or comp.isRunning == nil then return false end
    local ok, running = pcall(function() return comp:isRunning() end)
    return ok and running == true
end

if ISWidgetCraftLogicControl == nil then
    print("[KnoxForge] Melt: ISWidgetCraftLogicControl absent, coulee sans verrou a froid.")
    return KnoxForge.Melt
end

local originalStartCraft = ISWidgetCraftLogicControl.startCraft

function ISWidgetCraftLogicControl:startCraft()
    local Heat = KnoxForge.Heat
    if Heat ~= nil and Heat.required() and Heat.isHeatStation(self.entity)
       and not Heat.isHot(self.entity) then
        Heat.notify(self.player, getText("IGUI_KF_Forge_Cold"))
        return
    end
    originalStartCraft(self)
end

return KnoxForge.Melt
