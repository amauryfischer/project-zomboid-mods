#!/usr/bin/env python3
"""Genere media/scripts/recipes_kf_repair.txt : remise a neuf des outils Knox Forge.

Les outils KF portent deja les tags vanilla de reparation de fortune
(base:repairwithtape, base:repairwithglue) : du ruban sur une pioche, ca marche.
Mais rien ne permettait de la remettre vraiment a neuf alors qu'on a une enclume
et du metal. Ces deux recettes consomment l'outil abime et en rendent un intact,
ce qui donne aussi une raison de garder du stock de barres apres s'etre equipe.

Un seul itemMapper identite couvre toute une famille : une recette, dix-neuf
outils, au lieu de dix-neuf recettes a maintenir.

Relancer apres modification des tables ; ne jamais editer le .txt a la main.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ITEMS = ROOT / "Contents/mods/KnoxForge/42/media/scripts/items_knox_forge.txt"
OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/recipes_kf_repair.txt"
I18N = ROOT / "tools/i18n/repair.txt"

# Les outils de pierre se retaillent a mains nues ; les autres repassent au feu.
STONE_TOOLS = {"KF_StonePickaxe", "KF_StoneHammer", "KF_StoneChisel"}

# Tags de famille : tout outil KF porte le tag de palier 0 de sa famille.
FAMILY_TAGS = "base:kfpickaxet0;base:kfaxet0;base:kfhammert0;base:kfchisel"


def repairable_tools():
    """Les items KF qui s'usent, separes selon qu'ils contiennent du metal."""
    text = ITEMS.read_text(encoding="utf-8")
    stone, metal = [], []
    for m in re.finditer(r"item (KF_\w+)\s*\{(.*?)\n    \}", text, re.S):
        name, body = m.group(1), m.group(2)
        if "ConditionMax" not in body:
            continue
        (stone if name in STONE_TOOLS else metal).append(name)
    return sorted(stone), sorted(metal)


def mapper_block(tools, name):
    lines = "\n".join(f"            Base.{t} = Base.{t}," for t in tools)
    return f"""        itemMapper {name}
        {{
{lines}
            default = Base.{tools[0]},
        }}"""


def metal_recipe(tools):
    return f"""    craftRecipe KF_Reforge_MetalTool
    {{
        time = 600,
        SkillRequired = Blacksmith:2,
        xpAward = Blacksmith:20,
        Tags = KnoxForgeAnvil;PrimitiveForge,
        category = Repair,
        timedAction = HammerMetalStanding,
        AllowBatchCraft = false,
        Tooltip = Tooltip_craft_KF_Reforge,
        inputs
        {{
            item 3 tags[base:charcoal],
            item 1 tags[base:barstockquarter],
            item 1 tags[{FAMILY_TAGS}] flags[Prop2;IsDamaged] mappers[ReforgeMapper],
            item 1 tags[base:smithinghammer;base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],
        }}
        outputs
        {{
            item 1 mapper:ReforgeMapper,
        }}
{mapper_block(tools, "ReforgeMapper")}
    }}"""


def stone_recipe(tools):
    return f"""    craftRecipe KF_Reknap_StoneTool
    {{
        time = 300,
        xpAward = Masonry:10,
        Tags = InHandCraft,
        category = Knapping,
        timedAction = Making,
        AllowBatchCraft = false,
        Tooltip = Tooltip_craft_KF_Reknap,
        inputs
        {{
            item 2 [Base.Stone2],
            item 1 [Base.SharpedStone],
            item 1 tags[{FAMILY_TAGS}] flags[Prop2;IsDamaged] mappers[ReknapMapper],
        }}
        outputs
        {{
            item 1 mapper:ReknapMapper,
        }}
{mapper_block(tools, "ReknapMapper")}
    }}"""


def main():
    stone, metal = repairable_tools()
    if not stone or not metal:
        raise SystemExit("gen_kf_repair: aucun outil reparable trouve dans items_knox_forge.txt")

    blocks = ["module Base", "{", metal_recipe(metal), "", stone_recipe(stone), "", "}"]
    OUT.write_text(kf_xp.rescale(kf_category.rebrand("\n".join(blocks).replace("\n\n}", "\n}"))) + "\n",
                   encoding="utf-8", newline="\n")

    I18N.write_text("\n".join([
        "# Remise a neuf des outils : l'outil abime entre, un outil intact sort.",
        "Recipes|Recipe_KF_Reforge_MetalTool|Tool (Reforge)|Outil (reforge)",
        "Recipes|Recipe_KF_Reknap_StoneTool|Stone Tool (Reknap)|Outil de pierre (retaille)",
        "Tooltip|Tooltip_craft_KF_Reforge|Melt a worn Knox Forge tool back into shape at the anvil. Costs bar stock and charcoal, and returns it as new.|Remettre en forme un outil Knox Forge usé sur l'enclume. Coûte du stock de barre et du charbon, et le rend comme neuf.",
        "Tooltip|Tooltip_craft_KF_Reknap|Rework a worn stone tool with fresh stone. No forge needed.|Retravailler un outil de pierre usé avec de la pierre fraîche. Aucune forge nécessaire.",
    ]) + "\n", encoding="utf-8", newline="\n")

    print(f"2 recettes ecrites dans {OUT.relative_to(ROOT)}")
    print(f"  metal : {len(metal)} outils -> {', '.join(metal[:4])}...")
    print(f"  pierre : {len(stone)} outils -> {', '.join(stone)}")


if __name__ == "__main__":
    main()
