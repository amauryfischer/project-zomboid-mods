-- PZ charge les fichiers par ordre alphabetique et TidyFilter (F) precede TidyRules (R) :
-- sans ce require, DIYTidy n'existe pas encore quand ce chunk s'execute.
require "DIYSurvivalCraft_TidyRules"
require "Entity/ISUI/CraftRecipe/ISHandCraftPanel"

local function keep(recipe, view)
    -- refreshRecipeList, plus bas, remplace celui de daneLibrary : ses recettes masquées doivent le rester.
    local dane = daneLibrary and daneLibrary.Recipes
    if dane and dane.isHidden and dane.isHidden(recipe) then return false end
    if view == "*" then return true end
    return DIYTidy.viewOf(recipe) == view
end

function DIYTidy.filterList(list, view)
    if not list then return list end
    local out = ArrayList.new()
    for i = 0, list:size() - 1 do
        local recipe = list:get(i)
        if keep(recipe, view) then out:add(recipe) end
    end
    return out
end

local originalSetList = ISHandCraftPanel.setRecipeList

-- Le filtre agit au moment ou la liste part au Java, ici comme dans setRecipeList plus bas.
function ISHandCraftPanel:refreshRecipeList(_forceRefresh)
    if self:updateContainers(_forceRefresh) then
        local list
        if self.recipeQuery then
            list = CraftRecipeManager.queryRecipes(self.recipeQuery)
        else
            list = self.craftBench:getRecipes()
        end
        if self.seeAllRecipe then
            list = ScriptManager.instance:getAllCraftRecipes()
        end
        self.logic:setRecipes(DIYTidy.filterList(list, self.diyTidyView))

        -- diyTidyView nil = vue fabrication normale (pas entretien/recuperation/favoris) :
        -- c'est le seul moment ou la logique vient de recevoir le vrai parc de fabrication,
        -- donc le seul moment ou geler la liste de categories lue par TidyCategory.
        if self.diyTidyView == nil then
            self.diyTidyCategories = self.logic:getCategoryList()
        end
    end
end

function ISHandCraftPanel:setRecipeList(_recipeList)
    originalSetList(self, DIYTidy.filterList(_recipeList, self.diyTidyView))
end
