require "ISUI/ISPanel"
require "ISUI/ISButton"
require "ISUI/ISTextEntryBox"
require "ISUI/ISTickBox"
require "KnoxForge_StationUI/KFUI_Style"
pcall(require, "NeatUI_Framework/ScrollView/NIVirtualScrollView")

if KnoxForge == nil then KnoxForge = {} end
KFUI = KFUI or {}

local S = KFUI.Style
local PAD = S.PAD
local GAP = S.GAP
local ROW_H = S.FONT_HGT_SMALL * 2 + PAD * 2
local ROW_PAD = GAP
local LINE = S.FONT_HGT_SMALL + GAP
local BTN_H = S.FONT_HGT_SMALL + PAD
local ICON = S.FONT_HGT_SMALL * 3
local INPUT_ICON = S.FONT_HGT_SMALL + GAP
local REFRESH_TICKS = 30
local DIRTY_TICKS = 10
local BODY_COLOR = { r = 0.16, g = 0.16, b = 0.16 }
local TITLE_COLOR = { r = 0.2, g = 0.2, b = 0.2 }

KFUI_RecipeRow = ISPanel:derive("KFUI_RecipeRow")
KFUI_RecipePanel = ISPanel:derive("KFUI_RecipePanel")

Events.OnContainerUpdate.Add(function() KFUI.inventoryDirty = true end)

local fit = S.fit

local function recipeIcon(recipe)
    local ok, tex = pcall(function()
        local icon = recipe:getIconTexture()
        if icon ~= nil then return icon end
        local outputs = recipe:getOutputs()
        for i = 0, outputs:size() - 1 do
            local items = outputs:get(i):getPossibleResultItems()
            if items:size() > 0 then return items:get(0):getNormalTexture() end
        end
        return nil
    end)
    if ok then return tex end
    return nil
end

local function inputName(input)
    local ok, name, icon = pcall(function()
        if input:getResourceType() == ResourceType.Item then
            local items = input:getPossibleInputItems()
            if items:size() > 0 then
                local label = items:get(0):getDisplayName()
                if items:size() > 1 then label = label .. " ..." end
                return label, items:get(0):getNormalTexture()
            end
        end
        return tostring(input:getResourceType()), nil
    end)
    if ok then return name, icon end
    return "?", nil
end

local function categoryLabel(recipe)
    local ok, cat = pcall(function() return recipe:getCategory() end)
    if not ok or cat == nil or cat == "" then return "" end
    cat = tostring(cat)
    local key = "IGUI_CraftingCategories_" .. string.upper(string.sub(cat, 1, 1)) .. string.sub(cat, 2)
    local text = getText(key)
    if text == key then return cat end
    return text
end

----------------------------------------------------------------------
-- Ligne de liste : en-tete de palier ou recette selon sa donnee
----------------------------------------------------------------------
function KFUI_RecipeRow:new(x, y, w, h, panel)
    local o = ISPanel:new(x, y, w, h)
    setmetatable(o, self)
    self.__index = self
    o.panel = panel
    o.background = false
    return o
end

function KFUI_RecipeRow:onMouseDown()
    return true
end

function KFUI_RecipeRow:onMouseUp()
    if self.data ~= nil and self.data.recipe ~= nil then self.panel:selectRecipe(self.data.recipe) end
    return true
end

function KFUI_RecipeRow:prerender()
    local d = self.data
    if d == nil then return end
    if d.header then
        S.drawPanel(self, "DefaultPanel/InnerTitle_BG.png", 0, 0, self.width, self.height, TITLE_COLOR, 1)
        self:drawText(d.label, PAD, (self.height - S.FONT_HGT_MEDIUM) / 2,
                      S.Ember.r, S.Ember.g, S.Ember.b, 1, UIFont.Medium)
        self:drawTextRight(tostring(d.count), self.width - PAD, (self.height - S.FONT_HGT_SMALL) / 2,
                           S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
        return
    end
    local shade = self:isMouseOver() and 0.24 or 0.16
    self:drawRect(0, 0, self.width, self.height, 1, shade, shade, shade)
    if self.panel.selectedName == d.name then
        self:drawRectBorder(0, 0, self.width, self.height, 1, S.Ember.r, S.Ember.g, S.Ember.b)
    end
    local iconSize = self.height - GAP * 2
    local alpha = d.ok and 1 or 0.6
    if d.icon ~= nil then self:drawTextureScaledAspect(d.icon, GAP, GAP, iconSize, iconSize, alpha, 1, 1, 1) end
    local x = iconSize + GAP * 3
    local textW = self.width - x - GAP
    local ty = math.floor((self.height - S.FONT_HGT_SMALL * 2 - GAP) / 2)
    self:drawText(fit(d.label, textW, UIFont.Small), x, ty, S.Text.r, S.Text.g, S.Text.b, alpha, UIFont.Small)
    local status, color = self.panel:rowStatus(d)
    self:drawText(fit(d.tierLabel .. " - " .. status, textW, UIFont.Small), x, ty + S.FONT_HGT_SMALL + GAP,
                  color.r, color.g, color.b, 1, UIFont.Small)
end

----------------------------------------------------------------------
-- Onglet Recettes
----------------------------------------------------------------------
function KFUI_RecipePanel:new(x, y, w, h, player, entity)
    local o = ISPanel:new(x, y, w, h)
    setmetatable(o, self)
    self.__index = self
    o.player = player
    o.entity = entity
    o.craftBench = KFUI.craftBench(entity)
    o.background = false
    o.rows = {}
    o.meta = {}
    o.missingCache = {}
    o.search = ""
    o.craftableOnly = false
    o.ticks = 0
    return o
end

local function makeButton(panel, x, y, w, h, title, onClick, accent, font)
    local btn = ISButton:new(x, y, w, h, title, panel, onClick)
    btn:initialise()
    btn.font = font or UIFont.Small
    S.styleButton(btn, accent)
    panel:addChild(btn)
    return btn
end

function KFUI_RecipePanel:createChildren()
    if self.craftBench == nil or NIVirtualScrollView == nil then return end
    local Heat = KnoxForge.Heat
    self.heatStation = Heat.isHeatStation(self.entity) and Heat.required()
    self.leftW = math.floor(self.width * 0.44)
    self.rightX = self.leftW + PAD
    self.rightW = self.width - self.rightX

    local sh = BTN_H
    self.searchBox = ISTextEntryBox:new("", 0, 0, self.leftW, sh)
    self.searchBox:initialise()
    self.searchBox.placeholderText = getText("IGUI_KF_UI_Search")
    self.searchBox:instantiate()
    self.searchBox:setClearButton(true)
    self.searchBox.onTextChangeFunction = KFUI_RecipePanel.onSearchChanged
    self.searchBox.target = self
    self:addChild(self.searchBox)

    self.tick = ISTickBox:new(0, sh + GAP, self.leftW, S.FONT_HGT_SMALL, "", self, KFUI_RecipePanel.onTickChanged)
    self.tick:initialise()
    self.tick:addOption(getText("IGUI_KF_UI_CraftableOnly"))
    self:addChild(self.tick)

    self.listY = sh + GAP + self.tick:getHeight() + PAD
    self.scroll = NIVirtualScrollView:new(0, self.listY, self.leftW, self.height - self.listY)
    self.scroll:initialise()
    self.scroll:setConfig(ROW_H, ROW_PAD)
    local rowW = self.leftW - math.floor(S.FONT_HGT_SMALL * 0.6) - GAP
    self.scroll:setOnCreateItem(function() return KFUI_RecipeRow:new(2, 0, rowW, ROW_H, self) end)
    self.scroll:setOnUpdateItem(function(row, data) row.data = data end)
    self:addChild(self.scroll)

    local bh = BTN_H
    local by = self.height - bh
    local craftLabel = getText("IGUI_KF_UI_Craft")
    local craftW = S.textWidth(UIFont.Medium, craftLabel) + PAD * 2
    self.craftButton = makeButton(self, self.width - craftW, by, craftW, bh, craftLabel,
                                  KFUI_RecipePanel.onCraft, true, UIFont.Medium)
    local maxLabel = getText("IGUI_KF_UI_Max")
    local maxW = S.textWidth(UIFont.Small, maxLabel) + PAD * 2
    self.maxButton = makeButton(self, self.craftButton:getX() - GAP - maxW, by, maxW, bh, maxLabel,
                                KFUI_RecipePanel.onMax, false)
    local qtyW = S.FONT_HGT_SMALL * 3
    self.qtyBox = ISTextEntryBox:new("1", self.maxButton:getX() - GAP - qtyW, by, qtyW, bh)
    self.qtyBox:initialise()
    self.qtyBox:instantiate()
    self.qtyBox:setOnlyNumbers(true)
    self:addChild(self.qtyBox)

    self.logic = HandcraftLogic.new(self.player, self.craftBench, self.entity)
    self.logic:setManualSelectInputs(true)
    -- Seconde logique pour chiffrer les manques d'une ligne sans toucher a la selection.
    self.probe = HandcraftLogic.new(self.player, self.craftBench, self.entity)
    self.probe:setManualSelectInputs(true)
    self:refreshList(true)
    if self.logic:getRecipe() == nil then
        local first = self.logic:getRecipeList():getFirstRecipe()
        if first ~= nil then self:selectRecipe(first) end
    end
end

function KFUI_RecipePanel:metaFor(recipe)
    local name = recipe:getName()
    local meta = self.meta[name]
    if meta == nil then
        meta = { tier = KnoxForge.Tiers.ofRecipe(recipe), icon = recipeIcon(recipe) }
        self.meta[name] = meta
    end
    return meta
end

function KFUI_RecipePanel:refreshList(force)
    local containers = ISInventoryPaneContextMenu.getContainers(self.player)
    if self.logic:setContainers(containers) or force then
        self.probe:setContainers(containers)
        self.logic:setRecipes(self.craftBench:getRecipes())
    else
        self.logic:refresh()
    end
    self.logic:autoPopulateInputs()
    self.missingCache = {}
    self:rebuildRows()
    self:refreshDetail()
end

function KFUI_RecipePanel:rebuildRows()
    local Tiers = KnoxForge.Tiers
    local all = self.logic:getRecipeList():getAllRecipes()
    local needle = string.lower(self.search)
    local buckets = {}
    for i = 0, all:size() - 1 do
        local recipe = all:get(i)
        local label = recipe:getTranslationName()
        local info = self.logic:getCachedRecipeInfo(recipe)
        local ok = info ~= nil and info:isValid() and info:isCanPerform()
        local keep = (needle == "" or string.find(string.lower(label), needle, 1, true) ~= nil)
                     and (not self.craftableOnly or ok)
        if keep then
            local meta = self:metaFor(recipe)
            buckets[meta.tier] = buckets[meta.tier] or {}
            table.insert(buckets[meta.tier], { recipe = recipe, name = recipe:getName(), label = label,
                                               tierLabel = Tiers.label(meta.tier), ok = ok, icon = meta.icon })
        end
    end
    local rows = {}
    for _, tier in ipairs(Tiers.Order) do
        local bucket = buckets[tier]
        if bucket ~= nil then
            table.sort(bucket, function(a, b) return a.label < b.label end)
            rows[#rows + 1] = { header = true, label = Tiers.label(tier), count = #bucket }
            for _, row in ipairs(bucket) do rows[#rows + 1] = row end
        end
    end
    self.rows = rows
    self.scroll:setDataSource(rows, true)
end

function KFUI_RecipePanel:missingText(recipe)
    local name = recipe:getName()
    if self.missingCache[name] ~= nil then return self.missingCache[name] end
    local parts = {}
    pcall(function()
        self.probe:setRecipe(recipe)
        self.probe:autoPopulateInputs()
        local inputs = recipe:getInputs()
        for i = 0, inputs:size() - 1 do
            local input = inputs:get(i)
            if not self.probe:isInputSatisfied(input) then
                local label = inputName(input)
                parts[#parts + 1] = label .. " " .. tostring(self.probe:getInputCount(input)) .. "/" .. tostring(input:getIntAmount())
            end
        end
    end)
    self.missingCache[name] = table.concat(parts, ", ")
    return self.missingCache[name]
end

function KFUI_RecipePanel:rowStatus(d)
    local info = self.logic:getCachedRecipeInfo(d.recipe)
    if info ~= nil and not info:isValid() then return getText("IGUI_KF_UI_Locked"), S.Dim end
    if info ~= nil and info:isCanPerform() then return getText("IGUI_KF_UI_Ready"), S.Good end
    local missing = self:missingText(d.recipe)
    if missing == "" then return getText("IGUI_KF_UI_NotReady"), S.Bad end
    return getText("IGUI_KF_UI_Missing", missing), S.Bad
end

function KFUI_RecipePanel:selectRecipe(recipe)
    self.logic:setRecipe(recipe)
    self.logic:autoPopulateInputs()
    self:refreshDetail()
end

function KFUI_RecipePanel:refreshDetail()
    local recipe = self.logic:getRecipe()
    self.selectedName = recipe ~= nil and recipe:getName() or nil
    if recipe == nil then
        self.detail = nil
        self.craftButton:setEnable(false)
        return
    end
    local d = { label = recipe:getTranslationName(), icon = self:metaFor(recipe).icon,
                category = categoryLabel(recipe),
                time = string.format("%.1f", recipe:getTime(self.player) / 10),
                skills = {}, inputs = {} }
    for i = 0, recipe:getRequiredSkillCount() - 1 do
        local skill = recipe:getRequiredSkill(i)
        local perk = skill:getPerk()
        d.skills[#d.skills + 1] = {
            text = getText("IGUI_KF_UI_Skill", perk:getName(), skill:getLevel(), self.player:getPerkLevel(perk)),
            ok = CraftRecipeManager.hasPlayerRequiredSkill(skill, self.player),
        }
    end
    local xp = {}
    for i = 0, recipe:getXPAwardCount() - 1 do
        local award = recipe:getXPAward(i)
        xp[#xp + 1] = tostring(award:getPerk():getName()) .. " +" .. tostring(award:getAmount())
    end
    d.xp = table.concat(xp, ", ")
    local inputs = recipe:getInputs()
    for i = 0, inputs:size() - 1 do
        local input = inputs:get(i)
        local entry = { satisfied = self.logic:isInputSatisfied(input),
                        have = self.logic:getInputCount(input), need = input:getIntAmount() }
        entry.name, entry.icon = inputName(input)
        d.inputs[#d.inputs + 1] = entry
    end
    d.cold = self.heatStation and not KnoxForge.Heat.isHot(self.entity)
    d.max = self.logic:getPossibleCraftCount(false)
    d.can = self.logic:cachedCanPerformCurrentRecipe()
    self.detail = d
    self.craftButton:setEnable(d.can and not d.cold)
end

function KFUI_RecipePanel:update()
    ISPanel.update(self)
    if self.logic == nil then return end
    self.ticks = self.ticks + 1
    if KFUI.inventoryDirty and self.ticks % DIRTY_TICKS == 0 then
        KFUI.inventoryDirty = false
        self:refreshList(false)
    end
    if self.ticks >= REFRESH_TICKS then
        self.ticks = 0
        self:refreshDetail()
    end
end

function KFUI_RecipePanel:onSearchChanged(box)
    self.search = box:getInternalText() or ""
    self:rebuildRows()
end

function KFUI_RecipePanel:onTickChanged(index, selected)
    self.craftableOnly = selected == true
    self:rebuildRows()
end

function KFUI_RecipePanel:onMax()
    self.qtyBox:setText(tostring(math.max(1, self.logic:getPossibleCraftCount(false))))
end

function KFUI_RecipePanel:onCraft()
    local logic = self.logic
    local recipe = logic:getRecipe()
    if recipe == nil or logic:isCraftActionInProgress() then return end
    if self.detail ~= nil and self.detail.cold then
        KnoxForge.Heat.notify(self.player, getText("IGUI_KF_Forge_Cold"))
        return
    end
    local qty = math.max(1, math.floor(tonumber(self.qtyBox:getInternalText()) or 1))
    qty = math.min(qty, math.max(1, logic:getPossibleCraftCount(true)))

    local returnToContainer = {}
    if not recipe:isCanBeDoneFromFloor() then
        local items = logic:getRecipeData():getAllInputItems()
        local putBack = logic:getRecipeData():getAllPutBackInputItems()
        for i = 0, items:size() - 1 do
            local item = items:get(i)
            if item:getContainer() ~= self.player:getInventory() then
                ISInventoryPaneContextMenu.transferIfNeeded(self.player, item)
                if putBack:contains(item) then table.insert(returnToContainer, item) end
            end
        end
    end

    logic:updateManualInputAllowedItemTypes()
    local actions = ISEntityUI.HandcraftStartMultiple(self.player, logic, false, qty, false)
    if actions == nil then return end
    for _, action in ipairs(actions) do
        action:setOnStart(self.onCraftStart, self)
        action:setOnComplete(self.onCraftComplete, self)
        action:setOnCancel(self.onCraftCancel, self)
        ISTimedActionQueue.add(action)
    end
    ISCraftingUI.ReturnItemsToOriginalContainer(self.player, returnToContainer)
end

function KFUI_RecipePanel:onCraftStart(action)
    self.logic:startCraftAction(action)
end

function KFUI_RecipePanel:onCraftComplete()
    self.logic:stopCraftAction()
    KFUI.inventoryDirty = true
end

function KFUI_RecipePanel:onCraftCancel()
    self.logic:stopCraftAction(true)
    KFUI.inventoryDirty = true
end

function KFUI_RecipePanel:line(text, x, y, color, alpha)
    self:drawText(text, x, y + math.floor(GAP / 2), color.r, color.g, color.b, alpha or 1, UIFont.Small)
    return y + LINE
end

function KFUI_RecipePanel:drawDetail()
    local Heat = KnoxForge.Heat
    local x, w = self.rightX, self.rightW
    local bottomH = BTN_H + PAD
    S.drawPanel(self, "DefaultPanel/ContentPanel_BG.png", x, 0, w, self.height - bottomH, BODY_COLOR, 1)
    local d = self.detail
    if d == nil then
        self:drawTextCentre(getText("IGUI_KF_UI_NoRecipe"), x + w / 2, self.height / 3,
                            S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
        return
    end

    local y = PAD
    if d.icon ~= nil then self:drawTextureScaledAspect(d.icon, x + PAD, y, ICON, ICON, 1, 1, 1, 1) end
    local tx = x + PAD + ICON + PAD
    self:drawText(fit(d.label, w - ICON - PAD * 3, UIFont.Medium), tx, y, S.Text.r, S.Text.g, S.Text.b, 1, UIFont.Medium)
    self:drawText(d.category, tx, y + S.FONT_HGT_MEDIUM + GAP, S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
    y = y + ICON + PAD

    y = self:line(getText("IGUI_KF_UI_Time", d.time), x + PAD, y, S.Text)
    if #d.skills == 0 then
        y = self:line(getText("IGUI_KF_UI_NoSkill"), x + PAD, y, S.Dim)
    end
    for _, skill in ipairs(d.skills) do
        y = self:line(skill.text, x + PAD, y, skill.ok and S.Good or S.Bad)
    end
    if d.xp ~= "" then y = self:line(getText("IGUI_KF_UI_Xp", d.xp), x + PAD, y, S.Dim) end

    y = y + GAP
    S.drawPanel(self, "DefaultPanel/InnerTitle_BG.png", x, y, w, LINE + GAP, TITLE_COLOR, 1)
    self:drawText(getText("IGUI_KF_UI_Inputs"), x + PAD, y + GAP, S.Ember.r, S.Ember.g, S.Ember.b, 1, UIFont.Small)
    y = y + LINE + GAP * 2
    local markX = x + w - PAD - INPUT_ICON
    for _, input in ipairs(d.inputs) do
        local alpha = input.satisfied and 1 or 0.5
        if input.icon ~= nil then
            self:drawTextureScaledAspect(input.icon, x + PAD, y, INPUT_ICON, INPUT_ICON, alpha, 1, 1, 1)
        end
        local count = tostring(input.have) .. " / " .. tostring(input.need)
        local countW = S.textWidth(UIFont.Small, count)
        local nameX = x + PAD + INPUT_ICON + GAP
        self:drawText(fit(input.name, markX - GAP * 2 - countW - nameX, UIFont.Small), nameX, y + math.floor(GAP / 2),
                      S.Text.r, S.Text.g, S.Text.b, alpha, UIFont.Small)
        local color = input.satisfied and S.Good or S.Bad
        self:drawTextRight(count, markX - GAP, y + math.floor(GAP / 2), color.r, color.g, color.b, 1, UIFont.Small)
        local mark = S.texture(input.satisfied and "ICON/Icon_True.png" or "ICON/Icon_False.png")
        if mark ~= nil then self:drawTextureScaledAspect(mark, markX, y, INPUT_ICON, INPUT_ICON, 1, 1, 1, 1) end
        y = y + INPUT_ICON + GAP
    end

    if self.heatStation then
        y = y + GAP
        if d.cold then
            self:line(getText("IGUI_KF_Forge_State_Cold"), x + PAD, y, S.Bad)
        else
            self:line(getText("IGUI_KF_Forge_State_Hot", Heat.formatMinutes(Heat.minutesLeft(self.entity))),
                      x + PAD, y, S.Good)
        end
    end

    self:drawTextRight(getText("IGUI_KF_UI_MaxHint", d.max), self.qtyBox:getX() - GAP, self.qtyBox:getY() + GAP,
                       S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
end

function KFUI_RecipePanel:prerender()
    if self.logic == nil then return end
    if #self.rows == 0 then
        self:drawTextCentre(getText("IGUI_KF_UI_Empty"), self.leftW / 2, self.listY + LINE * 2,
                            S.Dim.r, S.Dim.g, S.Dim.b, 1, UIFont.Small)
    end
    self:drawDetail()
end

return KFUI_RecipePanel
