-- lua tools/tests/tidy.lua <racine lua du mod> : une recette masquée par daneLibrary le reste dans toutes les vues.
require = function() end
Events = setmetatable({}, { __index = function() return { Add = function() end } end })
ArrayList = { new = function()
    local list = { rows = {} }
    function list:add(row) self.rows[#self.rows + 1] = row end
    function list:size() return #self.rows end
    function list:get(i) return self.rows[i + 1] end
    return list
end }
ISHandCraftPanel = {}
DIYTidy = { viewOf = function() end }
dofile(arg[1] .. "/client/DIYSurvivalCraft_TidyFilter.lua")
local list = ArrayList.new()
list:add("visible") list:add("masquée")
assert(DIYTidy.filterList(list, nil):size() == 2)
daneLibrary = { Recipes = { isHidden = function(recipe) return recipe == "masquée" end } }
for _, view in ipairs({ false, "*" }) do
    local out = DIYTidy.filterList(list, view or nil)
    assert(out:size() == 1 and out:get(0) == "visible")
end
print("tri OK")
