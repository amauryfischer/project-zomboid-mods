--[[
    Knox Forge - Nommer l'objet qui fait planter le clic droit (client, -debug)

    ISWorldObjectContextMenuLogic.fetch lit getSprite():getName() sans garde sur
    chaque objet de la case. Un objet pose par un mod sans sprite valide fait
    donc planter le menu du jeu de base, avant qu'aucun mod ne soit consulte :
    l'erreur ne nomme ni le coupable ni son mod.

    Ce fichier s'intercale avant fetch et journalise la case. Il ne tourne qu'en
    -debug et ne change rien au jeu.
]]

if not getDebug() then return end
if ISWorldObjectContextMenu == nil then return end
print("[KnoxForge] journal du clic droit actif (-debug)")

local function safeCall(fn, fallback)
    local ok, value = pcall(fn)
    if ok and value ~= nil then return tostring(value) end
    return fallback
end

local function describe(o, i)
    local cls = safeCall(function() return o:getClass():getSimpleName() end, "classe inconnue")
    local nom = safeCall(function() return o:getName() end, "sans nom")
    local spr = safeCall(function()
        local s = o:getSprite()
        return s and s:getName() or nil
    end, nil)
    local line = "[KnoxForge]   " .. i .. ". " .. cls .. " nom=" .. nom
    if spr == nil then
        line = line .. " SPRITE SANS NOM -- objet fautif"
    else
        line = line .. " sprite=" .. spr
    end
    print(line)
end

local original = ISWorldObjectContextMenu.createMenu

function ISWorldObjectContextMenu.createMenu(player, worldobjects, x, y, test)
    if worldobjects ~= nil then
        print("[KnoxForge] --- clic droit, " .. #worldobjects .. " objet(s) ---")
        for i = 1, #worldobjects do
            describe(worldobjects[i], i)
        end
    end
    return original(player, worldobjects, x, y, test)
end
