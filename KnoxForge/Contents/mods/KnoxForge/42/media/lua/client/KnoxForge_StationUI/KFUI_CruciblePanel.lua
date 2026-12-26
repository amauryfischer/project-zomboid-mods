require "ISUI/ISPanel"
require "ISUI/ISButton"
require "ISUI/ISTextEntryBox"
require "KnoxForge_StationUI/KFUI_Style"
pcall(require, "NeatUI_Framework/ScrollView/NIVirtualScrollView")

if KnoxForge == nil then KnoxForge = {} end
KFUI = KFUI or {}

local S = KFUI.Style
local PAD = S.PAD
local GAP = S.GAP
local LINE = S.FONT_HGT_SMALL + GAP
local TITLE_H = S.FONT_HGT_SMALL + PAD
local BTN_H = S.FONT_HGT_SMALL + PAD
local ROW_H = S.FONT_HGT_SMALL * 2 + GAP * 2
local ROW_PAD = GAP
local MAX_BARS = 4
local REFRESH_TICKS = 30
local DIRTY_TICKS = 10
local BODY_COLOR = { r = 0.16, g = 0.16, b = 0.16 }
local TITLE_COLOR = { r = 0.2, g = 0.2, b = 0.2 }

KFUI_CrucibleRow = ISPanel:derive("KFUI_CrucibleRow")
KFUI_CruciblePanel = ISPanel:derive("KFUI_CruciblePanel")

local icons, names = {}, {}

local function itemIcon(fullType)
    if icons[fullType] == nil then
        local ok, tex = pcall(function() return ScriptManager.instance:getItem(fullType):getNormalTexture() end)
        icons[fullType] = (ok and tex ~= nil) and tex or false
    end
    return icons[fullType] or nil
end

local function itemName(fullType)
    if names[fullType] == nil then
        local ok, name = pcall(function() return getItemNameFromFullType(fullType) end)
        names[fullType] = (ok and name ~= nil) and tostring(name) or fullType
    end
    return names[fullType]
end

local function makeButton(panel, x, y, w, h, title, onClick, accent)
    local btn = ISButton:new(x, y, w, h, title, panel, onClick)
    btn:initialise()
    btn.font = UIFont.Small
    S.styleButton(btn, accent)
    panel:addChild(btn)
    return btn
end

----------------------------------------------------------------------
-- Ligne : en-tete de metal, ou icone + deux lignes + deux boutons
----------------------------------------------------------------------
function KFUI_CrucibleRow:new(x, y, w, h, panel)
    local o = ISPanel:new(x, y, w, h)
    setmetatable(o, self)
    self.__index = self
    o.panel = panel
    o.background = false
    return o
end

function KFUI_CrucibleRow:createChildren()
    local by = math.floor((self.height - BTN_H) / 2)
    self.b2 = makeButton(self, 0, by, BTN_H, BTN_H, "", KFUI_CrucibleRow.onB2, true)
    self.b1 = makeButton(self, 0, by, BTN_H, BTN_H, "", KFUI_CrucibleRow.onB1, false)
end

function KFUI_CrucibleRow:setData(d)
    self.data = d
    local x = self.width - GAP
    for _, slot in ipairs({ { self.b2, d.b2 }, { self.b1, d.b1 } }) do
        local btn, spec = slot[1], slot[2]
        if spec ~= nil and not d.header then
            local w = S.textWidth(UIFont.Small, spec.label) + PAD * 2
            x = x - w
            btn:setX(x)
            btn:setWidth(w)
            btn:setTitle(spec.label)
            btn:setEnable(spec.enabled == true)
            btn:setVisible(true)
            x = x - GAP
        else
            btn:setVisible(false)
        end
    end
    self.textRight = x
end

function KFUI_CrucibleRow:onB1()
    if self.data ~= nil and self.data.b1 ~= nil then self.data.b1.fn() end
end

function KFUI_CrucibleRow:onB2()
    if self.data ~= nil and self.data.b2 ~= nil then self.data.b2.fn() end
end

function KFUI_CrucibleRow:onMouseDown()
    return true
end

function KFUI_CrucibleRow:onMouseUp()
    return self.panel:acceptDrop()
end

function KFUI_CrucibleRow:prerender()
    local d = self.data
    if d == nil then return end
    if d.header then
        S.drawPanel(self, "DefaultPanel/InnerTitle_BG.png", 0, 0, self.width, self.height, TITLE_COLOR, 1)
        self:drawText(d.label, PAD, (self.height - S.FONT_HGT_MEDIUM) / 2,
                      S.Ember.r, S.Ember.g, S.Ember.b, 1, UIFont.Medium)
        self:drawTextRight(d.right or "", self.width - PAD, (self.height - S.FONT_HGT_SMALL) / 2,
                           S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
        return
    end
    local shade = self:isMouseOver() and 0.24 or 0.16
    self:drawRect(0, 0, self.width, self.height, 1, shade, shade, shade)
    local iconSize = self.height - GAP * 2
    local alpha = d.ok and 1 or 0.6
    local x = GAP
    if d.icon ~= nil then
        self:drawTextureScaledAspect(d.icon, x, GAP, iconSize, iconSize, alpha, 1, 1, 1)
        x = x + iconSize + GAP
    end
    local textW = (self.textRight or self.width) - x - GAP
    local ty = math.floor((self.height - S.FONT_HGT_SMALL * 2 - GAP) / 2)
    self:drawText(S.fit(d.label, textW, UIFont.Small), x, ty, S.Text.r, S.Text.g, S.Text.b, alpha, UIFont.Small)
    local color = d.color or S.Dim
    self:drawText(S.fit(d.sub or "", textW, UIFont.Small), x, ty + S.FONT_HGT_SMALL + GAP,
                  color.r, color.g, color.b, 1, UIFont.Small)
end

----------------------------------------------------------------------
-- Onglet Creuset
----------------------------------------------------------------------
function KFUI_CruciblePanel:new(x, y, w, h, player, entity)
    local o = ISPanel:new(x, y, w, h)
    setmetatable(o, self)
    self.__index = self
    o.player = player
    o.entity = entity
    o.background = false
    o.bath = {}
    o.bars = {}
    o.hot = false
    o.search = ""
    o.ticks = 0
    return o
end

function KFUI_CruciblePanel:makeScroll(x, y, w, h)
    local scroll = NIVirtualScrollView:new(x, y, w, h)
    scroll:initialise()
    scroll:setConfig(ROW_H, ROW_PAD)
    local rowW = w - math.floor(S.FONT_HGT_SMALL * 0.6) - GAP
    scroll:setOnCreateItem(function() return KFUI_CrucibleRow:new(2, 0, rowW, ROW_H, self) end)
    scroll:setOnUpdateItem(function(row, data) row:setData(data) end)
    self:addChild(scroll)
    return scroll
end

function KFUI_CruciblePanel:createChildren()
    if NIVirtualScrollView == nil then return end
    self.leftW = math.floor((self.width - PAD) / 2)
    self.rightX = self.leftW + PAD
    self.rightW = self.width - self.rightX

    local top = LINE + GAP
    local bathH = TITLE_H + GAP + LINE + MAX_BARS * LINE + GAP + BTN_H + GAP
    self.meltY = top
    self.bathY = self.height - bathH
    self.meltScroll = self:makeScroll(0, top + TITLE_H, self.leftW, self.bathY - PAD - top - TITLE_H)

    local label = getText("IGUI_KF_UI_CrucibleAllIngots")
    local w = S.textWidth(UIFont.Small, label) + PAD * 2
    self.ingotsButton = makeButton(self, self.leftW - PAD - w, self.height - GAP - BTN_H, w, BTN_H, label,
                                   KFUI_CruciblePanel.onAllIngots, true)

    self.fuseY = top
    local fuseListH = math.floor((self.height - top) * 0.45) - TITLE_H
    self.fuseScroll = self:makeScroll(self.rightX, top + TITLE_H, self.rightW, fuseListH)
    self.mouldY = top + TITLE_H + fuseListH + PAD
    self.searchBox = ISTextEntryBox:new("", self.rightX, self.mouldY + TITLE_H + GAP, self.rightW, BTN_H)
    self.searchBox:initialise()
    self.searchBox.placeholderText = getText("IGUI_KF_UI_Search")
    self.searchBox:instantiate()
    self.searchBox:setClearButton(true)
    self.searchBox.onTextChangeFunction = KFUI_CruciblePanel.onSearchChanged
    self.searchBox.target = self
    self:addChild(self.searchBox)
    local listY = self.mouldY + TITLE_H + GAP + BTN_H + GAP
    self.mouldScroll = self:makeScroll(self.rightX, listY, self.rightW, self.height - listY)
    self:refresh()
end

function KFUI_CruciblePanel:metalName(metal)
    return itemName(KnoxForge.Crucible.Metals[metal])
end

function KFUI_CruciblePanel:lvl(level)
    return getText("IGUI_KF_UI_CrucibleLvl", level)
end

function KFUI_CruciblePanel:meltableGroups()
    local Crucible = KnoxForge.Crucible
    local groups, order = {}, {}
    local list = ArrayList.new()
    pcall(function()
        self.player:getInventory():getAllEvalRecurse(function(item)
            return Crucible.Meltables[item:getFullType()] ~= nil
        end, list)
    end)
    for i = 0, list:size() - 1 do
        local item = list:get(i)
        local fullType = item:getFullType()
        local group = groups[fullType]
        if group == nil then
            group = { entry = Crucible.Meltables[fullType], items = {}, icon = item:getTex(), label = item:getName() }
            groups[fullType] = group
            order[#order + 1] = group
        end
        group.items[#group.items + 1] = item
    end
    table.sort(order, function(a, b) return a.label < b.label end)
    return order
end

function KFUI_CruciblePanel:refresh()
    local Crucible = KnoxForge.Crucible
    local bath = Crucible.load(self.entity)
    self.bath = bath
    self.hot = Crucible.ready(self.entity)
    self.level = Crucible.level(self.player)
    self.total = Crucible.total(bath)
    local room = Crucible.room(bath)
    local panel = self

    local rows = {}
    for _, group in ipairs(self:meltableGroups()) do
        local entry = group.entry
        local fits = math.floor(room / entry.twelfths)
        local levelOk = self.level >= entry.level
        local ok = levelOk and fits >= 1
        local sub = getText("IGUI_KF_UI_CrucibleMeltLine", #group.items, Crucible.format(entry.twelfths))
        if not levelOk then
            sub = sub .. " - " .. self:lvl(entry.level)
        elseif fits < 1 then
            sub = sub .. " - " .. getText("IGUI_KF_UI_CrucibleBathFull")
        end
        rows[#rows + 1] = {
            icon = group.icon, label = group.label, sub = sub, ok = ok, color = ok and S.Good or S.Bad,
            b1 = { label = getText("IGUI_KF_UI_CrucibleMeltOne"), enabled = self.hot and ok,
                   fn = function() panel:melt(group.items, 1) end },
            b2 = { label = getText("IGUI_KF_UI_CrucibleMeltAll"), enabled = self.hot and ok and #group.items > 1,
                   fn = function() panel:melt(group.items, math.min(#group.items, fits)) end },
        }
    end
    self.meltScroll:setDataSource(rows, true)

    self.bars = {}
    local ingots = false
    for _, metal in ipairs(Crucible.metals(bath)) do
        self.bars[#self.bars + 1] = { label = self:metalName(metal), twelfths = bath[metal] }
        if bath[metal] >= Crucible.Ingot then ingots = true end
    end
    self.ingotsButton:setEnable(self.hot and ingots)

    rows = {}
    for _, alloy in ipairs(Crucible.Alloys) do
        local batches = Crucible.canFuse(bath, alloy)
        local levelOk = self.level >= alloy.level
        local ok = levelOk and batches >= 1
        local parts = {}
        for _, input in ipairs(alloy.inputs) do
            parts[#parts + 1] = tostring(input[2]) .. " " .. self:metalName(input[1])
        end
        local sub = getText("IGUI_KF_UI_CrucibleGives", table.concat(parts, " + "),
                            tostring(alloy.output) .. " " .. self:metalName(alloy.id))
        if levelOk and batches < 1 then
            local missing = {}
            for _, short in ipairs(Crucible.shortfall(bath, alloy)) do
                missing[#missing + 1] = Crucible.format(short.twelfths) .. " " .. self:metalName(short.metal)
            end
            sub = getText("IGUI_KF_UI_Missing", table.concat(missing, ", "))
        end
        rows[#rows + 1] = {
            icon = itemIcon(Crucible.Metals[alloy.id]),
            label = self:metalName(alloy.id) .. " - " .. self:lvl(alloy.level),
            sub = sub, ok = ok, color = ok and S.Good or S.Bad,
            b1 = { label = getText("IGUI_KF_UI_CrucibleFuseOne"), enabled = self.hot and ok,
                   fn = function() panel:fuse(alloy, 1) end },
            b2 = { label = getText("IGUI_KF_UI_CrucibleFuseMax", math.max(batches, 2)),
                   enabled = self.hot and ok and batches > 1,
                   fn = function() panel:fuse(alloy, batches) end },
        }
    end
    self.fuseScroll:setDataSource(rows, true)

    rows = {}
    local extras = {}
    local needle = string.lower(self.search)
    for _, metal in ipairs(Crucible.metals(bath)) do
        local moulds = {}
        for _, pair in ipairs(Crucible.mouldsFor(metal)) do
            if needle == "" or string.find(string.lower(itemName(pair.output.item)), needle, 1, true) ~= nil then
                moulds[#moulds + 1] = pair
            end
        end
        if #moulds > 0 then
            rows[#rows + 1] = { header = true, label = self:metalName(metal), right = Crucible.format(bath[metal]) }
        end
        for _, pair in ipairs(moulds) do
            local mould, output = pair.mould, pair.output
            local extraOk = true
            if mould.extra ~= nil then
                if extras[mould.extra] == nil then
                    extras[mould.extra] = self.player:getInventory():getFirstTypeRecurse(mould.extra) ~= nil
                end
                extraOk = extras[mould.extra]
            end
            local levelOk = self.level >= output.level
            local ok = levelOk and extraOk and Crucible.canCast(bath, metal, mould.cost)
            local sub = getText("IGUI_KF_UI_CrucibleCastCost", Crucible.format(mould.cost))
            if mould.extra ~= nil then
                local key = extraOk and "IGUI_KF_UI_CrucibleWith" or "IGUI_KF_UI_Missing"
                sub = sub .. " - " .. getText(key, itemName(mould.extra))
            end
            local label = itemName(output.item)
            if (mould.count or 1) > 1 then label = label .. " ×" .. tostring(mould.count) end
            rows[#rows + 1] = {
                icon = itemIcon(output.item),
                label = label .. " - " .. self:lvl(output.level),
                sub = sub, ok = ok, color = ok and S.Good or S.Bad,
                b2 = { label = getText("IGUI_KF_UI_CrucibleCast"), enabled = self.hot and ok,
                       fn = function() panel:cast(mould, output, metal) end },
            }
        end
    end
    self.mouldScroll:setDataSource(rows, true)
    self.mouldRows = #rows
end

function KFUI_CruciblePanel:update()
    ISPanel.update(self)
    if self.meltScroll == nil then return end
    self.ticks = self.ticks + 1
    if KFUI.inventoryDirty and self.ticks % DIRTY_TICKS == 0 then
        KFUI.inventoryDirty = false
        self.ticks = 0
        self:refresh()
    elseif self.ticks >= REFRESH_TICKS then
        self.ticks = 0
        self:refresh()
    end
end

function KFUI_CruciblePanel:onSearchChanged(box)
    self.search = box:getInternalText() or ""
    self:refresh()
end

function KFUI_CruciblePanel:walkToStation()
    local square = self.entity:getSquare()
    return square == nil or luautils.walkAdj(self.player, square, false)
end

function KFUI_CruciblePanel:melt(items, count)
    if not self.hot or count < 1 or not self:walkToStation() then return end
    for i = 1, math.min(count, #items) do
        ISInventoryPaneContextMenu.transferIfNeeded(self.player, items[i])
        ISTimedActionQueue.add(ISKFMeltAction:new(self.player, self.entity, items[i]))
    end
end

function KFUI_CruciblePanel:fuse(alloy, batches)
    if not self.hot or not self:walkToStation() then return end
    ISTimedActionQueue.add(ISKFFuseAction:new(self.player, self.entity, alloy.id, batches))
end

function KFUI_CruciblePanel:cast(mould, output, metal)
    if not self.hot or not self:walkToStation() then return end
    if mould.extra ~= nil then
        local extra = self.player:getInventory():getFirstTypeRecurse(mould.extra)
        if extra == nil then return end
        ISInventoryPaneContextMenu.transferIfNeeded(self.player, extra)
    end
    ISTimedActionQueue.add(ISKFCastAction:new(self.player, self.entity, mould.id, metal))
end

function KFUI_CruciblePanel:onAllIngots()
    local Crucible = KnoxForge.Crucible
    if not Crucible.ready(self.entity) then
        KnoxForge.Heat.notify(self.player, getText("IGUI_KF_Forge_Cold"))
        return
    end
    local bath = Crucible.load(self.entity)
    local inv = self.player:getInventory()
    for _, ingot in ipairs(Crucible.toIngots(bath)) do
        for _ = 1, ingot.count do
            local item = inv:AddItem(Crucible.Metals[ingot.metal])
            if item ~= nil and sendAddItemToContainer ~= nil then
                pcall(function() sendAddItemToContainer(inv, item) end)
            end
        end
    end
    Crucible.save(self.entity, bath)
    self:refresh()
end

-- Meme lecture qu'ISItemDropBox:onMouseUp : ce que l'inventaire tient en
-- main, objets seuls ou piles dont le premier element est un temoin.
function KFUI_CruciblePanel:acceptDrop()
    if ISMouseDrag.dragging == nil or ISMouseDrag.draggingFocus == self then return false end
    if self.meltScroll == nil or self:getMouseX() > self.leftW then return false end
    local Crucible = KnoxForge.Crucible
    local items = {}
    local function keep(item)
        if not instanceof(item, "InventoryItem") then return end
        if Crucible.Meltables[item:getFullType()] ~= nil then items[#items + 1] = item end
    end
    for _, v in ipairs(ISMouseDrag.dragging) do
        if instanceof(v, "InventoryItem") then
            keep(v)
        elseif type(v) == "table" and type(v.items) == "table" and #v.items > 1 then
            for k, sub in ipairs(v.items) do
                if k ~= 1 then keep(sub) end
            end
        end
    end
    if #items == 0 then return false end
    if not self.hot then
        KnoxForge.Heat.notify(self.player, getText("IGUI_KF_Forge_Cold"))
        return true
    end
    local room = Crucible.room(Crucible.load(self.entity))
    local accepted = {}
    for _, item in ipairs(items) do
        local twelfths = Crucible.Meltables[item:getFullType()].twelfths
        if twelfths <= room then
            room = room - twelfths
            accepted[#accepted + 1] = item
        end
    end
    self:melt(accepted, #accepted)
    return true
end

function KFUI_CruciblePanel:onMouseUp(x, y)
    return self:acceptDrop()
end

function KFUI_CruciblePanel:drawSection(x, y, w, bodyH, title)
    S.drawPanel(self, "DefaultPanel/InnerTitle_BG.png", x, y, w, TITLE_H, TITLE_COLOR, 1)
    self:drawText(title, x + PAD, y + (TITLE_H - S.FONT_HGT_SMALL) / 2, S.Ember.r, S.Ember.g, S.Ember.b, 1, UIFont.Small)
    S.drawPanel(self, "DefaultPanel/ContentPanel_BG.png", x, y + TITLE_H, w, bodyH, BODY_COLOR, 1)
    return y + TITLE_H + GAP
end

function KFUI_CruciblePanel:drawBanner()
    local Heat = KnoxForge.Heat
    if not Heat.required() then return end
    local text, color = getText("IGUI_KF_Forge_State_Cold"), S.Bad
    if self.hot then
        text, color = getText("IGUI_KF_Forge_State_Hot", Heat.formatMinutes(Heat.minutesLeft(self.entity))), S.Good
    end
    self:drawRect(0, 0, self.width, LINE, 0.35, color.r, color.g, color.b)
    self:drawTextCentre(text, self.width / 2, math.floor(GAP / 2), 1, 1, 1, 1, UIFont.Small)
end

function KFUI_CruciblePanel:drawBath()
    local Crucible = KnoxForge.Crucible
    local y = self:drawSection(0, self.bathY, self.leftW, self.height - self.bathY - TITLE_H,
                               getText("IGUI_KF_UI_CrucibleBath"))
    local total = getText("IGUI_KF_UI_CrucibleBathTotal", Crucible.format(self.total),
                          math.floor(Crucible.Cap / Crucible.Ingot))
    self:drawText(total, PAD, y + math.floor(GAP / 2), S.Text.r, S.Text.g, S.Text.b, 1, UIFont.Small)
    y = y + LINE
    if #self.bars == 0 then
        self:drawText(getText("IGUI_KF_UI_CrucibleBathEmpty"), PAD, y + math.floor(GAP / 2),
                      S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
        return
    end
    local barX = PAD
    local barW = self.leftW - PAD * 2
    local textY = math.floor(GAP / 2)
    for i = 1, math.min(#self.bars, MAX_BARS) do
        local bar = self.bars[i]
        self:drawRect(barX, y, barW, LINE - 2, 1, 0.08, 0.08, 0.08)
        local fill = math.floor(barW * bar.twelfths / Crucible.Cap)
        if fill > 0 then self:drawRect(barX, y, fill, LINE - 2, 0.8, S.Ember.r, S.Ember.g, S.Ember.b) end
        self:drawText(bar.label, barX + GAP, y + textY - 1, S.Text.r, S.Text.g, S.Text.b, 1, UIFont.Small)
        self:drawTextRight(Crucible.format(bar.twelfths), barX + barW - GAP, y + textY - 1,
                           S.Text.r, S.Text.g, S.Text.b, 1, UIFont.Small)
        y = y + LINE
    end
    if #self.bars > MAX_BARS then
        self:drawText(getText("IGUI_KF_UI_More", #self.bars - MAX_BARS), PAD, y + textY,
                      S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
    end
end

function KFUI_CruciblePanel:prerender()
    if self.meltScroll == nil then return end
    self:drawBanner()
    local melt = self.meltScroll
    self:drawSection(0, self.meltY, self.leftW, melt:getHeight(), getText("IGUI_KF_UI_CrucibleMelt"))
    if #melt.dataSource == 0 then
        self:drawTextCentre(getText("IGUI_KF_UI_CrucibleNothingToMelt"), self.leftW / 2, melt:getY() + LINE,
                            S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
    end
    self:drawBath()
    self:drawSection(self.rightX, self.fuseY, self.rightW, self.fuseScroll:getHeight(),
                     getText("IGUI_KF_UI_CrucibleFuse"))
    local mould = self.mouldScroll
    self:drawSection(self.rightX, self.mouldY, self.rightW, self.height - self.mouldY - TITLE_H,
                     getText("IGUI_KF_UI_CrucibleMoulds"))
    if (self.mouldRows or 0) == 0 then
        self:drawTextCentre(getText("IGUI_KF_UI_CrucibleNoMould"), self.rightX + self.rightW / 2, mould:getY() + LINE,
                            S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
    end
end

return KFUI_CruciblePanel
