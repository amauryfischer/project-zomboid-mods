--[[
    Knox Forge - Table des traitements d'armes (partage, GENERE)
    ------------------------------------------------------------
    Genere par tools/gen_kf_treat.py. Ne pas editer : relancer le generateur.

    Coats  enduits consommables : un pot donne « charges » coups.
    Perms  forgeages permanents : « cost » emplacements pris sur l'arme.
    Slots  (solidite minimale, emplacements) du plus exigeant au moins exigeant.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.TreatData = {}

KnoxForge.TreatData.Coats = {
    { id = "Fire", item = "Base.KF_Coat_Fire", charges = 12, color = { 255, 140, 45 }, params = { chance = 0.35 } },
    { id = "Poison", item = "Base.KF_Coat_Poison", charges = 16, color = { 120, 200, 70 }, params = { damage = 0.55, ticks = 6 } },
    { id = "Shock", item = "Base.KF_Coat_Shock", charges = 10, color = { 90, 170, 255 }, params = { knockChance = 0.25, staggerChance = 0.6 } },
    { id = "Frost", item = "Base.KF_Coat_Frost", charges = 10, color = { 170, 225, 245 }, params = { crawlChance = 0.3 } },
    { id = "Acid", item = "Base.KF_Coat_Acid", charges = 12, color = { 200, 220, 60 }, params = { bonusDamage = 0.9, selfWear = 0.2 } },
}

KnoxForge.TreatData.Perms = {
    { id = "Sharp", skill = 2, cost = 1, gem = false, inputs = { { tag = "base:whetstone", count = 1, keep = true }, { tag = "base:barstockquarter", count = 1, keep = false } }, params = { critical = 8 } },
    { id = "Sheath", skill = 2, cost = 1, gem = false, inputs = { { tag = "base:barstockquarter", count = 2, keep = false }, { tag = "base:charcoal", count = 2, keep = false } }, params = { durability = 1.6 } },
    { id = "Hush", skill = 3, cost = 1, gem = false, inputs = { { item = "Base.LeatherStrips", count = 2, keep = false }, { item = "Base.RippedSheets", count = 2, keep = false } }, params = { noise = 0.5 } },
    { id = "Balance", skill = 4, cost = 1, gem = false, inputs = { { tag = "base:barstockquarter", count = 1, keep = false }, { item = "Base.Twine", count = 2, keep = false } }, params = { endurance = 0.85, swing = 0.9 } },
    { id = "Reap", skill = 6, cost = 2, gem = false, inputs = { { tag = "base:barstockquarter", count = 3, keep = false }, { tag = "base:charcoal", count = 3, keep = false } }, params = { hits = 1 } },
    { id = "Ruby", skill = 5, cost = 1, gem = true, inputs = { { item = "Base.Ruby", count = 1, keep = false }, { tag = "base:barstockquarter", count = 1, keep = false } }, params = { damage = 1.15 } },
    { id = "Sapphire", skill = 5, cost = 1, gem = true, inputs = { { item = "Base.Sapphire", count = 1, keep = false }, { tag = "base:barstockquarter", count = 1, keep = false } }, params = { accuracy = 10 } },
    { id = "Emerald", skill = 6, cost = 1, gem = true, inputs = { { item = "Base.Emerald", count = 1, keep = false }, { tag = "base:barstockquarter", count = 1, keep = false } }, params = { range = 1.12 } },
    { id = "Diamond", skill = 8, cost = 2, gem = true, inputs = { { item = "Base.Diamond", count = 1, keep = false }, { tag = "base:barstockquarter", count = 2, keep = false }, { tag = "base:charcoal", count = 2, keep = false } }, params = { sturdy = 1.5 } },
}

KnoxForge.TreatData.Slots = { { 25, 4 }, { 15, 3 }, { 8, 2 }, { 0, 1 } }

return KnoxForge.TreatData
