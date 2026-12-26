--[[
    Knox Forge - Outils de verification (client, mode debug uniquement)

    Le lint statique valide les fichiers ; il ne voit pas ce que le moteur a
    reellement charge. Une icone absente du .pack, un WorldStaticModel mal
    orthographie ou un fichier de recettes rejete au parsing passent le lint et
    ne se voient qu'en jeu, apres des heures de progression normale. Ces outils
    donnent la matiere et l'auditent en une minute.

    Clic droit au sol avec le mode debug actif -> « Knox Forge (debug) ».
    Aussi appelables depuis la console Lua : KnoxForge.Debug.audit() etc.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Debug = {}

local Debug = KnoxForge.Debug
local C = KnoxForge.Constants

local PREFIX = "KF_"

-- Matieres vanilla sans lesquelles aucune station Knox Forge ne se construit.
local VANILLA_MATERIALS = {
    "Base.Stone2", "Base.LargeStone", "Base.Clay", "Base.StoneBlock",
    "Base.IronIngot", "Base.SteelBar", "Base.IronBar", "Base.Charcoal",
    "Base.TreeBranch2", "Base.Plank", "Base.LongHandle", "Base.Handle",
    "Base.Hinge", "Base.Doorknob", "Base.WeldingRods", "Base.BlowTorch",
}

local TOOLS = {
    "Base.Tongs", "Base.CrudeWoodenTongs", "Base.BallPeenHammer", "Base.SmithingHammer",
    "Base.MetalworkingPliers", "Base.Sledgehammer",
}

local SKILLS = { "Blacksmith", "MetalWelding", "Masonry", "Woodwork", "Maintenance" }

-- setHaloNote n'a pas la meme signature selon les versions : le retour visuel
-- ne doit jamais faire echouer l'outil qui l'affiche.
local function halo(text, r, g, b)
    local player = getPlayer()
    if not player or not player.setHaloNote then return end
    if not pcall(function() player:setHaloNote(text, r, g, b, 400) end) then
        pcall(function() player:setHaloNote(text) end)
    end
end

----------------------------------------------------------------------
-- Collecte
----------------------------------------------------------------------
local function scriptItems()
    local out = {}
    local all = getScriptManager():getAllItems()
    if all == nil then return out end
    for i = 0, all:size() - 1 do
        local it = all:get(i)
        local name = it and it:getName()
        if name and luautils.stringStarts(name, PREFIX) then
            out[#out + 1] = it
        end
    end
    return out
end

local function scriptRecipes()
    local out = {}
    local all = ScriptManager.instance:getAllCraftRecipes()
    if all == nil then return out end
    for i = 0, all:size() - 1 do
        local r = all:get(i)
        local name = r and r:getName()
        if name and luautils.stringStarts(name, PREFIX) then
            out[#out + 1] = r
        end
    end
    return out
end

----------------------------------------------------------------------
-- Audit : ce que le moteur a reellement charge
----------------------------------------------------------------------
local function auditItems(report)
    local items = scriptItems()
    report[#report + 1] = string.format("items KF charges : %d", #items)

    local noIcon, noModel, noName = {}, {}, {}
    for _, it in ipairs(items) do
        local name = it:getName()

        local ok, tex = pcall(function() return it:getNormalTexture() end)
        if not ok or tex == nil then noIcon[#noIcon + 1] = name .. " (" .. tostring(it:getIcon()) .. ")" end

        for _, getter in ipairs({ "getWorldStaticModel", "getStaticModel" }) do
            local ok2, model = pcall(function() return it[getter](it) end)
            if ok2 and model ~= nil and model ~= "" then
                if getScriptManager():getModelScript(model) == nil then
                    noModel[#noModel + 1] = name .. " -> " .. model
                end
            end
        end

        local display = it:getDisplayName()
        if display == nil or display == "" or display == name then
            noName[#noName + 1] = name
        end
    end

    local function add(label, list)
        report[#report + 1] = string.format("  %s : %d", label, #list)
        for i = 1, math.min(#list, 15) do report[#report + 1] = "    - " .. list[i] end
        if #list > 15 then report[#report + 1] = string.format("    ... et %d autres", #list - 15) end
    end
    add("sans texture d'icone", noIcon)
    add("modele 3D introuvable", noModel)
    add("nom non traduit", noName)

    return #noIcon + #noModel + #noName
end

local function auditRecipes(report)
    local recipes = scriptRecipes()
    report[#report + 1] = string.format("recettes KF chargees : %d", #recipes)

    local noIcon, noName = {}, {}
    for _, r in ipairs(recipes) do
        local name = r:getName()
        local ok, tex = pcall(function() return r:getIconTexture() end)
        if not ok or tex == nil then noIcon[#noIcon + 1] = name end
        local ok2, tr = pcall(function() return r:getTranslationName() end)
        if not ok2 or tr == nil or tr == "" or tr == name then noName[#noName + 1] = name end
    end

    report[#report + 1] = string.format("  sans icone : %d", #noIcon)
    for i = 1, math.min(#noIcon, 15) do report[#report + 1] = "    - " .. noIcon[i] end
    report[#report + 1] = string.format("  nom non traduit : %d", #noName)
    for i = 1, math.min(#noName, 15) do report[#report + 1] = "    - " .. noName[i] end

    return #noIcon + #noName
end

local function auditEntities(report)
    -- Une entite dont le SpriteConfig a ete rejete (sprite duplique) n'est plus
    -- posable : le seul symptome cote joueur est son absence du menu Construire.
    local expected = {
        "KF_Anvil", "KF_Forge", "KF_Foundry", "KF_Workshop", "KF_Smokehouse", "KF_DryingRack",
        "KF_IronCrate", "KF_SteelChest", "KF_TitaniumVault",
        "KF_DryStoneWall", "KF_DryStoneFloor", "KF_DryStoneDoorFrame", "KF_DryStoneWindowFrame",
        "KF_StoneWall", "KF_BronzeWall", "KF_MetalWall", "KF_TitaniumWall", "KF_TungstenSteelWall",
        "KF_MetalDoor",
        "KF_StoneBarricade", "KF_BronzeBarricade", "KF_TitaniumBarricade", "KF_TungstenSteelBarricade",
    }
    local missing, known = {}, {}
    for _, id in ipairs(expected) do
        known[id] = true
        local ok, script = pcall(function() return getScriptManager():getGameEntityScript(id) end)
        if not ok or script == nil then missing[#missing + 1] = id end
    end

    -- Une entite chargee que cette liste ignore : la liste a pris du retard.
    local extra = {}
    local ok, all = pcall(function() return ScriptManager.instance:getAllGameEntities() end)
    if ok and all ~= nil then
        for i = 0, all:size() - 1 do
            local ok2, name = pcall(function() return all:get(i):getName() end)
            if ok2 and name and luautils.stringStarts(name, "KF_") and not known[name] then
                extra[#extra + 1] = name
            end
        end
    end

    if #missing == 0 then
        report[#report + 1] = string.format("entites KF : les %d stations et pieces repondent", #expected)
    else
        report[#report + 1] = "entites KF INTROUVABLES : " .. table.concat(missing, ", ")
    end
    for _, name in ipairs(extra) do
        report[#report + 1] = "  entite chargee hors liste d'audit : " .. name
    end
    return #missing + #extra
end

local function auditDeposits(report)
    local missing = {}
    for _, d in ipairs(C.Deposits) do
        local item = getScriptManager():getItem(d.primary)
        if item == nil then missing[#missing + 1] = d.id .. " -> " .. d.primary end
    end
    for oreId in pairs(C.OreTiers) do
        if getScriptManager():getItem(oreId) == nil then
            missing[#missing + 1] = "bonus -> " .. oreId
        end
    end
    report[#report + 1] = string.format("gisements : %d types, %d drops introuvables", #C.Deposits, #missing)
    for i = 1, math.min(#missing, 10) do report[#report + 1] = "    - " .. missing[i] end
    return #missing
end

function Debug.audit()
    local report = { "===== Knox Forge : audit du contenu charge =====" }
    local problems = 0
    problems = problems + auditItems(report)
    problems = problems + auditRecipes(report)
    problems = problems + auditEntities(report)
    problems = problems + auditDeposits(report)
    report[#report + 1] = string.format("===== %d problemes =====", problems)

    for _, line in ipairs(report) do print("[KnoxForge] " .. line) end

    halo(string.format("Audit Knox Forge : %d problemes (console)", problems),
         problems == 0 and 0 or 255, problems == 0 and 255 or 80, 80)
    return problems
end

----------------------------------------------------------------------
-- Dons
----------------------------------------------------------------------
local function give(inv, fullType, count)
    local script = getScriptManager():getItem(fullType)
    if script == nil then
        print("[KnoxForge] item inconnu : " .. tostring(fullType))
        return 0
    end
    for _ = 1, (count or 1) do inv:AddItem(fullType) end
    return count or 1
end

function Debug.giveAllItems()
    local player = getPlayer()
    if not player then return end
    local inv = player:getInventory()
    local n = 0
    for _, it in ipairs(scriptItems()) do
        n = n + give(inv, "Base." .. it:getName(), 1)
    end
    print(string.format("[KnoxForge] %d items KF donnes (un de chaque).", n))
    halo(string.format("%d items Knox Forge", n), 120, 255, 120)
end

function Debug.giveMaterials()
    local player = getPlayer()
    if not player then return end
    local inv = player:getInventory()
    local n = 0
    for _, it in ipairs(scriptItems()) do
        local name = it:getName()
        -- Les demi-produits : ce qui alimente les recettes, pas ce qui en sort.
        if string.find(name, "Ore") or string.find(name, "Ingot")
           or string.find(name, "Sheet") or string.find(name, "Bar")
           or string.find(name, "Chunk") or string.find(name, "Coal")
           or string.find(name, "Coat") or string.find(name, "Raw") then
            n = n + give(inv, "Base." .. name, 20)
        end
    end
    for _, ft in ipairs(VANILLA_MATERIALS) do n = n + give(inv, ft, 30) end
    for _, ft in ipairs(TOOLS) do n = n + give(inv, ft, 1) end
    print(string.format("[KnoxForge] %d objets donnes (matieres + outils).", n))
    halo("Matieres Knox Forge livrees", 120, 255, 120)
end

function Debug.maxSkills()
    local player = getPlayer()
    if not player then return end
    for _, skill in ipairs(SKILLS) do
        local perk = Perks[skill]
        if perk then
            for _ = 1, 10 do player:LevelPerk(perk) end
        end
    end
    print("[KnoxForge] competences de forge montees a 10.")
    halo("Competences a 10", 120, 255, 120)
end

----------------------------------------------------------------------
-- Prospection : le rapport en jeu ne montre que ce que le rang autorise ;
-- la console montre le balayage brut, seul moyen de verifier ce qui a
-- reellement ete lu autour du joueur.
----------------------------------------------------------------------
function Debug.prospectNow()
    local player = getPlayer()
    if not player or KnoxForge.Prospect == nil then return end
    local reading = KnoxForge.Prospect.reading(player)
    local scan = KnoxForge.Prospect.scan(player, reading.radius)
    print(string.format(
        "[KnoxForge] sondage : lecture=%d rang=%s rayon=%d cases=%d non-chargees=%d gisements=%d",
        reading.level, reading.rankKey, reading.radius, scan.squares, scan.unloaded, scan.count))
    for _, id in ipairs(scan.ids) do
        local e = scan.byId[id]
        print(string.format("[KnoxForge]   %s x%d, le plus proche a %d cases (%s, %s)",
            id, e.n, e.tiles, e.dir, e.wear))
    end
    local dominant = KnoxForge.ProspectReport.dominantFamily(scan)
    local added = KnoxForge.Prospect.record(player, scan, reading, dominant)
    KnoxForge.ProspectReport.show(player, scan, reading, added)
end

function Debug.prospectForget()
    local player = getPlayer()
    if not player or KnoxForge.Prospect == nil then return end
    KnoxForge.Prospect.forget(player)
    print("[KnoxForge] carnet de prospection efface.")
    halo("Carnet de prospection efface", 255, 200, 120)
end

----------------------------------------------------------------------
-- Menu contextuel
----------------------------------------------------------------------
local function onFillMenu(playerNum, context, worldobjects, test)
    if test or not isDebugEnabled() then return end
    if not context then return end

    local sub = ISContextMenu:getNew(context)
    context:addSubMenu(context:addOption("Knox Forge (debug)", worldobjects, nil), sub)

    sub:addOption("Auditer le contenu charge", nil, Debug.audit)
    sub:addOption("Donner un de chaque item", nil, Debug.giveAllItems)
    sub:addOption("Donner les matieres et outils", nil, Debug.giveMaterials)
    sub:addOption("Monter les competences a 10", nil, Debug.maxSkills)
    if KnoxForge.debugSpawnAllDeposits then
        sub:addOption("Poser un gisement de chaque type", nil, KnoxForge.debugSpawnAllDeposits)
    end
    if KnoxForge.debugScanDeposits then
        sub:addOption("Compter les gisements alentour", nil, function() KnoxForge.debugScanDeposits(50) end)
    end
    if KnoxForge.debugRegrowAll then
        sub:addOption("Faire repousser les gisements epuises", nil, KnoxForge.debugRegrowAll)
    end
    if KnoxForge.Prospect then
        sub:addOption("Sonder ici (detail en console)", nil, Debug.prospectNow)
        sub:addOption("Effacer le carnet de prospection", nil, Debug.prospectForget)
    end
end

Events.OnFillWorldObjectContextMenu.Add(onFillMenu)

return KnoxForge.Debug
