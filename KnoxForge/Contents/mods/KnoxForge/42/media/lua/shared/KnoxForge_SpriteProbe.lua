--[[
    Knox Forge - Les tuiles du mod sont-elles enregistrees ? (partage)

    IsoSpriteManager:getSprite(nom) et le global getSprite(nom) rendent tous
    deux un sprite pour un nom inconnu, mais SANS NOM : c'est getName() qui
    discrimine, pas nil. IsoObject.new(case, nom), lui, donne un sprite sans
    nom meme pour une tuile vanilla ; seul IsoObject.new(cellule, case, sprite)
    garde le nom. La sonde imprime les quatre chemins pour une tuile vanilla,
    deux tuiles du mod et un nom bidon qui sert de temoin.
]]

local NAMES = { "boulders_0", "knoxforge_ore_12", "knoxforge_hearth_0", "kf_zz_nexistepas" }

local function nameOrWhy(ok, sprite)
    if not ok or sprite == nil then return "nil" end
    local ok2, n = pcall(function() return sprite:getName() end)
    if not ok2 or n == nil then return "ANONYME" end
    return tostring(n)
end

local function viaManager(name)
    return nameOrWhy(pcall(function() return IsoSpriteManager.instance:getSprite(name) end))
end

local function viaGlobal(name)
    return nameOrWhy(pcall(function() return getSprite(name) end))
end

local function objectName(ok, obj)
    if not ok or obj == nil then return "IsoObject.new nil" end
    local spr = obj:getSprite()
    if spr == nil then return "getSprite() nil" end
    if spr:getName() == nil then return "nom nil" end
    return tostring(spr:getName())
end

local function viaObjectByName(name, square)
    if square == nil then return "pas de case" end
    return objectName(pcall(function() return IsoObject.new(square, name) end))
end

local function viaObjectBySprite(name, square)
    if square == nil then return "pas de case" end
    return objectName(pcall(function()
        return IsoObject.new(getCell(), square, getSprite(name))
    end))
end

local function probe()
    local player = getPlayer and getPlayer() or nil
    local square = player and player:getSquare() or nil
    for _, name in ipairs(NAMES) do
        print(string.format("[KnoxForge] sonde %-18s manager=%s | getSprite=%s | objet(case,nom)=%s | objet(cellule,case,sprite)=%s",
              name, viaManager(name), viaGlobal(name),
              viaObjectByName(name, square), viaObjectBySprite(name, square)))
    end
end

-- ⚠️ Pas OnLoadedTileDefinitions : il part avant que le Lua des mods soit
-- charge, la sonde ne se serait jamais declenchee.
Events.OnGameStart.Add(probe)
