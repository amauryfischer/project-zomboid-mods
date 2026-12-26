DIYSurvivalCraft_Recipes = DIYSurvivalCraft_Recipes or {}

-- Le refillLighter vanilla ne fait rien si l'objet consommé n'a pas de charges (bois, papier, cartes...).
function DIYSurvivalCraft_Recipes.refillLighter(data, character)
    local lighter = data:getAllKeepInputItems():get(0)
    local fuel = data:getAllConsumedItems():get(0)
    local gain = 0.3
    if instanceof(fuel, "DrainableComboItem") then
        gain = gain + fuel:getCurrentUsesFloat()
    end
    lighter:setCurrentUsesFloat(math.min(1, lighter:getCurrentUsesFloat() + gain))
end
