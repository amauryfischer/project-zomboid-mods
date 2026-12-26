--[[
    Knox Forge - Deposit Spawner (server)

    Un gisement au plus par chunk de 10x10. Le tirage et la case sont une
    fonction de la graine de la partie et des coordonnees : recharger un chunk
    redonne la meme reponse. Le chunk servi est marque dans le ModData global.
    Un gisement epuise y est note aussi : il repousse au meme endroit, meme
    minerai, apres DepositRegrowDays jours de jeu.

    ⚠️ B42 : IsoCell n'a pas de getModData(), PropertyContainer:Is() n'existe
    plus (has(IsoFlagType) a la place).
]]

if KnoxForge == nil then KnoxForge = {} end
if KnoxForge.DepositSpawner == nil then KnoxForge.DepositSpawner = {} end

local Spawner = KnoxForge.DepositSpawner
local C = KnoxForge.Constants
if C == nil then
    print("[KnoxForge] DepositSpawner: KnoxForge.Constants not loaded yet, deferring.")
    return
end

local CELL_SIZE       = 300
local CHUNK_SIZE      = 10
local ZONE_SAMPLES    = 10
local DEEP_FOREST_RATIO = 0.30
local PLACEMENT_RADIUS  = 3
local MODDATA_KEY     = "KnoxForge_Deposits"
-- Repartition geographique : TownZone/TrailerPark = proximite d'une ville,
-- DeepForest/OrganicForest = recul (docs/research/2026-09-03-worldgen-b42.md §c).
local TOWN_ZONES      = { TownZone = true, TrailerPark = true }
local REMOTE_ZONES    = { DeepForest = true, OrganicForest = true }

local state = nil

local function getState()
    if state == nil then
        state = ModData.getOrCreate(MODDATA_KEY)
        if state.chunks == nil then state.chunks = {} end
        if state.remote == nil then state.remote = {} end
        if state.regrow == nil then state.regrow = {} end
        if state.seed == nil then state.seed = ZombRand(100000) end
    end
    return state
end

local function resetState()
    state = nil
end

----------------------------------------------------------------------
-- Eloignement d'une cellule, echantillonne une seule fois puis persiste.
-- Aucune cellule n'est exclue : c'est le test de sol naturel, case par case,
-- qui decide ou un gisement peut se poser.
----------------------------------------------------------------------
local function cellRemoteness(cx, cy)
    local st = getState()
    local key = cx .. ":" .. cy
    if st.remote[key] ~= nil then return st.remote[key] end

    local deepHits, townHits = 0, 0
    for _ = 1, ZONE_SAMPLES do
        local zones = getZones(cx * CELL_SIZE + ZombRand(CELL_SIZE),
                               cy * CELL_SIZE + ZombRand(CELL_SIZE), 0)
        if zones ~= nil then
            for i = 0, zones:size() - 1 do
                local zone = zones:get(i)
                local zt = zone and zone:getType()
                if zt ~= nil then
                    if REMOTE_ZONES[zt] then deepHits = deepHits + 1 end
                    if TOWN_ZONES[zt] then townHits = townHits + 1 end
                end
            end
        end
    end

    local remoteness
    if townHits > 0 then
        remoteness = 0
    elseif (deepHits / ZONE_SAMPLES) >= DEEP_FOREST_RATIO then
        remoteness = 3
    elseif deepHits > 0 then
        remoteness = 2
    else
        remoteness = 1
    end
    st.remote[key] = remoteness
    return remoteness
end

local function pickDepositDef(cellRemote)
    if KnoxForge.Mining and KnoxForge.Mining.sandbox
       and not KnoxForge.Mining.sandbox("RemoteOreEnabled", true) then
        cellRemote = C.MaxRemoteness
    end
    local total, pool = 0, {}
    for i = 1, #C.Deposits do
        local d = C.Deposits[i]
        if (d.remoteness or 0) <= cellRemote then
            total = total + d.weight
            pool[#pool + 1] = d
        end
    end
    if #pool == 0 then return C.Deposits[1] end
    local roll, acc = ZombRandFloat(0, total), 0
    for i = 1, #pool do
        acc = acc + pool[i].weight
        if roll <= acc then return pool[i] end
    end
    return pool[#pool]
end

----------------------------------------------------------------------
-- Sol naturel : dehors, de plain-pied, libre, sur une tuile de terrain.
-- La liste de prefixes couvre l'herbe de base B42 autant que les melanges ;
-- s'en tenir a blends_natural_01 ne laissait passer presque aucune case.
----------------------------------------------------------------------
local function isNaturalGround(sq)
    if sq == nil or sq:getZ() ~= 0 then return false end
    if sq:getBuilding() ~= nil or sq:hasWater() or sq:isVehicleIntersecting() then return false end
    if not sq:isFree(false) then return false end

    local floor = sq:getFloor()
    local name = floor and floor:getSprite() and floor:getSprite():getName() or nil
    if name == nil then return false end
    for i = 1, #C.NaturalFloorPrefixes do
        if luautils.stringStarts(name, C.NaturalFloorPrefixes[i]) then return true end
    end
    return false
end

local function pickSpriteName(def)
    local list = def.sprites or C.DepositSprites
    if list == nil or #list == 0 then return nil end
    return list[ZombRand(#list) + 1]
end

----------------------------------------------------------------------
-- Un gisement laisse un eboulis autour de lui : de quoi ramasser la pierre
-- et le bois du premier outil sans passer par la fouille.
----------------------------------------------------------------------
local function scatterAround(square, depositId)
    local cell = square:getCell()
    if cell == nil then return end
    local x, y = square:getX(), square:getY()

    -- Les rochers vanilla sont tous gris : rien ne distingue un filon de cuivre
    -- d'un tas de cailloux sans clic droit. Un echantillon du minerai pose a
    -- cote se voit de loin et dit ce que le rocher contient.
    local def = C.DepositById[depositId]
    if def and def.primary and def.primary ~= "Base.Stone2" then
        local sq = cell:getGridSquare(x + ZombRand(3) - 1, y + ZombRand(3) - 1, 0)
        if isNaturalGround(sq) then
            sq:AddWorldInventoryItem(def.primary, ZombRandFloat(0.2, 0.8), ZombRandFloat(0.2, 0.8), 0.0)
        end
    end

    for _, spec in ipairs(C.DepositScatter) do
        local count = spec.min + ZombRand(spec.max - spec.min + 1)
        for _ = 1, count do
            local sq = cell:getGridSquare(x + ZombRand(5) - 2, y + ZombRand(5) - 2, 0)
            if isNaturalGround(sq) then
                sq:AddWorldInventoryItem(spec.item, ZombRandFloat(0.1, 0.9), ZombRandFloat(0.1, 0.9), 0.0)
            end
        end
    end
end

-- Combien de coups un gisement encaisse : le curseur permet d'en faire une
-- mine qu'on exploite sur plusieurs jours, ou un caillou qui part vite.
local function hitsMultiplier()
    if KnoxForge.Mining and KnoxForge.Mining.sandbox then
        return KnoxForge.Mining.sandbox("DepositHits", 1.0)
    end
    return 1.0
end

-- ⚠️ IsoObject.new(case, nom) fabrique un sprite SANS NOM, meme pour une tuile
-- vanilla. Le clic droit du jeu de base (ISWorldObjectContextMenuLogic.fetch)
-- lit getSprite():getName() sans garde et plante sur la case entiere, avant
-- meme que le moindre mod soit consulte. Le jeu de base construit ses objets
-- avec IsoObject.new(getCell(), case, getSprite(nom)) : le sprite vient du
-- gestionnaire et garde son nom. Un nom inconnu y donne un sprite anonyme,
-- d'ou le test sur getName() avant de poser quoi que ce soit ; on retombe
-- alors sur un rocher vanilla plutot que de priver le joueur du gisement.
local function tryRock(square, spriteName)
    if spriteName == nil then return nil, "nom nil" end
    local sprite = getSprite(spriteName)
    if sprite == nil or sprite:getName() == nil then return nil, "tuile inconnue" end
    local obj = IsoObject.new(getCell(), square, sprite)
    if obj == nil then return nil, "IsoObject.new nil" end
    local spr = obj:getSprite()
    if spr == nil or spr:getName() == nil then return nil, "sprite anonyme" end
    return obj
end

-- Un gisement sans rocher est invisible : le journal doit dire lequel, et
-- pour quelle raison chaque sprite a ete refuse. Une fois par type, sinon le
-- journal se noie.
local reportedFlat = {}
local function reportFlat(def, reasons)
    if reportedFlat[def.id] then return end
    reportedFlat[def.id] = true
    print("[KnoxForge] gisement " .. def.id .. " pose a plat, sprites refuses : "
          .. table.concat(reasons, ", "))
end

local function spawnRock(square, def)
    local reasons = {}
    local name = pickSpriteName(def)
    local target, why = tryRock(square, name)
    if target ~= nil then return target end
    reasons[#reasons + 1] = tostring(name) .. " (" .. why .. ")"

    local fallback = C.SpritesCommonRock
    for _ = 1, 4 do
        name = fallback[ZombRand(#fallback) + 1]
        target, why = tryRock(square, name)
        if target ~= nil then
            if not KnoxForge.warnedTiles then
                KnoxForge.warnedTiles = true
                print("[KnoxForge] tuiles du mod non enregistrees, gisements "
                      .. "poses sur des rochers du jeu de base.")
            end
            return target
        end
        reasons[#reasons + 1] = name .. " (" .. why .. ")"
    end
    reportFlat(def, reasons)
    return nil
end


local function placeDeposit(square, depositId, quiet)
    local def = C.DepositById[depositId]
    if def == nil then return false end

    local target = spawnRock(square, def)
    local md = target and target:getModData() or square:getModData()
    if md == nil then return false end
    md[C.ModDataKey_DepositType]  = depositId
    local hits = math.max(1, math.floor((def.hits or 100) * hitsMultiplier()))
    md[C.ModDataKey_DepositHits]    = hits
    md[C.ModDataKey_DepositHitsMax] = hits
    md[C.ModDataKey_RequiredTier] = def.tier

    if target ~= nil then
        square:AddTileObject(target)
        -- setName prend une chaine deja traduite et doit etre appele une fois
        -- l'objet pose, pour que sendObjectChange sache par quelle case notifier.
        target:setName(getText("IGUI_KF_Deposit_" .. depositId))
        if isServer() then
            target:sendObjectChange(IsoObjectChange.NAME)
            if target.transmitCompleteItemToClients then
                target:transmitCompleteItemToClients()
            end
        end
    else
        square:AddWorldInventoryItem("Base.Stone2", 0.5, 0.5, 0.0)
    end

    -- Une repousse ne redistribue rien : sinon chaque cycle empile pierres et
    -- echantillons autour du rocher.
    if not quiet then scatterAround(square, depositId) end
    return true
end

----------------------------------------------------------------------
-- Repousse. L'entree vit dans le ModData global ; la case se recharge soit
-- a son chargement, soit au balayage horaire quand le joueur campe dessus.
----------------------------------------------------------------------
local function regrowDays()
    if KnoxForge.Mining and KnoxForge.Mining.sandbox then
        return tonumber(KnoxForge.Mining.sandbox("DepositRegrowDays", 7)) or 7
    end
    return 7
end

local function worldHours()
    local gt = getGameTime()
    return gt and gt:getWorldAgeHours() or 0
end

local function chunkKeyOf(x, y)
    return math.floor(x / CHUNK_SIZE) .. ":" .. math.floor(y / CHUNK_SIZE)
end

function Spawner.onExhausted(square, depositId)
    if square == nil or depositId == nil or regrowDays() <= 0 then return end
    local x, y = square:getX(), square:getY()
    getState().regrow[chunkKeyOf(x, y)] = { x = x, y = y, id = depositId, at = worldHours() }
end

-- Une case batie ou occupee depuis l'epuisement ne rend pas le filon.
local function canRegrow(square)
    if square:getBuilding() ~= nil or square:hasWater() then return false end
    if square:isSolid() or square:isSolidTrans() then return false end
    local md = square:getModData()
    return not (md and md[C.ModDataKey_DepositType])
end

-- Rend true quand l'entree est consommee : gisement repousse ou emplacement
-- perdu. Une case non chargee laisse l'entree en attente.
local function tryRegrow(chunkKey, entry, square)
    if worldHours() - (entry.at or 0) < regrowDays() * 24 then return false end
    square = square or getCell():getGridSquare(entry.x, entry.y, 0)
    if square == nil then return false end
    if canRegrow(square) then
        placeDeposit(square, entry.id, true)
    else
        print(string.format("[KnoxForge] gisement %s perdu en (%d, %d) : case occupee.",
                            tostring(entry.id), entry.x, entry.y))
    end
    getState().regrow[chunkKey] = nil
    return true
end

local function sweepRegrow()
    local st = getState()
    for chunkKey, entry in pairs(st.regrow) do
        tryRegrow(chunkKey, entry, nil)
    end
end

----------------------------------------------------------------------
-- Une seule case candidate par chunk, toujours la meme : un tirage au hasard
-- a chaque chargement finissait par remplir tous les chunks.
----------------------------------------------------------------------
local function chunkRoll(cx, cy, salt)
    local v = math.sin(cx * 12.9898 + cy * 78.233 + (getState().seed + salt) * 37.719) * 43758.5453
    return v - math.floor(v)
end

function Spawner.isDepositSquare(x, y, density)
    local cx, cy = math.floor(x / CHUNK_SIZE), math.floor(y / CHUNK_SIZE)
    local spot = math.floor(chunkRoll(cx, cy, 1) * CHUNK_SIZE * CHUNK_SIZE)
    if (x % CHUNK_SIZE) + (y % CHUNK_SIZE) * CHUNK_SIZE ~= spot then return false end
    return chunkRoll(cx, cy, 2) < C.ChunkDepositChance * density
end

local function onLoadGridsquare(square)
    if square == nil or square:getZ() ~= 0 then return end

    local st = getState()
    local x, y = square:getX(), square:getY()
    local chunkKey = chunkKeyOf(x, y)
    local pending = st.regrow[chunkKey]
    if pending ~= nil then
        if pending.x == x and pending.y == y then tryRegrow(chunkKey, pending, square) end
        return
    end
    if st.chunks[chunkKey] then return end

    local density = 1.0
    if KnoxForge.Mining and KnoxForge.Mining.sandbox then
        density = KnoxForge.Mining.sandbox("DepositDensity", 1.0)
    end
    if not Spawner.isDepositSquare(x, y, density) then return end
    if not isNaturalGround(square) then return end

    st.chunks[chunkKey] = true
    local remote = cellRemoteness(math.floor(x / CELL_SIZE), math.floor(y / CELL_SIZE))
    placeDeposit(square, pickDepositDef(remote).id)
end

----------------------------------------------------------------------
-- Debug (console Lua)
----------------------------------------------------------------------
function KnoxForge.debugDepositState()
    local st = getState()
    local chunks, waiting = 0, 0
    for _ in pairs(st.chunks) do chunks = chunks + 1 end
    for _ in pairs(st.regrow) do waiting = waiting + 1 end
    print(string.format("[KnoxForge] chunks marques=%d chance/chunk=%.2f repousses en attente=%d",
                        chunks, C.ChunkDepositChance, waiting))
end

-- Force l'echeance de toutes les repousses en attente, puis balaye.
function KnoxForge.debugRegrowAll()
    local st = getState()
    local n = 0
    for _, entry in pairs(st.regrow) do entry.at = -1e9; n = n + 1 end
    sweepRegrow()
    local left = 0
    for _ in pairs(st.regrow) do left = left + 1 end
    print(string.format("[KnoxForge] repousse forcee : %d en attente, %d restent (cases non chargees).", n, left))
end

function KnoxForge.debugSpawnDeposit(depositId)
    local player = getPlayer()
    if not player then print("[KnoxForge] Pas de joueur.") return end
    local cell = player:getCell()
    local px, py = math.floor(player:getX()), math.floor(player:getY())
    for r = 1, 12 do
        for dx = -r, r do
            for dy = -r, r do
                local sq = cell:getGridSquare(px + dx, py + dy, 0)
                if isNaturalGround(sq) then
                    placeDeposit(sq, depositId or "KF_StoneDeposit")
                    print(string.format("[KnoxForge] Gisement pose en (%d, %d).", px + dx, py + dy))
                    return
                end
            end
        end
    end
    print("[KnoxForge] Aucune case de sol naturel a moins de 12 cases.")
end

function KnoxForge.debugSpawnAllDeposits()
    local player = getPlayer()
    if not player then print("[KnoxForge] Pas de joueur.") return end
    local cell = player:getCell()
    local px, py = math.floor(player:getX()), math.floor(player:getY())

    local used, placed, i = {}, 0, 1
    for r = 2, 20 do
        for dx = -r, r do
            for dy = -r, r do
                if i > #C.Deposits then
                    print(string.format("[KnoxForge] %d gisements poses autour de (%d, %d).", placed, px, py))
                    return
                end
                local key = dx .. ":" .. dy
                if not used[key] and (math.abs(dx) == r or math.abs(dy) == r) then
                    used[key] = true
                    local sq = cell:getGridSquare(px + dx, py + dy, 0)
                    if isNaturalGround(sq) and sq:getObjects():size() < 2 then
                        placeDeposit(sq, C.Deposits[i].id)
                        placed = placed + 1
                        i = i + 1
                    end
                end
            end
        end
    end
    print(string.format("[KnoxForge] %d/%d gisements poses (manque de sol naturel).", placed, #C.Deposits))
end

function KnoxForge.debugScanDeposits(radius)
    radius = radius or 50
    local player = getPlayer()
    if not player then print("[KnoxForge] Pas de joueur.") return end
    local cell = player:getCell()
    local px, py = math.floor(player:getX()), math.floor(player:getY())
    local found = 0
    for dx = -radius, radius do
        for dy = -radius, radius do
            local sq = cell:getGridSquare(px + dx, py + dy, 0)
            if sq then
                local md = sq:getModData()
                if md and md[C.ModDataKey_DepositType] then found = found + 1 end
                local objs = sq:getObjects()
                for i = 0, objs:size() - 1 do
                    local o = objs:get(i)
                    local md2 = o and o:getModData() or nil
                    if md2 and md2[C.ModDataKey_DepositType] then
                        found = found + 1
                        print(string.format("[KnoxForge]   %s @ (%d, %d) tier=%s PV=%s",
                            md2[C.ModDataKey_DepositType], px + dx, py + dy,
                            tostring(md2[C.ModDataKey_RequiredTier]), tostring(md2[C.ModDataKey_DepositHits])))
                    end
                end
            end
        end
    end
    print(string.format("[KnoxForge] %d gisement(s) dans un rayon de %d cases.", found, radius))
end

Spawner.resetState = resetState

Events.OnInitGlobalModData.Add(resetState)
Events.OnGameStart.Add(resetState)
Events.LoadGridsquare.Add(onLoadGridsquare)
Events.EveryHours.Add(sweepRegrow)

return KnoxForge.DepositSpawner
