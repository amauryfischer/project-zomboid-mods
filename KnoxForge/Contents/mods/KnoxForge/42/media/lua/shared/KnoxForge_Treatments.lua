--[[
    Knox Forge - Traitements d'armes : etat, emplacements, affichage (partage)
    --------------------------------------------------------------------------
    Deux familles cohabitent sur la meme arme :

      enduits    consommables, cumulables, chacun avec ses charges. L'etat vit
                 dans ModData.KF_Coat sous la forme { Fire = 12, Poison = 8 }.
      forgeages  permanents, un emplacement chacun. ModData.KF_Perm liste les
                 identifiants appliques ; ModData.KF_PermBase garde les valeurs
                 d'origine des sept champs concernes.

    ⚠️ Aucun des sept champs qu'un forgeage modifie n'est sauvegarde par le
    moteur : ni criticalChance, ni conditionLowerChance, ni soundRadius, ni
    soundVolume, ni swingTime, ni enduranceMod, ni maxHitCount. Au rechargement
    ils reviennent a la valeur du script pendant que la ModData, elle, survit —
    l'arme annoncait donc « Affutage » avec ses statistiques d'origine. D'ou
    KF_PermBase et reapplyPerms : les sept champs sont recalcules depuis la
    base, jamais incrementes depuis la valeur courante, ce qui rend l'operation
    idempotente et permet de la rejouer a chaque balancement.

    Le nombre d'emplacements se mesure sur la solidite de l'arme plutot que sur
    une liste : une batte en bois en a un, une lame en titane quatre, et les
    armes des autres mods sont couvertes sans rien declarer.

    Les tables de donnees sont generees : voir tools/gen_kf_treat.py.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Treatments = {}

local Treat = KnoxForge.Treatments
local Data = KnoxForge.TreatData

if Data == nil then
    print("[KnoxForge] Treatments: TreatData absente, chargement differe.")
    return
end

local MD_COAT = "KF_Coat"
local MD_PERM = "KF_Perm"
local MD_BASENAME = "KF_TreatBaseName"
local MD_PERMBASE = "KF_PermBase"

----------------------------------------------------------------------
-- Acces aux definitions
----------------------------------------------------------------------
local function indexById(list)
    local byId = {}
    for _, row in ipairs(list) do byId[row.id] = row end
    return byId
end

Treat.CoatById = indexById(Data.Coats)
Treat.PermById = indexById(Data.Perms)

function Treat.coats() return Data.Coats end
function Treat.perms() return Data.Perms end

-- Le menu presente les deux familles separement : un forgeage se paie en
-- barres, un sertissage en gemme taillee.
local function permsWhere(gem)
    local out = {}
    for _, def in ipairs(Data.Perms) do
        if (def.gem == true) == gem then out[#out + 1] = def end
    end
    return out
end

function Treat.forgings() return permsWhere(false) end
function Treat.settings() return permsWhere(true) end

----------------------------------------------------------------------
-- Eligibilite
----------------------------------------------------------------------
function Treat.isTreatable(item)
    if item == nil or not instanceof(item, "HandWeapon") then return false end
    -- Une arme a feu n'a pas de lame a enduire ni de fut a rehausser.
    if item.isRanged ~= nil then
        local ok, ranged = pcall(function() return item:isRanged() end)
        if ok and ranged then return false end
    end
    return true
end

local function modData(item)
    if item == nil or item.getModData == nil then return nil end
    local ok, md = pcall(function() return item:getModData() end)
    if not ok then return nil end
    return md
end

-- Solidite maximale de la piece : ce que vaut sa matiere.
local function conditionMax(item)
    if item == nil or item.getConditionMax == nil then return 0 end
    local ok, value = pcall(function() return item:getConditionMax() end)
    if not ok or type(value) ~= "number" then return 0 end
    return value
end

-- ⚠️ La solidite de reference est celle d'ORIGINE : le sertissage de diamant
-- augmente conditionMax, et le lire tel quel ferait gagner un emplacement a
-- l'arme au moment meme ou elle en consomme un.
function Treat.slotsFor(item)
    local cond = conditionMax(item)
    local md = modData(item)
    if md ~= nil and type(md[MD_PERMBASE]) == "table"
            and type(md[MD_PERMBASE].sturdy) == "number" then
        cond = md[MD_PERMBASE].sturdy
    end
    for _, tier in ipairs(Data.Slots) do
        if cond >= tier[1] then return tier[2] end
    end
    return 1
end

----------------------------------------------------------------------
-- Etat porte par l'arme
----------------------------------------------------------------------
local function coatTable(item, create)
    local md = modData(item)
    if md == nil then return nil end
    if md[MD_COAT] == nil then
        if not create then return nil end
        md[MD_COAT] = {}
    end
    return md[MD_COAT]
end

local function permTable(item, create)
    local md = modData(item)
    if md == nil then return nil end
    if md[MD_PERM] == nil then
        if not create then return nil end
        md[MD_PERM] = {}
    end
    return md[MD_PERM]
end

function Treat.charges(item, id)
    local coats = coatTable(item, false)
    local n = coats and coats[id]
    return type(n) == "number" and n or 0
end

function Treat.hasPerm(item, id)
    local perms = permTable(item, false)
    return perms ~= nil and perms[id] == true
end

-- Le chemin de frappe passe ici a chaque zombie touche : une lecture, pas cinq.
function Treat.hasAnyCoat(item)
    local md = modData(item)
    if md == nil then return false end
    local coats = md[MD_COAT]
    return type(coats) == "table" and next(coats) ~= nil
end

-- Enduits actifs, dans l'ordre de la table generee : l'affichage ne doit pas
-- changer d'ordre d'une ouverture d'inventaire a l'autre.
function Treat.activeCoats(item)
    local out = {}
    for _, def in ipairs(Data.Coats) do
        local n = Treat.charges(item, def.id)
        if n > 0 then out[#out + 1] = { def = def, charges = n } end
    end
    return out
end

function Treat.activePerms(item)
    local out = {}
    for _, def in ipairs(Data.Perms) do
        if Treat.hasPerm(item, def.id) then out[#out + 1] = def end
    end
    return out
end

function Treat.slotsUsed(item)
    local used = 0
    for _, def in ipairs(Treat.activePerms(item)) do used = used + (def.cost or 1) end
    return used
end

function Treat.slotsFree(item)
    return Treat.slotsFor(item) - Treat.slotsUsed(item)
end

----------------------------------------------------------------------
-- Affichage : un seul constructeur, sinon deux systemes se marchent dessus
----------------------------------------------------------------------
local function baseName(item)
    local md = modData(item)
    if md == nil then return item:getName() end
    if md[MD_BASENAME] == nil then md[MD_BASENAME] = item:getName() end
    return md[MD_BASENAME]
end

local function label(key, id)
    local text = getText(key .. id)
    -- getText rend la cle telle quelle quand la traduction manque : mieux vaut
    -- l'identifiant nu qu'une cle technique en plein milieu du nom.
    if text == key .. id then return id end
    return text
end

-- Melange des couleurs des enduits actifs : deux enduits donnent une teinte
-- intermediaire, ce qui se lit d'un coup d'oeil dans l'inventaire.
local function blendedColor(actives)
    if #actives == 0 then return nil end
    local r, g, b = 0, 0, 0
    for _, entry in ipairs(actives) do
        r = r + entry.def.color[1]
        g = g + entry.def.color[2]
        b = b + entry.def.color[3]
    end
    return r / #actives, g / #actives, b / #actives
end

function Treat.refresh(item)
    if item == nil then return end
    local base = baseName(item)
    local coats = Treat.activeCoats(item)
    local perms = Treat.activePerms(item)

    local parts = {}
    for _, def in ipairs(perms) do parts[#parts + 1] = label("IGUI_KF_Perm_", def.id) end
    for _, entry in ipairs(coats) do
        parts[#parts + 1] = string.format("%s %d", label("IGUI_KF_Coat_", entry.def.id), entry.charges)
    end

    if #parts == 0 then
        pcall(function() item:setName(base) end)
    else
        pcall(function() item:setName(base .. " (" .. table.concat(parts, ", ") .. ")") end)
    end

    local r, g, b = blendedColor(coats)
    pcall(function()
        if r == nil then
            item:setCustomColor(false)
        else
            item:setCustomColor(true)
            item:setColor(ColorInfo.new(r / 255, g / 255, b / 255, 1))
        end
    end)

    local lines = {}
    for _, entry in ipairs(coats) do
        lines[#lines + 1] = getText("IGUI_KF_Treat_Charges",
                                    label("IGUI_KF_Coat_", entry.def.id), tostring(entry.charges))
    end
    for _, def in ipairs(perms) do
        lines[#lines + 1] = label("IGUI_KF_PermTip_", def.id)
    end
    -- Sans le rameau « sinon », une arme dont le dernier enduit vient de partir
    -- garderait l'infobulle qui annonce ses charges.
    if #lines > 0 then
        pcall(function() item:setTooltip(table.concat(lines, " <LINE> ")) end)
    else
        pcall(function() item:setTooltip(nil) end)
    end
end

----------------------------------------------------------------------
-- Application
----------------------------------------------------------------------
function Treat.applyCoat(item, id)
    local def = Treat.CoatById[id]
    if def == nil or not Treat.isTreatable(item) then return false end
    local coats = coatTable(item, true)
    if coats == nil then return false end
    -- Ré-enduire ne cumule pas a l'infini : on repart du plein.
    coats[id] = math.max(coats[id] or 0, def.charges)
    Treat.refresh(item)
    return true
end

-- Les sept champs qu'un forgeage touche. Une arme d'un autre mod peut n'en
-- exposer qu'une partie : les getters absents sont ignores en silence, le
-- traitement s'applique alors partiellement plutot que d'echouer.
-- ⚠️ getMaxDamage rend la valeur reduite par le tranchant, setMaxDamage ecrit la valeur pleine : relire puis
-- reecrire une lame emoussee lui oterait ses degats pour toujours.
function Treat.fullMaxDamage(item)
    local low, high = item:getMinDamage(), item:getMaxDamage()
    if high <= low then return high end
    return low + (high - low) / item:getSharpnessMultiplier()
end

local FIELDS = {
    { key = "critical",   get = "getCriticalChance",       set = "setCriticalChance" },
    { key = "durability", get = "getConditionLowerChance", set = "setConditionLowerChance" },
    { key = "soundR",     get = "getSoundRadius",          set = "setSoundRadius" },
    { key = "soundV",     get = "getSoundVolume",          set = "setSoundVolume" },
    { key = "swing",      get = "getSwingTime",            set = "setSwingTime" },
    { key = "endurance",  get = "getEnduranceMod",         set = "setEnduranceMod" },
    { key = "hits",       get = "getMaxHitCount",          set = "setMaxHitCount" },
    -- Les cinq suivants, eux, sont bien ecrits par la sauvegarde. Ils sont
    -- dans la base pour deux raisons : le recalcul reste correct s'ils sont
    -- rejoues, et slotsFor peut lire la solidite d'ORIGINE d'une arme.
    { key = "dmgMin",     get = "getMinDamage",            set = "setMinDamage" },
    { key = "dmgMax",     get = "getMaxDamage",            set = "setMaxDamage", read = Treat.fullMaxDamage },
    { key = "range",      get = "getMaxRange",             set = "setMaxRange" },
    { key = "accuracy",   get = "getHitChance",            set = "setHitChance" },
    { key = "sturdy",     get = "getConditionMax",         set = "setConditionMax" },
}

local function readField(w, f)
    local fn = f.read or w[f.get]
    if fn == nil then return nil end
    local ok, value = pcall(fn, w)
    if ok and type(value) == "number" then return value end
    return nil
end

local function writeField(w, f, value)
    local fn = w[f.set]
    if fn == nil or value == nil then return end
    pcall(fn, w, value)
end

-- Les valeurs d'origine, capturees avant le tout premier forgeage. Une fois
-- ecrites elles ne bougent plus : c'est la reference de tous les recalculs.
local function baseValues(item)
    local md = modData(item)
    if md == nil then return nil end
    if md[MD_PERMBASE] == nil then
        local base = {}
        for _, f in ipairs(FIELDS) do
            local v = readField(item, f)
            if v ~= nil then base[f.key] = v end
        end
        md[MD_PERMBASE] = base
    end
    return md[MD_PERMBASE]
end

-- Chaque forgeage transforme le jeu de valeurs, pas l'arme : c'est ce qui rend
-- le recalcul idempotent.
local STAT_APPLY = {
    critical = function(v, x)
        if v.critical ~= nil then v.critical = math.min(100, v.critical + x) end
    end,
    durability = function(v, x)
        if v.durability ~= nil then v.durability = math.max(1, math.floor(v.durability * x)) end
    end,
    noise = function(v, x)
        if v.soundR ~= nil then v.soundR = math.max(1, math.floor(v.soundR * x)) end
        if v.soundV ~= nil then v.soundV = math.max(1, math.floor(v.soundV * x)) end
    end,
    swing = function(v, x)
        if v.swing ~= nil then v.swing = v.swing * x end
    end,
    endurance = function(v, x)
        if v.endurance ~= nil then v.endurance = v.endurance * x end
    end,
    hits = function(v, x)
        if v.hits ~= nil then v.hits = v.hits + x end
    end,
    -- Sertissages de gemmes : uniquement des champs que la sauvegarde ecrit.
    damage = function(v, x)
        if v.dmgMin ~= nil then v.dmgMin = v.dmgMin * x end
        if v.dmgMax ~= nil then v.dmgMax = v.dmgMax * x end
    end,
    range = function(v, x)
        if v.range ~= nil then v.range = v.range * x end
    end,
    accuracy = function(v, x)
        if v.accuracy ~= nil then v.accuracy = math.min(100, math.floor(v.accuracy + x)) end
    end,
    sturdy = function(v, x)
        if v.sturdy ~= nil then v.sturdy = math.floor(v.sturdy * x) end
    end,
}

-- Recalcule les sept champs depuis la base et la liste des forgeages actifs.
-- Appelable autant de fois qu'on veut : deux appels donnent le meme resultat.
function Treat.reapplyPerms(item)
    if not Treat.isTreatable(item) then return false end
    local perms = permTable(item, false)
    if perms == nil or next(perms) == nil then return false end
    local base = baseValues(item)
    if base == nil then return false end

    local values = {}
    for _, f in ipairs(FIELDS) do values[f.key] = base[f.key] end

    -- Ordre alphabetique : plusieurs multiplicateurs et un math.floor rendent
    -- le resultat dependant de l'ordre, que pairs() ne garantit pas.
    local ids = {}
    for id in pairs(perms) do ids[#ids + 1] = id end
    table.sort(ids)

    for _, id in ipairs(ids) do
        local def = Treat.PermById[id]
        if def ~= nil and def.params ~= nil then
            for stat, value in pairs(def.params) do
                local fn = STAT_APPLY[stat]
                if fn ~= nil then fn(values, value) end
            end
        end
    end

    for _, f in ipairs(FIELDS) do writeField(item, f, values[f.key]) end
    return true
end

function Treat.applyPerm(item, id)
    local def = Treat.PermById[id]
    if def == nil or not Treat.isTreatable(item) then return false end
    if Treat.hasPerm(item, id) then return false end
    if Treat.slotsFree(item) < (def.cost or 1) then return false end

    -- Capturer la base avant d'ecrire quoi que ce soit sur l'arme.
    if baseValues(item) == nil then return false end

    local perms = permTable(item, true)
    if perms == nil then return false end
    perms[id] = true
    Treat.reapplyPerms(item)
    Treat.refresh(item)
    return true
end

-- Retourne le nombre de charges restantes, ou nil si l'enduit vient de partir.
function Treat.consumeCharge(item, id)
    local coats = coatTable(item, false)
    if coats == nil or type(coats[id]) ~= "number" then return nil end
    coats[id] = coats[id] - 1
    if coats[id] <= 0 then
        coats[id] = nil
        Treat.refresh(item)
        return nil
    end
    Treat.refresh(item)
    return coats[id]
end

return KnoxForge.Treatments
