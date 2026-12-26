require "ISUI/ISPanel"
require "ISUI/ISButton"
require "KnoxForge_StationUI/KFUI_Style"

if KnoxForge == nil then KnoxForge = {} end
KFUI = KFUI or {}
KFUI.windows = KFUI.windows or {}

-- Stations servies par la fenetre ; state = onglet Etat (chaleur ou trempe),
-- crucible = onglet Creuset (bain de metal).
KFUI.Stations = {
    KF_Workshop   = { state = false },
    KF_Forge      = { state = true, crucible = true },
    KF_Foundry    = { state = true, crucible = true },
    KF_Anvil      = { state = true },
    KF_Smokehouse = { state = true },
}

local S = KFUI.Style
local CLOSE_DISTANCE = 3

KFUI_Window = ISPanel:derive("KFUI_Window")

function KFUI.stationIcon(entity)
    local ok, tex = pcall(function()
        local sprite = entity:getSprite()
        local name = sprite ~= nil and sprite:getName() or nil
        if name == nil then return nil end
        local texture = getTexture(name)
        if texture ~= nil and texture.splitIcon ~= nil then return texture:splitIcon() end
        return texture
    end)
    if ok then return tex end
    return nil
end

function KFUI.craftBench(entity)
    local ok, comp = pcall(function() return entity:getComponent(ComponentType.CraftBench) end)
    if ok then return comp end
    return nil
end

local function displayName(entity)
    local ok, name = pcall(function() return entity:getEntityDisplayName() end)
    if ok and name ~= nil and name ~= "" then return tostring(name) end
    return KnoxForge.Heat.stationName(entity)
end

function KFUI_Window:new(x, y, w, h, player, entity)
    local o = ISPanel:new(x, y, w, h)
    setmetatable(o, self)
    self.__index = self
    o.player = player
    o.playerNum = player:getPlayerNum()
    o.entity = entity
    o.stationId = KnoxForge.Heat.stationId(entity)
    o.scope = KFUI.Stations[o.stationId] or {}
    o.heatStation = KnoxForge.Heat.isHeatStation(entity)
    o.title = displayName(entity)
    o.icon = KFUI.stationIcon(entity)
    o.headerHeight = S.FONT_HGT_MEDIUM + S.PAD * 2
    o.moveWithMouse = true
    o.backgroundColor = { r = 0, g = 0, b = 0, a = 0 }
    o.borderColor = { r = 0, g = 0, b = 0, a = 0 }
    o.tabs = {}
    o:setWantKeyEvents(true)
    entity:setUsingPlayer(player)
    return o
end

function KFUI_Window:addTab(name, key, rightX)
    local label = getText(key)
    local h = self.headerHeight - S.PAD
    local w = S.textWidth(UIFont.Small, label) + S.PAD * 2
    local btn = ISButton:new(rightX - w, S.GAP, w, h, label, self, KFUI_Window.onTab)
    btn:initialise()
    btn.kfTab = name
    btn.font = UIFont.Small
    S.styleTab(btn)
    self:addChild(btn)
    table.insert(self.tabs, btn)
    return btn:getX()
end

function KFUI_Window:createChildren()
    local h = self.headerHeight - S.PAD
    self.closeButton = ISButton:new(self.width - S.GAP - h, S.GAP, h, h, "X", self, KFUI_Window.close)
    self.closeButton:initialise()
    S.styleButton(self.closeButton)
    self:addChild(self.closeButton)

    self.hasRecipes = KFUI.craftBench(self.entity) ~= nil
    local x = self.closeButton:getX() - S.PAD
    if self.hasRecipes then x = self:addTab("recipes", "IGUI_KF_UI_TabRecipes", x) - S.GAP end
    if self.scope.crucible then x = self:addTab("crucible", "IGUI_KF_UI_TabCrucible", x) - S.GAP end
    if self.scope.state then self:addTab("state", "IGUI_KF_UI_TabState", x) end

    if self.scope.state then
        self:showTab("state")
    elseif self.hasRecipes then
        self:showTab("recipes")
    end
end

function KFUI_Window:onTab(button)
    self:showTab(button.kfTab)
end

function KFUI_Window:showTab(name)
    if self.content ~= nil then
        self:removeChild(self.content)
        self.content = nil
    end
    self.tab = name
    for _, btn in ipairs(self.tabs) do btn.kfActive = (btn.kfTab == name) end

    local class = nil
    if name == "state" then class = KFUI_StatePanel end
    if name == "crucible" then class = KFUI_CruciblePanel end
    if name == "recipes" then class = KFUI_RecipePanel end
    if class == nil then return end

    local pad = S.PAD
    self.content = class:new(pad, self.headerHeight + pad, self.width - pad * 2,
                             self.height - self.headerHeight - pad * 2, self.player, self.entity)
    self.content:initialise()
    self:addChild(self.content)
end

function KFUI_Window:heatBadge()
    local Heat = KnoxForge.Heat
    local left = Heat.minutesLeft(self.entity)
    if left <= 0 then return getText("IGUI_KF_UI_Cold"), S.Dim end
    return getText("IGUI_KF_UI_Hot", Heat.formatMinutes(left)), S.Ember
end

function KFUI_Window:prerender()
    local hh = self.headerHeight
    S.drawPanel(self, "DefaultPanel/MainPanelBG_FlatTop.png", 0, hh, self.width, self.height - hh, S.Iron, 0.97)
    S.drawPanel(self, "DefaultPanel/MainTitle_BG.png", 0, 0, self.width, hh, { r = 0.07, g = 0.07, b = 0.07 }, 0.97)
    self:drawRect(0, hh - 1, self.width, 1, 1, 0, 0, 0)

    local x = S.PAD
    if self.icon ~= nil then
        local size = hh - S.PAD
        self:drawTextureScaledAspect(self.icon, x, S.GAP, size, size, 1, 1, 1, 1)
        x = x + size + S.GAP
    end
    self:drawText(self.title, x, (hh - S.FONT_HGT_MEDIUM) / 2, S.Text.r, S.Text.g, S.Text.b, 1, UIFont.Medium)
    x = x + S.textWidth(UIFont.Medium, self.title) + S.PAD

    if self.heatStation then
        local text, color = self:heatBadge()
        self:drawText(text, x, (hh - S.FONT_HGT_SMALL) / 2, color.r, color.g, color.b, 1, UIFont.Small)
    end
end

function KFUI_Window:update()
    ISPanel.update(self)
    if self.player:isDead() or self.player:DistToProper(self.entity) > CLOSE_DISTANCE then
        self:close()
    end
end

-- Les panneaux enfants couvrent tout le corps : sans cette garde, un clic sur
-- une ligne de recette deplace la fenetre.
function KFUI_Window:onMouseDown(x, y)
    self:bringToTop()
    if self:getMouseY() > self.headerHeight then return true end
    return ISPanel.onMouseDown(self, x, y)
end

function KFUI_Window:onMouseUp(x, y)
    ISPanel.onMouseUp(self, x, y)
    self:rememberPosition()
    return true
end

function KFUI_Window:onMouseUpOutside(x, y)
    ISPanel.onMouseUpOutside(self, x, y)
    self:rememberPosition()
    return true
end

function KFUI_Window:rememberPosition()
    local md = self.player:getModData()
    md.KF_UI_X = self:getX()
    md.KF_UI_Y = self:getY()
end

function KFUI_Window:isKeyConsumed(key)
    return key == Keyboard.KEY_ESCAPE
end

function KFUI_Window:onKeyRelease(key)
    if key == Keyboard.KEY_ESCAPE and self:isVisible() then self:close() end
end

function KFUI_Window:close()
    if self.closed then return end
    self.closed = true
    self:rememberPosition()
    pcall(function() self.entity:setUsingPlayer(nil) end)
    if KFUI.windows[self.playerNum] == self then KFUI.windows[self.playerNum] = nil end
    self:setVisible(false)
    self:removeFromUIManager()
end

local function clamp(value, low, high)
    return math.max(low, math.min(value, high))
end

function KFUI.open(player, entity)
    if player == nil or entity == nil then return nil end
    local using = entity.getUsingPlayer ~= nil and entity:getUsingPlayer() or nil
    if using ~= nil and using ~= player then
        KnoxForge.Heat.notify(player, getText("IGUI_ObjectAlreadyUsedSayMessage"))
        return nil
    end

    local num = player:getPlayerNum()
    local old = KFUI.windows[num]
    if old ~= nil then old:close() end

    local screenW, screenH = getCore():getScreenWidth(), getCore():getScreenHeight()
    local w = math.min(S.FONT_HGT_SMALL * 58, screenW - 40)
    local h = math.min(S.FONT_HGT_SMALL * 40, screenH - 40)
    local md = player:getModData()
    local x = clamp(tonumber(md.KF_UI_X) or math.floor((screenW - w) / 2), 0, screenW - w)
    local y = clamp(tonumber(md.KF_UI_Y) or math.floor((screenH - h) / 2), 0, screenH - h)

    local window = KFUI_Window:new(x, y, w, h, player, entity)
    window:initialise()
    window:addToUIManager()
    window:bringToTop()
    KFUI.windows[num] = window
    return window
end

Events.OnPlayerDeath.Add(function(player)
    if player == nil or player.getPlayerNum == nil then return end
    local window = KFUI.windows[player:getPlayerNum()]
    if window ~= nil then window:close() end
end)

return KFUI_Window
