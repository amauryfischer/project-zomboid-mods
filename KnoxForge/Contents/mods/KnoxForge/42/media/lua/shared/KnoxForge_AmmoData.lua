--[[
    Knox Forge - Quelle douille laisse quelle cartouche (partage, GENERE)
    ---------------------------------------------------------------------
    Genere par tools/gen_kf_ammo.py. Ne pas editer : relancer le generateur.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.AmmoData = {}

KnoxForge.AmmoData.CaseFor = {
    ["Base.Bullets9mm"] = "Base.KF_CasePistol",
    ["Base.Bullets45"] = "Base.KF_CasePistol",
    ["Base.Bullets38"] = "Base.KF_CasePistol",
    ["Base.Bullets357"] = "Base.KF_CasePistol",
    ["Base.Bullets44"] = "Base.KF_CasePistol",
    ["Base.308Bullets"] = "Base.KF_CaseRifle",
    ["Base.556Bullets"] = "Base.KF_CaseRifle",
    ["Base.3030Bullets"] = "Base.KF_CaseRifle",
    ["Base.ShotgunShells"] = "Base.KF_CaseShotgun",
}

return KnoxForge.AmmoData
