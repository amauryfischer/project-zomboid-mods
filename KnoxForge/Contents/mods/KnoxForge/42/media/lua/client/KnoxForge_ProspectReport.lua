--[[
    Knox Forge - Prospection : le rapport de sondage (client)

    Un releve qui ne se lit pas ne sert a rien. Cette fenetre dit, dans l'ordre :
    d'ou vient la lecture (competence + outil), ce qu'il faut atteindre pour la
    finesse suivante, ce que le sol a rendu, ce que le terrain peut porter.
    Le joueur ne doit jamais avoir a deviner pourquoi il en sait si peu.
]]

if KnoxForge == nil then KnoxForge = {} end
if KnoxForge.ProspectReport == nil then KnoxForge.ProspectReport = {} end

local Report = KnoxForge.ProspectReport
local P = KnoxForge.ProspectConstants

local COL_DIM = "<RGB:0.78,0.78,0.72> "
local COL_HEAD = "<RGB:1,0.78,0.35> "
local COL_TEXT = "<RGB:1,1,1> "

local function depositName(id)
    return getText("IGUI_KF_Deposit_" .. tostring(id))
end

local function abundanceKey(count)
    for _, step in ipairs(P.Abundance) do
        if count >= step.min then return step.key end
    end
    return "None"
end

Report.abundanceKey = abundanceKey

-- Les noms sont donnes du plus rare au plus commun : c'est l'ordre dans lequel
-- un prospecteur lit son propre releve.
local function sortedIds(ids)
    local C = KnoxForge.Constants
    local list = {}
    for i = 1, #ids do list[i] = ids[i] end
    table.sort(list, function(a, b)
        local da = C.DepositById[a]
        local db = C.DepositById[b]
        local wa = da and da.weight or 0
        local wb = db and db.weight or 0
        if wa ~= wb then return wa < wb end
        return tostring(a) < tostring(b)
    end)
    return list
end

local function nameList(defs, max)
    local names = {}
    for i = 1, #defs do names[i] = depositName(defs[i].id) end
    if #names <= max then return table.concat(names, ", ") end
    local kept = {}
    for i = 1, max do kept[i] = names[i] end
    return getText("IGUI_KF_Prospect_More", table.concat(kept, ", "), #names - max)
end

-- Famille la plus interessante du secteur : celle qui donne sa couleur au
-- point pose sur la carte.
function Report.dominantFamily(scan)
    local present = {}
    for _, id in ipairs(scan.ids) do present[KnoxForge.Prospect.familyOf(id)] = true end
    for _, family in ipairs(P.FamilyOrder) do
        if present[family] then return family end
    end
    return nil
end

----------------------------------------------------------------------
-- Texte du rapport
----------------------------------------------------------------------
function Report.build(player, scan, reading, added)
    local parts = {}
    parts[#parts + 1] = "<CENTRE> <H1> " .. getText("IGUI_KF_Prospect_Title")
    parts[#parts + 1] = "<LINE> <LEFT> " .. COL_DIM

    -- Kahlua ne garantit pas les drapeaux de string.format : le signe se pose
    -- a la main plutot que par « %+d ».
    local rank = reading.profile.rank
    local bonus = (rank >= 0 and "+" or "") .. rank
    if reading.toolTier >= 0 and reading.tool ~= nil then
        parts[#parts + 1] = getText("IGUI_KF_Prospect_Formula", reading.masonry,
                                    reading.tool:getName(), bonus, reading.level)
    else
        parts[#parts + 1] = getText("IGUI_KF_Prospect_FormulaBare", reading.masonry,
                                    bonus, reading.level)
    end

    local rankName = getText("IGUI_KF_Prospect_Rank_" .. reading.rankKey)
    if reading.nextKey then
        parts[#parts + 1] = "<LINE> " .. getText("IGUI_KF_Prospect_Next", rankName,
            reading.nextLevel, getText("IGUI_KF_Prospect_Rank_" .. reading.nextKey))
    else
        parts[#parts + 1] = "<LINE> " .. getText("IGUI_KF_Prospect_NextMax", rankName)
    end

    parts[#parts + 1] = "<LINE> " .. getText("IGUI_KF_Prospect_Radius", scan.radius)
    -- Une lecture au bord de la zone chargee ne trouve rien et n'a rien lu :
    -- sans cette ligne, le joueur croirait le secteur vide.
    if scan.squares > 0 and (scan.unloaded / scan.squares) > 0.2 then
        parts[#parts + 1] = "<LINE> <RGB:1,0.6,0.4> " .. getText("IGUI_KF_Prospect_Partial") .. COL_DIM
    end

    parts[#parts + 1] = "<LINE> <LINE> " .. COL_HEAD .. getText("IGUI_KF_Prospect_Sec_Ground")
    parts[#parts + 1] = "<LINE> " .. COL_TEXT
        .. getText("IGUI_KF_Prospect_Abund_" .. abundanceKey(scan.count))

    if scan.count > 0 and reading.rankIndex == 2 then
        local counts, order = {}, {}
        for _, id in ipairs(scan.ids) do
            local family = KnoxForge.Prospect.familyOf(id)
            if counts[family] == nil then
                counts[family] = 0
                order[#order + 1] = family
            end
            counts[family] = counts[family] + scan.byId[id].n
        end
        for _, family in ipairs(P.FamilyOrder) do
            if counts[family] then
                parts[#parts + 1] = "<LINE> " .. getText("IGUI_KF_Prospect_FamLine",
                    getText("IGUI_KF_Prospect_Fam_" .. family), counts[family])
            end
        end
    end

    if scan.count > 0 and reading.rankIndex >= 3 then
        for _, id in ipairs(sortedIds(scan.ids)) do
            local entry = scan.byId[id]
            local dir = getText("IGUI_KF_Prospect_Dir_" .. entry.dir)
            if reading.rankIndex >= 4 then
                parts[#parts + 1] = "<LINE> " .. getText("IGUI_KF_Prospect_Line4",
                    depositName(id), entry.n, entry.tiles, dir)
                    .. " " .. getText("IGUI_KF_Prospect_Wear",
                                      getText("IGUI_KF_Wear_" .. entry.wear))
            else
                parts[#parts + 1] = "<LINE> " .. getText("IGUI_KF_Prospect_Line3",
                    depositName(id), entry.n, dir)
            end
        end
    end

    if reading.rankIndex >= 2 then
        parts[#parts + 1] = "<LINE> <LINE> " .. COL_HEAD .. getText("IGUI_KF_Prospect_Sec_Zone")
        local remote = KnoxForge.Prospect.cellRemoteness(scan.x, scan.y)
        if KnoxForge.Prospect.sandbox("RemoteOreEnabled", true) == false then
            parts[#parts + 1] = "<LINE> " .. COL_TEXT .. getText("IGUI_KF_Prospect_ZoneOff")
        elseif remote == nil then
            parts[#parts + 1] = "<LINE> " .. COL_TEXT .. getText("IGUI_KF_Prospect_ZoneUnknown")
        else
            local here, beyond = KnoxForge.Prospect.depositsByRemoteness(remote)
            parts[#parts + 1] = "<LINE> " .. COL_TEXT .. getText("IGUI_KF_Prospect_ZoneLine",
                getText("IGUI_KF_Prospect_Zone_" .. remote), nameList(here, P.MaxListed))
            if #beyond > 0 then
                parts[#parts + 1] = "<LINE> " .. getText("IGUI_KF_Prospect_ZoneMissing",
                    nameList(beyond, P.MaxListed))
            end
        end
    end

    parts[#parts + 1] = "<LINE> <LINE> " .. COL_DIM
    if reading.rankIndex >= 3 then
        parts[#parts + 1] = getText("IGUI_KF_Prospect_MapSpots", scan.count, added or 0)
    else
        parts[#parts + 1] = getText("IGUI_KF_Prospect_MapSector")
    end

    return table.concat(parts, " ")
end

function Report.show(player, scan, reading, added)
    local w, h = 620, 540
    local x = (getCore():getScreenWidth() - w) / 2
    local y = (getCore():getScreenHeight() - h) / 2
    local modal = ISModalRichText:new(x, y, w, h, Report.build(player, scan, reading, added), false)
    modal:initialise()
    modal:addToUIManager()
    modal.chatText.marginTop = 12
    modal.chatText.marginLeft = 16
    modal.chatText.marginRight = 16
    modal.chatText:paginate()
    return modal
end

-- Le halo redit en trois mots ce que la fenetre vient de detailler : c'est ce
-- qui reste a l'ecran quand elle est refermee.
function Report.halo(player, scan)
    if player == nil or player.setHaloNote == nil then return end
    local text = getText("IGUI_KF_Prospect_Halo",
                         getText("IGUI_KF_Prospect_Short_" .. abundanceKey(scan.count)))
    if not pcall(function() player:setHaloNote(text, 255, 210, 120, 400) end) then
        pcall(function() player:setHaloNote(text) end)
    end
end

return KnoxForge.ProspectReport
