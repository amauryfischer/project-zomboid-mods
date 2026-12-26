#!/usr/bin/env python3
"""Genere media/scripts/items_knox_forge.txt depuis les tables ci-dessous.

Les blocs d'outils derivent des items vanilla PickAxe / Axe / Hammer / HammerStone :
seuls les champs de tier changent, le reste est recopie tel quel.
Relancer apres toute modification des tables ; ne jamais editer le .txt a la main.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_metals as km

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/items_knox_forge.txt"

ORES = [
    ("Copper", "Copper Ore"), ("Tin", "Tin Ore"), ("Iron", "Iron Ore"), ("Zinc", "Zinc Ore"),
    ("Lead", "Lead Ore"), ("Nickel", "Nickel Ore"), ("Silver", "Silver Ore"), ("Gold", "Gold Ore"),
    ("Aluminum", "Aluminum Ore"), ("Titanium", "Titanium Ore"), ("Tungsten", "Tungsten Ore"),
]
PURE_INGOTS = [m for m in km.KF_INGOTS if m not in km.ALLOY_IDS]
ALLOYS = [(m, km.NAME_EN[m]) for m in km.KF_INGOTS if m in km.ALLOY_IDS]
BAR_METALS = [(m, km.NAME_EN[m].replace(" Ingot", "")) for m in km.KF_BAR_METALS]
GEMS = [("Ruby", "Rough Ruby"), ("Sapphire", "Rough Sapphire"), ("Emerald", "Rough Emerald"),
        ("Diamond", "Rough Diamond")]

PICKAXES = [
    # (id, nom affiche, tier, metal, TreeDamage, MaxDamage, CondMax, CLC, sprite)
    ("KF_StonePickaxe", "Stone Pickaxe", 0, "Stone", 10, 2.0, 10, 12, "PickAxe"),
    ("KF_CopperPickaxe", "Copper Pickaxe", 0, "Copper", 12, 1.9, 10, 15, "PickAxe"),
    ("KF_BronzePickaxe", "Bronze Pickaxe", 1, "Bronze", 15, 1.9, 10, 15, "PickAxe"),
    ("KF_IronPickaxe", "Iron Pickaxe", 1, "Iron", 20, 2.0, 11, 15, "PickAxe"),
    ("KF_SteelPickaxe", "Steel Pickaxe", 2, "Steel", 35, 2.2, 13, 20, "PickAxeForged"),
    ("KF_TitaniumPickaxe", "Titanium Pickaxe", 3, "Titanium", 45, 2.4, 16, 30, "PickAxeForged"),
    ("KF_TungstenPickaxe", "Tungsten Pickaxe", 4, "Tungsten", 50, 2.6, 20, 40, "PickAxeForged"),
]
AXES = [
    ("KF_CopperAxe", "Copper Axe", 0, "Copper", 25, 1.7, 10, 20),
    ("KF_BronzeAxe", "Bronze Axe", 1, "Bronze", 30, 1.8, 11, 25),
    ("KF_IronAxe", "Iron Axe", 1, "Iron", 35, 2.0, 13, 35),
    ("KF_SteelAxe", "Steel Axe", 2, "Steel", 55, 3.0, 15, 40),
    ("KF_TitaniumAxe", "Titanium Axe", 3, "Titanium", 65, 3.2, 18, 60),
    ("KF_DamascusAxe", "Damascus Axe", 4, "Damascus", 70, 3.4, 22, 80),
    ("KF_TungstenAxe", "Tungsten Axe", 4, "Tungsten", 75, 3.6, 24, 90),
]
HAMMERS = [
    ("KF_StoneHammer", "Stone Hammer", 0, "Stone", 0.7, 5, 5, "StoneHammer"),
    ("KF_CopperHammer", "Copper Hammer", 0, "Copper", 0.8, 8, 15, "HammerForged"),
    ("KF_BronzeHammer", "Bronze Hammer", 1, "Bronze", 0.9, 9, 20, "HammerForged"),
    ("KF_IronHammer", "Iron Hammer", 1, "Iron", 1.0, 10, 30, "HammerForged"),
    ("KF_SteelHammer", "Steel Smithing Hammer", 2, "Steel", 1.0, 13, 40, "HammerForged"),
    ("KF_TitaniumHammer", "Titanium Smithing Hammer", 3, "Titanium", 1.1, 16, 50, "HammerForged"),
    ("KF_MasterHammer", "Master Smithing Hammer", 4, "Master", 1.2, 20, 60, "HammerForged"),
    ("KF_TungstenHammer", "Tungsten Smithing Hammer", 4, "Tungsten", 1.2, 22, 60, "HammerForged"),
]
CHISELS = [
    ("KF_StoneChisel", "Stone Chisel", "Stone", "StoneChisel", 8),
    ("KF_CopperChisel", "Copper Chisel", "Copper", "MetalworkingChisel", 10),
    ("KF_BronzeChisel", "Bronze Chisel", "Bronze", "MetalworkingChisel", 11),
    ("KF_IronChisel", "Iron Chisel", "Iron", "MetalworkingChisel", 12),
    ("KF_SteelChisel", "Steel Chisel", "Steel", "MetalworkingChisel", 20),
    ("KF_TitaniumChisel", "Titanium Chisel", "Titanium", "MetalworkingChisel", 26),
    ("KF_TungstenChisel", "Tungsten Chisel", "Tungsten", "MetalworkingChisel", 32),
]
# Sondage du sol (media/lua/shared/KnoxForge_Prospect.lua). Ces marteaux ne
# cassent rien : ils lisent. Leur palier a ses propres tags, pour qu'un marteau
# de forge ne fasse pas office de marteau de geologue.
# (id, nom affiche, palier, modele 3D, ConditionMax)
PROSPECT_TOOLS = [
    ("KF_StoneProspectorHammer", "Stone Prospecting Hammer", 0, "StoneHammer", 8),
    ("KF_IronProspectorHammer", "Prospector's Hammer", 1, "HammerForged", 20),
]

lines = ["module Base", "{"]


def emit(block):
    lines.append(block.rstrip())
    lines.append("")


def tier_tags(prefix, tier):
    """Tags cumules : un outil de tier N porte aussi les tags des tiers inferieurs."""
    return ";".join(f"base:{prefix}t{i}" for i in range(tier + 1))


# Le cuivre partage le palier de la pierre sans en avoir le texte.
def tooltip_key(family, metal, tier):
    if metal == "Copper":
        return f"Tooltip_item_KF_{family}_Copper"
    return f"Tooltip_item_KF_{family}_T{tier}"


DOOR_DAMAGE_HAMMER = {"Stone": 2, "Copper": 6}


# --- Minerais -----------------------------------------------------------------
# Infobulle par matiere : gen_i18n_uses.py la compose a partir des recettes.
for key, display in ORES:
    emit(f"""    item KF_{key}Ore
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {display},
        Weight = 1.0,
        Icon = KF_{key}Ore,
        StaticModel = IronOre,
        WorldStaticModel = IronOre,
        Tags = base:hasmetal;base:kfore,
        Tooltip = Tooltip_item_KF_{key}Ore,
    }}""")

emit("""    item KF_SulfurChunk
    {
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = Sulfur Chunk,
        Weight = 1.0,
        Icon = KF_SulfurChunk,
        StaticModel = IronOre,
        WorldStaticModel = IronOre,
        Tags = base:kfore,
        Tooltip = Tooltip_item_KF_SulfurChunk,
    }""")

# --- Combustibles -------------------------------------------------------------
emit("""    item KF_Coal
    {
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = Coal,
        Weight = 0.6,
        Icon = KF_Coal,
        StaticModel = Charcoal_Ground,
        WorldStaticModel = Charcoal_Ground,
        FireFuelRatio = 3.0,
        Tags = base:charcoal;base:isfirefuel;base:kffuel,
        Tooltip = Tooltip_item_KF_Coal,
    }""")
emit("""    item KF_CokedCoal
    {
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = Coke,
        Weight = 0.5,
        Icon = KF_CokedCoal,
        StaticModel = Charcoal_Ground,
        WorldStaticModel = Charcoal_Ground,
        FireFuelRatio = 4.0,
        Tags = base:charcoal;base:isfirefuel;base:kffuel;base:kfcoke,
        Tooltip = Tooltip_item_KF_Coke,
    }""")

# --- Gemmes brutes ------------------------------------------------------------
for key, display in GEMS:
    emit(f"""    item KF_Raw{key}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {display},
        Weight = 0.2,
        Icon = KF_Raw{key},
        StaticModel = Stone,
        WorldStaticModel = Stone,
        Tags = base:kfrawgem,
        Tooltip = Tooltip_item_KF_Raw{key},
    }}""")

# --- Lingots purs et alliages -------------------------------------------------
for key in PURE_INGOTS:
    emit(f"""    item KF_{key}Ingot
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {km.NAME_EN[key]},
        Weight = 2.0,
        Icon = KF_{key}Ingot,
        MetalValue = 100.0,
        StaticModel = IronIngot,
        WorldStaticModel = IronIngot,
        Tags = base:hasmetal;base:ingot;base:kfingot,
        Tooltip = Tooltip_item_KF_{key}Ingot,
    }}""")
for key, display in ALLOYS:
    emit(f"""    item KF_{key}Ingot
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {display},
        Weight = 2.0,
        Icon = KF_{key}Ingot,
        MetalValue = 120.0,
        StaticModel = IronIngot,
        WorldStaticModel = IronIngot,
        Tags = base:hasmetal;base:ingot;base:kfingot,
        Tooltip = Tooltip_item_KF_{key}Ingot,
    }}""")

# --- Barres de stock ----------------------------------------------------------
for key, display in BAR_METALS:
    for suffix, sub, weight, stock_tag in (
        ("Bar", "Bar", 2.0, "base:barstock"),
        ("BarHalf", "Half Bar", 1.0, "base:barstockhalf"),
        ("BarQuarter", "Quarter Bar", 0.5, "base:barstockquarter"),
    ):
        emit(f"""    item KF_{key}{suffix}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {display} {sub},
        Weight = {weight},
        Icon = KF_{key}{suffix},
        MetalValue = 120.0,
        StaticModel = IronBarStock,
        WorldStaticModel = IronBarStock,
        Tags = base:hasmetal;base:kfbar;{stock_tag},
        Tooltip = Tooltip_item_KF_{key}{suffix},
    }}""")

# --- Pioches ------------------------------------------------------------------
for item_id, display, tier, metal, tree, maxdmg, cond, clc, sprite in PICKAXES:
    metal_tag = "" if metal == "Stone" else "base:hasmetal;"
    emit(f"""    item {item_id}
    {{
        DisplayCategory = ToolWeapon,
        ItemType = base:weapon,
        DisplayName = {display},
        Weight = 3.0,
        Icon = {item_id},
        AttachmentType = BigBlade,
        BaseSpeed = 0.8,
        Categories = base:axe,
        SubCategory = Swinging,
        DamageCategory = Slash,
        DamageMakeHole = true,
        ConditionMax = {cond},
        ConditionLowerChanceOneIn = {clc},
        HeadCondition = {cond},
        HeadConditionLowerChanceMultiplier = 1.5,
        MinDamage = {round(maxdmg * 0.45, 2)},
        MaxDamage = {maxdmg},
        CriticalChance = 25.0,
        CritDmgMultiplier = 9.0,
        DoorDamage = {min(35, 15 + tier * 6)},
        TreeDamage = {tree},
        MaxHitcount = 3,
        MinRange = 0.61,
        MaxRange = 1.6,
        MinAngle = 0.65,
        MinimumSwingtime = 3.0,
        Swingtime = 3.0,
        SwingAmountBeforeImpact = 0.002,
        SwingAnim = Bat,
        IdleAnim = Idle_Weapon2,
        RunAnim = Run_Weapon2,
        KnockBackOnNoDeath = true,
        KnockdownMod = 2.0,
        PushBackMod = 0.3,
        SplatBloodOnNoDeath = true,
        SplatNumber = 3,
        SplatSize = 5,
        TwoHandWeapon = true,
        MetalValue = 120.0,
        HitAngleMod = -30.0,
        WeaponSprite = {sprite},
        BreakSound = PickAxeBreak,
        DoorHitSound = PickAxeHit,
        DropSound = PickAxeDrop,
        HitFloorSound = PickAxeHit,
        HitSound = PickAxeHit,
        SwingSound = PickAxeSwing,
        DigType = PickAxe,
        Tags = base:pickaxe;base:digplow;base:removestump;base:hastoolhead;{metal_tag}base:killanimal;base:repairwithglue;base:repairwithtape;{tier_tags("kfpickaxe", tier)},
        Tooltip = {tooltip_key("Pickaxe", metal, tier)},
    }}""")

# --- Haches -------------------------------------------------------------------
for item_id, display, tier, metal, tree, maxdmg, cond, clc in AXES:
    emit(f"""    item {item_id}
    {{
        DisplayCategory = ToolWeapon,
        ItemType = base:weapon,
        DisplayName = {display},
        Weight = 3.0,
        Icon = {item_id},
        AttachmentType = BigWeapon,
        BaseSpeed = 1.0,
        Categories = base:axe,
        SubCategory = Swinging,
        DamageCategory = Slash,
        DamageMakeHole = true,
        ConditionMax = {cond},
        ConditionLowerChanceOneIn = {clc},
        HeadCondition = {cond},
        HeadConditionLowerChanceMultiplier = 1.5,
        Sharpness = 1.0,
        MinDamage = {round(maxdmg * 0.4, 2)},
        MaxDamage = {maxdmg},
        CriticalChance = 20.0,
        CritDmgMultiplier = 5.0,
        DoorDamage = {min(55, 25 + tier * 8)},
        TreeDamage = {tree},
        MaxHitcount = 2,
        MinRange = 0.61,
        MaxRange = 1.2,
        MinAngle = 0.72,
        MinimumSwingtime = 3.0,
        Swingtime = 3.0,
        SwingAmountBeforeImpact = 0.002,
        SwingAnim = Bat,
        IdleAnim = Idle_Weapon2,
        RunAnim = Run_Weapon2,
        KnockBackOnNoDeath = true,
        KnockdownMod = 2.0,
        PushBackMod = 0.3,
        SplatBloodOnNoDeath = true,
        SplatNumber = 3,
        SplatSize = 5,
        TwoHandWeapon = true,
        MetalValue = 120.0,
        HitAngleMod = -30.0,
        WeaponLength = 0.38,
        WeaponSprite = FireAxe,
        BreakSound = AxeBreak,
        DoorHitSound = AxeHit,
        DropSound = AxeDrop,
        HitFloorSound = AxeHit,
        HitSound = AxeHit,
        SwingSound = AxeSwing,
        Tags = base:choptree;base:cutplant;base:sharpenable;base:removebarricade;base:hastoolhead;base:hasmetal;base:killanimal;base:repairwithglue;base:repairwithtape;{tier_tags("kfaxe", tier)},
        Tooltip = {tooltip_key("Axe", metal, tier)},
    }}""")

# --- Marteaux -----------------------------------------------------------------
for item_id, display, tier, metal, maxdmg, cond, clc, sprite in HAMMERS:
    extra = []
    if tier >= 2:
        extra.append("base:smithinghammer")
    if tier >= 4:
        extra.append("base:ballpeenhammer")
    metal_tag = "" if metal == "Stone" else "base:hasmetal;"
    sounds = "StoneHammer" if metal == "Stone" else "Hammer"
    emit(f"""    item {item_id}
    {{
        DisplayCategory = ToolWeapon,
        ItemType = base:weapon,
        DisplayName = {display},
        Weight = 1.5,
        Icon = {item_id},
        AttachmentType = Hammer,
        BaseSpeed = 1.0,
        CanBarricade = true,
        Categories = base:smallblunt,
        SubCategory = Swinging,
        ConditionMax = {cond},
        ConditionLowerChanceOneIn = {clc},
        HeadCondition = {cond},
        HeadConditionLowerChanceMultiplier = 2.0,
        MinDamage = {round(maxdmg * 0.5, 2)},
        MaxDamage = {maxdmg},
        CriticalChance = 20.0,
        CritDmgMultiplier = 3.0,
        DoorDamage = {DOOR_DAMAGE_HAMMER.get(metal, 9)},
        TreeDamage = 0,
        MaxHitcount = 1,
        MinRange = 0.61,
        MaxRange = 1.1,
        MinAngle = 0.67,
        MinimumSwingtime = 3.0,
        Swingtime = 3.0,
        SwingAmountBeforeImpact = 0.02,
        SwingAnim = Bat,
        IdleAnim = Idle_Weapon2,
        RunAnim = Run_Weapon2,
        KnockBackOnNoDeath = true,
        KnockdownMod = 0.0,
        PushBackMod = 0.5,
        SplatBloodOnNoDeath = true,
        SplatNumber = 1,
        MetalValue = 25.0,
        WeaponLength = 0.23,
        WeaponSprite = {sprite},
        BreakSound = {sounds}Break,
        DoorHitSound = {sounds}Hit,
        DropSound = {sounds}Drop,
        HitFloorSound = {sounds}Hit,
        HitSound = {sounds}Hit,
        SwingSound = {sounds}Swing,
        Tags = base:hammer;base:clubhammer;base:hastoolhead;{metal_tag}base:killanimal;base:repairwithglue;base:repairwithtape;{(';'.join(extra) + ';') if extra else ''}{tier_tags("kfhammer", tier)},
        Tooltip = {tooltip_key("Hammer", metal, tier)},
    }}""")

# --- Burins et pinces ---------------------------------------------------------
for item_id, display, metal, model, cond in CHISELS:
    if metal == "Stone":
        tags = "base:crudechisel;base:crude;base:carpentrychisel;base:kfchisel"
    else:
        tags = "base:crudechisel;base:masonschisel;base:metalworkingchisel;base:carpentrychisel;base:kfchisel;base:hasmetal"
    emit(f"""    item {item_id}
    {{
        DisplayCategory = Tool,
        ItemType = base:normal,
        DisplayName = {display},
        Weight = 1.0,
        Icon = {item_id},
        ConditionMax = {cond},
        ConditionLowerChanceOneIn = {cond},
        StaticModel = {model},
        WorldStaticModel = {model},
        Tags = {tags},
        Tooltip = Tooltip_item_KF_Chisel,
    }}""")

# --- Marteaux de sondage ------------------------------------------------------
for item_id, display, tier, model, cond in PROSPECT_TOOLS:
    metal = "base:hasmetal;" if tier > 0 else ""
    value = "\n        MetalValue = 25.0," if tier > 0 else ""
    emit(f"""    item {item_id}
    {{
        DisplayCategory = Tool,
        ItemType = base:normal,
        DisplayName = {display},
        Weight = 1.0,
        Icon = {item_id},
        ConditionMax = {cond},
        ConditionLowerChanceOneIn = {cond},{value}
        StaticModel = {model},
        WorldStaticModel = {model},
        Tags = {metal}{tier_tags("kfprospect", tier)},
        Tooltip = Tooltip_item_KF_Prospect_T{tier},
    }}""")

emit("""    item KF_Tongs
    {
        DisplayCategory = Tool,
        ItemType = base:normal,
        DisplayName = Blacksmith Tongs,
        Weight = 1.0,
        Icon = KF_Tongs,
        MetalValue = 30.0,
        StaticModel = Tongs,
        WorldStaticModel = Tongs,
        Tags = base:tongs;base:hasmetal;base:kftool,
        Tooltip = Tooltip_item_KF_Tongs,
    }""")

# Objet deplacable et non entite : l'atelier fabrique un item que le joueur
# pose avec l'outil de deplacement, comme le trophee de chasse du jeu de base.
# Le poids suit PickUpWeight/10 de la tuile, ce que le moteur applique des le
# premier ramassage.
emit("""    item KF_RusticCrate
    {
        DisplayCategory = Furniture,
        ItemType = base:moveable,
        DisplayName = Rustic Crate,
        Weight = 2.0,
        Icon = KF_RusticCrate,
        WorldObjectSprite = location_shop_greenes_01_35,
        Tooltip = Tooltip_item_KF_RusticCrate,
    }""")

emit("""    item KF_PlankCrate
    {
        DisplayCategory = Furniture,
        ItemType = base:moveable,
        DisplayName = Plank Crate,
        Weight = 7.5,
        Icon = KF_PlankCrate,
        WorldObjectSprite = carpentry_01_19,
        Tooltip = Tooltip_item_KF_PlankCrate,
    }""")

emit("""    item KF_SheetMetalCrate
    {
        DisplayCategory = Furniture,
        ItemType = base:moveable,
        DisplayName = Sheet Metal Crate,
        Weight = 8.0,
        Icon = KF_SheetMetalCrate,
        WorldObjectSprite = constructedobjects_01_44,
        Tooltip = Tooltip_item_KF_SheetMetalCrate,
    }""")

emit("""    item KF_Handbook
    {
        DisplayCategory = Literature,
        ItemType = base:literature,
        DisplayName = Blacksmith's Handbook,
        Weight = 0.4,
        Icon = Notebook,
        StaticModel = EmptyNotebook,
        WorldStaticModel = EmptyNotebook,
        Tags = base:magazine;base:kfhandbook,
        LearnedRecipes = KF_IronCrate;KF_SteelChest;KF_TitaniumVault;KF_MetalWall;KF_MetalDoor,
        Tooltip = Tooltip_item_KF_Handbook,
    }""")

lines.append("}")
OUT.write_text("\n".join(lines).replace("\n\n}", "\n}") + "\n", encoding="utf-8", newline="\n")

count = sum(1 for line in lines if line.strip().startswith("item KF_"))
icons = sorted({line.split("=")[1].strip().rstrip(",") for line in lines if line.strip().startswith("Icon =")})
tooltips = sorted({line.split("=")[1].strip().rstrip(",") for line in lines if line.strip().startswith("Tooltip =")})
print(f"{count} items ecrits dans {OUT.relative_to(ROOT)}")
print(f"{len(icons)} icones : {' '.join(icons)}")
print(f"{len(tooltips)} tooltips : {' '.join(tooltips)}")
