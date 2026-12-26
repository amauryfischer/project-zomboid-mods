--[[
    Knox Forge - Prospection : lecture du sol (shared)

    Le mod pose quinze types de gisements repartis selon l'eloignement des
    villes, et rien ne rendait cette geographie lisible : on tombait sur un
    filon par hasard. Ce module balaye les cases chargees autour du joueur,
    en tire un releve dont la precision depend de la Maconnerie et de l'outil,
    et l'ecrit dans le carnet du personnage (sa ModData).

    Le balayage reprend celui de KnoxForge.debugScanDeposits : la ModData d'un
    gisement vit soit sur l'IsoObject pose, soit sur la case (repli sans
    sprite). Elle n'est jamais modifiee ici.

    ⚠️ Une case non chargee ne repond pas : getGridSquare rend nil et le
    gisement qui s'y trouvera n'existe pas encore. C'est pourquoi la portee est
    plafonnee et le rapport dit quand la lecture est partielle.
]]

require "KnoxForge_ProspectConstants"

if KnoxForge == nil then KnoxForge = {} end
if KnoxForge.Prospect == nil then KnoxForge.Prospect = {} end

local Prospect = KnoxForge.Prospect
local P = KnoxForge.ProspectConstants

----------------------------------------------------------------------
-- Reglages de bac a sable
----------------------------------------------------------------------
function Prospect.sandbox(name, default)
    if KnoxForge.Mining and KnoxForge.Mining.sandbox then
        return KnoxForge.Mining.sandbox(name, default)
    end
    local ok, value = pcall(function() return SandboxVars.KnoxForge[name] end)
    if ok and value ~= nil then return value end
    return default
end

function Prospect.enabled()
    return Prospect.sandbox("ProspectEnabled", true) ~= false
end

function Prospect.radiusSetting()
    local r = tonumber(Prospect.sandbox("ProspectRadius", P.DefaultRadius)) or P.DefaultRadius
    if r < P.MinRadius then r = P.MinRadius end
    if r > P.MaxRadius then r = P.MaxRadius end
    return math.floor(r)
end

----------------------------------------------------------------------
-- Outil de sondage
----------------------------------------------------------------------
local function tierOfItem(item)
    if item == nil or KnoxForge.Tags == nil then return nil end
    for tier = P.MaxToolTier, 0, -1 do
        if KnoxForge.Tags.hasTag(item, P.ToolTagPrefix .. tier) then return tier end
    end
    return nil
end

-- Le sondage ne demande pas d'equiper quoi que ce soit : l'outil compte des
-- qu'il est sur soi, sac compris.
function Prospect.findTool(player)
    if player == nil then return nil, P.BareHandsTier end
    local best, bestTier = nil, P.BareHandsTier

    local function consider(item)
        local tier = tierOfItem(item)
        if tier ~= nil and tier > bestTier then best, bestTier = item, tier end
    end

    for _, getter in ipairs({ "getPrimaryHandItem", "getSecondaryHandItem" }) do
        if player[getter] then consider(player[getter](player)) end
    end

    local inv = player.getInventory and player:getInventory() or nil
    local items = inv and inv.getItems and inv:getItems() or nil
    if items ~= nil then
        for i = 0, items:size() - 1 do
            local it = items:get(i)
            consider(it)
            -- Un sac porte n'est pas dans l'inventaire principal : sans cette
            -- descente, l'outil range dedans ne compterait pas.
            if it and it.getInventory then
                local sub = it:getInventory()
                local subItems = sub and sub.getItems and sub:getItems() or nil
                if subItems ~= nil then
                    for j = 0, subItems:size() - 1 do consider(subItems:get(j)) end
                end
            end
        end
    end

    return best, bestTier
end

function Prospect.toolProfile(tier)
    return P.Tools[tier] or P.Tools[P.BareHandsTier]
end

----------------------------------------------------------------------
-- Niveau de lecture et rangs
----------------------------------------------------------------------
function Prospect.masonryLevel(player)
    if player == nil or player.getPerkLevel == nil then return 0 end
    local ok, level = pcall(function() return player:getPerkLevel(Perks.Masonry) end)
    if ok and level ~= nil then return level end
    return 0
end

function Prospect.rankIndexFor(level)
    local index = 1
    for i = 1, #P.Ranks do
        if level >= P.Ranks[i].min then index = i end
    end
    return index
end

-- Tout ce qui decide de la finesse du releve, en un seul endroit : le rapport
-- l'affiche tel quel pour que le joueur sache d'ou vient sa lecture.
function Prospect.reading(player)
    local tool, tier = Prospect.findTool(player)
    local profile = Prospect.toolProfile(tier)
    local masonry = Prospect.masonryLevel(player)
    local level = masonry + profile.rank
    local index = Prospect.rankIndexFor(level)

    -- Le bonus de portee de l'outil ne doit pas faire sortir le balayage de la
    -- zone chargee : au-dela de MaxRadius on lirait « rien » faute de cases.
    local radius = math.floor(Prospect.radiusSetting() * profile.radius)
    if radius > P.MaxRadius then radius = P.MaxRadius end

    local nextRank = P.Ranks[index + 1]
    return {
        tool = tool,
        toolTier = tier,
        profile = profile,
        masonry = masonry,
        level = level,
        rankIndex = index,
        rankKey = P.Ranks[index].key,
        nextLevel = nextRank and nextRank.min or nil,
        nextKey = nextRank and nextRank.key or nil,
        radius = radius,
    }
end

----------------------------------------------------------------------
-- Sol sondable : meme regle que la pose des gisements (DepositSpawner
-- isNaturalGround, qui reste local a son fichier).
----------------------------------------------------------------------
function Prospect.isDiggableGround(square)
    local C = KnoxForge.Constants
    if square == nil or C == nil then return false end
    if square:getZ() ~= 0 then return false end
    if square:getBuilding() ~= nil or square:hasWater() then return false end

    local floor = square:getFloor()
    local sprite = floor and floor:getSprite() or nil
    local name = sprite and sprite:getName() or nil
    if name == nil then return false end
    for i = 1, #C.NaturalFloorPrefixes do
        if luautils.stringStarts(name, C.NaturalFloorPrefixes[i]) then return true end
    end
    return false
end

----------------------------------------------------------------------
-- Balayage
----------------------------------------------------------------------
local function depositModDataOf(square)
    local C = KnoxForge.Constants
    if C == nil then return nil end
    local objects = square.getObjects and square:getObjects() or nil
    if objects ~= nil then
        for i = 0, objects:size() - 1 do
            local obj = objects:get(i)
            local md = obj and obj.getModData and obj:getModData() or nil
            if md and md[C.ModDataKey_DepositType] then return md end
        end
    end
    local md = square.getModData and square:getModData() or nil
    if md and md[C.ModDataKey_DepositType] then return md end
    return nil
end

function Prospect.familyOf(depositId)
    local family = P.FamilyByDeposit[depositId]
    if family ~= nil then return family end
    local C = KnoxForge.Constants
    local def = C and C.DepositById[depositId] or nil
    return P.FamilyByTier[def and def.tier or 0] or "Common"
end

local function directionKey(dx, dy)
    if dx == 0 and dy == 0 then return "Here" end
    local adx, ady = math.abs(dx), math.abs(dy)
    local ns = dy < 0 and "N" or "S"
    local ew = dx > 0 and "E" or "W"
    if adx <= ady * 0.4 then return ns end
    if ady <= adx * 0.4 then return ew end
    return ns .. ew
end

-- Usure du gisement, dans les memes termes que le menu de minage.
local function wearKey(md)
    local C = KnoxForge.Constants
    local hits = md[C.ModDataKey_DepositHits]
    local max = md[C.ModDataKey_DepositHitsMax]
    if max == nil or max <= 0 then
        local def = C.DepositById[md[C.ModDataKey_DepositType]]
        max = def and def.hits or 100
    end
    if hits == nil then hits = max end
    local ratio = hits / max
    for _, state in ipairs(C.WearStates) do
        if ratio >= state.ratio then return state.key end
    end
    return "Spent"
end

function Prospect.scan(player, radius)
    local out = { byId = {}, ids = {}, spots = {}, count = 0, unloaded = 0, squares = 0,
                  x = 0, y = 0, radius = radius }
    local cell = player and player.getCell and player:getCell() or nil
    if cell == nil or KnoxForge.Constants == nil then return out end

    local px, py = math.floor(player:getX()), math.floor(player:getY())
    out.x, out.y, out.radius = px, py, radius
    local limit = radius * radius

    for dx = -radius, radius do
        for dy = -radius, radius do
            if dx * dx + dy * dy <= limit then
                out.squares = out.squares + 1
                local sq = cell:getGridSquare(px + dx, py + dy, 0)
                if sq == nil then
                    out.unloaded = out.unloaded + 1
                else
                    local md = depositModDataOf(sq)
                    if md ~= nil then
                        local C = KnoxForge.Constants
                        local id = md[C.ModDataKey_DepositType]
                        local dist = math.sqrt(dx * dx + dy * dy)
                        local entry = out.byId[id]
                        if entry == nil then
                            entry = { id = id, n = 0, dist = dist, dx = dx, dy = dy, wear = wearKey(md) }
                            out.byId[id] = entry
                            out.ids[#out.ids + 1] = id
                        elseif dist < entry.dist then
                            entry.dist, entry.dx, entry.dy, entry.wear = dist, dx, dy, wearKey(md)
                        end
                        entry.n = entry.n + 1
                        out.count = out.count + 1
                        out.spots[#out.spots + 1] = { id = id, x = px + dx, y = py + dy }
                    end
                end
            end
        end
    end

    for _, entry in pairs(out.byId) do
        entry.dir = directionKey(entry.dx, entry.dy)
        entry.tiles = math.floor(entry.dist + 0.5)
    end
    return out
end

----------------------------------------------------------------------
-- Eloignement de la cellule, tel que le spawner l'a echantillonne. C'est ce
-- qui dit au joueur pourquoi tel minerai ne sort jamais pres de chez lui.
----------------------------------------------------------------------
function Prospect.cellRemoteness(x, y)
    local ok, value = pcall(function()
        local st = ModData.getOrCreate(P.SpawnerModDataKey)
        if st == nil or st.remote == nil then return nil end
        return st.remote[math.floor(x / P.CellSize) .. ":" .. math.floor(y / P.CellSize)]
    end)
    if ok then return value end
    return nil
end

function Prospect.depositsByRemoteness(remote)
    local C = KnoxForge.Constants
    local here, beyond = {}, {}
    if C == nil then return here, beyond end
    for i = 1, #C.Deposits do
        local d = C.Deposits[i]
        if (d.remoteness or 0) <= remote then
            here[#here + 1] = d
        else
            beyond[#beyond + 1] = d
        end
    end
    return here, beyond
end

----------------------------------------------------------------------
-- Carnet du personnage
----------------------------------------------------------------------
function Prospect.book(player)
    if player == nil or player.getModData == nil then return nil end
    local md = player:getModData()
    if md == nil then return nil end
    local book = md[P.ModDataKey]
    if book == nil then
        book = {}
        md[P.ModDataKey] = book
    end
    if book.samples == nil then book.samples = {} end
    if book.spots == nil then book.spots = {} end
    return book
end

-- Lecture seule : la carte du monde passe ici a chaque image et n'a aucune
-- raison d'ecrire dans la ModData du personnage.
function Prospect.peek(player)
    if player == nil or player.getModData == nil then return nil end
    local md = player:getModData()
    return md and md[P.ModDataKey] or nil
end

function Prospect.sectorKey(x, y)
    return math.floor(x / P.SectorSize) .. ":" .. math.floor(y / P.SectorSize)
end

function Prospect.hours()
    local gt = getGameTime()
    if gt == nil or gt.getWorldAgeHours == nil then return 0 end
    return gt:getWorldAgeHours()
end

-- Le carnet vit dans la sauvegarde : on ne garde que les releves les plus
-- recents une fois le plafond atteint.
local function trim(store, max)
    local n = 0
    for _ in pairs(store) do n = n + 1 end
    while n > max do
        local oldestKey, oldest = nil, nil
        for key, entry in pairs(store) do
            local hour = entry.hour or 0
            if oldest == nil or hour < oldest then oldestKey, oldest = key, hour end
        end
        if oldestKey == nil then return end
        store[oldestKey] = nil
        n = n - 1
    end
end

-- Un gisement epuise disparait du monde : ce qui n'est plus trouve dans le
-- rayon balaye sort de la carte, sinon le carnet finit par mentir.
local function pruneSpots(book, scan)
    local seen = {}
    for _, spot in ipairs(scan.spots) do seen[spot.x .. ":" .. spot.y] = true end
    local limit = scan.radius * scan.radius
    for key, spot in pairs(book.spots) do
        if not seen[key] then
            local dx, dy = (spot.x or 0) - scan.x, (spot.y or 0) - scan.y
            if dx * dx + dy * dy <= limit then book.spots[key] = nil end
        end
    end
end

function Prospect.record(player, scan, reading, dominant)
    local book = Prospect.book(player)
    if book == nil then return 0 end

    pruneSpots(book, scan)

    local hour = Prospect.hours()
    book.samples[Prospect.sectorKey(scan.x, scan.y)] = {
        x = scan.x, y = scan.y, hour = hour,
        rank = reading.rankIndex, count = scan.count, family = dominant,
    }

    -- Le releve ne pose des points precis que lorsque le personnage sait
    -- reellement ce qu'il a sous les pieds.
    local added = 0
    if reading.rankIndex >= 3 then
        for _, spot in ipairs(scan.spots) do
            local key = spot.x .. ":" .. spot.y
            if book.spots[key] == nil then added = added + 1 end
            book.spots[key] = { id = spot.id, x = spot.x, y = spot.y, hour = hour }
        end
    end

    trim(book.samples, P.MaxSamples)
    trim(book.spots, P.MaxSpots)
    return added
end

function Prospect.lastSample(player, x, y)
    local book = Prospect.peek(player)
    if book == nil or book.samples == nil then return nil end
    return book.samples[Prospect.sectorKey(x, y)]
end

function Prospect.forget(player)
    local book = Prospect.book(player)
    if book == nil then return end
    book.samples = {}
    book.spots = {}
end

return KnoxForge.Prospect
