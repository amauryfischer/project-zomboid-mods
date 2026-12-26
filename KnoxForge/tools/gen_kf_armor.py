#!/usr/bin/env python3
"""Genere media/scripts/items_kf_armor.txt et recipes_kf_armor.txt.

Armures en alliages KF : les 8 pieces de reference vanilla (Vambrace_FullMetal,
Greave, ShinKneeGuard, Thigh_ArticMetal cote gauche+droit, plus Codpiece,
Gorget, Gloves_MetalArmour) sont reprises telles quelles - meme ClothingItem,
meme BodyLocation, meme BloodLocation - avec seulement les defenses, le poids
et les modificateurs de vitesse recalcules par metal. Aucune texture de
vetement ni modele 3D n'est cree : l'apparence portee reste 100% vanilla.

Les recettes calquent les recettes vanilla equivalentes (memes inputs annexes,
station, plus l'enclume KF) en remplacant [Base.SmallSheetMetal] par la tole
KF de l'alliage. Les tetes gauche/droite de Vambrace_FullMetal et
Thigh_ArticMetal n'ont pas de recette vanilla (item loot-only) : la recette
KF du cote droit est calquee sur celle du cote gauche a l'identique.

Relancer apres toute modification des tables ; ne jamais editer les .txt a la main.
"""
import pathlib

import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp
ROOT = pathlib.Path(__file__).resolve().parent.parent
ITEMS_OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/items_kf_armor.txt"
RECIPES_OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/recipes_kf_armor.txt"

# --- Metaux retenus -----------------------------------------------------------
# def_f : multiplicateur des defenses (Bite/Scratch/Bullet).
# w_f   : multiplicateur du poids.
# speed_mult : multiplicateur applique au MALUS de vitesse (1 - modificateur
#              vanilla), pas au modificateur lui-meme : >1 aggrave, <1 allege.
# bsmith/tailor : delta applique aux SkillRequired/AutoLearnAll vanilla.
# xp_f  : multiplicateur de l'xpAward (coherent avec l'effort de forge accru).
METALS = [
    ("Bronze", "Bronze", "bronze", dict(def_f=0.8, w_f=1.10, speed_mult=1.0, bsmith=-2, tailor=-1, xp_f=0.8)),
    ("Stainless", "Stainless Steel", "inox", dict(def_f=1.0, w_f=0.95, speed_mult=0.9, bsmith=0, tailor=0, xp_f=1.0)),
    ("Titanium", "Titanium", "titane", dict(def_f=1.2, w_f=0.75, speed_mult=0.5, bsmith=2, tailor=1, xp_f=1.2)),
    ("TungstenSteel", "Tungsten Steel", "acier au tungstène",
     dict(def_f=1.4, w_f=1.20, speed_mult=1.75, bsmith=4, tailor=2, xp_f=1.4)),
]


def r2(x):
    """Arrondi a 2 decimales sans le biais 'round-half-to-even' de Python."""
    return round(x + 1e-9, 2)


def fmt(x):
    """Formate un nombre pour le script PZ, au style vanilla (jamais d'entier nu)."""
    s = f"{x:.2f}".rstrip("0")
    return s + "0" if s.endswith(".") else s


def defense(base, mult):
    return min(95, round(base * mult))


def weight(base, mult):
    return r2(base * mult)


def speed(base, mult):
    return r2(1 - (1 - base) * mult)


# --- Pieces de reference vanilla (donnees relevees dans clothing.txt) ---------
# Chaque entree "paired" fournit gauche/droite ; "single" une seule piece.
# icon_key sert de racine aux icones KF (une icone par piece x metal, partagee
# entre les deux cotes puisque l'image vanilla est identique en L/R).
PAIRED = [
    dict(
        key="Vambrace", icon_key="VambraceFull",
        clothing_left="Vambrace_FullMetal_Left", clothing_right="Vambrace_FullMetal_Right",
        body_left="base:forearm_left", body_right="base:forearm_right",
        blood_left="ForeArm_L", blood_right="ForeArm_R",
        submenu_left="LeftForearm", submenu_right="RightForearm",
        extra_option_left="RightForearm", extra_option_right="LeftForearm",
        bite=100, scratch=100, bullet=20, w=1.0,
        speedfield="CombatSpeedModifier", speed_left=0.99, speed_right=0.98,
        discomfort=0.05, insulation=0.35, wind=0.3,
        tags="base:ignorezombiedensity;base:hasmetal;base:smeltablesteelmedium",
        cond_max=5, cond_lower=4,
        recipe_name="Assemble_FullMetal_Forearm_Armor", recipe_time=600,
        skill_bsmith=8, skill_tailor=4, autolearn=9, xp_bsmith=25, xp_tailor=10,
        sheet_qty=2, charcoal_qty=5,
        extra_inputs=[
            "item 2 [Base.LeatherStrips] mode:destroy,",
            "item 2 [Base.Buckle],",
            "item 1 tags[base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop2;MayDegradeLight],",
            "item 1 tags[base:sewingneedle] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:awl] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:heavythread],",
        ],
    ),
    dict(
        key="Greave", icon_key="Greave",
        clothing_left="Greave_Left", clothing_right="Greave_Right",
        body_left="base:calf_left", body_right="base:calf_right",
        blood_left="LowerLeg_L", blood_right="LowerLeg_R",
        submenu_left="LeftShin", submenu_right="RightShin",
        extra_option_left="RightShin", extra_option_right="LeftShin",
        bite=60, scratch=80, bullet=15, w=1.0,
        speedfield="RunSpeedModifier", speed_left=0.9, speed_right=0.9,
        discomfort=0.05, insulation=0.35, wind=0.3,
        tags="base:ignorezombiedensity;base:hasmetal;base:smeltablesteelsmall",
        cond_max=5, cond_lower=4,
        recipe_name="Assemble_Shin_Armor", recipe_time=400,
        skill_bsmith=4, skill_tailor=2, autolearn=6, xp_bsmith=10, xp_tailor=10,
        sheet_qty=1, charcoal_qty=3,
        extra_inputs=[
            "item 2 [Base.LeatherStrips] mode:destroy,",
            "item 2 [Base.Buckle],",
            "item 1 tags[base:smithinghammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop2;MayDegradeLight],",
            "item 1 tags[base:sewingneedle] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:awl] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:heavythread],",
        ],
    ),
    dict(
        key="ShinGuard", icon_key="ShinGuard",
        clothing_left="ShinKneeGuard_L_Metal", clothing_right="ShinKneeGuard_R_Metal",
        body_left="base:calf_left", body_right="base:calf_right",
        blood_left="LowerLeg_L", blood_right="LowerLeg_R",
        submenu_left="LeftShin", submenu_right="RightShin",
        extra_option_left="RightShin", extra_option_right="LeftShin",
        bite=80, scratch=90, bullet=20, w=2.0,
        speedfield="RunSpeedModifier", speed_left=0.85, speed_right=0.85,
        discomfort=0.05, insulation=0.35, wind=0.3,
        tags="base:hasmetal;base:ignorezombiedensity;base:smeltablesteelmediumplus",
        cond_max=5, cond_lower=4,
        recipe_name="Assemble_Articulated_Shin_Armor", recipe_time=800,
        skill_bsmith=8, skill_tailor=4, autolearn=9, xp_bsmith=25, xp_tailor=10,
        sheet_qty=3, charcoal_qty=7,
        extra_inputs=[
            "item 2 [Base.LeatherStrips] mode:destroy,",
            "item 2 [Base.Buckle],",
            "item 1 tags[base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop2;MayDegradeLight],",
            "item 1 tags[base:sewingneedle] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:awl] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:heavythread],",
        ],
    ),
    dict(
        key="ThighGuard", icon_key="ThighGuard",
        clothing_left="Thigh_ArticMetal_L", clothing_right="Thigh_ArticMetal_R",
        body_left="base:thigh_left", body_right="base:thigh_right",
        blood_left="UpperLeg_L", blood_right="UpperLeg_R",
        submenu_left="LeftThigh", submenu_right="RightThigh",
        extra_option_left="RightThigh", extra_option_right="LeftThigh",
        bite=80, scratch=90, bullet=20, w=1.0,
        speedfield="RunSpeedModifier", speed_left=0.95, speed_right=0.95,
        discomfort=0.05, insulation=0.35, wind=0.3,
        tags="base:ignorezombiedensity;base:hasmetal;base:smeltablesteelmedium",
        cond_max=5, cond_lower=4,
        recipe_name="Assemble_Articulated_Thigh_Armor", recipe_time=600,
        skill_bsmith=8, skill_tailor=4, autolearn=9, xp_bsmith=25, xp_tailor=10,
        sheet_qty=2, charcoal_qty=5,
        extra_inputs=[
            "item 2 [Base.LeatherStrips] mode:destroy,",
            "item 2 [Base.Buckle],",
            "item 1 tags[base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop2;MayDegradeLight],",
            "item 1 tags[base:sewingneedle] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:awl] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:heavythread],",
        ],
    ),
]

SINGLE = [
    dict(
        key="Codpiece", icon_key="Codpiece",
        clothing="Codpiece_Metal", body="base:codpiece", blood="Groin",
        bite=100, scratch=100, bullet=15, w=1.0,
        speedfield="RunSpeedModifier", speed=0.97,
        discomfort=0.3, insulation=None, wind=None,
        tags="base:hasmetal;base:ignorezombiedensity;base:smeltablesteelmedium",
        cond_max=5, cond_lower=4,
        recipe_name="Forge_Codpiece", recipe_time=400,
        skill_bsmith=4, skill_tailor=3, autolearn=6, xp_bsmith=10, xp_tailor=5,
        sheet_qty=1, charcoal_qty=3,
        extra_inputs=[
            "item 1 tags[base:smithinghammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:tongs] mode:keep flags[Prop2;MayDegradeLight],",
            "item 1 tags[base:metalworkingpunch;base:smallpunch] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:headingtool] mode:keep,",
            "item 1 tags[base:scissors] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:sewingneedle] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:awl] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:leathercrudetannedsmall],",
            "item 1 tags[base:heavythread],",
            "item 1 [Base.LeatherStrips] mode:destroy,",
        ],
    ),
    dict(
        key="Gorget", icon_key="Gorget",
        clothing="Gorget_Metal", body="base:gorget", blood="Neck",
        bite=100, scratch=100, bullet=15, w=1.0,
        speedfield=None, speed=None,
        discomfort=0.3, insulation=1.0, wind=1.0,
        tags="base:hasmetal;base:ignorezombiedensity;base:smeltablesteelmedium",
        cond_max=5, cond_lower=4,
        recipe_name="Forge_Gorget", recipe_time=600,
        skill_bsmith=6, skill_tailor=3, autolearn=6, xp_bsmith=15, xp_tailor=5,
        sheet_qty=2, charcoal_qty=5,
        extra_inputs=[
            "item 1 tags[base:smithinghammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:tongs] mode:keep flags[Prop2;MayDegradeLight],",
            "item 1 tags[base:metalworkingpunch;base:smallpunch] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:headingtool] mode:keep,",
            "item 1 tags[base:scissors] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:sewingneedle] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:awl] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:leathercrudetannedsmall],",
            "item 1 tags[base:heavythread],",
            "item 1 [Base.LeatherStrips] mode:destroy,",
        ],
    ),
    dict(
        key="Gloves", icon_key="Gloves",
        clothing="Gloves_MetalArmour", body="base:hands", blood="Hands",
        bite=70, scratch=80, bullet=10, w=1.0,
        speedfield=None, speed=None,
        discomfort=0.1, insulation=0.25, wind=0.3,
        tags="base:hasmetal;base:ignorezombiedensity;base:smeltablesteelsmall",
        cond_max=5, cond_lower=4,
        recipe_name="Forge_Armored_Gloves", recipe_time=300,
        skill_bsmith=6, skill_tailor=3, autolearn=6, xp_bsmith=15, xp_tailor=5,
        sheet_qty=1, charcoal_qty=1,
        extra_inputs=[
            "item 1 tags[base:smithinghammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:tongs] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:awl;base:smallpunch] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:headingtool] mode:keep,",
            "item 1 tags[base:scissors] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:sewingneedle] mode:keep flags[MayDegradeLight],",
            "item 1 tags[base:heavythread],",
            "item 1 [Base.Gloves_FingerlessGloves;Base.Gloves_FingerlessLeatherGloves;"
            "Base.Gloves_FingerlessLeatherGloves_Black;Base.Gloves_LeatherGloves;"
            "Base.Gloves_LeatherGlovesBlack;Base.Gloves_LeatherGlovesBrown],",
        ],
    ),
]

# --- Toles d'alliage : icone vanilla de base pour la teinte -------------------
SHEET_ICON_BASE = {"Sheet": "SheetMetal", "SmallSheet": "MetalSheetSmall"}

item_lines = ["module Base", "{"]
recipe_lines = ["module Base", "{"]


def emit_item(block):
    item_lines.append(block.rstrip())
    item_lines.append("")


def emit_recipe(block):
    recipe_lines.append(block.rstrip())
    recipe_lines.append("")


# --- Toles KF (une par alliage) ------------------------------------------------
for metal, metal_disp, metal_fr, m in METALS:
    # Grande tole - forgee depuis la barre pleine (miroir de Forge_Steel_Sheet).
    emit_item(f"""    item KF_{metal}Sheet
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {metal_disp} Sheet,
        Weight = 2.0,
        Icon = KF_{metal}Sheet,
        MetalValue = 80.0,
        WorldStaticModel = MetalSheet,
        Tags = base:hasmetal;base:kfsheet,
        Tooltip = Tooltip_item_KF_ArmorSheet,
    }}""")
    # Petite tole - forgee depuis le quart de barre (miroir de Forge_Small_Steel_Sheet).
    emit_item(f"""    item KF_{metal}SmallSheet
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {metal_disp} Small Sheet,
        Weight = 0.5,
        Icon = KF_{metal}SmallSheet,
        MetalValue = 20.0,
        WorldStaticModel = MetalSheetSmall,
        Tags = base:hasmetal;base:kfsheet;base:kfsheetsmall,
        Tooltip = Tooltip_item_KF_ArmorSheet,
    }}""")

    emit_recipe(f"""    craftRecipe KF_Forge_{metal}Sheet
    {{
        time = 200,
        SkillRequired = Blacksmith:4,
        NeedToBeLearn = true,
        timedAction = HammerMetalStanding,
        xpAward = Blacksmith:45,
        AutoLearnAll = Blacksmith:6,
        Tags = KnoxForgeAnvil;Forge,
        category = Metalworking,
        inputs
        {{
            item 1 tags[base:charcoal],
            item 1 [Base.KF_{metal}Bar],
            item 1 tags[base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:tongs] mode:keep flags[Prop2;MayDegradeLight],
            item 1 tags[base:metalworkingchisel] mode:keep flags[MayDegradeLight],
        }}
        outputs
        {{
            item 1 Base.KF_{metal}Sheet,
        }}
    }}""")
    emit_recipe(f"""    craftRecipe KF_Forge_{metal}SmallSheet
    {{
        time = 200,
        SkillRequired = Blacksmith:4,
        NeedToBeLearn = true,
        timedAction = HammerMetalStanding,
        xpAward = Blacksmith:45,
        AutoLearnAll = Blacksmith:6,
        Tags = KnoxForgeAnvil;Forge,
        category = Metalworking,
        inputs
        {{
            item 1 tags[base:charcoal],
            item 1 [Base.KF_{metal}BarQuarter],
            item 1 tags[base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:tongs] mode:keep flags[Prop2;MayDegradeLight],
            item 1 tags[base:metalworkingchisel] mode:keep flags[MayDegradeLight],
        }}
        outputs
        {{
            item 1 Base.KF_{metal}SmallSheet,
        }}
    }}""")
    emit_recipe(f"""    craftRecipe KF_Split_{metal}Sheet
    {{
        time = 200,
        SkillRequired = Blacksmith:3,
        timedAction = HammerMetalStanding,
        Tags = KnoxForgeAnvil;Forge,
        category = Metalworking,
        inputs
        {{
            item 1 [Base.KF_{metal}Sheet],
            item 1 tags[base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:tongs] mode:keep flags[Prop2;MayDegradeLight],
            item 1 tags[base:metalworkingchisel] mode:keep flags[MayDegradeLight],
        }}
        outputs
        {{
            item 4 Base.KF_{metal}SmallSheet,
        }}
    }}""")


def clamp_skill(v):
    return max(0, min(10, v))


# --- Pieces d'armure appariees (gauche/droite) --------------------------------
for spec in PAIRED:
    for metal, metal_disp, metal_fr, m in METALS:
        bite = defense(spec["bite"], m["def_f"])
        scratch = defense(spec["scratch"], m["def_f"])
        bullet = defense(spec["bullet"], m["def_f"])
        w = weight(spec["w"], m["w_f"])
        icon = f"KF_{metal}{spec['icon_key']}"

        for side, side_fr in (("left", "gauche"), ("right", "droite")):
            other = "right" if side == "left" else "left"
            item_id = f"KF_{metal}{spec['key']}{side.capitalize()}"
            other_id = f"KF_{metal}{spec['key']}{other.capitalize()}"
            clothing = spec[f"clothing_{side}"]
            body = spec[f"body_{side}"]
            blood = spec[f"blood_{side}"]
            submenu = spec[f"submenu_{side}"]
            extra_option = spec[f"extra_option_{side}"]
            speed_val = speed(spec[f"speed_{side}"], m["speed_mult"])

            fields = [
                "DisplayCategory = ProtectiveGear,",
                "ItemType = base:clothing,",
                f"DisplayName = {metal_disp} {spec['key']} ({side.capitalize()}),",
                f"Weight = {fmt(w)},",
                f"Icon = {icon},",
                f"BloodLocation = {blood},",
                f"BodyLocation = {body},",
                f"BiteDefense = {bite},",
                f"ScratchDefense = {scratch},",
                f"BulletDefense = {bullet},",
                "CanHaveHoles = false,",
                f"ClothingExtraSubmenu = {submenu},",
                f"ClothingItem = {clothing},",
                f"ClothingItemExtra = Base.{other_id},",
                f"ClothingItemExtraOption = {extra_option},",
                f"Insulation = {fmt(spec['insulation'])},",
                f"WindResistance = {fmt(spec['wind'])},",
                f"{spec['speedfield']} = {fmt(speed_val)},",
                "BreakSound = ArmourBreakMetal,",
                "BulletHitArmourSound = ArmourFirearmHitMetal,",
                "WeaponHitArmourSound = ArmourMeleeHitMetal,",
                f"DiscomfortModifier = {fmt(spec['discomfort'])},",
                f"Tags = {spec['tags']},",
                f"ConditionMax = {spec['cond_max']},",
                f"ConditionLowerChanceOneIn = {spec['cond_lower']},",
            ]
            body_txt = "\n".join(f"        {f}" for f in fields)
            emit_item(f"    item {item_id}\n    {{\n{body_txt}\n    }}")

        # Recettes : la gauche calque la recette vanilla ; la droite est
        # calquee a l'identique (structure), seul l'output differe, car
        # vanilla ne fournit pas de recette pour le cote droit de ces pieces.
        bsmith = clamp_skill(spec["skill_bsmith"] + m["bsmith"])
        tailor = clamp_skill(spec["skill_tailor"] + m["tailor"])
        autolearn = clamp_skill(spec["autolearn"] + m["bsmith"])
        xp_bsmith = max(1, round(spec["xp_bsmith"] * m["xp_f"]))
        xp_tailor = max(1, round(spec["xp_tailor"] * m["xp_f"]))
        extra_block = "\n".join(f"            {line}" for line in spec["extra_inputs"])

        for side in ("left", "right"):
            item_id = f"KF_{metal}{spec['key']}{side.capitalize()}"
            recipe_id = f"KF_Forge_{metal}{spec['key']}{side.capitalize()}"
            emit_recipe(f"""    craftRecipe {recipe_id}
    {{
        time = {spec['recipe_time']},
        SkillRequired = Blacksmith:{bsmith};Tailoring:{tailor},
        NeedToBeLearn = true,
        timedAction = HammerMetalStanding,
        xpAward = Blacksmith:{xp_bsmith};Tailoring:{xp_tailor},
        Tags = KnoxForgeAnvil;Forge,
        category = Armor,
        AutoLearnAll = Blacksmith:{autolearn},
        inputs
        {{
            item {spec['charcoal_qty']} tags[base:charcoal],
            item {spec['sheet_qty']} [Base.KF_{metal}SmallSheet],
{extra_block}
        }}
        outputs
        {{
            item 1 Base.{item_id},
        }}
    }}""")

# --- Pieces d'armure isolees ---------------------------------------------------
for spec in SINGLE:
    for metal, metal_disp, metal_fr, m in METALS:
        bite = defense(spec["bite"], m["def_f"])
        scratch = defense(spec["scratch"], m["def_f"])
        bullet = defense(spec["bullet"], m["def_f"])
        w = weight(spec["w"], m["w_f"])
        icon = f"KF_{metal}{spec['icon_key']}"
        item_id = f"KF_{metal}{spec['key']}"

        fields = [
            "DisplayCategory = ProtectiveGear,",
            "ItemType = base:clothing,",
            f"DisplayName = {metal_disp} {spec['key']},",
            f"Weight = {fmt(w)},",
            f"Icon = {icon},",
            f"BodyLocation = {spec['body']},",
            "CanHaveHoles = false,",
            f"ClothingItem = {spec['clothing']},",
            f"Tags = {spec['tags']},",
            f"BloodLocation = {spec['blood']},",
            f"BiteDefense = {bite},",
            f"ScratchDefense = {scratch},",
            f"BulletDefense = {bullet},",
        ]
        if spec["insulation"] is not None:
            fields.append(f"Insulation = {fmt(spec['insulation'])},")
        if spec["wind"] is not None:
            fields.append(f"WindResistance = {fmt(spec['wind'])},")
        if spec["speedfield"] is not None:
            speed_val = speed(spec["speed"], m["speed_mult"])
            fields.append(f"{spec['speedfield']} = {fmt(speed_val)},")
        fields += [
            f"DiscomfortModifier = {fmt(spec['discomfort'])},",
            "BreakSound = ArmourBreakMetal,",
            "BulletHitArmourSound = ArmourFirearmHitMetal,",
            "WeaponHitArmourSound = ArmourMeleeHitMetal,",
            f"ConditionMax = {spec['cond_max']},",
            f"ConditionLowerChanceOneIn = {spec['cond_lower']},",
        ]
        body_txt = "\n".join(f"        {f}" for f in fields)
        emit_item(f"    item {item_id}\n    {{\n{body_txt}\n    }}")

        bsmith = clamp_skill(spec["skill_bsmith"] + m["bsmith"])
        tailor = clamp_skill(spec["skill_tailor"] + m["tailor"])
        autolearn = clamp_skill(spec["autolearn"] + m["bsmith"])
        xp_bsmith = max(1, round(spec["xp_bsmith"] * m["xp_f"]))
        xp_tailor = max(1, round(spec["xp_tailor"] * m["xp_f"]))
        extra_block = "\n".join(f"            {line}" for line in spec["extra_inputs"])
        recipe_id = f"KF_Forge_{metal}{spec['key']}"
        emit_recipe(f"""    craftRecipe {recipe_id}
    {{
        time = {spec['recipe_time']},
        SkillRequired = Blacksmith:{bsmith};Tailoring:{tailor},
        NeedToBeLearn = true,
        timedAction = HammerMetalStanding,
        xpAward = Blacksmith:{xp_bsmith};Tailoring:{xp_tailor},
        Tags = KnoxForgeAnvil;Forge,
        category = Armor,
        AutoLearnAll = Blacksmith:{autolearn},
        inputs
        {{
            item {spec['charcoal_qty']} tags[base:charcoal],
            item {spec['sheet_qty']} [Base.KF_{metal}SmallSheet],
{extra_block}
        }}
        outputs
        {{
            item 1 Base.{item_id},
        }}
    }}""")

item_lines.append("}")
recipe_lines.append("}")

ITEMS_OUT.write_text("\n".join(item_lines).replace("\n\n}", "\n}") + "\n", encoding="utf-8", newline="\n")
RECIPES_OUT.write_text(kf_xp.rescale(kf_category.rebrand("\n".join(recipe_lines).replace("\n\n}", "\n}"))) + "\n", encoding="utf-8", newline="\n")

items_text = ITEMS_OUT.read_text(encoding="utf-8")
n_items = sum(1 for line in items_text.split("\n") if line.strip().startswith("item KF_"))
n_recipes = sum(1 for line in recipe_lines if line.strip().startswith("craftRecipe "))
icons = sorted({line.split("=")[1].strip().rstrip(",") for line in items_text.split("\n") if line.strip().startswith("Icon =")})
print(f"{n_items} items ecrits dans {ITEMS_OUT.relative_to(ROOT)}")
print(f"{n_recipes} recettes ecrites dans {RECIPES_OUT.relative_to(ROOT)}")
print(f"{len(icons)} icones necessaires : {' '.join(icons)}")
