require "Entity/ISUI/CraftRecipe/ISWidgetRecipeCategories"
require "Entity/ISUI/CraftRecipe/ISHandCraftPanel"
require "DIYSurvivalCraft_TidyRules"

local function viewForSentinel(sentinel)
    for _, v in ipairs(DIYTidy.VIEWS) do
        if v.sentinel == sentinel then return v end
    end
    return nil
end

-- ISWidgetRecipeCategories est aussi instancie par ISBuildPanel (menu Construire), qui ne
-- derive pas de ISHandCraftPanel : ce marqueur distingue les deux au moment de populate,
-- sans quoi le menu Construire heriterait de nos deux entrees.
ISHandCraftPanel.diyTidyOwner = true

local originalPopulate = ISWidgetRecipeCategories.populateCategoryList
function ISWidgetRecipeCategories:populateCategoryList()
    if not (self.callbackTarget and self.callbackTarget.diyTidyOwner) then
        originalPopulate(self)
        return
    end

    -- ⚠️ Garde de reentrance : originalPopulate, quand il ne retrouve pas la
    -- categorie selectionnee (nos sentinelles, ou nil au tout premier appel),
    -- se resette lui-meme sur Tout et redeclenche en cascade un rafraichissement
    -- qui peut rappeler cette fonction avant que l'appel en cours ne soit fini.
    -- Sans la garde, l'appel imbrique reconstruit la colonne en entier, puis
    -- l'appel exterieur, en reprenant la main, y insere une deuxieme fois ses
    -- propres entrees, les dupliquant.
    if self.diyTidyPopulating then return end
    self.diyTidyPopulating = true

    -- ⚠️ pcall : si originalPopulate (ou l'insertion qui suit) leve une erreur, le
    -- drapeau doit quand meme retomber, sinon la colonne ne se reconstruit plus
    -- jamais tant que ce panneau reste ouvert. error(err, 0) la relance telle
    -- quelle, sans lui ajouter une deuxieme position : celle d'origine suffit.
    local ok, err = pcall(function()
        -- ⚠️ originalPopulate renvoie lui-meme sur « Tout » (et ecrase selectedCategory)
        -- toute categorie absente de getCategoryList, avant qu'on ait pu la relire ici :
        -- nos sentinelles n'y etant jamais, il faut les lui cacher le temps de l'appel,
        -- sous peine de reset en cascade.
        local held = viewForSentinel(self.selectedCategory)
        if held then self.selectedCategory = "" end
        originalPopulate(self)
        if held then self.selectedCategory = held.sentinel end

        local list = self.recipeCategoryPanel
        local insertAt = 3
        -- Si une categorie normale est deja selectionnee, originalPopulate a pose
        -- list.selected sur sa position d'avant insertion : nos deux entrees la
        -- decalent d'autant, sinon la surbrillance migre sur une sentinelle.
        if not held and list.selected >= insertAt then
            list.selected = list.selected + #DIYTidy.VIEWS
        end
        for _, v in ipairs(DIYTidy.VIEWS) do
            list:insertItem(insertAt, getText("IGUI_CraftingCategories_" .. v.labelKey), v.sentinel)
            if held == v then
                list.selected = insertAt
            end
            insertAt = insertAt + 1
        end

        -- insertItem ne renumerote que l'item insere, et seul sort() reindexe la liste.
        for i, item in ipairs(list.items) do
            item.itemindex = i
        end
    end)

    self.diyTidyPopulating = false

    if not ok then
        error(err, 0)
    end
end

local originalCategoryList = ISHandCraftPanel.getCategoryList
function ISHandCraftPanel:getCategoryList()
    -- BaseCraftingLogic:getCategoryList() reconstruit une liste a partir des recettes
    -- actuellement chargees dans la logique : en vue entretien/recuperation/favoris, ce
    -- ne sont plus les recettes de fabrication. TidyFilter fige donc diyTidyCategories a
    -- chaque envoi d'une vraie liste de fabrication ; on le lit ici tel quel. Le gel
    -- stabilise la colonne, il ne « protege » pas Repair/Packing : ces categories sont
    -- classees en entretien par DIYTidy.classify, donc absentes de la liste figee comme
    -- de toute liste de fabrication.
    if self.diyTidyCategories then
        return self.diyTidyCategories
    end
    return originalCategoryList(self)
end

local originalCategoryChanged = ISHandCraftPanel.onCategoryChanged
function ISHandCraftPanel:onCategoryChanged(_category)
    local view = viewForSentinel(_category)
    local previous = self.diyTidyView

    if view then
        self.diyTidyView = view.id
    elseif _category == "*" then
        self.diyTidyView = "*"
    else
        self.diyTidyView = nil
    end

    local passed = view and "" or _category

    if self.diyTidyView ~= previous then
        -- Le filtre agit au moment du setRecipes : sans ce rafraichissement force, le clic
        -- ne changerait rien a l'ecran. Le true est indispensable, updateContainers rend
        -- faux quand les conteneurs n'ont pas bouge.
        self:refreshRecipeList(true)
    end

    originalCategoryChanged(self, passed)
end
