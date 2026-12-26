-- Harnais autonome : lua5.4 tools/tests/test_crucible.lua
local root = (arg and arg[0] or ""):match("^(.*)/tools/tests/[^/]+$") or "."
local shared = root .. "/Contents/mods/KnoxForge/42/media/lua/shared/"
dofile(shared .. "KnoxForge_CrucibleData.lua")
dofile(shared .. "KnoxForge_Crucible.lua")
local C = KnoxForge.Crucible
assert(C.Moulds ~= nil and C.add ~= nil, "les deux fichiers remplissent la meme table")
-- Le jeu charge les fichiers partages dans un ordre non garanti : l'inverse doit marcher aussi.
KnoxForge = nil
dofile(shared .. "KnoxForge_Crucible.lua")
dofile(shared .. "KnoxForge_CrucibleData.lua")
C = KnoxForge.Crucible
assert(C.Moulds ~= nil and C.add ~= nil, "ordre inverse")

local function count(t)
    local n = 0
    for _ in pairs(t) do n = n + 1 end
    return n
end

-- Tables coherentes : metaux connus, entiers, aucun alliage ne grossit le bain.
for id, entry in pairs(C.Meltables) do
    assert(C.Metals[entry.metal], id .. " : metal inconnu " .. tostring(entry.metal))
    assert(entry.twelfths == math.floor(entry.twelfths) and entry.twelfths >= 1, id .. " : douziemes")
end
for _, alloy in ipairs(C.Alloys) do
    assert(C.Metals[alloy.id], alloy.id .. " : sortie inconnue")
    local sum = 0
    for _, input in ipairs(alloy.inputs) do
        assert(C.Metals[input[1]], alloy.id .. " : entree inconnue " .. input[1])
        sum = sum + input[2]
    end
    assert(alloy.output <= sum, alloy.id .. " : la fusion cree du metal")
end
local ids = {}
for _, mould in ipairs(C.Moulds) do
    assert(mould.cost == math.floor(mould.cost) and mould.cost >= 1, mould.id .. " : cout")
    assert(mould.count >= 1 and mould.time >= 1, mould.id .. " : count/time")
    assert(not ids[mould.id], mould.id .. " : identifiant en double")
    ids[mould.id] = true
    local seen = {}
    for _, output in ipairs(mould.outputs) do
        assert(C.Metals[output.metal], mould.id .. " : metal inconnu " .. output.metal)
        assert(not seen[output.metal], mould.id .. " : metal en double " .. output.metal)
        seen[output.metal] = true
        assert(output.level >= 0 and output.xp >= 20, mould.id .. " : niveau/xp")
    end
end
assert(C.findMould("Pickaxe", "Copper").extra == "Base.LongHandle")
assert(C.findMould("Chisel", "Copper").extra == nil)
for _, metal in ipairs(C.MetalOrder) do assert(C.Metals[metal], "MetalOrder : " .. metal) end
assert(#C.MetalOrder == count(C.Metals), "MetalOrder incomplet")

-- Fondre : 3 barres = 1 lingot, minerais, ferraille, format.
local bath = {}
for _ = 1, 3 do assert(C.add(bath, "Iron", C.Meltables["Base.IronBar"].twelfths)) end
assert(bath.Iron == 12, "3 barres = 12 douziemes")
assert(C.format(bath.Iron) == "1.0")
assert(C.Meltables["Base.KF_IronOre"].twelfths == 6)
assert(C.Meltables["Base.IronOre"].twelfths == 3)
assert(C.Meltables["Base.ScrapMetal"].metal == "Iron" and C.Meltables["Base.ScrapMetal"].twelfths == 2)
assert(C.Meltables["Base.KF_TungstenOre"].level == 6)
assert(C.format(1) == "0.1" and C.format(23) == "1.9" and C.format(0) == "0.0")

-- Plafond : 24 lingots toutes matieres confondues, refus net au-dela.
bath = {}
assert(C.add(bath, "Copper", 20 * 12))
assert(C.add(bath, "Tin", 4 * 12))
assert(C.room(bath) == 0 and C.total(bath) == C.Cap)
assert(not C.add(bath, "Iron", 1), "plafond depasse")
assert(bath.Iron == nil)
assert(not C.add(bath, "Iron", 0))

-- Fusionner : acier avec 2 fer ; refus quand le bain manque.
bath = { Iron = 24 }
local steel = C.findAlloy("Steel")
assert(C.canFuse(bath, steel) == 1)
assert(C.fuse(bath, steel, 5) == 1, "un seul lot possible")
assert(bath.Steel == 24 and bath.Iron == nil)
local bronze = C.findAlloy("Bronze")
bath = { Copper = 36, Tin = 12 }
assert(C.fuse(bath, bronze, 1) == 1)
assert(bath.Bronze == 48 and count(bath) == 1)
bath = { Copper = 24 }
assert(C.canFuse(bath, bronze) == 0)
assert(C.fuse(bath, bronze, 1) == 0 and bath.Copper == 24 and bath.Bronze == nil)
local short = C.shortfall(bath, bronze)
assert(#short == 2 and short[1].metal == "Copper" and short[1].twelfths == 12)
assert(short[2].metal == "Tin" and short[2].twelfths == 12)
bath = { Copper = 72, Tin = 36 }
assert(C.canFuse(bath, bronze) == 2)
assert(C.fuse(bath, bronze, 2) == 2 and bath.Bronze == 96 and bath.Copper == nil and bath.Tin == 12)

-- Couler : moule, refus, lingots avec reste.
bath = { Steel = 24 }
local mould, output = C.findMould("Pickaxe", "Steel")
assert(mould and output and output.item == "Base.KF_SteelPickaxe" and output.level == 3)
assert(C.cast(bath, "Steel", mould.cost) and bath.Steel == nil)
assert(not C.cast(bath, "Steel", 1))
assert(C.findMould("Pickaxe", "Tin") == nil)
local tungsten = select(2, C.findMould("Pickaxe", "TungstenSteel"))
assert(tungsten.item == "Base.KF_TungstenPickaxe")
bath = { Iron = 12 }
mould = C.findMould("SwordBlade", "Iron")
assert(C.cast(bath, "Iron", mould.cost) and bath.Iron == 8)
assert(C.format(bath.Iron) == "0.7")
bath = { Steel = 23, Copper = 12 }
local ingots = C.toIngots(bath)
assert(#ingots == 2 and ingots[1].metal == "Copper" and ingots[1].count == 1)
assert(ingots[2].metal == "Steel" and ingots[2].count == 1)
assert(bath.Steel == 11 and bath.Copper == nil)
assert(#C.toIngots(bath) == 0)
assert(#C.mouldsFor("Iron") >= 9 and #C.mouldsFor("Bogus") == 0)
local metals = C.metals({ Steel = 1, Copper = 1, Iron = 1, Monel = 1 })
assert(metals[1] == "Copper" and metals[2] == "Iron" and metals[3] == "Steel" and metals[4] == "Monel")

-- ModData : doubles en entree, entiers en sortie, inconnus et zeros ignores.
local store = { KF_Crucible = { Iron = 12.0, Zinc = 0, Bogus = 5, Tin = 7.9 } }
local transmitted = 0
local obj = {
    getModData = function() return store end,
    transmitModData = function() transmitted = transmitted + 1 end,
}
bath = C.load(obj)
assert(bath.Iron == 12 and math.type(bath.Iron) == "integer")
assert(bath.Tin == 7 and bath.Zinc == nil and bath.Bogus == nil)
assert(C.save(obj, { Steel = 24, Iron = 0 }) and transmitted == 1)
assert(store.KF_Crucible.Steel == 24 and store.KF_Crucible.Iron == nil)
assert(C.save(obj, {}) and store.KF_Crucible == nil)
assert(count(C.load({ getModData = function() return {} end })) == 0)
assert(count(C.load(nil)) == 0)

print("OK : creuset")
