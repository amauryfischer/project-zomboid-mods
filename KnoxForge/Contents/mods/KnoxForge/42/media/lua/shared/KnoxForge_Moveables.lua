--[[
Knox Forge - Rangements fabriques (objets deplacables)
Une recette cree l'objet sans passer par le ramassage vanilla, et seul ce
ramassage appelle ReadFromWorldSprite : nom, poids et image de la tuile.
Sans cet appel, l'objet sort de l'atelier sans icone ni tuile a poser.
]]
if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Moveables = KnoxForge.Moveables or {}
local Moveables = KnoxForge.Moveables

local function init(item)
    if item == nil or not instanceof(item, "Moveable") then return end
    local script = item:getScriptItem()
    local sprite = script and script:getWorldObjectSprite() or nil
    if sprite == nil or sprite == "" then return end
    item:ReadFromWorldSprite(sprite)
    -- ReadFromWorldSprite impose le nom de la tuile ; celui du mod dit mieux
    -- ce que le joueur vient de fabriquer.
    item:setName(script:getDisplayName())
end

function Moveables.onCreate(craftRecipeData, character)
    local items = craftRecipeData and craftRecipeData:getAllCreatedItems()
    if items == nil then return end
    for i = 0, items:size() - 1 do init(items:get(i)) end
end

return Moveables
