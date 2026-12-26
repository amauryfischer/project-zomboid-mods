-- Harnais autonome : lua5.4 tools/tests/test_tiers.lua
local root = (arg and arg[0] or ""):match("^(.*)/tools/tests/[^/]+$") or "."
dofile(root .. "/Contents/mods/KnoxForge/42/media/lua/shared/KnoxForge_CrucibleData.lua")
dofile(root .. "/Contents/mods/KnoxForge/42/media/lua/shared/KnoxForge_Tiers.lua")
local Tiers = KnoxForge.Tiers

local function list(t)
    return { size = function() return #t end, get = function(_, i) return t[i + 1] end }
end
local function item(fullName) return { getFullName = function() return fullName end } end
local function output(...)
    local items = { ... }
    return { getPossibleResultItems = function() return list(items) end }
end
local function recipe(name, ...)
    local outputs = { ... }
    return { getName = function() return name end, getOutputs = function() return list(outputs) end }
end

local cases = {
    { "tungsten", recipe("KF_Alloy_TungstenSteel", output(item("Base.TungstenSteelIngot"))) },
    { "alloy",    recipe("KF_Alloy_Stainless", output(item("Base.StainlessIngot"))) },
    { "steel",    recipe("KF_Alloy_Steel", output(item("Base.SteelIngot"))) },
    { "alloy",    recipe("KF_Forge_NickelSilverForks", output(item("Base.NickelSilverForks"))) },
    { "alloy",    recipe("KF_Cast_AluminumBucket", output(item("Base.AluminumBucket"))) },
    { "other",    recipe("KF_Smelt_Gold", output(item("Base.GoldIngot"))) },
    { "other",    recipe("KF_Smelt_Silver", output(item("Base.SilverIngot"))) },
    { "copper",   recipe("KF_Cut_CopperScrap", output(item("Base.CopperScrap"))) },
    { "stone",    recipe("KF_CraftStonePickaxe", output(item("Base.KF_StonePickaxe"))) },
    { "iron",     recipe("KF_Cut_IronChunks", output(item("Base.IronChunk"))) },
    { "bronze",   recipe("KF_Forge_Tongs", output(item("Base.BronzeTongs"))) },
    { "other",    recipe("KF_Forge_Tongs", output(item("Base.BlacksmithTongs"))) },
    { "titanium", recipe("KF_Assemble_TitaniumKatana") },
    { "other",    recipe("KF_Craft_Coat_Fire") },
    { "other",    nil },
    { "steel",    recipe("KF_Pour_Steel", { getPossibleResultItems = function() error("fluide") end }) },
    { "iron",     recipe("KF_Cast_Pot", output(item("Base.KF_CastIronIngot"))) },
    { "alloy",    recipe("KF_Cast_Wrench", output(item("Base.KF_AluminumBronzeIngot"))) },
    { "alloy",    recipe("KF_Cast_Doorknob", output(item("Base.KF_ZamakIngot"))) },
    { "alloy",    recipe("KF_Cast_Fork", output(item("Base.KF_SterlingIngot"))) },
    { "alloy",    recipe("KF_Cast_Ring", output(item("Base.KF_RoseGoldIngot"))) },
    { "alloy",    recipe("KF_Cast_Canteen", output(item("Base.KF_DuraluminIngot"))) },
    { "alloy",    recipe("KF_Cast_Hook", output(item("Base.KF_MonelIngot"))) },
    { "alloy",    recipe("KF_Cast_Bucket", output(item("Base.KF_DuraluminBucket"))) },
}

-- Chaque alliage du creuset a un palier : sinon il tombe dans « autres ».
for _, alloy in ipairs(KnoxForge.Crucible.Alloys) do
    assert(Tiers.ofName(KnoxForge.Crucible.Metals[alloy.id]) ~= nil, alloy.id .. " sans palier")
end

for i, case in ipairs(cases) do
    local got = Tiers.ofRecipe(case[2])
    assert(got == case[1], string.format("cas %d : attendu %s, obtenu %s", i, case[1], tostring(got)))
end

assert(Tiers.index("stone") == 1 and Tiers.index("other") == #Tiers.Order)
assert(Tiers.index("inconnu") == #Tiers.Order)
print("OK : " .. #cases .. " cas")
