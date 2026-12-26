if KnoxForge == nil then KnoxForge = {} end
-- `or {}` : KnoxForge_CrucibleData.lua (genere) remplit les tables, dans un ordre de chargement quelconque.
KnoxForge.Crucible = KnoxForge.Crucible or {}

local Crucible = KnoxForge.Crucible

Crucible.ModDataKey = "KF_Crucible"
Crucible.Ingot = 12
Crucible.Cap = 24 * Crucible.Ingot

-- Le bac a sable peut retirer la chauffe : alors la station est toujours prete.
function Crucible.ready(station)
    local Heat = KnoxForge.Heat
    if Heat == nil or station == nil then return false end
    return not Heat.required() or Heat.isHot(station)
end

function Crucible.level(character)
    local ok, level = pcall(function() return character:getPerkLevel(Perks.Blacksmith) end)
    if ok and type(level) == "number" then return level end
    return 0
end

-- L'XP suit le metal coule. Rien pour ce qui se refond : couler et refondre des
-- barres en donnerait sans fin.
function Crucible.castXp(mould, output)
    if Crucible.Meltables[output.item] ~= nil then return 0 end
    return math.ceil(output.xp * math.min(1, mould.cost / Crucible.Ingot))
end

function Crucible.total(bath)
    local sum = 0
    for _, n in pairs(bath) do sum = sum + n end
    return sum
end

function Crucible.room(bath)
    return Crucible.Cap - Crucible.total(bath)
end

function Crucible.metals(bath)
    local out = {}
    for _, metal in ipairs(Crucible.MetalOrder) do
        if (bath[metal] or 0) > 0 then out[#out + 1] = metal end
    end
    return out
end

function Crucible.format(twelfths)
    return string.format("%.1f", (twelfths or 0) / Crucible.Ingot)
end

local function take(bath, metal, twelfths)
    local left = (bath[metal] or 0) - twelfths
    if left > 0 then bath[metal] = left else bath[metal] = nil end
end

-- Un minerai ne fond pas a moitie : refus net si le bain ne peut pas tout prendre.
function Crucible.add(bath, metal, twelfths)
    if twelfths <= 0 or twelfths > Crucible.room(bath) then return false end
    bath[metal] = (bath[metal] or 0) + twelfths
    return true
end

function Crucible.canFuse(bath, alloy)
    local batches = nil
    for _, input in ipairs(alloy.inputs) do
        local have = math.floor((bath[input[1]] or 0) / (input[2] * Crucible.Ingot))
        if batches == nil or have < batches then batches = have end
    end
    return batches or 0
end

function Crucible.shortfall(bath, alloy)
    local out = {}
    for _, input in ipairs(alloy.inputs) do
        local need = input[2] * Crucible.Ingot - (bath[input[1]] or 0)
        if need > 0 then out[#out + 1] = { metal = input[1], twelfths = need } end
    end
    return out
end

function Crucible.fuse(bath, alloy, batches)
    batches = math.min(batches or 1, Crucible.canFuse(bath, alloy))
    if batches <= 0 then return 0 end
    for _, input in ipairs(alloy.inputs) do
        take(bath, input[1], input[2] * Crucible.Ingot * batches)
    end
    bath[alloy.id] = (bath[alloy.id] or 0) + alloy.output * Crucible.Ingot * batches
    return batches
end

function Crucible.canCast(bath, metal, cost)
    return (bath[metal] or 0) >= cost
end

function Crucible.cast(bath, metal, cost)
    if not Crucible.canCast(bath, metal, cost) then return false end
    take(bath, metal, cost)
    return true
end

-- Lingots entiers ; le reste demeure dans le bain plutot que d'etre perdu.
function Crucible.toIngots(bath, metal)
    local out = {}
    for _, m in ipairs(Crucible.MetalOrder) do
        if metal == nil or m == metal then
            local count = math.floor((bath[m] or 0) / Crucible.Ingot)
            if count > 0 then
                take(bath, m, count * Crucible.Ingot)
                out[#out + 1] = { metal = m, count = count }
            end
        end
    end
    return out
end

function Crucible.mouldsFor(metal)
    local out = {}
    for _, mould in ipairs(Crucible.Moulds) do
        for _, output in ipairs(mould.outputs) do
            if output.metal == metal then out[#out + 1] = { mould = mould, output = output } end
        end
    end
    return out
end

function Crucible.findMould(mouldId, metal)
    for _, mould in ipairs(Crucible.Moulds) do
        if mould.id == mouldId then
            for _, output in ipairs(mould.outputs) do
                if output.metal == metal then return mould, output end
            end
        end
    end
    return nil, nil
end

function Crucible.findAlloy(alloyId)
    for _, alloy in ipairs(Crucible.Alloys) do
        if alloy.id == alloyId then return alloy end
    end
    return nil
end

local function modData(obj)
    if obj == nil or obj.getModData == nil then return nil end
    local ok, md = pcall(function() return obj:getModData() end)
    if not ok then return nil end
    return md
end

-- La ModData rend des doubles : tout repasse en entier, et zero disparait.
function Crucible.load(obj)
    local bath = {}
    local md = modData(obj)
    local raw = md ~= nil and md[Crucible.ModDataKey] or nil
    if type(raw) ~= "table" then return bath end
    for metal, n in pairs(raw) do
        n = math.floor(tonumber(n) or 0)
        if n > 0 and Crucible.Metals[metal] ~= nil then bath[metal] = n end
    end
    return bath
end

function Crucible.save(obj, bath)
    local md = modData(obj)
    if md == nil then return false end
    local raw = nil
    for metal, n in pairs(bath) do
        if n > 0 then
            raw = raw or {}
            raw[metal] = n
        end
    end
    md[Crucible.ModDataKey] = raw
    if obj.transmitModData ~= nil then pcall(function() obj:transmitModData() end) end
    return true
end

return KnoxForge.Crucible
