--[[
    Knox Forge - Greffe sur l'action de fabrication (partage)
    ---------------------------------------------------------
    Deux points d'accroche sur ISHandcraftAction, la timed action que toute
    recette de plan de travail emprunte :

      isValid()       refuse la recette tant que le foyer est froid, et le dit.
      performRecipe() marque chaude l'arme ou l'outil qui sort du feu.

    Le fichier vit dans shared/ : en reseau, performRecipe() tourne cote
    serveur (ISHandcraftAction:complete), pas seulement chez le client.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.HeatHook = {}

pcall(require, "Entity/TimedActions/ISHandcraftAction")

local C = KnoxForge.Constants

if C == nil or ISHandcraftAction == nil then
    print("[KnoxForge] HeatHook: ISHandcraftAction absent, chauffe et trempe inactives.")
    return KnoxForge.HeatHook
end

local original = {
    isValid = ISHandcraftAction.isValid,
    performRecipe = ISHandcraftAction.performRecipe,
}

----------------------------------------------------------------------
-- Une recette passe par le feu si elle exige une station qui en fait : c'est
-- la meme liste de tags que les stations declarent dans leur CraftBench.
----------------------------------------------------------------------
local function isHotWork(craftRecipe)
    if craftRecipe == nil or craftRecipe.getTags == nil then return false end
    local ok, tags = pcall(function() return craftRecipe:getTags() end)
    if not ok or tags == nil then return false end
    for i = 0, tags:size() - 1 do
        if C.HotWorkTags[tostring(tags:get(i)):lower()] == true then return true end
    end
    return false
end

----------------------------------------------------------------------
-- Refus sur foyer froid
----------------------------------------------------------------------
-- isValid() tourne a chaque image : l'identite de la station ne se recalcule
-- qu'une fois par action.
local function onColdStation(action)
    local Heat = KnoxForge.Heat
    if Heat == nil or not Heat.required() then return false end
    if action.kfHeatStation == nil then
        action.kfHeatStation = Heat.isHeatStation(action.isoObject)
    end
    if action.kfHeatStation ~= true then return false end
    return not Heat.isHot(action.isoObject)
end

function ISHandcraftAction:isValid()
    if onColdStation(self) then
        -- Une action qui s'arrete sans un mot est le pire des echecs : le
        -- joueur croit la recette cassee.
        if self.kfColdWarned ~= true then
            self.kfColdWarned = true
            KnoxForge.Heat.notify(self.character, getText("IGUI_KF_Forge_Cold"))
        end
        return false
    end
    return original.isValid(self)
end

----------------------------------------------------------------------
-- Marquage des pieces sorties du feu
----------------------------------------------------------------------
local function handWeapons(character, into)
    local inv = character and character.getInventory and character:getInventory() or nil
    if inv == nil or inv.getAllEvalRecurse == nil then return false end
    return pcall(function()
        inv:getAllEvalRecurse(function(item) return instanceof(item, "HandWeapon") end, into)
    end)
end

local function handWeaponIds(character)
    local ids = {}
    local list = ArrayList.new()
    if not handWeapons(character, list) then return ids end
    for i = 0, list:size() - 1 do
        ids[list:get(i):getID()] = true
    end
    return ids
end

local function markCreated(action, Heat)
    if action.logic == nil then return 0 end
    local items = ArrayList.new()
    local ok = pcall(function() action.logic:getCreatedOutputItems(items) end)
    if not ok then return 0 end
    local marked = 0
    for i = 0, items:size() - 1 do
        local item = items:get(i)
        if instanceof(item, "HandWeapon") and Heat.markHot(item) then marked = marked + 1 end
    end
    return marked
end

-- Repli si le moteur a deja vide la liste des sorties : ce qui est apparu dans
-- l'inventaire pendant la recette.
local function markNew(action, Heat, before)
    if before == nil then return 0 end
    local list = ArrayList.new()
    if not handWeapons(action.character, list) then return 0 end
    local marked = 0
    for i = 0, list:size() - 1 do
        local item = list:get(i)
        if before[item:getID()] ~= true and Heat.markHot(item) then marked = marked + 1 end
    end
    return marked
end

function ISHandcraftAction:performRecipe()
    local Heat = KnoxForge.Heat
    local track = Heat ~= nil and Heat.quenchEnabled() and isHotWork(self.craftRecipe)
    local before = nil
    if track then before = handWeaponIds(self.character) end

    original.performRecipe(self)

    if not track then return end

    local marked = markCreated(self, Heat)
    if marked == 0 then marked = markNew(self, Heat, before) end

    if marked > 0 then
        Heat.notify(self.character,
                    getText("IGUI_KF_Quench_Ready", Heat.formatMinutes(Heat.quenchWindow())))
    end
end

return KnoxForge.HeatHook
