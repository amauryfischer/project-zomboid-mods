require "ISUI/ISButton"

if KnoxForge == nil then KnoxForge = {} end
KFUI = KFUI or {}
KFUI.Style = {}

local S = KFUI.Style

S.FONT_HGT_SMALL  = getTextManager():getFontHeight(UIFont.Small)
S.FONT_HGT_MEDIUM = getTextManager():getFontHeight(UIFont.Medium)
S.PAD = math.max(12, S.FONT_HGT_SMALL)
S.GAP = math.floor(S.PAD / 2)

S.Iron  = { r = 0.12, g = 0.12, b = 0.12 }
S.Ember = { r = 0.95, g = 0.5,  b = 0.1 }
S.Good  = { r = 0.3,  g = 1,    b = 0.3 }
S.Bad   = { r = 1,    g = 0.3,  b = 0.3 }
S.Text  = { r = 0.9,  g = 0.9,  b = 0.9 }
S.Dim   = { r = 0.55, g = 0.55, b = 0.55 }

local ROOT = "media/ui/NeatUI/"
local nine, flat = {}, {}

-- Le cache de textures n'est pas pret quand les scripts se lisent : chargement
-- a la premiere image, et un echec est memorise pour ne pas retenter par frame.
function S.ninePatch(name)
    if nine[name] == nil then
        local ok, tex = pcall(function() return NinePatchTexture.getSharedTexture(ROOT .. name) end)
        nine[name] = (ok and tex ~= nil) and tex or false
    end
    return nine[name] or nil
end

function S.texture(name)
    if flat[name] == nil then
        local ok, tex = pcall(function() return getTexture(ROOT .. name) end)
        flat[name] = (ok and tex ~= nil) and tex or false
    end
    return flat[name] or nil
end

function S.drawPanel(panel, name, x, y, w, h, color, alpha)
    local tex = S.ninePatch(name)
    if tex ~= nil then
        tex:render(panel:getAbsoluteX() + x, panel:getAbsoluteY() + y, w, h,
                   color.r, color.g, color.b, alpha or 1)
    else
        panel:drawRect(x, y, w, h, alpha or 1, color.r, color.g, color.b)
    end
end

function S.textWidth(font, text)
    return getTextManager():MeasureStringX(font, text or "")
end

function S.fit(text, width, font)
    text = tostring(text or "")
    if S.textWidth(font, text) <= width then return text end
    local cut = math.max(1, math.floor(#text * width / S.textWidth(font, text)) - 3)
    -- Ne pas couper un caractere UTF-8 en deux : reculer devant un octet de suite.
    while cut > 1 and (string.byte(text, cut + 1) or 0) >= 128 and (string.byte(text, cut + 1) or 0) < 192 do cut = cut - 1 end
    return string.sub(text, 1, cut) .. "..."
end

function S.heatColor(ratio)
    ratio = math.max(0, math.min(1, ratio or 0))
    local base = 0.35
    return base + (S.Ember.r - base) * ratio,
           base + (S.Ember.g - base) * ratio,
           base + (S.Ember.b - base) * ratio
end

local function drawButtonFrame(btn, r, g, b, alpha)
    local bg = S.texture("Button/Background.png")
    if bg ~= nil then
        btn:drawTextureScaled(bg, 0, 0, btn.width, btn.height, alpha, r, g, b)
    else
        btn:drawRect(0, 0, btn.width, btn.height, alpha, r, g, b)
    end
    local border = S.texture("Button/Boarder.png")
    if border ~= nil then
        btn:drawTextureScaled(border, 0, 0, btn.width, btn.height, 1, 0.4, 0.4, 0.4)
    end
end

function S.styleButton(btn, accent)
    btn:setDisplayBackground(false)
    btn.prerender = function(b)
        local shade = 0.2
        if not b.enable then
            shade = 0.12
        elseif b.pressed then
            shade = 0.1
        elseif b:isMouseOver() then
            shade = 0.3
        end
        local r, g, bl = shade, shade, shade
        if accent and b.enable then
            local k = shade / 0.2
            r, g, bl = math.min(1, S.Ember.r * k), math.min(1, S.Ember.g * k), math.min(1, S.Ember.b * k)
        end
        drawButtonFrame(b, r, g, bl, 0.85)
        b:updateTooltip()
    end
end

function S.styleTab(btn)
    btn:setDisplayBackground(false)
    btn.prerender = function(b)
        local r, g, bl = 0.2, 0.2, 0.2
        if b.kfActive then
            r, g, bl = S.Ember.r, S.Ember.g, S.Ember.b
        elseif b:isMouseOver() then
            r, g, bl = 0.3, 0.3, 0.3
        end
        drawButtonFrame(b, r, g, bl, 0.85)
        b.textColor.a = b.kfActive and 1 or 0.7
    end
end

return KFUI.Style
