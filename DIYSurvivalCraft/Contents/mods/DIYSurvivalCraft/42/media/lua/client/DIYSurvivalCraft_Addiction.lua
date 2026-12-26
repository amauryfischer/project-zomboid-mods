--[[
    DIY Survival Craft - Dependance a la nicotine
    ----------------------------------------------
    Handlers OnEat des sept paliers de cigarettes (RecipeCodeOnEat.diySmokeTier1..7),
    compteur de dependance dans character:getModData().DIY_Nicotine, trait Fumeur,
    manque et effets temporaires. Spec : docs/plans/2026-09-08-cigarettes-rarete-dependance.md

    ⚠️ Ne jamais definir RecipeCodeOnEat.consumeNicotine ici : c'est un callback du jeu de
    base, implemente en Java et utilise par les cigarettes vanilla. Le redefinir en Lua,
    meme vide, l'ecrase pour TOUTES les cigarettes du jeu.
]]

if RecipeCodeOnEat == nil then
    RecipeCodeOnEat = {}
end

DIYSurvivalCraft_Addiction = DIYSurvivalCraft_Addiction or {}

local CONFIG = {
    depPerTier = { 1, 1, 2, 3, 4, 6, 8 },
    -- Repli si food:getStressChange() n'est pas accessible, meme valeurs que StressChange des scripts
    stressPerTier = { 5, 6, 8, 12, 12, 12, 12 },
    toleranceMaxTier = 3,
    toleranceFloor = 0.35,
    toleranceDivisor = 150,
    traitOnAt = 20,
    traitOffBelow = 10,
    decayHours = 12,
    withdrawalMinDep = 20,
    withdrawalHours = { 6, 12, 24 },
    withdrawalDepDivisor = 100,
    stressPerTick = 0.05,
    stressCap = 0.6,
    panicPerTick = 5,
    panicCap = { 60, 90 },
    unhappyPerTick = 2,
    unhappyCap = { 70, 90 },
    fatiguePerTick = 0.01,
    -- Valeur de PainReductionFromMeds (mecanisme des antidouleurs) qui annule toute douleur
    painMedsFull = 100,
    -- Effets Lua par palier ; stress et malheur sont dans les scripts (StressChange, UnhappyChange)
    tiers = {
        [1] = {},
        [2] = {},
        [3] = { pain = 6 },
        [4] = { pain = 12, fatigue = 0.10 },
        [5] = { pain = 12, fatigue = 0.10, panicReset = true, endurance = 0.30 },
        [6] = { pain = 12, fatigue = 0.10, panicReset = true, endurance = 0.30,
                buffHours = 1, buffs = { "noPanicUntil", "fullEnduranceUntil", "noPainUntil" } },
        [7] = { pain = 12, fatigue = 0.10, panicReset = true, endurance = 0.30, fatigueReset = true,
                buffHours = 4, buffs = { "noPanicUntil", "fullEnduranceUntil", "noPainUntil", "noFatigueUntil" } },
    },
}

local warned = {}
local function warnOnce(key, message)
    if warned[key] then return end
    warned[key] = true
    print("[DIYSurvivalCraft] " .. message)
end

local function worldHours()
    return getGameTime():getWorldAgeHours()
end

local function getStat(character, stat)
    return character:getStats():get(stat)
end

local function setStat(character, stat, value)
    local lo, hi = stat:getMinimumValue(), stat:getMaximumValue()
    if value < lo then value = lo elseif value > hi then value = hi end
    character:getStats():set(stat, value)
end

local function addStat(character, stat, delta)
    setStat(character, stat, getStat(character, stat) + delta)
end

-- Monte vers un plafond sans jamais rabaisser une valeur qui le depasse deja
local function raiseStatTo(character, stat, delta, cap)
    local current = getStat(character, stat)
    if current >= cap then return end
    setStat(character, stat, math.min(cap, current + delta))
end

local function getState(character)
    local modData = character:getModData()
    local state = modData.DIY_Nicotine
    if state == nil then
        state = { dep = 0, lastDecayHour = worldHours(), buffs = {} }
        modData.DIY_Nicotine = state
    end
    if state.buffs == nil then state.buffs = {} end
    return state
end

-- La douleur des blessures n'est pas modifiable par partie du corps (BodyPart n'a que
-- additionalPain) : on la couvre par le mecanisme des antidouleurs, en montant sans cumuler
local function reducePain(character, amount)
    local bodyDamage = character:getBodyDamage()
    local parts = bodyDamage:getBodyParts()
    for i = 0, parts:size() - 1 do
        local part = parts:get(i)
        local extra = part:getAdditionalPain()
        if extra > 0 then
            part:setAdditionalPain(math.max(0, extra - amount))
        end
    end
    pcall(function()
        if bodyDamage:getPainReductionFromMeds() < amount then
            bodyDamage:setPainReductionFromMeds(amount)
        end
    end)
end

local function extendBuff(state, name, untilHour)
    local current = state.buffs[name]
    if current == nil or current < untilHour then
        state.buffs[name] = untilHour
    end
end

local function applyBuffs(character, state, now)
    local buffs = state.buffs
    local expired = {}
    for name, untilHour in pairs(buffs) do
        if untilHour <= now then table.insert(expired, name) end
    end
    for _, name in ipairs(expired) do buffs[name] = nil end

    if buffs.noPanicUntil then
        setStat(character, CharacterStat.PANIC, CharacterStat.PANIC:getMinimumValue())
    end
    if buffs.fullEnduranceUntil then
        setStat(character, CharacterStat.ENDURANCE, CharacterStat.ENDURANCE:getMaximumValue())
    end
    if buffs.noPainUntil then
        reducePain(character, CONFIG.painMedsFull)
    end
    if buffs.noFatigueUntil then
        setStat(character, CharacterStat.FATIGUE, CharacterStat.FATIGUE:getMinimumValue())
    end
end

local function applyTierEffects(character, state, tier, now)
    local effects = CONFIG.tiers[tier]
    if effects.pain then reducePain(character, effects.pain) end
    if effects.fatigue then addStat(character, CharacterStat.FATIGUE, -effects.fatigue) end
    if effects.fatigueReset then
        setStat(character, CharacterStat.FATIGUE, CharacterStat.FATIGUE:getMinimumValue())
    end
    if effects.panicReset then
        setStat(character, CharacterStat.PANIC, CharacterStat.PANIC:getMinimumValue())
    end
    if effects.endurance then addStat(character, CharacterStat.ENDURANCE, effects.endurance) end
    if effects.buffHours then
        for _, name in ipairs(effects.buffs) do
            extendBuff(state, name, now + effects.buffHours)
        end
        applyBuffs(character, state, now)
    end
end

local function stressRelief(food, tier)
    local value
    if food ~= nil and food.getStressChange ~= nil then
        local ok, result = pcall(food.getStressChange, food)
        if ok and type(result) == "number" then value = result end
    end
    if value == nil then value = CONFIG.stressPerTier[tier] or 0 end
    value = math.abs(value)
    -- StressChange des scripts est en centiemes (-5 = 0.05 de stress, echelle 0..1)
    if value > 1 then value = value / 100 end
    return value
end

local function applyTolerance(character, state, food, tier, percent)
    if tier > CONFIG.toleranceMaxTier then return end
    if type(percent) ~= "number" then percent = 1 end
    local factor = math.max(CONFIG.toleranceFloor, 1 - state.dep / CONFIG.toleranceDivisor)
    local giveBack = stressRelief(food, tier) * (1 - factor) * percent
    if giveBack > 0 then
        addStat(character, CharacterStat.STRESS, giveBack)
    end
end

local function callVanillaNicotine(food, character, ...)
    local vanilla = RecipeCodeOnEat.consumeNicotine
    if vanilla == nil then
        warnOnce("consumeNicotine", "RecipeCodeOnEat.consumeNicotine introuvable, code vanilla de la cigarette non appele")
        return
    end
    local ok, err = pcall(vanilla, food, character, ...)
    if not ok then
        warnOnce("consumeNicotine", "RecipeCodeOnEat.consumeNicotine a echoue : " .. tostring(err))
    end
end

local function smoke(tier, food, character, ...)
    if character == nil then return end
    local percent = ...
    callVanillaNicotine(food, character, ...)
    character:setTimeSinceLastSmoke(0)

    local state = getState(character)
    local now = worldHours()
    applyTierEffects(character, state, tier, now)
    applyTolerance(character, state, food, tier, percent)
    state.dep = state.dep + CONFIG.depPerTier[tier]
    state.lastDecayHour = now
    state.lastHoursSince = 0
    state.lastSmokeHour = now
end

function RecipeCodeOnEat.diySmokeTier1(food, character, ...) smoke(1, food, character, ...) end
function RecipeCodeOnEat.diySmokeTier2(food, character, ...) smoke(2, food, character, ...) end
function RecipeCodeOnEat.diySmokeTier3(food, character, ...) smoke(3, food, character, ...) end
function RecipeCodeOnEat.diySmokeTier4(food, character, ...) smoke(4, food, character, ...) end
function RecipeCodeOnEat.diySmokeTier5(food, character, ...) smoke(5, food, character, ...) end
function RecipeCodeOnEat.diySmokeTier6(food, character, ...) smoke(6, food, character, ...) end
function RecipeCodeOnEat.diySmokeTier7(food, character, ...) smoke(7, food, character, ...) end

-- Les cigarettes vanilla gardent leur OnEat : on les repere au compteur du moteur qui repart
-- de zero, et elles comptent comme le palier 1
local function detectVanillaSmoke(state, now, hoursSince)
    local previous = state.lastHoursSince
    state.lastHoursSince = hoursSince
    if previous == nil or hoursSince >= previous then return end
    state.dep = state.dep + CONFIG.depPerTier[1]
    state.lastDecayHour = now
    state.lastSmokeHour = now
end

-- Le compteur moteur sert a reperer une cigarette vanilla, pas a mesurer le manque :
-- son curseur debug s'arrete a 10 h, signe d'un plafond possible. L'horloge du mod
-- part de la derniere cigarette connue ; sans aucune, pas de manque.
local function hoursWithoutSmoke(state, now)
    if state.lastSmokeHour == nil then return 0 end
    return math.max(0, now - state.lastSmokeHour)
end

local function applyDecay(state, now)
    local steps = math.floor((now - state.lastDecayHour) / CONFIG.decayHours)
    if steps < 1 then return end
    state.dep = math.max(0, state.dep - steps)
    state.lastDecayHour = state.lastDecayHour + steps * CONFIG.decayHours
end

local function trySetSmokerTrait(character, wanted)
    local traits = character:getCharacterTraits()
    local attempts = {
        function()
            if wanted then traits:add(CharacterTrait.SMOKER) else traits:remove(CharacterTrait.SMOKER) end
        end,
        function() traits:setValue(CharacterTrait.SMOKER, wanted) end,
    }
    for _, attempt in ipairs(attempts) do
        pcall(attempt)
        if character:hasTrait(CharacterTrait.SMOKER) == wanted then return true end
    end
    warnOnce("trait", "l'API a refuse de " .. (wanted and "poser" or "retirer") .. " le trait Fumeur")
    return false
end

-- Seul le trait pose par la dependance se retire : un Fumeur choisi a la creation le reste
local function updateTrait(character, state)
    local has = character:hasTrait(CharacterTrait.SMOKER)
    if not has and state.dep >= CONFIG.traitOnAt then
        if trySetSmokerTrait(character, true) then state.traitGranted = true end
    elseif has and state.traitGranted and state.dep < CONFIG.traitOffBelow then
        if trySetSmokerTrait(character, false) then state.traitGranted = nil end
    end
end

local function withdrawalStage(state, hoursSince)
    if state.dep < CONFIG.withdrawalMinDep then return 0 end
    local scale = 1 + state.dep / CONFIG.withdrawalDepDivisor
    local stage = 0
    for i, hours in ipairs(CONFIG.withdrawalHours) do
        if hoursSince >= hours / scale then stage = i end
    end
    return stage
end

local function applyWithdrawal(character, stage)
    if stage < 1 then return end
    raiseStatTo(character, CharacterStat.STRESS, CONFIG.stressPerTick, CONFIG.stressCap)
    if stage < 2 then return end
    local capIndex = stage - 1
    raiseStatTo(character, CharacterStat.PANIC, CONFIG.panicPerTick, CONFIG.panicCap[capIndex])
    raiseStatTo(character, CharacterStat.UNHAPPINESS, CONFIG.unhappyPerTick, CONFIG.unhappyCap[capIndex])
    if stage < 3 then return end
    raiseStatTo(character, CharacterStat.FATIGUE, CONFIG.fatiguePerTick, CharacterStat.FATIGUE:getMaximumValue())
end

local function tick()
    local character = getPlayer()
    if character == nil or character:isDead() then return end
    local state = getState(character)
    local now = worldHours()
    local hoursSince = character:getTimeSinceLastSmoke()

    detectVanillaSmoke(state, now, hoursSince)
    applyDecay(state, now)
    updateTrait(character, state)
    applyWithdrawal(character, withdrawalStage(state, hoursWithoutSmoke(state, now)))
    applyBuffs(character, state, now)
end

Events.EveryTenMinutes.Add(tick)

function DIYSurvivalCraft_Addiction.debug()
    local character = getPlayer()
    if character == nil then
        print("[DIYSurvivalCraft] pas de joueur local")
        return
    end
    local state = getState(character)
    local now = worldHours()
    local hoursSince = character:getTimeSinceLastSmoke()
    local sinceMod = hoursWithoutSmoke(state, now)
    print(string.format("[DIYSurvivalCraft] dependance=%.0f  fumeur=%s  traitPose=%s  derniere cigarette il y a %.2f h (moteur %.2f h)  manque etape %.0f  prochain sevrage dans %.1f h",
        state.dep, tostring(character:hasTrait(CharacterTrait.SMOKER)), tostring(state.traitGranted or false),
        sinceMod, hoursSince, withdrawalStage(state, sinceMod), CONFIG.decayHours - (now - state.lastDecayHour)))
    print(string.format("[DIYSurvivalCraft] stress=%.2f panique=%.1f malheur=%.1f fatigue=%.2f endurance=%.2f douleur=%.1f",
        getStat(character, CharacterStat.STRESS), getStat(character, CharacterStat.PANIC),
        getStat(character, CharacterStat.UNHAPPINESS), getStat(character, CharacterStat.FATIGUE),
        getStat(character, CharacterStat.ENDURANCE), getStat(character, CharacterStat.PAIN)))
    local okMeds, meds = pcall(function() return character:getBodyDamage():getPainReductionFromMeds() end)
    print("[DIYSurvivalCraft] painReductionFromMeds=" .. (okMeds and tostring(meds) or "indisponible"))
    local any = false
    for name, untilHour in pairs(state.buffs) do
        any = true
        print(string.format("[DIYSurvivalCraft] buff %s : encore %.2f h", name, untilHour - now))
    end
    if not any then print("[DIYSurvivalCraft] aucun buff actif") end
end
