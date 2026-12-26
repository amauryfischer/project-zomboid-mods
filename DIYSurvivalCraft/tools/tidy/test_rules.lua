-- Rejoue le corpus du parc sur DIYTidy.classify et verifie la repartition de reference.
-- Lancement : lua5.4 tools/tidy/test_rules.lua

dofile("Contents/mods/DIYSurvivalCraft/42/media/lua/client/DIYSurvivalCraft_TidyRules.lua")

local CAS = {
    { "OpenWaterRationCan",       "Cooking",        0, "upkeep"  },
    { "FixWithDuctTape",          "Repair",         0, "upkeep"  },
    { "SharpenBlade",             "Repair",         0, "upkeep"  },
    { "SharpenBone",              "Carving",        1, nil       },
    { "FixDyeWithTannin",         "DIYPaint",       1, nil       },
    { "RefillBlowTorch",          "Metalworking",   1, "upkeep"  },
    { "damnCraftDismantleHood",   "Recycling",      0, "salvage" },
    { "damnCraft.DismantleTire",  "Recycling",      1, "salvage" },
    { "DismantleCardsAsTinder",   "DIY",            0, "salvage" },
    { "MakeScrapMetalWeapon",     "Weaponry",       1, nil       },
    { "KF_Remelt_IronScrap",      "KnoxForgeMetal", 1, nil       },
    -- Nom invente, absent du parc : isole la regle du prefixe Scrap sans dependre d'une recette reelle.
    { "ScrapArmor",               "Metalworking",   1, "salvage" },
    { "GetLongStick",             "Assembly",       1, "salvage" },
    { "TinderSplinters",          "DIY",            0, "upkeep"  },
    { "SapphCooking MakeCoffeeMugSapph", "Cooking", 0, nil       },
}

local fails = 0
for _, c in ipairs(CAS) do
    local got = DIYTidy.classify(c[1], c[2], "test", c[3])
    if got ~= c[4] then
        print(string.format("ECHEC  %-30s attendu=%s obtenu=%s", c[1], tostring(c[4]), tostring(got)))
        fails = fails + 1
    end
end

local n = { upkeep = 0, salvage = 0, craft = 0 }
for line in io.lines("tools/tidy/corpus.tsv") do
    local name, cat, mod, nout = line:match("^([^\t]*)\t([^\t]*)\t([^\t]*)\t(%d+)$")
    if name then
        local v = DIYTidy.classify(name, cat, mod, tonumber(nout))
        n[v or "craft"] = n[v or "craft"] + 1
        if v and mod:find("KnoxForge", 1, true) then
            print("ECHEC  une recette de Knox Forge bascule : " .. name)
            fails = fails + 1
        end
    end
end

print(string.format("entretien=%d recuperation=%d fabrication=%d", n.upkeep, n.salvage, n.craft))
for vue, attendu in pairs({ upkeep = 165, salvage = 193, craft = 2615 }) do
    if n[vue] ~= attendu then
        print(string.format("ECHEC  %s : attendu %d, obtenu %d", vue, attendu, n[vue]))
        fails = fails + 1
    end
end

if fails > 0 then
    print(fails .. " echec(s)")
    os.exit(1)
end
print("OK")
