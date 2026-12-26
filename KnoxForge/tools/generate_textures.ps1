# Knox Forge — texture generator
# ---------------------------------
# Generates 32x32 PNG icons for every KF_ item using System.Drawing.
# Also writes poster.png (256x256) and preview.png (512x512).
# Run from PowerShell: pwsh-style or Windows PowerShell 5.1 both work.
#
# This script is original art (no third-party IP).
# Output goes into ..\Contents\mods\KnoxForge\42\media\textures\

Add-Type -AssemblyName System.Drawing

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TexDir = Join-Path $ScriptDir "..\Contents\mods\KnoxForge\42\media\textures"
$ModRoot = Join-Path $ScriptDir "..\Contents\mods\KnoxForge"
$WorkshopRoot = Join-Path $ScriptDir ".."
$ItemsFile = Join-Path $ScriptDir "..\Contents\mods\KnoxForge\42\media\scripts\items_knox_forge.txt"

if (-not (Test-Path $TexDir)) { New-Item -ItemType Directory -Path $TexDir -Force | Out-Null }

# ------------------------------------------------------------
# helpers
# ------------------------------------------------------------
function New-Bitmap32 {
    $bmp = New-Object System.Drawing.Bitmap 32, 32
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::FromArgb(0, 0, 0, 0))
    $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
    return $bmp, $g
}

function Save-PngBmp([System.Drawing.Bitmap]$bmp, $name) {
    $path = Join-Path $TexDir ("Item_" + $name + ".png")
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
}

function Color([int]$r, [int]$g, [int]$b, [int]$a = 255) {
    return [System.Drawing.Color]::FromArgb($a, $r, $g, $b)
}

function Pix($g, $color, $x, $y) {
    $b = New-Object System.Drawing.SolidBrush $color
    $g.FillRectangle($b, $x, $y, 1, 1)
    $b.Dispose()
}

function Rect($g, $color, $x, $y, $w, $h) {
    $b = New-Object System.Drawing.SolidBrush $color
    $g.FillRectangle($b, $x, $y, $w, $h)
    $b.Dispose()
}

# Brighten / darken color by delta -100..+100
function Tint([System.Drawing.Color]$c, [int]$delta) {
    $r = [Math]::Max(0, [Math]::Min(255, $c.R + $delta))
    $gg = [Math]::Max(0, [Math]::Min(255, $c.G + $delta))
    $bb = [Math]::Max(0, [Math]::Min(255, $c.B + $delta))
    return Color $r $gg $bb $c.A
}

# ------------------------------------------------------------
# shape primitives — all 32x32, items roughly centered
# ------------------------------------------------------------

# Irregular rocky lump (16x14) centered, used for raw stone & ore base.
function Draw-RockyLump($g, [System.Drawing.Color]$base, $flecksColor = $null) {
    $dark = Tint $base -40
    $light = Tint $base 40
    # Body — vague oval-ish blob using row spans
    $rows = @(
        @(8, 12, 20),   # y, x_start, x_end
        @(9, 10, 22),
        @(10, 8, 24),
        @(11, 7, 25),
        @(12, 7, 25),
        @(13, 7, 25),
        @(14, 7, 25),
        @(15, 8, 24),
        @(16, 8, 23),
        @(17, 9, 22),
        @(18, 10, 22),
        @(19, 11, 21),
        @(20, 13, 19)
    )
    foreach ($r in $rows) {
        Rect $g $base $r[1] $r[0] ($r[2] - $r[1] + 1) 1
    }
    # Outline (dark)
    foreach ($r in $rows) {
        Pix $g $dark ($r[1] - 1) $r[0]
        Pix $g $dark ($r[2] + 1) $r[0]
    }
    # Top dark cap & bottom shadow
    Pix $g $dark 11 7
    Pix $g $dark 13 7
    Pix $g $dark 16 7
    Pix $g $dark 19 7
    Pix $g $dark 9 21
    Pix $g $dark 12 21
    Pix $g $dark 16 21
    Pix $g $dark 20 21
    # Highlight pixels (lighter)
    Pix $g $light 11 9
    Pix $g $light 13 10
    Pix $g $light 15 9
    # Flecks (metal indicator)
    if ($flecksColor) {
        $f = $flecksColor
        Pix $g $f 11 12
        Pix $g $f 14 13
        Pix $g $f 18 11
        Pix $g $f 13 16
        Pix $g $f 19 15
        Pix $g (Tint $f -20) 11 12
        Pix $g (Tint $f 20) 16 14
    }
}

# Rectangular ingot — trapezoidal with shading
function Draw-Ingot($g, [System.Drawing.Color]$base) {
    $light = Tint $base 50
    $dark = Tint $base -50
    $darker = Tint $base -80
    # Top face (small lighter band)
    Rect $g $light 11 11 10 2
    Pix $g $base 10 12
    Pix $g $base 21 12
    # Body
    Rect $g $base 9 13 14 8
    # Shadow bottom
    Rect $g $dark 9 20 14 1
    Rect $g $dark 9 21 14 1
    # Outline
    for ($x = 9; $x -le 22; $x++) {
        Pix $g $darker $x 22
    }
    Pix $g $darker 8 13
    Pix $g $darker 23 13
    for ($y = 14; $y -le 21; $y++) {
        Pix $g $darker 8 $y
        Pix $g $darker 23 $y
    }
    # Top highlight pixel
    Pix $g (Color 255 255 255 220) 12 12
    Pix $g (Color 255 255 255 220) 13 12
    # Top edge
    Pix $g $darker 10 10
    Pix $g $darker 21 10
    for ($x = 11; $x -le 20; $x++) { Pix $g $darker $x 10 }
}

# Pickaxe (rotated 45°): handle bottom-left → top-right, head curved top
function Draw-Pickaxe($g, [System.Drawing.Color]$headColor) {
    $handle = Color 110 70 30
    $handleD = Color 70 40 15
    $headD = Tint $headColor -60
    $headL = Tint $headColor 50
    # Handle diagonal
    for ($i = 0; $i -le 14; $i++) {
        Pix $g $handle (8 + $i) (24 - $i)
        Pix $g $handle (9 + $i) (24 - $i)
        Pix $g $handleD (8 + $i) (25 - $i)
    }
    # Head — curved arc at top
    Rect $g $headColor 17 5 9 3
    Pix $g $headColor 16 6
    Pix $g $headColor 16 7
    Pix $g $headColor 26 6
    Pix $g $headColor 26 7
    Pix $g $headColor 27 7
    Pix $g $headColor 15 7
    Pix $g $headColor 14 8
    Pix $g $headColor 28 8
    # Outline
    Rect $g $headD 17 4 9 1
    Pix $g $headD 16 5
    Pix $g $headD 26 5
    Pix $g $headD 27 6
    Pix $g $headD 15 6
    Pix $g $headD 14 7
    Pix $g $headD 13 8
    Pix $g $headD 29 8
    Pix $g $headD 17 8
    Pix $g $headD 25 8
    # Highlight
    Pix $g $headL 18 5
    Pix $g $headL 19 5
    Pix $g $headL 27 5
}

# Hammer — vertical handle + block head
function Draw-Hammer($g, [System.Drawing.Color]$headColor) {
    $handle = Color 110 70 30
    $handleD = Color 70 40 15
    $headD = Tint $headColor -60
    $headL = Tint $headColor 50
    # Handle
    for ($y = 13; $y -le 27; $y++) {
        Pix $g $handle 15 $y
        Pix $g $handle 16 $y
        Pix $g $handleD 17 $y
    }
    Pix $g $handleD 14 27
    Pix $g $handleD 14 26
    # Block head
    Rect $g $headColor 10 8 12 5
    Rect $g $headD 10 7 12 1
    Rect $g $headD 10 13 12 1
    Pix $g $headD 9 8
    Pix $g $headD 9 9
    Pix $g $headD 9 10
    Pix $g $headD 9 11
    Pix $g $headD 9 12
    Pix $g $headD 22 8
    Pix $g $headD 22 9
    Pix $g $headD 22 10
    Pix $g $headD 22 11
    Pix $g $headD 22 12
    # Highlight
    Pix $g $headL 11 9
    Pix $g $headL 12 9
    Pix $g $headL 13 9
}

# Chisel — small flat blade at top, thin handle
function Draw-Chisel($g, [System.Drawing.Color]$bladeColor) {
    $handle = Color 110 70 30
    $handleD = Color 70 40 15
    $bladeD = Tint $bladeColor -60
    $bladeL = Tint $bladeColor 50
    # Handle (small wood section near bottom)
    Rect $g $handle 14 18 4 8
    Rect $g $handleD 14 26 4 1
    Pix $g $handleD 13 19
    Pix $g $handleD 18 19
    # Blade — narrow rectangle going up
    Rect $g $bladeColor 14 6 4 12
    Rect $g $bladeD 14 6 4 1
    Pix $g $bladeD 13 6
    Pix $g $bladeD 18 6
    Pix $g $bladeD 13 7
    Pix $g $bladeD 18 7
    for ($y = 8; $y -le 17; $y++) {
        Pix $g $bladeD 13 $y
        Pix $g $bladeD 18 $y
    }
    # Highlight
    Pix $g $bladeL 14 8
    Pix $g $bladeL 14 9
    Pix $g $bladeL 14 10
    # Tip (angled)
    Pix $g $bladeD 14 5
    Pix $g $bladeColor 15 5
    Pix $g $bladeColor 16 5
    Pix $g $bladeD 17 5
}

# Bellows — leather + wood plates
function Draw-Bellows($g) {
    $wood = Color 130 80 35
    $woodD = Color 80 50 20
    $leather = Color 140 70 30
    $leatherD = Color 90 45 15
    $leatherL = Color 180 100 50
    # Top wood plate
    Rect $g $wood 8 8 17 3
    Rect $g $woodD 8 11 17 1
    # Bottom wood plate
    Rect $g $wood 8 20 17 3
    Rect $g $woodD 8 20 17 1
    # Leather bag center
    for ($y = 12; $y -le 19; $y++) {
        $w = if ($y -le 15) { 17 - ($y - 12) } else { 17 - (19 - $y) }
        $x = (32 - $w) / 2
        Rect $g $leather $x $y $w 1
    }
    # Leather highlight
    for ($y = 13; $y -le 18; $y++) {
        Pix $g $leatherL 10 $y
    }
    # Leather shadow
    for ($y = 13; $y -le 18; $y++) {
        Pix $g $leatherD 22 $y
    }
    # Spout right
    Rect $g $wood 24 15 4 2
    Pix $g $woodD 28 16
}

# Furnace — stone box with flame
function Draw-Furnace($g) {
    $stone = Color 130 130 130
    $stoneD = Color 80 80 80
    $stoneL = Color 170 170 170
    $shadow = Color 40 40 40
    $flame1 = Color 240 100 30
    $flame2 = Color 250 200 60
    # Body
    Rect $g $stone 7 7 18 18
    Rect $g $stoneD 7 7 18 1
    Rect $g $stoneD 7 24 18 1
    Rect $g $stoneD 7 7 1 18
    Rect $g $stoneD 24 7 1 18
    # Stone block texture
    Pix $g $stoneL 10 10
    Pix $g $stoneL 14 13
    Pix $g $stoneL 19 11
    Pix $g $stoneL 17 17
    Pix $g $stoneD 12 16
    Pix $g $stoneD 20 19
    Pix $g $stoneD 9 20
    # Opening
    Rect $g $shadow 12 14 8 7
    # Flame
    Rect $g $flame1 13 16 6 4
    Rect $g $flame2 14 17 4 2
    Pix $g $flame2 15 16
    Pix $g $flame2 16 16
    Pix $g $flame1 13 15
    Pix $g $flame1 18 15
    # Chimney
    Rect $g $stoneD 14 5 4 2
    Rect $g $stone 14 6 4 1
}

# Forge — darker box, bigger flame
function Draw-Forge($g) {
    $stone = Color 90 70 60
    $stoneD = Color 55 40 35
    $stoneL = Color 130 100 85
    $shadow = Color 20 10 5
    $flame1 = Color 255 130 30
    $flame2 = Color 255 220 80
    $flame3 = Color 255 250 200
    # Body wider
    Rect $g $stone 5 8 22 17
    Rect $g $stoneD 5 8 22 1
    Rect $g $stoneD 5 24 22 1
    Rect $g $stoneD 5 8 1 17
    Rect $g $stoneD 26 8 1 17
    # Texture
    Pix $g $stoneL 8 11
    Pix $g $stoneL 12 14
    Pix $g $stoneL 22 12
    Pix $g $stoneL 19 19
    Pix $g $stoneD 10 18
    Pix $g $stoneD 23 20
    # Opening
    Rect $g $shadow 9 13 14 9
    # Big flame
    Rect $g $flame1 10 16 12 5
    Rect $g $flame2 12 17 8 3
    Rect $g $flame3 14 18 4 1
    Pix $g $flame2 16 15
    Pix $g $flame2 13 15
    Pix $g $flame2 19 15
    Pix $g $flame1 11 14
    Pix $g $flame1 21 14
    Pix $g $flame1 16 14
    # Anvil-ish chimney
    Rect $g $stoneD 14 5 4 3
    Rect $g $stone 14 6 4 2
}

# Anvil silhouette
function Draw-Anvil($g) {
    $body = Color 50 50 60
    $bodyD = Color 25 25 30
    $bodyL = Color 90 90 105
    # Top horn (left taper)
    Rect $g $body 4 10 8 3
    Rect $g $bodyD 4 13 8 1
    Pix $g $body 3 11
    Pix $g $body 12 11
    # Main top plate
    Rect $g $body 11 9 16 4
    Rect $g $bodyD 11 9 16 1
    Rect $g $bodyD 11 13 16 1
    # Neck
    Rect $g $body 14 13 8 4
    Rect $g $bodyD 14 17 8 1
    # Base
    Rect $g $body 10 17 16 7
    Rect $g $bodyD 10 24 16 1
    Rect $g $bodyD 10 17 1 7
    Rect $g $bodyD 25 17 1 7
    # Highlights
    Rect $g $bodyL 12 10 13 1
    Pix $g $bodyL 15 14
    Pix $g $bodyL 19 14
    Pix $g $bodyL 14 19
    Pix $g $bodyL 21 19
}

# Crate / kit — wooden box with metal banding
function Draw-Crate($g, [System.Drawing.Color]$bandColor) {
    $wood = Color 145 95 50
    $woodD = Color 90 55 25
    $woodL = Color 175 120 65
    $bandD = Tint $bandColor -50
    # Body
    Rect $g $wood 6 8 20 18
    Rect $g $woodD 6 8 20 1
    Rect $g $woodD 6 25 20 1
    Rect $g $woodD 6 8 1 18
    Rect $g $woodD 25 8 1 18
    # Vertical planks
    Pix $g $woodD 12 9
    for ($y = 10; $y -le 24; $y++) { Pix $g $woodD 12 $y }
    Pix $g $woodD 19 9
    for ($y = 10; $y -le 24; $y++) { Pix $g $woodD 19 $y }
    # Highlights
    for ($y = 9; $y -le 24; $y++) {
        Pix $g $woodL 7 $y
        Pix $g $woodL 13 $y
        Pix $g $woodL 20 $y
    }
    # Metal bands (band color = tier)
    Rect $g $bandColor 6 11 20 2
    Rect $g $bandD 6 12 20 1
    Rect $g $bandColor 6 21 20 2
    Rect $g $bandD 6 22 20 1
    # Corner rivets
    Pix $g $bandD 7 11
    Pix $g $bandD 24 11
    Pix $g $bandD 7 21
    Pix $g $bandD 24 21
}

# Coal/charcoal — dark irregular lumps
function Draw-CoalLump($g, [System.Drawing.Color]$base) {
    $dark = Tint $base -30
    $light = Tint $base 60
    # Multi-lump
    Rect $g $base 8 10 6 5
    Rect $g $base 14 12 6 4
    Rect $g $base 18 8 6 5
    Rect $g $base 10 15 5 5
    Rect $g $base 15 16 7 5
    Rect $g $base 21 14 5 6
    # Shadows
    Rect $g $dark 8 14 6 1
    Rect $g $dark 14 15 6 1
    Rect $g $dark 18 12 6 1
    Rect $g $dark 10 19 5 1
    Rect $g $dark 15 20 7 1
    Rect $g $dark 21 19 5 1
    # Highlights
    Pix $g $light 9 11
    Pix $g $light 16 13
    Pix $g $light 19 9
    Pix $g $light 11 16
    Pix $g $light 22 15
}

# Brick — single rectangular brick
function Draw-Brick($g, [System.Drawing.Color]$base) {
    $dark = Tint $base -50
    $light = Tint $base 40
    Rect $g $base 6 12 20 9
    Rect $g $dark 6 12 20 1
    Rect $g $dark 6 20 20 1
    Rect $g $dark 6 12 1 9
    Rect $g $dark 25 12 1 9
    # Mortar lines (subtle)
    Pix $g $dark 14 14
    Pix $g $dark 14 18
    # Texture pixels
    Pix $g $light 8 13
    Pix $g $light 18 14
    Pix $g $light 11 17
    Pix $g $light 22 16
    Pix $g $dark 10 16
    Pix $g $dark 20 18
}

# Gem — bright facets
function Draw-Gem($g) {
    $gem = Color 100 150 255
    $gemD = Color 50 80 180
    $gemL = Color 200 220 255
    $bright = Color 255 255 255
    # Diamond shape
    $rows = @(
        @(10, 15, 16),
        @(11, 14, 17),
        @(12, 13, 18),
        @(13, 12, 19),
        @(14, 11, 20),
        @(15, 10, 21),
        @(16, 10, 21),
        @(17, 11, 20),
        @(18, 12, 19),
        @(19, 13, 18),
        @(20, 14, 17),
        @(21, 15, 16)
    )
    foreach ($r in $rows) { Rect $g $gem $r[1] $r[0] ($r[2] - $r[1] + 1) 1 }
    # Facets
    foreach ($r in $rows) {
        Pix $g $gemD $r[2] $r[0]
        Pix $g $gemL $r[1] $r[0]
    }
    # Center sparkle
    Pix $g $bright 14 13
    Pix $g $bright 15 13
    Pix $g $bright 16 12
    Pix $g $gemL 13 14
    Pix $g $gemL 17 15
}

# Molten metal blob — glowing pool of liquid metal
# Tint color shifts the glow toward the source metal hue.
function Draw-Molten($g, [System.Drawing.Color]$tint) {
    $core = Color 255 250 200       # white-hot center
    $hot = Color 255 200 80         # bright yellow-orange
    $mid = Color 240 110 30         # orange
    # Mix tint into the rim slightly for metal identity
    $rim = Color ([int](($tint.R + 60) / 2 + 60)) ([int](($tint.G + 30) / 2 + 30)) ([int](($tint.B + 10) / 2 + 10))
    $dark = Color 100 30 10

    # Blob outline (irregular oval)
    $rows = @(
        @(11, 12, 19),
        @(12, 10, 21),
        @(13, 9, 22),
        @(14, 8, 23),
        @(15, 8, 23),
        @(16, 8, 23),
        @(17, 9, 22),
        @(18, 10, 21),
        @(19, 11, 20),
        @(20, 13, 18)
    )
    # Outer rim (dark)
    foreach ($r in $rows) {
        Pix $g $dark ($r[1] - 1) $r[0]
        Pix $g $dark ($r[2] + 1) $r[0]
    }
    # Body
    foreach ($r in $rows) { Rect $g $mid $r[1] $r[0] ($r[2] - $r[1] + 1) 1 }
    # Hot middle
    Rect $g $hot 10 13 12 5
    # Tinted rim hints
    Pix $g $rim 9 13
    Pix $g $rim 9 14
    Pix $g $rim 22 14
    Pix $g $rim 22 15
    # Core hot spot
    Rect $g $core 13 15 6 2
    # Sparks above
    Pix $g $hot 14 9
    Pix $g $core 17 9
    Pix $g $hot 16 10
    Pix $g (Color 255 220 100) 12 10
    Pix $g (Color 255 220 100) 20 10
}

# Workbench (Établi) — table top + tool silhouettes
function Draw-Etabli($g) {
    $wood = Color 145 95 50
    $woodD = Color 90 55 25
    $woodL = Color 175 120 65
    $iron = Color 80 80 90
    $ironL = Color 130 130 145
    # Tabletop
    Rect $g $wood 4 12 24 5
    Rect $g $woodD 4 16 24 1
    Rect $g $woodL 4 12 24 1
    # Plank seams
    Pix $g $woodD 10 13
    Pix $g $woodD 10 14
    Pix $g $woodD 10 15
    Pix $g $woodD 18 13
    Pix $g $woodD 18 14
    Pix $g $woodD 18 15
    # Legs
    Rect $g $wood 6 17 3 9
    Rect $g $wood 23 17 3 9
    Rect $g $woodD 6 17 1 9
    Rect $g $woodD 23 17 1 9
    # Cross brace
    Rect $g $wood 9 22 14 2
    Rect $g $woodD 9 23 14 1
    # Tools on top — hammer head
    Rect $g $iron 7 8 4 2
    Pix $g $ironL 7 8
    Pix $g $ironL 8 8
    Rect $g (Color 110 70 30) 9 10 1 3
    # Tools on top — small ingot
    Rect $g (Color 200 170 70) 20 9 5 3
    Pix $g (Color 230 200 90) 21 9
    Pix $g (Color 230 200 90) 22 9
    # Saw / blade hint
    Pix $g $ironL 15 10
    Pix $g $ironL 16 10
    Pix $g $ironL 17 10
    Pix $g $ironL 14 10
    Pix $g $iron 14 11
    Pix $g $iron 17 11
}

# Master pickaxe — pickaxe with gold inlay accent (overlay function)
function Apply-MasterAccent($g) {
    $gold = Color 240 200 70
    $goldD = Color 180 140 30
    # A few gold accent pixels near the head
    Pix $g $gold 18 6
    Pix $g $gold 20 6
    Pix $g $gold 22 6
    Pix $g $goldD 18 7
    Pix $g $goldD 22 7
    # Handle band
    Pix $g $gold 12 20
    Pix $g $gold 13 19
}

# Master hammer — hammer with brass band
function Apply-MasterHammerAccent($g) {
    $brass = Color 200 170 70
    $brassD = Color 140 110 30
    # Brass band on head front
    Rect $g $brass 12 11 8 1
    Pix $g $brassD 11 11
    Pix $g $brassD 20 11
    # Handle pommel
    Pix $g $brass 15 25
    Pix $g $brass 16 25
    Pix $g $brassD 15 26
    Pix $g $brassD 16 26
}

# Damascus pattern overlay — wavy bands on a base ingot
function Apply-DamascusPattern($g) {
    $streak = Color 200 200 220 180
    $dark = Color 30 30 50 200
    # Wavy horizontal bands
    Pix $g $streak 10 14
    Pix $g $streak 11 14
    Pix $g $streak 12 15
    Pix $g $streak 13 15
    Pix $g $streak 14 14
    Pix $g $streak 15 14
    Pix $g $streak 16 15
    Pix $g $streak 17 15
    Pix $g $streak 18 14
    Pix $g $streak 19 14
    Pix $g $streak 20 15
    Pix $g $streak 21 15

    Pix $g $dark 10 17
    Pix $g $dark 11 18
    Pix $g $dark 12 17
    Pix $g $dark 13 18
    Pix $g $dark 14 17
    Pix $g $dark 15 18
    Pix $g $dark 16 17
    Pix $g $dark 17 18
    Pix $g $dark 18 17
    Pix $g $dark 19 18
    Pix $g $dark 20 17
    Pix $g $dark 21 18

    Pix $g $streak 10 19
    Pix $g $streak 12 19
    Pix $g $streak 14 19
    Pix $g $streak 16 19
    Pix $g $streak 18 19
    Pix $g $streak 20 19
}

# ------------------------------------------------------------
# item definitions
# ------------------------------------------------------------
# Each = @{name, type, color (hex parts)}, generator picks shape from type.

$Items = @(
    # Raw / building materials
    @{n="KF_Stone";              t="rocky";   c=@(140,140,140); fl=$null},
    @{n="KF_Cobblestone";        t="rocky";   c=@(110,110,110); fl=@(80,80,80)},
    @{n="KF_Flint";              t="rocky";   c=@(80,60,45);    fl=@(40,30,20)},
    @{n="KF_ClayLump";           t="rocky";   c=@(180,90,50);   fl=$null},
    @{n="KF_Mortar";             t="rocky";   c=@(200,195,180); fl=@(160,155,140)},
    @{n="KF_ClayBrick";          t="brick";   c=@(170,60,55)},
    @{n="KF_Coal";               t="coal";    c=@(35,35,40)},
    @{n="KF_CokedCoal";          t="coal";    c=@(60,30,80)},
    @{n="KF_Charcoal";           t="coal";    c=@(50,30,15)},

    # Ores (rocky + flecks)
    @{n="KF_IronOre";            t="rocky";   c=@(130,125,120); fl=@(170,80,50)},
    @{n="KF_CopperOre";          t="rocky";   c=@(135,130,125); fl=@(200,110,40)},
    @{n="KF_TinOre";             t="rocky";   c=@(140,135,130); fl=@(190,190,200)},
    @{n="KF_LeadOre";            t="rocky";   c=@(120,115,115); fl=@(60,60,80)},
    @{n="KF_ZincOre";            t="rocky";   c=@(140,135,130); fl=@(160,180,200)},
    @{n="KF_NickelOre";          t="rocky";   c=@(135,130,120); fl=@(180,170,140)},
    @{n="KF_SilverOre";          t="rocky";   c=@(140,135,130); fl=@(230,230,230)},
    @{n="KF_GoldOre";            t="rocky";   c=@(140,130,120); fl=@(235,200,60)},
    @{n="KF_AluminumOre";        t="rocky";   c=@(150,145,140); fl=@(210,210,215)},
    @{n="KF_SulfurChunk";        t="rocky";   c=@(220,200,60);  fl=@(255,230,80)},
    @{n="KF_RawGemstone";        t="gem";     c=@(100,150,255)},

    # Pure ingots
    @{n="KF_IronIngot";          t="ingot";   c=@(110,115,125)},
    @{n="KF_CopperIngot";        t="ingot";   c=@(185,115,50)},
    @{n="KF_TinIngot";           t="ingot";   c=@(180,180,190)},
    @{n="KF_LeadIngot";          t="ingot";   c=@(90,90,105)},
    @{n="KF_ZincIngot";          t="ingot";   c=@(170,190,210)},
    @{n="KF_NickelIngot";        t="ingot";   c=@(180,170,150)},
    @{n="KF_SilverIngot";        t="ingot";   c=@(210,210,220)},
    @{n="KF_GoldIngot";          t="ingot";   c=@(220,180,55)},
    @{n="KF_AluminumIngot";      t="ingot";   c=@(200,200,210)},

    # Alloys
    @{n="KF_BronzeIngot";        t="ingot";   c=@(195,135,65)},
    @{n="KF_BrassIngot";         t="ingot";   c=@(200,170,70)},
    @{n="KF_SteelIngot";         t="ingot";   c=@(105,115,135)},
    @{n="KF_PewterIngot";        t="ingot";   c=@(135,140,145)},
    @{n="KF_StainlessSteelIngot";t="ingot";   c=@(185,195,205)},
    @{n="KF_ElectrumIngot";      t="ingot";   c=@(230,210,150)},
    @{n="KF_CupronickelIngot";   t="ingot";   c=@(195,170,150)},
    @{n="KF_NickelSilverIngot";  t="ingot";   c=@(205,195,160)},
    @{n="KF_DamascusSteelIngot"; t="damascus";c=@(60,60,75)},

    # Tool pickaxes
    @{n="KF_StonePickaxe";       t="pickaxe"; c=@(140,140,140)},
    @{n="KF_BronzePickaxe";      t="pickaxe"; c=@(195,135,65)},
    @{n="KF_IronPickaxe";        t="pickaxe"; c=@(105,115,135)},
    @{n="KF_SteelPickaxe";       t="pickaxe"; c=@(180,190,210)},
    # Tool hammers
    @{n="KF_StoneHammer";        t="hammer";  c=@(140,140,140)},
    @{n="KF_IronHammer";         t="hammer";  c=@(105,115,135)},
    @{n="KF_SteelHammer";        t="hammer";  c=@(180,190,210)},
    # Chisels
    @{n="KF_StoneChisel";        t="chisel";  c=@(140,140,140)},
    @{n="KF_IronChisel";         t="chisel";  c=@(105,115,135)},
    @{n="KF_Bellows";            t="bellows"; c=@(0,0,0)},

    # Stations
    @{n="KF_StoneFurnace_Item";  t="furnace"; c=@(0,0,0)},
    @{n="KF_Forge_Item";         t="forge";   c=@(0,0,0)},
    @{n="KF_Anvil_Item";         t="anvil";   c=@(0,0,0)},

    # Kits — band color signals tier
    @{n="KF_WallKit_Stone";            t="crate"; c=@(140,140,140)},
    @{n="KF_WallKit_Brick";            t="crate"; c=@(170,60,55)},
    @{n="KF_WallKit_ReinforcedStone";  t="crate"; c=@(105,115,135)},
    @{n="KF_WallKit_Steel";            t="crate"; c=@(180,190,210)},
    @{n="KF_DoorKit_Iron";             t="crate"; c=@(105,115,135)},
    @{n="KF_DoorKit_Steel";            t="crate"; c=@(180,190,210)},
    @{n="KF_ChestKit_Iron";            t="crate"; c=@(105,115,135)},
    @{n="KF_ChestKit_Steel";           t="crate"; c=@(180,190,210)},

    # v0.2 — Molten metals (intermediate, output of Forge column smelt)
    @{n="KF_Molten_Iron";              t="molten"; c=@(180,90,70)},
    @{n="KF_Molten_Copper";            t="molten"; c=@(220,130,50)},
    @{n="KF_Molten_Tin";               t="molten"; c=@(220,200,170)},
    @{n="KF_Molten_Lead";              t="molten"; c=@(160,120,120)},
    @{n="KF_Molten_Zinc";              t="molten"; c=@(190,200,220)},
    @{n="KF_Molten_Nickel";            t="molten"; c=@(210,190,150)},
    @{n="KF_Molten_Silver";            t="molten"; c=@(220,220,230)},
    @{n="KF_Molten_Gold";              t="molten"; c=@(255,220,80)},
    @{n="KF_Molten_Aluminum";          t="molten"; c=@(220,220,230)},

    # v0.2 — Workbench (Établi)
    @{n="KF_Etabli_Item";              t="etabli"; c=@(0,0,0)},

    # v0.2 — Tier-3 craftables (Master tools + Reinforced/Gilded kits)
    @{n="KF_MasterPickaxe";            t="master_pick";   c=@(120,130,160)},
    @{n="KF_MasterHammer";             t="master_hammer"; c=@(200,210,225)},
    @{n="KF_DoorKit_Reinforced";       t="crate";         c=@(220,180,55)},
    @{n="KF_ChestKit_Gilded";          t="crate";         c=@(230,210,150)}
)

# ------------------------------------------------------------
# generate every item
# ------------------------------------------------------------
$generated = @()
foreach ($it in $Items) {
    $bg = New-Bitmap32
    $bmp = $bg[0]; $g = $bg[1]
    $col = Color $it.c[0] $it.c[1] $it.c[2]
    $flCol = $null
    if ($it.ContainsKey('fl') -and $it.fl) {
        $flCol = Color $it.fl[0] $it.fl[1] $it.fl[2]
    }
    switch ($it.t) {
        "rocky"    { Draw-RockyLump $g $col $flCol }
        "coal"     { Draw-CoalLump $g $col }
        "brick"    { Draw-Brick $g $col }
        "ingot"    { Draw-Ingot $g $col }
        "damascus" { Draw-Ingot $g $col; Apply-DamascusPattern $g }
        "gem"      { Draw-Gem $g }
        "pickaxe"  { Draw-Pickaxe $g $col }
        "hammer"   { Draw-Hammer $g $col }
        "chisel"   { Draw-Chisel $g $col }
        "bellows"  { Draw-Bellows $g }
        "furnace"  { Draw-Furnace $g }
        "forge"    { Draw-Forge $g }
        "anvil"    { Draw-Anvil $g }
        "crate"    { Draw-Crate $g $col }
        "molten"   { Draw-Molten $g $col }
        "etabli"   { Draw-Etabli $g }
        "master_pick"   { Draw-Pickaxe $g $col; Apply-MasterAccent $g }
        "master_hammer" { Draw-Hammer $g $col; Apply-MasterHammerAccent $g }
        default    { Draw-RockyLump $g $col $null }
    }
    Save-PngBmp $bmp $it.n
    $g.Dispose()
    $bmp.Dispose()
    $generated += $it.n
}

Write-Host "Generated $($generated.Count) item icons."

# ------------------------------------------------------------
# poster.png (256x256, in-game mod menu)
# ------------------------------------------------------------
function Draw-Poster($size) {
    $bmp = New-Object System.Drawing.Bitmap $size, $size
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAlias

    # Gradient background dark forge-ish
    $rect = New-Object System.Drawing.Rectangle 0, 0, $size, $size
    $c1 = [System.Drawing.Color]::FromArgb(255, 30, 20, 15)
    $c2 = [System.Drawing.Color]::FromArgb(255, 90, 40, 20)
    $brush = New-Object System.Drawing.Drawing2D.LinearGradientBrush $rect, $c1, $c2, ([System.Drawing.Drawing2D.LinearGradientMode]::ForwardDiagonal)
    $g.FillRectangle($brush, $rect)
    $brush.Dispose()

    # Anvil silhouette center
    $anvilCol = [System.Drawing.Color]::FromArgb(255, 20, 18, 25)
    $ab = New-Object System.Drawing.SolidBrush $anvilCol
    $cx = $size / 2; $cy = $size / 2 + ($size * 0.05)
    $w = $size * 0.55
    $h = $size * 0.35
    # Top
    $g.FillRectangle($ab, [int]($cx - $w/2), [int]($cy - $h/2), [int]$w, [int]($h * 0.18))
    # Horn left
    $g.FillRectangle($ab, [int]($cx - $w/2 - $w*0.18), [int]($cy - $h/2 + $h*0.05), [int]($w * 0.2), [int]($h * 0.13))
    # Neck
    $g.FillRectangle($ab, [int]($cx - $w*0.12), [int]($cy - $h/2 + $h*0.18), [int]($w * 0.24), [int]($h * 0.3))
    # Base
    $g.FillRectangle($ab, [int]($cx - $w*0.4), [int]($cy - $h/2 + $h*0.48), [int]($w * 0.8), [int]($h * 0.52))
    $ab.Dispose()

    # Sparks
    $spark = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 200, 80))
    $sparkD = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 130, 30))
    $rng = New-Object System.Random 42
    for ($i = 0; $i -lt 30; $i++) {
        $sx = $rng.Next(0, $size)
        $sy = $rng.Next(0, [int]($size * 0.6))
        $sz = $rng.Next(2, 5)
        $b = if ($rng.Next(0,2) -eq 0) { $spark } else { $sparkD }
        $g.FillEllipse($b, $sx, $sy, $sz, $sz)
    }
    $spark.Dispose(); $sparkD.Dispose()

    # Title text
    $fontFamily = "Impact"
    try {
        $titleFont = New-Object System.Drawing.Font $fontFamily, ($size * 0.13), ([System.Drawing.FontStyle]::Bold)
    } catch {
        $titleFont = New-Object System.Drawing.Font "Arial", ($size * 0.12), ([System.Drawing.FontStyle]::Bold)
    }
    $titleBrush = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 255, 220, 130))
    $titleShadow = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(200, 0, 0, 0))
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $titleRect = New-Object System.Drawing.RectangleF 0, ($size * 0.05), $size, ($size * 0.2)
    $shadowRect = New-Object System.Drawing.RectangleF 2, (($size * 0.05) + 2), $size, ($size * 0.2)
    $g.DrawString("KNOX FORGE", $titleFont, $titleShadow, $shadowRect, $sf)
    $g.DrawString("KNOX FORGE", $titleFont, $titleBrush, $titleRect, $sf)
    $titleBrush.Dispose(); $titleShadow.Dispose(); $titleFont.Dispose()

    # Subtitle
    $subFont = New-Object System.Drawing.Font "Arial", ($size * 0.05), ([System.Drawing.FontStyle]::Regular)
    $subBrush = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(255, 220, 200, 180))
    $subRect = New-Object System.Drawing.RectangleF 0, ($size * 0.83), $size, ($size * 0.1)
    $g.DrawString("Mining  /  Smelting  /  Forging", $subFont, $subBrush, $subRect, $sf)
    $subBrush.Dispose(); $subFont.Dispose()

    $g.Dispose()
    return $bmp
}

$poster = Draw-Poster 256
$poster.Save((Join-Path $ModRoot "poster.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$poster.Save((Join-Path $ModRoot "42\poster.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$poster.Dispose()
Write-Host "Generated poster.png (256x256)"

$preview = Draw-Poster 512
$preview.Save((Join-Path $WorkshopRoot "preview.png"), [System.Drawing.Imaging.ImageFormat]::Png)
$preview.Dispose()
Write-Host "Generated preview.png (512x512)"

# ------------------------------------------------------------
# patch items_knox_forge.txt — set Icon = KF_<name> for each item
# ------------------------------------------------------------
Write-Host "Patching Icon= fields in items_knox_forge.txt..."
$content = Get-Content $ItemsFile -Raw

foreach ($it in $Items) {
    $name = $it.n
    # Pattern: "item <name> { ... Icon = <something>," — replace just the Icon value.
    # Use non-greedy block match.
    $pattern = "(item\s+" + [regex]::Escape($name) + "\s*\{[^}]*?Icon\s*=\s*)[A-Za-z_][A-Za-z0-9_]*"
    $replacement = '${1}' + $name
    $content = [regex]::Replace($content, $pattern, $replacement, [System.Text.RegularExpressions.RegexOptions]::Singleline)
}

Set-Content -Path $ItemsFile -Value $content -Encoding UTF8
Write-Host "Patched $($Items.Count) Icon= lines."
Write-Host "Done."
