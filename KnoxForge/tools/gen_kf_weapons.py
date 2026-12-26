#!/usr/bin/env python3
"""Genere media/scripts/items_kf_weapons.txt et recipes_kf_weapons.txt (armes de
melee en alliages haut de gamme) depuis les tables ci-dessous.

Chaque lame/arme KF recopie champ pour champ l'item vanilla de reference (memes
WeaponSprite/StaticModel/animations : aucun modele invente) ; seuls MaxDamage,
MinDamage, ConditionMax, CriticalChance et le poids sont echelonnes par metal.
Les recettes de forge recyclent les entrees annexes (charbon, marteau, pinces)
des recettes vanilla equivalentes ; seul le stock consomme change (barre KF).
Relancer apres toute modification des tables ; ne jamais editer les .txt a la main.
"""
import pathlib

import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp
ROOT = pathlib.Path(__file__).resolve().parent.parent
ITEMS_OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/items_kf_weapons.txt"
RECIPES_OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/recipes_kf_weapons.txt"
I18N_OUT = ROOT / "tools/i18n/assemble.txt"

# Rang des metaux : Bronze (sous le fer) < acier vanilla < Titanium < Damascus < TungstenSteel.
# (nom affiche EN, mult degats, mult condition, mult poids)
METALS = [
    ("Bronze", "Bronze", 0.85, 0.75, 1.00),
    ("Stainless", "Stainless Steel", 1.00, 1.10, 1.00),
    ("Titanium", "Titanium", 1.10, 1.30, 0.85),
    ("Damascus", "Damascus Steel", 1.15, 1.50, 1.00),
    ("TungstenSteel", "Tungsten Steel", 1.25, 1.80, 1.15),
]

# Skill Blacksmith de forge au palier "arme lourde" (Epee/Machette) par metal ;
# Poignard et Epee courte reprennent les ecarts de la progression vanilla des
# lames (Forge_Hunting_Knife_Blade:5, _ShortSwordBlade:7, _Sword_Blade:9 => -4/-2/0).
HEAVY_SKILL = {"Bronze": 2, "Stainless": 5, "Titanium": 6, "Damascus": 8, "TungstenSteel": 9}

# Noms francais des recettes. Le joueur cherche « épée », pas « assembler » :
# chaque arme finie porte donc son propre nom dans le menu d'artisanat.
METAL_FR = {
    "Bronze": "bronze",
    "Stainless": "inox",
    "Titanium": "titane",
    "Damascus": "acier de Damas",
    "TungstenSteel": "acier au tungstène",
}
WEAPON_FR = {
    "HuntingKnife": "Poignard",
    "ShortSword": "Épée courte",
    "Sword": "Épée",
    "Machete": "Machette",
    "Katana": "Katana",
}


def r1(x):
    """Arrondi au dixieme (les degats/poids vanilla sont au dixieme)."""
    return round(x + 1e-9, 1)


def r0(x):
    return int(x + 0.5)


# key, nom EN, id lame vanilla, id arme vanilla, suffixe de stock KF,
# charbon, tag marteau, tag pinces, temps de forge, xp forge, ecart de skill
# vs palier lourd, poids ref, condition ref, degats max ref, degats min ref, crit ref
WEAPONS = [
    ("HuntingKnife", "Hunting Knife", "HuntingKnifeBlade", "HuntingKnifeForged", "BarQuarter",
     4, "base:ballpeenhammer", "base:metalworkingpliers;base:tongs", 500, 20, 4,
     1.0, 10, 1.2, 0.6, 50.0),
    ("ShortSword", "Short Sword", "ShortSwordBlade", "ShortSword", "BarHalf",
     8, "base:smithinghammer", "base:metalworkingpliers;base:tongs", 900, 30, 2,
     1.5, 13, 2.0, 1.5, 20.0),
    ("Sword", "Sword", "SwordBlade", "Sword", "Bar",
     8, "base:ballpeenhammer", "base:tongs", 900, 40, 0,
     2.0, 13, 3.0, 2.0, 20.0),
    ("Machete", "Machete", "MacheteBlade", "MacheteForged", "Bar",
     8, "base:smithinghammer", "base:metalworkingpliers;base:tongs", 900, 40, 0,
     2.0, 13, 3.0, 2.0, 20.0),
    # Piece de prestige : la plus longue a forger, au palier de skill le plus
    # haut de son metal, et la seule dont les degats vanilla de reference sont
    # deja ceux d'une arme de fin de partie.
    ("Katana", "Katana", "KatanaBlade", "Katana", "Bar",
     12, "base:smithinghammer", "base:metalworkingpliers;base:tongs", 1400, 60, 0,
     2.0, 10, 8.0, 8.0, 35.0),
]

# Gabarits lame : copie exacte des champs de l'item vanilla (Base.<blade vanilla>).
BLADE_TPL = {
    "HuntingKnife": """    item {id}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        Tags = base:hasmetal;base:largeblade;base:sharpenable;base:showcondition;base:smeltablesteelmedium,
        StaticModel = HuntingKnifeBladeForged,
        WorldStaticModel = HuntingKnifeBladeForged,
        ConditionMax = {cond},
        Sharpness = 1.0,
        Tooltip = Tooltip_item_KF_Blade,
        Researchablerecipes = Forge_Hunting_Knife_Blade;Forge_Large_Knife_Blade;Forge_Crude_Blade;Forge_Small_Knife;Forge_Fleshing_Tool,
    }}""",
    "ShortSword": """    item {id}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        Tags = base:hasmetal;base:fullblade;base:sharpenable;base:showcondition;base:smeltablesteelmediumplus,
        StaticModel = ShortSwordBlade,
        WorldStaticModel = ShortSwordBlade,
        ConditionMax = {cond},
        Sharpness = 1.0,
        Tooltip = Tooltip_item_KF_Blade,
        Researchablerecipes = Forge_Crude_Shortsword_Blade;Forge_Crude_Sword_Blade;Forge_ShortSwordBlade;Forge_Sword_Blade;Forge_Machete_Blade;Forge_Crude_Blade;Forge_Scrap_Shortsword,
    }}""",
    "Sword": """    item {id}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        Tags = base:hasmetal;base:fullblade;base:sharpenable;base:showcondition;base:smeltablesteellarge,
        StaticModel = SwordBlade,
        WorldStaticModel = SwordBlade,
        ConditionMax = {cond},
        Sharpness = 1.0,
        Tooltip = Tooltip_item_KF_Blade,
        Researchablerecipes = Forge_Crude_Shortsword_Blade;Forge_Crude_Sword_Blade;Forge_ShortSwordBlade;Forge_Sword_Blade;Forge_Machete_Blade;Forge_Crude_Blade;Forge_Scrap_Shortsword,
    }}""",
    "Katana": """    item {id}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        Tags = base:hasmetal;base:fullblade;base:sharpenable;base:showcondition;base:smeltablesteellarge,
        StaticModel = Katana_Blade,
        WorldStaticModel = Katana_Blade,
        ConditionMax = {cond},
        Sharpness = 1.0,
        Tooltip = Tooltip_item_KF_Blade,
        Researchablerecipes = Forge_Crude_Shortsword_Blade;Forge_Crude_Sword_Blade;Forge_ShortSwordBlade;Forge_Sword_Blade;Forge_Straight_Razor,
    }}""",
    "Machete": """    item {id}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        Tags = base:hasmetal;base:fullblade;base:sharpenable;base:showcondition;base:smeltablesteellarge,
        StaticModel = MacheteBladeForged,
        WorldStaticModel = MacheteBladeForged,
        ConditionMax = {cond},
        Sharpness = 1.0,
        Tooltip = Tooltip_item_KF_Blade,
        Researchablerecipes = Forge_Machete_Blade;Forge_Crude_Shortsword_Blade;Forge_Large_Knife_Blade;Forge_Crude_Blade;Forge_Fleshing_Tool;Forge_Scrap_Shortsword,
    }}""",
}

# Gabarits arme : copie exacte des champs de l'item vanilla (Base.<arme vanilla>).
WEAPON_TPL = {
    "HuntingKnife": """    item {id}
    {{
        DisplayCategory = Weapon,
        ItemType = base:weapon,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        AimingMod = 0.8,
        AttachmentType = Knife,
        BreakSound = HuntingKnifeBreak,
        Categories = base:smallblade,
        CloseKillMove = Jaw_Stab,
        ConditionLowerChanceOneIn = 15,
        ConditionMax = {cond},
        CritDmgMultiplier = 3.0,
        CriticalChance = {crit},
        DamageCategory = Slash,
        DamageMakeHole = true,
        DoorDamage = 1,
        DoorHitSound = HuntingKnifeHit,
        DropSound = HuntingKnifeDrop,
        HitFloorSound = HuntingKnifeHit,
        HitSound = HuntingKnifeHit,
        IdleAnim = Idle_Weapon2,
        ImpactSound = HuntingKnifeHit,
        IsAimedHandWeapon = true,
        KnockBackOnNoDeath = false,
        KnockdownMod = 0.0,
        MaxDamage = {maxd},
        MaxHitcount = 1,
        MaxRange = 0.9,
        MetalValue = 30.0,
        MinAngle = 0.65,
        MinDamage = {mind},
        MinRange = 0.61,
        MinimumSwingtime = 2.0,
        PushBackMod = 0.01,
        RunAnim = Run_Weapon2,
        SplatBloodOnNoDeath = true,
        SplatNumber = 4,
        SubCategory = Stab,
        SwingAmountBeforeImpact = 0.02,
        SwingAnim = Stab,
        SwingSound = HuntingKnifeSwing,
        Swingtime = 2.0,
        TreeDamage = 0,
        WeaponLength = 0.25,
        WeaponSprite = HuntingKnifeForged,
        Tags = base:cutplant;base:sharpknife;base:butcheranimal;base:hasmetal;base:sharpenable;base:killanimal;base:forge_crude_blade,
        Sharpness = 1.0,
        OnBreak = OnBreak.HuntingKnife,
        Tooltip = Tooltip_item_KF_Weapon,
        Researchablerecipes = Forge_Hunting_Knife_Blade;Forge_Large_Knife_Blade;Forge_Crude_Blade;Forge_Small_Knife;Forge_Fleshing_Tool,
    }}""",
    "ShortSword": """    item {id}
    {{
        DisplayCategory = Weapon,
        ItemType = base:weapon,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        AttachmentType = Sword,
        BaseSpeed = 1.0,
        BreakSound = ShortSwordBreak,
        Categories = base:longblade,
        ConditionLowerChanceOneIn = 20,
        ConditionMax = {cond},
        CritDmgMultiplier = 4.0,
        CriticalChance = {crit},
        DamageCategory = Slash,
        DamageMakeHole = true,
        DoorDamage = 5,
        DoorHitSound = ShortSwordHit,
        DropSound = ShortSwordDrop,
        HitAngleMod = -30.0,
        HitFloorSound = ShortSwordHit,
        HitSound = ShortSwordHit,
        ImpactSound = ShortSwordHit,
        KnockBackOnNoDeath = true,
        KnockdownMod = 0.0,
        MaxDamage = {maxd},
        MaxHitcount = 3,
        MaxRange = 1.23,
        MinAngle = 0.8,
        MinDamage = {mind},
        MinRange = 0.61,
        MinimumSwingtime = 3.0,
        PushBackMod = 0.5,
        RunAnim = Run_Weapon2,
        SubCategory = Swinging,
        SwingAmountBeforeImpact = 0.02,
        SwingAnim = Bat,
        SwingSound = ShortSwordSwing,
        Swingtime = 3.0,
        Tags = base:ignorezombiedensity;base:hasmetal;base:sharpenable,
        TreeDamage = 5,
        WeaponLength = 0.3,
        WeaponSprite = ShortSword,
        Sharpness = 1.0,
        OnBreak = OnBreak.ShortSword,
        Tooltip = Tooltip_item_KF_Weapon,
        Researchablerecipes = Forge_Crude_Shortsword_Blade;Forge_Crude_Sword_Blade;Forge_ShortSwordBlade;Forge_Sword_Blade;Forge_Machete_Blade;Forge_Scrap_Shortsword,
    }}""",
    "Sword": """    item {id}
    {{
        DisplayCategory = Weapon,
        ItemType = base:weapon,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        AttachmentType = Sword,
        BaseSpeed = 1.0,
        BreakSound = SwordBreak,
        Categories = base:longblade,
        ConditionLowerChanceOneIn = 20,
        ConditionMax = {cond},
        CritDmgMultiplier = 5.0,
        CriticalChance = {crit},
        DamageCategory = Slash,
        DamageMakeHole = true,
        DoorDamage = 8,
        DoorHitSound = SwordHit,
        DropSound = SwordDrop,
        HitAngleMod = -30.0,
        HitFloorSound = SwordHit,
        HitSound = SwordHit,
        ImpactSound = SwordHit,
        KnockBackOnNoDeath = true,
        KnockdownMod = 0.0,
        MaxDamage = {maxd},
        MaxHitcount = 3,
        MaxRange = 1.4,
        MinAngle = 0.8,
        MinDamage = {mind},
        MinRange = 0.61,
        MinimumSwingtime = 3.0,
        PushBackMod = 0.5,
        RunAnim = Run_Weapon2,
        SubCategory = Swinging,
        SwingAmountBeforeImpact = 0.02,
        SwingAnim = Bat,
        SwingSound = SwordSwing,
        Swingtime = 3.0,
        Tags = base:ignorezombiedensity;base:hasmetal;base:sharpenable,
        TreeDamage = 5,
        TwoHandWeapon = true,
        WeaponLength = 0.4,
        WeaponSprite = Sword,
        Sharpness = 1.0,
        OnBreak = OnBreak.Sword,
        Tooltip = Tooltip_item_KF_Weapon,
        Researchablerecipes = Forge_Crude_Shortsword_Blade;Forge_Crude_Sword_Blade;Forge_ShortSwordBlade;Forge_Sword_Blade;Forge_Machete_Blade;Forge_Scrap_Shortsword,
    }}""",
    "Machete": """    item {id}
    {{
        DisplayCategory = GardeningWeapon,
        ItemType = base:weapon,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        AttachmentType = Sword,
        BaseSpeed = 1.0,
        BreakSound = MacheteBreak,
        Categories = base:longblade,
        ConditionLowerChanceOneIn = 25,
        ConditionMax = {cond},
        CritDmgMultiplier = 5.0,
        CriticalChance = {crit},
        DamageCategory = Slash,
        DamageMakeHole = true,
        DoorDamage = 10,
        DoorHitSound = MacheteHit,
        DropSound = MacheteDrop,
        HitFloorSound = MacheteHit,
        HitSound = MacheteHit,
        ImpactSound = MacheteHit,
        KnockBackOnNoDeath = false,
        KnockdownMod = 2.0,
        MaxDamage = {maxd},
        MaxHitcount = 2,
        MaxRange = 1.23,
        MinAngle = 0.7,
        MinDamage = {mind},
        MinRange = 0.61,
        MinimumSwingtime = 4.0,
        PushBackMod = 0.3,
        SplatBloodOnNoDeath = false,
        SplatNumber = 2,
        SubCategory = Swinging,
        SwingAmountBeforeImpact = 0.02,
        SwingAnim = Bat,
        SwingSound = MacheteSwing,
        Swingtime = 4.0,
        TreeDamage = 10,
        WeaponLength = 0.3,
        WeaponSprite = MacheteForged,
        Tags = base:ignorezombiedensity;base:cutplant;base:sharpknife;base:butcheranimal;base:hasmetal;base:sharpenable,
        Sharpness = 1.0,
        OnBreak = OnBreak.Machete,
        Tooltip = Tooltip_item_KF_Weapon,
        Researchablerecipes = Forge_Machete_Blade;Forge_Crude_Shortsword_Blade;Forge_Large_Knife_Blade;Forge_Fleshing_Tool;Forge_Scrap_Shortsword,
    }}""",
    "Katana": """    item {id}
    {{
        DisplayCategory = Weapon,
        ItemType = base:weapon,
        DisplayName = {name},
        Weight = {weight},
        Icon = {id},
        AttachmentType = Sword,
        BaseSpeed = 1.0,
        BreakSound = KatanaBreak,
        Categories = base:longblade,
        ConditionLowerChanceOneIn = 15,
        ConditionMax = {cond},
        CritDmgMultiplier = 6.0,
        CriticalChance = {crit},
        DamageCategory = Slash,
        DamageMakeHole = true,
        DoorDamage = 8,
        DoorHitSound = KatanaHit,
        DropSound = KatanaDrop,
        HitAngleMod = -30.0,
        HitFloorSound = KatanaHit,
        HitSound = KatanaHit,
        ImpactSound = KatanaHit,
        KnockBackOnNoDeath = true,
        KnockdownMod = 0.0,
        MaxDamage = {maxd},
        MaxHitcount = 3,
        MaxRange = 1.4,
        MinAngle = 0.8,
        MinDamage = {mind},
        MinRange = 0.61,
        MinimumSwingtime = 3.0,
        PushBackMod = 0.5,
        RunAnim = Run_Weapon2,
        SubCategory = Swinging,
        SwingAmountBeforeImpact = 0.02,
        SwingAnim = Bat,
        SwingSound = KatanaSwing,
        Swingtime = 3.0,
        Tags = base:ignorezombiedensity;base:hasmetal;base:fullblade;base:sharpenable,
        TreeDamage = 1,
        TwoHandWeapon = true,
        WeaponLength = 0.4,
        WeaponSprite = Katana,
        Sharpness = 1.0,
        OnBreak = OnBreak.Katana,
        Tooltip = Tooltip_item_KF_Weapon,
        Researchablerecipes = Forge_Crude_Shortsword_Blade;Forge_Crude_Sword_Blade;Forge_ShortSwordBlade;Forge_Sword_Blade;Forge_Straight_Razor,
    }}""",
}


def build_items():
    lines = ["module Base", "{"]
    stats = []  # pour le rapport / verification
    for metal, metal_disp, dmg_m, cond_m, weight_m in METALS:
        for (key, type_disp, blade_vanilla, weapon_vanilla, stock, charcoal, hammer_tag,
             pliers_tag, forge_time, forge_xp, skill_delta, w0, c0, maxd0, mind0, crit0) in WEAPONS:
            blade_id = f"KF_{metal}{blade_vanilla}"
            weapon_id = f"KF_{metal}{weapon_vanilla}"
            blade_weight = r1(w0 * weight_m)
            blade_cond = r0(c0 * cond_m)
            weapon_weight = r1(w0 * weight_m)
            weapon_cond = r0(c0 * cond_m)
            maxd = r1(maxd0 * dmg_m)
            mind = r1(mind0 * dmg_m)
            crit = r1(crit0 * dmg_m)

            lines.append(BLADE_TPL[key].format(
                id=blade_id, name=f"{metal_disp} {type_disp} Blade",
                weight=blade_weight, cond=blade_cond))
            lines.append("")
            lines.append(WEAPON_TPL[key].format(
                id=weapon_id, name=f"{metal_disp} {type_disp}",
                weight=weapon_weight, cond=weapon_cond, maxd=maxd, mind=mind, crit=crit))
            lines.append("")

            stats.append((metal, type_disp, mind, maxd, weapon_cond, crit, weapon_weight,
                          max(0, HEAVY_SKILL[metal] - skill_delta)))
    lines.append("}")
    ITEMS_OUT.write_text("\n".join(lines).replace("\n\n}", "\n}") + "\n", encoding="utf-8", newline="\n")
    return stats


def build_recipes():
    out = ["module Base", "{"]
    recipe_ids = []
    i18n = []
    blade_refs = []
    mapper_lines = []
    default_weapon_id = f"KF_{METALS[0][0]}{WEAPONS[0][3]}"
    for metal, metal_disp, dmg_m, cond_m, weight_m in METALS:
        for (key, type_disp, blade_vanilla, weapon_vanilla, stock, charcoal, hammer_tag,
             pliers_tag, forge_time, forge_xp, skill_delta, w0, c0, maxd0, mind0, crit0) in WEAPONS:
            blade_id = f"KF_{metal}{blade_vanilla}"
            weapon_id = f"KF_{metal}{weapon_vanilla}"
            recipe_id = f"KF_Forge_{metal}{key}Blade"
            skill = max(0, HEAVY_SKILL[metal] - skill_delta)
            recipe_ids.append(recipe_id)
            blade_refs.append(f"Base.{blade_id}")
            mapper_lines.append(f"            Base.{weapon_id} = Base.{blade_id},")
            out.append(f"""    craftRecipe {recipe_id}
    {{
        time = {forge_time},
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:{forge_xp},
        Tags = KnoxForgeAnvil;AdvancedForge,
        category = Blade,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_craft_KF_Blade,
        inputs
        {{
            item {charcoal} tags[base:charcoal],
            item 1 [Base.KF_{metal}{stock}],
            item 1 tags[{hammer_tag}] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[{pliers_tag}] mode:keep flags[Prop2;MayDegradeLight],
        }}
        outputs
        {{
            item 1 Base.{blade_id} flags[IsBlunt],
        }}
    }}""")
            out.append("")

    for metal, metal_disp, dmg_m, cond_m, weight_m in METALS:
        for (key, type_disp, blade_vanilla, weapon_vanilla, stock, charcoal, hammer_tag,
             pliers_tag, forge_time, forge_xp, skill_delta, w0, c0, maxd0, mind0, crit0) in WEAPONS:
            blade_id = f"KF_{metal}{blade_vanilla}"
            weapon_id = f"KF_{metal}{weapon_vanilla}"
            recipe_id = f"KF_Assemble_{metal}{key}"
            recipe_ids.append(recipe_id)
            i18n.append(f"Recipes|Recipe_{recipe_id}|{type_disp} ({metal_disp})|"
                        f"{WEAPON_FR[key]} ({METAL_FR[metal]})")
            out.append(f"""    craftRecipe {recipe_id}
    {{
        time = 100,
        category = Weaponry,
        Tags = AnySurfaceCraft,
        SkillRequired = Maintenance:1,
        timedAction = CraftWeapon1H,
        xpAward = Maintenance:1,
        Tooltip = Tooltip_craft_KF_AssembleBlade,
        inputs
        {{
            item 1 tags[base:hammer;base:clubhammer;base:mallet] mode:keep flags[Prop1;MayDegradeLight],
            item 1 [Base.{blade_id}] flags[Prop2;InheritCondition;InheritSharpness],
            item 1 [Base.SmallHandle],
        }}
        outputs
        {{
            item 1 Base.{weapon_id},
        }}
    }}""")
            out.append("")

    out.append("")
    out.append("}")
    RECIPES_OUT.write_text(kf_xp.rescale(kf_category.rebrand("\n".join(out).replace("\n\n}", "\n}"))) + "\n", encoding="utf-8", newline="\n")
    I18N_OUT.write_text("# Fragment i18n : assemblage des armes en alliage (genere).\n"
                        + "\n".join(i18n) + "\n", encoding="utf-8", newline="\n")
    return recipe_ids


def main():
    stats = build_items()
    recipe_ids = build_recipes()
    n_items = len(stats) * 2
    print(f"{n_items} items ecrits dans {ITEMS_OUT.relative_to(ROOT)}")
    print(f"{len(recipe_ids)} recettes ecrites dans {RECIPES_OUT.relative_to(ROOT)} : {' '.join(recipe_ids)}")
    print(f"{'Metal':14}{'Arme':12}{'MinDmg':8}{'MaxDmg':8}{'Cond':6}{'Crit':7}{'Poids':7}{'SkillForge':10}")
    for metal, type_disp, mind, maxd, cond, crit, weight, skill in stats:
        print(f"{metal:14}{type_disp:12}{mind:<8}{maxd:<8}{cond:<6}{crit:<7}{weight:<7}{skill:<10}")


if __name__ == "__main__":
    main()
