--[[
    Knox Forge - Prospection : report sur la carte du monde (client)

    Un releve qu'on oublie ne vaut rien : chaque sondage laisse une marque sur
    la carte du monde, et le rang « Releve » pose en plus un point par gisement
    reconnu. Les marques sont dessinees par-dessus la carte a partir du carnet
    du personnage, sans passer par les annotations du jeu : rien n'est ecrit
    dans les symboles vanilla, donc rien ne s'y duplique ni ne s'y perd.

    ⚠️ L'accrochage repose sur ISWorldMap:render et sur mapAPI:worldToUIX/Y.
    Tout le trace est sous pcall : si une de ces deux API change, les marques
    disparaissent, la carte continue de fonctionner.
]]

require "ISUI/Maps/ISWorldMap"

if KnoxForge == nil then KnoxForge = {} end
if KnoxForge.ProspectMap == nil then KnoxForge.ProspectMap = {} end

local Map = KnoxForge.ProspectMap
local P = KnoxForge.ProspectConstants

local FONT = UIFont.Small

local function familyColor(family)
    return P.FamilyColors[family] or { 0.85, 0.85, 0.85 }
end

local function drawLabel(ui, text, x, y, placed)
    for i = 1, #placed do
        if math.abs(placed[i].x - x) < P.MapLabelSpacing and math.abs(placed[i].y - y) < 12 then
            return
        end
    end
    local w = getTextManager():MeasureStringX(FONT, text)
    local h = getTextManager():getFontHeight(FONT)
    -- Plaque sombre sous le texte : la carte est claire de jour, sombre en
    -- mode nuit, et un libelle d'une seule couleur devient illisible sur l'une
    -- ou sur l'autre.
    ui:drawRect(x - 3, y - 1, w + 6, h + 2, 0.55, 0, 0, 0)
    ui:drawText(text, x, y, 1, 1, 1, 1, FONT)
    placed[#placed + 1] = { x = x, y = y }
end

local function drawSample(ui, sample, placed)
    local sx = ui.mapAPI:worldToUIX(sample.x, sample.y)
    local sy = ui.mapAPI:worldToUIY(sample.x, sample.y)
    if sx < 0 or sy < 0 or sx > ui.width or sy > ui.height then return end

    local size = P.MapDotSize + 3
    local c = familyColor(sample.family)
    ui:drawRect(sx - size / 2, sy - size / 2, size, size, 0.25, c[1], c[2], c[3])
    ui:drawRectBorder(sx - size / 2, sy - size / 2, size, size, 0.85, c[1], c[2], c[3])

    local short = getText("IGUI_KF_Prospect_Short_"
        .. KnoxForge.ProspectReport.abundanceKey(sample.count or 0))
    drawLabel(ui, getText("IGUI_KF_Prospect_Map_Sample", short), sx + size, sy - 6, placed)
end

local function drawSpot(ui, spot, placed)
    local sx = ui.mapAPI:worldToUIX(spot.x, spot.y)
    local sy = ui.mapAPI:worldToUIY(spot.x, spot.y)
    if sx < 0 or sy < 0 or sx > ui.width or sy > ui.height then return end

    local size = P.MapDotSize
    local c = familyColor(KnoxForge.Prospect.familyOf(spot.id))
    ui:drawRect(sx - size / 2, sy - size / 2, size, size, 0.95, c[1], c[2], c[3])
    ui:drawRectBorder(sx - size / 2, sy - size / 2, size, size, 0.9, 0.1, 0.1, 0.1)

    drawLabel(ui, getText("IGUI_KF_Deposit_" .. tostring(spot.id)), sx + size, sy - 6, placed)
end

function Map.draw(ui)
    if ui == nil or ui.mapAPI == nil or KnoxForge.Prospect == nil then return end
    local player = getSpecificPlayer(ui.playerNum or 0) or getPlayer()
    local book = KnoxForge.Prospect.peek(player)
    if book == nil then return end

    local placed = {}
    if book.samples then
        for _, sample in pairs(book.samples) do
            if sample and sample.x then drawSample(ui, sample, placed) end
        end
    end
    if book.spots then
        for _, spot in pairs(book.spots) do
            if spot and spot.x then drawSpot(ui, spot, placed) end
        end
    end
end

if ISWorldMap ~= nil then
    local baseRender = ISWorldMap.render
    function ISWorldMap:render()
        baseRender(self)
        pcall(Map.draw, self)
    end
else
    print("[KnoxForge] ISWorldMap absent : les sondages ne seront pas reportes sur la carte.")
end

return KnoxForge.ProspectMap
