#!/usr/bin/env python3
"""Genere media/scripts/recipes_kf_vehicle.txt : pieces mecaniques forgees.

Le jeu de base ne fabrique aucune pièce de véhicule — il ne fait que les
consommer pour en tirer des armes de fortune. Passé le premier hiver, une
épave n'est donc plus qu'un stock fini : quand le dernier disque de frein du
comté est usé, la voiture ne roule plus. Un forgeron équipé devrait pouvoir en
refaire.

Les trois variantes vanilla d'une pièce (1, 2, 3) correspondent à des gammes de
véhicules : elles servent ici de paliers de qualité, du fer brut jusqu'aux
alliages Knox Forge. La pièce produite reste l'item vanilla, donc elle se monte
sur n'importe quel véhicule sans code de compatibilité.

Relancer apres modification des tables ; ne jamais editer le .txt a la main.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/recipes_kf_vehicle.txt"
I18N = ROOT / "tools/i18n/vehicle.txt"

# famille vanilla, nom EN, nom FR, compétence, temps de base, matière travaillée
FAMILIES = [
    ("OldBrake", "Brake Disc", "Disque de frein", "Blacksmith", 700, "bar"),
    ("NormalBrake", "Brake Disc", "Disque de frein", "Blacksmith", 700, "bar"),
    ("ModernBrake", "Brake Disc", "Disque de frein", "Blacksmith", 800, "bar"),
    ("NormalSuspension", "Suspension", "Suspension", "Blacksmith", 800, "bar"),
    ("ModernSuspension", "Suspension", "Suspension", "Blacksmith", 900, "bar"),
    ("OldCarMuffler", "Muffler", "Silencieux", "MetalWelding", 600, "sheet"),
    ("NormalCarMuffler", "Muffler", "Silencieux", "MetalWelding", 600, "sheet"),
    ("ModernCarMuffler", "Muffler", "Silencieux", "MetalWelding", 700, "sheet"),
    ("SmallGasTank", "Fuel Tank", "Réservoir d'essence", "MetalWelding", 700, "sheet"),
    ("NormalGasTank", "Fuel Tank", "Réservoir d'essence", "MetalWelding", 800, "sheet"),
    ("BigGasTank", "Fuel Tank", "Réservoir d'essence", "MetalWelding", 900, "sheet"),
]

GAMME_EN = {"Old": "Old", "Normal": "Standard", "Modern": "Modern",
            "Small": "Small", "Big": "Large"}
GAMME_FR = {"Old": "ancien", "Normal": "standard", "Modern": "moderne",
            "Small": "petit", "Big": "grand"}

TIER_EN = {1: "Basic", 2: "Reinforced", 3: "High-Performance"}
TIER_FR = {1: "basique", 2: "renforcé", 3: "haute performance"}

# palier -> (quantité, item), par matière travaillée
STOCK = {
    "bar": {1: (1, "Base.IronBar"), 2: (1, "Base.SteelBar;Base.KF_StainlessBar"),
            3: (1, "Base.KF_TitaniumBar;Base.KF_TungstenSteelBar")},
    "sheet": {1: (2, "Base.SheetMetal"), 2: (3, "Base.SheetMetal"),
              3: (2, "Base.KF_TitaniumSheet;Base.KF_StainlessSheet")},
}

SKILL_LEVEL = {"Blacksmith": {1: 3, 2: 5, 3: 8},
               "MetalWelding": {1: 3, 2: 5, 3: 7}}

# Un outil à main se refait sans gamme ni palier : il n'a qu'une seule recette.
TOOLS = [
    ("Jack", "Car Jack", "Cric", 5, 400, 1, "Base.SteelBar;Base.KF_StainlessBar"),
    ("LugWrench", "Lug Wrench", "Clé en croix", 3, 300, 1, "Base.SteelBar;Base.KF_TitaniumBar"),
    ("TirePump", "Tire Pump", "Pompe à pneu", 4, 400, 1, "Base.SheetMetal"),
]


def split_family(name):
    for prefix in ("Old", "Normal", "Modern", "Small", "Big"):
        if name.startswith(prefix):
            return prefix, name[len(prefix):]
    raise SystemExit("gen_kf_vehicle : gamme inconnue pour %s" % name)


def forge_block(recipe_id, part_id, skill, level, time, xp, qty, stock):
    return f"""    craftRecipe {recipe_id}
    {{
        time = {time},
        SkillRequired = {skill}:{level},
        xpAward = {skill}:{xp},
        Tags = KnoxForgeAnvil;Forge,
        category = Metalworking,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_craft_KF_VehiclePart,
        inputs
        {{
            item 6 tags[base:charcoal],
            item {qty} [{stock}],
            item 1 tags[base:smithinghammer;base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:tongs] mode:keep flags[Prop2;MayDegradeLight],
        }}
        outputs
        {{
            item 1 Base.{part_id},
        }}
    }}"""


def weld_block(recipe_id, part_id, skill, level, time, xp, qty, stock):
    return f"""    craftRecipe {recipe_id}
    {{
        time = {time},
        SkillRequired = {skill}:{level},
        xpAward = {skill}:{xp},
        Tags = AnySurfaceCraft,
        category = Welding,
        timedAction = Welding_Surface,
        Tooltip = Tooltip_craft_KF_VehiclePart,
        inputs
        {{
            item 1 [Base.BlowTorch] mode:keep flags[Prop1],
            item 2 [Base.WeldingRods],
            item {qty} [{stock}],
        }}
        outputs
        {{
            item 1 Base.{part_id},
        }}
    }}"""


def main():
    out = ["module Base", "{"]
    i18n = ["# Fragment i18n : pieces mecaniques forgees (tools/gen_kf_vehicle.py)."]
    count = 0

    for family, part_en, part_fr, skill, base_time, shape in FAMILIES:
        gamme, _ = split_family(family)
        for tier in (1, 2, 3):
            part_id = f"{family}{tier}"
            recipe_id = f"KF_Vehicle_{part_id}"
            level = SKILL_LEVEL[skill][tier]
            qty, stock = STOCK[shape][tier]
            block = forge_block if shape == "bar" else weld_block
            out.append(block(recipe_id, part_id, skill, level,
                             base_time + 100 * tier, 30 * tier, qty, stock))
            out.append("")
            i18n.append(
                f"Recipes|Recipe_{recipe_id}|{part_en}, {GAMME_EN[gamme]} ({TIER_EN[tier]})|"
                f"{part_fr} {GAMME_FR[gamme]} ({TIER_FR[tier]})")
            count += 1

    for part_id, tool_en, tool_fr, level, time, qty, stock in TOOLS:
        recipe_id = f"KF_Vehicle_{part_id}"
        shape = "bar" if "Bar" in stock else "sheet"
        block = forge_block if shape == "bar" else weld_block
        skill = "Blacksmith" if shape == "bar" else "MetalWelding"
        out.append(block(recipe_id, part_id, skill, level, time, 30, qty, stock))
        out.append("")
        i18n.append(f"Recipes|Recipe_{recipe_id}|{tool_en}|{tool_fr}")
        count += 1

    i18n.append("Tooltip|Tooltip_craft_KF_VehiclePart|"
                "Forge a working vehicle part. It fits any vehicle that accepts the "
                "vanilla part of the same grade.|"
                "Forger une pièce de véhicule fonctionnelle. Elle se monte sur tout "
                "véhicule acceptant la pièce d'origine de même gamme.")

    out.append("}")
    OUT.write_text(kf_xp.rescale(kf_category.rebrand("\n".join(out).replace("\n\n}", "\n}"))) + "\n",
                   encoding="utf-8", newline="\n")
    I18N.write_text("\n".join(i18n) + "\n", encoding="utf-8", newline="\n")
    print(f"{count} recettes ecrites dans {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
