--[[
    Knox Forge - Carnet du forgeron (client)

    Le mod ajoute une chaine de progression que rien, en jeu, ne raconte : un
    joueur qui ne l'a pas ecrite ne devine ni que la pierre vient de la fouille,
    ni que la forge se pose depuis le menu Construire. Le carnet est ce point
    d'entree, donne une fois par personnage.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.Handbook = {}

local Handbook = KnoxForge.Handbook

local HANDBOOK_ITEM = "Base.KF_Handbook"
local MODDATA_GIVEN = "KF_HandbookGiven"

local SECTIONS = { "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "S11" }

----------------------------------------------------------------------
-- Contenu
----------------------------------------------------------------------
local function buildText()
    local parts = {}
    parts[#parts + 1] = "<CENTRE> <H1> " .. getText("IGUI_KF_Handbook_Title")
    parts[#parts + 1] = "<LINE> <LINE> <RGB:0.8,0.8,0.75> " .. getText("IGUI_KF_Handbook_Intro")

    for _, key in ipairs(SECTIONS) do
        parts[#parts + 1] = "<LINE> <LINE> <RGB:1,0.78,0.35> "
            .. getText("IGUI_KF_Handbook_" .. key .. "_Title")
        parts[#parts + 1] = "<LINE> <RGB:1,1,1> "
            .. getText("IGUI_KF_Handbook_" .. key)
    end

    return table.concat(parts, " ")
end

function Handbook.open()
    local w, h = 640, 620
    local x = (getCore():getScreenWidth() - w) / 2
    local y = (getCore():getScreenHeight() - h) / 2
    local modal = ISModalRichText:new(x, y, w, h, buildText(), false)
    modal:initialise()
    modal:addToUIManager()
    modal.chatText.marginTop = 12
    modal.chatText.marginLeft = 16
    modal.chatText.marginRight = 16
    modal.chatText:paginate()
    return modal
end

----------------------------------------------------------------------
-- Menu contextuel de l'inventaire
----------------------------------------------------------------------
local function onFillInventoryMenu(playerNum, context, items)
    local found = nil
    for _, entry in ipairs(items) do
        local item = entry
        if not instanceof(entry, "InventoryItem") then item = entry.items and entry.items[1] end
        if item and item.getFullType and item:getFullType() == HANDBOOK_ITEM then
            found = item
            break
        end
    end
    if found == nil then return end
    context:addOption(getText("ContextMenu_KF_ReadHandbook"), nil, Handbook.open)
end

Events.OnFillInventoryObjectContextMenu.Add(onFillInventoryMenu)

----------------------------------------------------------------------
-- Remise du carnet, une seule fois par personnage
----------------------------------------------------------------------
local function giveHandbook()
    local player = getPlayer()
    if player == nil then return end

    local enabled = true
    if KnoxForge.Mining and KnoxForge.Mining.sandbox then
        enabled = KnoxForge.Mining.sandbox("GiveHandbook", true)
    end
    if not enabled then return end

    local md = player:getModData()
    if md[MODDATA_GIVEN] then return end
    md[MODDATA_GIVEN] = true

    -- Une partie deja commencee passe aussi par ici : le carnet arrive au
    -- premier chargement, pas seulement a la creation du personnage.
    local inv = player:getInventory()
    if inv:getFirstTypeRecurse(HANDBOOK_ITEM) == nil then
        inv:AddItem(HANDBOOK_ITEM)
        if player.setHaloNote then
            pcall(function()
                player:setHaloNote(getText("IGUI_KF_Handbook_Halo"), 255, 210, 120, 400)
            end)
        end
    end
end

Events.OnCreatePlayer.Add(giveHandbook)

return KnoxForge.Handbook
