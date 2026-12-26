require "ISUI/ISPanel"
require "ISUI/ISButton"
require "KnoxForge_StationUI/KFUI_Style"

if KnoxForge == nil then KnoxForge = {} end
KFUI = KFUI or {}

local S = KFUI.Style
local PAD = S.PAD
local GAP = S.GAP
local LINE = S.FONT_HGT_SMALL + GAP
local TITLE_H = S.FONT_HGT_SMALL + PAD
local FUEL_PER_CLICK = 4
local MAX_HOT = 8
local REFRESH_TICKS = 30
local TITLE_COLOR = { r = 0.2, g = 0.2, b = 0.2 }
local BODY_COLOR = { r = 0.16, g = 0.16, b = 0.16 }

KFUI_StatePanel = ISPanel:derive("KFUI_StatePanel")

local function makeButton(panel, x, y, w, h, title, onClick, accent)
    local btn = ISButton:new(x, y, w, h, title, panel, onClick)
    btn:initialise()
    btn.font = UIFont.Small
    S.styleButton(btn, accent)
    panel:addChild(btn)
    return btn
end

function KFUI_StatePanel:new(x, y, w, h, player, entity)
    local o = ISPanel:new(x, y, w, h)
    setmetatable(o, self)
    self.__index = self
    o.player = player
    o.entity = entity
    o.background = false
    o.snapshot = {}
    o.ticks = REFRESH_TICKS
    return o
end

function KFUI_StatePanel:createChildren()
    local Heat = KnoxForge.Heat
    self.showHeat = Heat.isHeatStation(self.entity) and Heat.required()
    self.showMelt = Heat.stationId(self.entity) == "KF_Foundry"
    self.showQuench = Heat.quenchEnabled()

    local bh = TITLE_H - GAP
    local by = math.floor(GAP / 2)
    local y = 0
    if self.showHeat then
        self.heatY = y
        local maxLabel = getText("IGUI_KF_UI_StokeMax", FUEL_PER_CLICK)
        local wMax = S.textWidth(UIFont.Small, maxLabel) + PAD * 2
        local w1 = S.textWidth(UIFont.Small, getText("IGUI_KF_UI_Stoke1")) + PAD * 2
        self.stokeMax = makeButton(self, self.width - PAD - wMax, y + by, wMax, bh, maxLabel,
                                   KFUI_StatePanel.onStokeMax, true)
        self.stoke1 = makeButton(self, self.stokeMax:getX() - GAP - w1, y + by, w1, bh,
                                 getText("IGUI_KF_UI_Stoke1"), KFUI_StatePanel.onStoke1, false)
        y = y + TITLE_H + LINE * 4 + GAP * 3 + PAD
    end
    if self.showMelt then
        self.meltY = y
        y = y + LINE + PAD
    end
    if self.showQuench then
        self.quenchY = y
        local label = getText("IGUI_KF_UI_QuenchButton", MAX_HOT)
        local w = S.textWidth(UIFont.Small, label) + PAD * 2
        self.quench = makeButton(self, self.width - PAD - w, y + by, w, bh, label,
                                 KFUI_StatePanel.onQuench, true)
    end
    self:refresh()
end

function KFUI_StatePanel:refresh()
    local Heat = KnoxForge.Heat
    local s = {}
    if self.showHeat then
        s.left = Heat.minutesLeft(self.entity)
        s.cap = Heat.capMinutes(self.entity)
        s.room = Heat.roomForFuel(self.entity)
        s.available = #Heat.findCharcoal(self.player, 999)
        s.batch = math.min(s.room, s.available, FUEL_PER_CLICK)
        self.stoke1:setEnable(s.batch >= 1)
        self.stokeMax:setEnable(s.batch > 1)
        self.stokeMax:setTitle(getText("IGUI_KF_UI_StokeMax", math.max(s.batch, 2)))
    end
    if self.showMelt then
        s.melting = KnoxForge.Melt ~= nil and KnoxForge.Melt.isRunning(self.entity)
    end
    if self.showQuench then
        s.hot = Heat.findHotItems(self.player)
        s.water = Heat.findWaterItem(self.player) or Heat.findWaterObject(self.player)
        self.quench:setEnable(#s.hot > 0 and s.water ~= nil)
        self.quench:setTitle(getText("IGUI_KF_UI_QuenchButton", #s.hot))
    end
    self.snapshot = s
end

function KFUI_StatePanel:update()
    ISPanel.update(self)
    self.ticks = self.ticks + 1
    if self.ticks >= REFRESH_TICKS then
        self.ticks = 0
        self:refresh()
    end
end

function KFUI_StatePanel:stoke(count)
    local Heat = KnoxForge.Heat
    local units = math.min(count, Heat.roomForFuel(self.entity))
    local fuel = Heat.findCharcoal(self.player, units)
    if #fuel == 0 then return end
    local square = self.entity:getSquare()
    if square ~= nil and not luautils.walkAdj(self.player, square, false) then return end
    for _, item in ipairs(fuel) do
        ISInventoryPaneContextMenu.transferIfNeeded(self.player, item)
        ISTimedActionQueue.add(ISKFStokeForgeAction:new(self.player, self.entity, item))
    end
end

function KFUI_StatePanel:onStoke1()
    self:stoke(1)
end

function KFUI_StatePanel:onStokeMax()
    self:stoke(self.snapshot.batch or 1)
end

function KFUI_StatePanel:onQuench()
    local Heat = KnoxForge.Heat
    local hot = Heat.findHotItems(self.player)
    local owner = Heat.findWaterItem(self.player) or Heat.findWaterObject(self.player)
    if #hot == 0 or owner == nil then return end
    if instanceof(owner, "IsoObject") then
        local square = owner:getSquare()
        if square ~= nil and not luautils.walkAdj(self.player, square, false) then return end
    end
    for _, item in ipairs(hot) do
        ISInventoryPaneContextMenu.transferIfNeeded(self.player, item)
        ISTimedActionQueue.add(ISKFQuenchAction:new(self.player, item, owner))
    end
end

function KFUI_StatePanel:drawSection(y, bodyH, title)
    S.drawPanel(self, "DefaultPanel/InnerTitle_BG.png", 0, y, self.width, TITLE_H, TITLE_COLOR, 1)
    self:drawText(title, PAD, y + (TITLE_H - S.FONT_HGT_SMALL) / 2, S.Ember.r, S.Ember.g, S.Ember.b, 1, UIFont.Small)
    S.drawPanel(self, "DefaultPanel/ContentPanel_BG.png", 0, y + TITLE_H, self.width, bodyH, BODY_COLOR, 1)
    return y + TITLE_H + GAP
end

function KFUI_StatePanel:line(text, y, color)
    color = color or S.Text
    self:drawText(text, PAD, y + math.floor(GAP / 2), color.r, color.g, color.b, 1, UIFont.Small)
    return y + LINE
end

function KFUI_StatePanel:drawHeat()
    local Heat = KnoxForge.Heat
    local s = self.snapshot
    local y = self:drawSection(self.heatY, LINE * 4 + GAP * 3, getText("IGUI_KF_UI_Heat"))

    local barW = self.width - PAD * 2
    local ratio = s.cap > 0 and (s.left / s.cap) or 0
    self:drawRect(PAD, y, barW, LINE, 1, 0.08, 0.08, 0.08)
    local r, g, b = S.heatColor(ratio)
    if ratio > 0 then self:drawRect(PAD, y, math.floor(barW * ratio), LINE, 1, r, g, b) end
    local state = getText("IGUI_KF_Forge_State_Cold")
    if s.left > 0 then state = getText("IGUI_KF_Forge_State_Hot", Heat.formatMinutes(s.left)) end
    self:drawTextCentre(state, PAD + barW / 2, y + math.floor(GAP / 2), 1, 1, 1, 1, UIFont.Small)
    y = y + LINE + GAP

    y = self:line(getText("IGUI_KF_UI_Room", s.room), y)
    y = self:line(getText("IGUI_KF_UI_Available", s.available), y, s.available > 0 and S.Text or S.Bad)
    if s.available == 0 then
        self:line(getText("IGUI_KF_Forge_NoFuel"), y, S.Dim)
    elseif s.room == 0 then
        self:line(getText("IGUI_KF_Forge_Full"), y, S.Dim)
    else
        self:line(getText("IGUI_KF_Forge_FuelValue", Heat.formatMinutes(Heat.fuelMinutes(self.entity)),
                          Heat.formatMinutes(Heat.capMinutes(self.entity))), y, S.Dim)
    end
end

function KFUI_StatePanel:drawMelt()
    if self.snapshot.melting then
        self:line(getText("IGUI_KF_UI_MeltRunning"), self.meltY, S.Ember)
    else
        self:line(getText("IGUI_KF_UI_MeltIdle"), self.meltY, S.Dim)
    end
end

function KFUI_StatePanel:drawQuench()
    local Heat = KnoxForge.Heat
    local s = self.snapshot
    local y = self:drawSection(self.quenchY, self.height - self.quenchY - TITLE_H, getText("IGUI_KF_UI_Quench"))

    if s.water == nil then
        y = self:line(getText("IGUI_KF_Quench_NoWater"), y, S.Bad)
    elseif instanceof(s.water, "IsoObject") then
        y = self:line(getText("IGUI_KF_UI_WaterNearby"), y, S.Good)
    else
        y = self:line(getText("IGUI_KF_UI_Water", s.water:getName()), y, S.Good)
    end

    local hot = s.hot or {}
    if #hot == 0 then
        self:line(getText("IGUI_KF_UI_NoHot"), y, S.Dim)
        return
    end
    for i = 1, math.min(#hot, MAX_HOT) do
        local item = hot[i]
        local hint = getText("IGUI_KF_Quench_Hint", Heat.formatMinutes(Heat.hotMinutesLeft(item)))
        y = self:line(item:getName() .. "  " .. hint, y, S.Ember)
    end
    if #hot > MAX_HOT then self:line(getText("IGUI_KF_UI_More", #hot - MAX_HOT), y, S.Dim) end
end

function KFUI_StatePanel:prerender()
    if self.showHeat then self:drawHeat() end
    if self.showMelt then self:drawMelt() end
    if self.showQuench then self:drawQuench() end
end

return KFUI_StatePanel
