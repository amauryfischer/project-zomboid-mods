#!/usr/bin/env python3
"""Genere media/scripts/recipes_kf_outlets.txt : les debouches des metaux qui
n'en avaient aucun.

Cinq alliages (aluminium, inox, cupronickel, maillechort, etain-plomb) et le
soufre se fabriquaient sans que rien ne les consomme : tools/check_progression.py
les signalait comme impasses. Chaque recette ici produit un objet vanilla
existant plutot qu'un nouvel item, pour brancher nos metaux sur l'economie du
jeu au lieu de la dupliquer. Le choix des sorties suit les proprietes reelles du
metal : l'aluminium ne rouille pas et se porte, l'inox coupe, le maillechort
imite l'argent, l'etain-plomb fond bas et fait de la vaisselle.

Relancer apres modification de la table ; ne jamais editer le .txt a la main.
"""
import pathlib

import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/recipes_kf_outlets.txt"
OUT_ITEMS = ROOT / "Contents/mods/KnoxForge/42/media/scripts/items_kf_outlets.txt"
I18N = ROOT / "tools/i18n/outlets.txt"

ANVIL_TAGS = "KnoxForgeAnvil;PrimitiveForge"
FURNACE_TAGS = "KnoxForgeFurnace;PrimitiveFurnace"

# id recette, lingot consomme, nombre, sortie vanilla, nombre, skill, temps,
# xp, nom EN, nom FR
OUTLETS = [
    # Aluminium : leger et inoxydable, il va aux contenants qu'on porte.
    ("KF_Cast_AluminumCanteen", "KF_AluminumIngot", 1, "Base.Canteen", 1, 2, 400, 20,
     "Canteen (Aluminum)", "Gourde (aluminium)"),
    ("KF_Cast_AluminumSaucepan", "KF_AluminumIngot", 1, "Base.Saucepan", 1, 1, 350, 15,
     "Saucepan (Aluminum)", "Casserole (aluminium)"),
    ("KF_Cast_AluminumBakingPan", "KF_AluminumIngot", 1, "Base.BakingPan", 1, 1, 350, 15,
     "Baking Pan (Aluminum)", "Plat à four (aluminium)"),
    ("KF_Cast_AluminumBucket", "KF_AluminumIngot", 2, "Base.Bucket", 1, 3, 600, 30,
     "Bucket (Aluminum)", "Seau (aluminium)"),

    # Inox : il coupe et ne rouille pas, donc couverts et ustensiles de cuisson.
    ("KF_Forge_StainlessKnives", "KF_StainlessIngot", 1, "Base.ButterKnife", 4, 3, 450, 25,
     "Table Knives (Stainless Steel)", "Couteaux de table (inox)"),
    ("KF_Forge_StainlessKettle", "KF_StainlessIngot", 1, "Base.Kettle", 1, 4, 550, 30,
     "Kettle (Stainless Steel)", "Bouilloire (inox)"),
    ("KF_Forge_StainlessPot", "KF_StainlessIngot", 1, "Base.Pot", 1, 4, 550, 30,
     "Cooking Pot (Stainless Steel)", "Marmite (inox)"),

    # Cupronickel : l'alliage des pieces et de la coutellerie de service.
    ("KF_Forge_CupronickelGoblet", "KF_CupronickelIngot", 1, "Base.Goblet", 1, 2, 400, 20,
     "Goblet (Cupronickel)", "Gobelet (cupronickel)"),
    ("KF_Forge_CupronickelLadle", "KF_CupronickelIngot", 1, "Base.Ladle", 2, 3, 400, 25,
     "Ladles (Cupronickel)", "Louches (cupronickel)"),
    ("KF_Forge_CupronickelWhisk", "KF_CupronickelIngot", 1, "Base.Whisk", 2, 3, 400, 25,
     "Whisks (Cupronickel)", "Fouets (cupronickel)"),

    # Maillechort : il imite l'argent, donc l'argenterie.
    ("KF_Forge_NickelSilverSpoons", "KF_NickelSilverIngot", 1, "Base.Spoon_Silver", 4, 4, 500, 30,
     "Spoons (Nickel Silver)", "Cuillères (maillechort)"),
    ("KF_Forge_NickelSilverForks", "KF_NickelSilverIngot", 1, "Base.Fork_Silver", 4, 4, 500, 30,
     "Forks (Nickel Silver)", "Fourchettes (maillechort)"),
    ("KF_Forge_NickelSilverGoblet", "KF_NickelSilverIngot", 1, "Base.Goblet_Silver", 1, 5, 600, 35,
     "Goblet (Nickel Silver)", "Gobelet (maillechort)"),

    # Etain-plomb : point de fusion bas, coule facilement, vaisselle de table.
    ("KF_Cast_PewterGoblet", "KF_PewterIngot", 1, "Base.Goblet", 1, 1, 300, 15,
     "Goblet (Pewter)", "Gobelet (étain-plomb)"),
    ("KF_Cast_PewterPlates", "KF_PewterIngot", 1, "Base.Plate", 2, 1, 300, 15,
     "Plates (Pewter)", "Assiettes (étain-plomb)"),
    ("KF_Cast_PewterBowls", "KF_PewterIngot", 1, "Base.Bowl", 2, 1, 300, 15,
     "Bowls (Pewter)", "Bols (étain-plomb)"),
]

# Le creuset ceramique. Le jeu de base sait deja refondre la ferraille — dix-huit
# recettes ExtractIron*/ExtractSteel* taguees PrimitiveFurnace, donc visibles sur
# notre forge — mais toutes reclament un creuset, qui demande un tour de potier
# pour le faconner et un four de potier pour le cuire. Deux stations entieres
# pour un pot en argile. On facconne le creuset a la main et on le cuit dans la
# forge, qui monte de toute facon a la temperature voulue : la refonte de
# ferraille s'ouvre alors sans dupliquer une seule des dix-huit recettes.
CRUCIBLES = [
    ("KF_Shape_Crucible", "Base.CeramicCrucibleUnfired",
     "Large Crucible (Unfired)", "Grand creuset (cru)"),
    ("KF_Shape_CrucibleSmall", "Base.CeramicCrucibleSmallUnfired",
     "Small Crucible (Unfired)", "Petit creuset (cru)"),
]
FIRING = [
    ("KF_Fire_Crucible", "Base.CeramicCrucibleUnfired", "Base.CeramicCrucible",
     "Large Crucible (Fired)", "Grand creuset (cuit)"),
    ("KF_Fire_CrucibleSmall", "Base.CeramicCrucibleSmallUnfired", "Base.CeramicCrucibleSmall",
     "Small Crucible (Fired)", "Petit creuset (cuit)"),
]


# Debiter un lingot en chutes : le seul pont entre la chaine miniere et les
# recettes vanilla du forgeron, qui reclament toutes IronChunk/IronScrap et
# jamais un lingot. Sans lui, miner du fer ne donne pas un clou.
SMITHING_HAMMER = "base:smithinghammer;base:ballpeenhammer"
ANY_HAMMER = "base:hammer;base:clubhammer"
SCRAP = [
    ("KF_Cut_IronChunks", "Base.IronIngot", 1, "Base.IronChunk", 3, 1, 350, 15, SMITHING_HAMMER,
     "Iron Chunks (Cut)", "Chutes de fer (débitage)"),
    ("KF_Cut_SteelChunks", "Base.SteelIngot", 1, "Base.SteelChunk", 3, 3, 400, 20, SMITHING_HAMMER,
     "Steel Chunks (Cut)", "Chutes d'acier (débitage)"),
    # Quatre chutes font une tole : le lingot rejoint la chaine vanilla du
    # cuivre (casserole, bouilloire, tasse, masque, lanterne) au marteau
    # ordinaire, comme Forge_Copper_Sheet.
    ("KF_Cut_CopperScrap", "Base.CopperIngot", 1, "Base.CopperScrap", 4, 0, 300, 15, ANY_HAMMER,
     "Copper Scrap (Cut)", "Chutes de cuivre (débitage)"),
]


# Le soufre part au four, pas a l'enclume : on le broie avec du charbon, on ne
# le martele pas. Seule source de poudre en dehors du demontage de munitions.
POWDER = ("KF_Grind_BlackPowder", "KF_SulfurChunk", 2, "Base.GunPowder", 2, 3, 500, 30,
          "Black Powder", "Poudre noire")


def anvil_recipe(rid, ingot, qty_in, out_item, qty_out, skill, time, xp):
    return f"""    craftRecipe {rid}
    {{
        time = {time},
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:{xp},
        Tags = {ANVIL_TAGS},
        category = Cookware,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_craft_KF_Outlet,
        inputs
        {{
            item 2 tags[base:charcoal],
            item {qty_in} [Base.{ingot}],
            item 1 tags[base:smithinghammer;base:ballpeenhammer] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop2;MayDegradeLight],
        }}
        outputs
        {{
            item {qty_out} {out_item},
        }}
    }}"""


def shape_crucible(rid, out_item):
    """Meme cout que le tour de potier vanilla, sans le tour."""
    return f"""    craftRecipe {rid}
    {{
        time = 300,
        SkillRequired = Pottery:1,
        xpAward = Pottery:15,
        Tags = AnySurfaceCraft,
        category = Pottery,
        timedAction = Making,
        Tooltip = Tooltip_craft_KF_Crucible,
        inputs
        {{
            item 2 [Base.Clay],
            item 1 [Base.Sandbag;Base.Gravelbag],
        }}
        outputs
        {{
            item 1 {out_item},
        }}
    }}"""


def fire_crucible(rid, source, out_item):
    return f"""    craftRecipe {rid}
    {{
        time = 400,
        xpAward = Pottery:20,
        Tags = {FURNACE_TAGS},
        category = Pottery,
        timedAction = Make_With_Brick_Low,
        Tooltip = Tooltip_craft_KF_CrucibleFire,
        inputs
        {{
            item 1 [{source}],
            item 2 tags[base:charcoal],
            item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop1;MayDegradeLight],
        }}
        outputs
        {{
            item 1 {out_item},
        }}
    }}"""


def scrap_recipe(rid, source, qty_in, out_item, qty_out, skill, time, xp, hammer):
    """Le lingot vient du mod ou du vanilla : on l'ecrit en toutes lettres."""
    return f"""    craftRecipe {rid}
    {{
        time = {time},
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:{xp},
        Tags = {ANVIL_TAGS},
        category = Metalworking,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_craft_KF_Scrap,
        inputs
        {{
            item 2 tags[base:charcoal],
            item {qty_in} [{source}],
            item 1 tags[{hammer}] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop2;MayDegradeLight],
        }}
        outputs
        {{
            item {qty_out} {out_item},
        }}
    }}"""


def powder_recipe():
    rid, ingot, qty_in, out_item, qty_out, skill, time, xp, _, _ = POWDER
    return f"""    craftRecipe {rid}
    {{
        time = {time},
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:{xp},
        Tags = {FURNACE_TAGS},
        category = Packing,
        timedAction = Make_With_Brick_Low,
        Tooltip = Tooltip_craft_KF_Powder,
        inputs
        {{
            item {qty_in} [Base.{ingot}],
            item 2 tags[base:charcoal],
            item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop1;MayDegradeLight],
        }}
        outputs
        {{
            item {qty_out} {out_item} flags[HasOneUse],
        }}
    }}"""


def sheet_sack_recipe():
    """Un sac a creuser, cousu dans un drap.

    Le vanilla sait deja coudre un sac (SewSack), mais depuis une piece de
    toile qui ne se tisse qu'au metier a tisser a partir de chanvre cultive :
    trois recoltes avant de pouvoir remplir un seul sac de sable. Un drap se
    trouve sur chaque lit de la carte, et c'est tout ce que demande celle-ci.
    """
    return """    craftRecipe KF_Sew_SheetSack
    {
        time = 150,
        xpAward = Tailoring:8,
        Tags = AnySurfaceCraft,
        category = Tailoring,
        timedAction = SewingCloth,
        AllowBatchCraft = true,
        Tooltip = Tooltip_craft_KF_SheetSack,
        inputs
        {
            item 1 tags[base:sewingneedle] mode:keep flags[Prop2],
            item 1 [Base.Sheet],
            item 1 tags[base:thread;base:twine],
        }
        outputs
        {
            item 1 Base.EmptySandbag,
        }
    }"""


def diamond_whetstone():
    """Une pierre a aiguiser au diamant, et l'objet qui la porte.

    Le jeu de base affute avec trois recettes qui prennent toutes
    « tags[base:whetstone] mode:keep » : un objet du mod portant ce tag y entre
    sans qu'on redefinisse la moindre recette vanilla, et sert du meme coup les
    huit recettes de forge qui reclament une pierre ou une lime. Ce que le tag
    apporte n'est pas un meilleur affutage — le code de l'affutage est en Java
    et ne lit pas l'outil — mais une duree de vie : ConditionMax 60 contre 20
    pour la pierre du jeu, 5 pour la pierre grossiere.

    C'est le second debouche des gemmes, apres les sertissages : le diamant
    taille ne servait a rien, ni dans le jeu de base ni dans aucun mod.
    """
    item = """    item KF_DiamondWhetstone
    {
        DisplayCategory = ToolWeapon,
        ItemType = base:normal,
        DisplayName = Diamond Whetstone,
        Weight = 0.4,
        Icon = Whetstone2,
        ConditionMax = 60,
        ConditionLowerChanceOneIn = 25,
        WorldStaticModel = Whetstone,
        Tags = base:whetstone;base:showcondition,
        Tooltip = Tooltip_item_KF_DiamondWhetstone,
    }"""
    recipe = """    craftRecipe KF_Craft_DiamondWhetstone
    {
        time = 300,
        SkillRequired = Blacksmith:6,
        xpAward = Blacksmith:140,
        Tags = KnoxForgeAnvil;PrimitiveForge,
        category = Tools,
        timedAction = HammerStoneStanding,
        Tooltip = Tooltip_item_KF_DiamondWhetstone,
        inputs
        {
            item 1 tags[base:kfchisel] mode:keep flags[Prop1;MayDegradeLight],
            item 1 [Base.Diamond] flags[Prop2],
            item 1 [Base.Whetstone;Base.CrudeWhetstone],
        }
        outputs
        {
            item 1 Base.KF_DiamondWhetstone,
        }
    }"""
    return item, recipe


def main():
    blocks = ["module Base", "{"]
    i18n = ["# Debouches des metaux sans usage : sorties vanilla, pas de nouvel item."]

    for rid, ingot, qi, out_item, qo, skill, time, xp, en, fr in OUTLETS:
        blocks.append(anvil_recipe(rid, ingot, qi, out_item, qo, skill, time, xp))
        blocks.append("")
        i18n.append(f"Recipes|Recipe_{rid}|{en}|{fr}")

    for rid, out_item, en, fr in CRUCIBLES:
        blocks.append(shape_crucible(rid, out_item))
        blocks.append("")
        i18n.append(f"Recipes|Recipe_{rid}|{en}|{fr}")

    for rid, source, out_item, en, fr in FIRING:
        blocks.append(fire_crucible(rid, source, out_item))
        blocks.append("")
        i18n.append(f"Recipes|Recipe_{rid}|{en}|{fr}")

    for rid, source, qi, out_item, qo, skill, time, xp, hammer, en, fr in SCRAP:
        blocks.append(scrap_recipe(rid, source, qi, out_item, qo, skill, time, xp, hammer))
        blocks.append("")
        i18n.append(f"Recipes|Recipe_{rid}|{en}|{fr}")

    blocks.append(sheet_sack_recipe())
    blocks.append("")
    i18n.append("Recipes|Recipe_KF_Sew_SheetSack|Sack (from a sheet)|Sac (dans un drap)")
    i18n.append("Tooltip|Tooltip_craft_KF_SheetSack|"
                "Sew a bed sheet into a digging sack. Needle and thread, nothing else. "
                "With a spade in hand, right-click sand, dirt, gravel or clay to fill it.|"
                "Coudre un drap en sac à creuser. Aiguille et fil, rien d'autre. "
                "Une bêche en main, clic droit sur du sable, de la terre, du gravier ou de l'argile.")

    blocks.append(powder_recipe())
    blocks.append("")
    i18n.append(f"Recipes|Recipe_{POWDER[0]}|{POWDER[8]}|{POWDER[9]}")

    whet_item, whet_recipe = diamond_whetstone()
    blocks.append(whet_recipe)
    blocks.append("")
    i18n.append("Recipes|Recipe_KF_Craft_DiamondWhetstone|"
                "Diamond Whetstone|Pierre à aiguiser diamantée")
    i18n.append("ItemName|ItemName_Base.KF_DiamondWhetstone|"
                "Diamond Whetstone|Pierre à aiguiser diamantée")
    i18n.append("Tooltip|Tooltip_item_KF_DiamondWhetstone|"
                "Diamond grit bonded to a stone block. It sharpens exactly like any "
                "other whetstone, and outlasts three of them.|"
                "De la poudre de diamant liée à un bloc de pierre. Elle affûte comme "
                "n'importe quelle autre pierre, et en vaut trois à l'usage.")

    i18n.append("Tooltip|Tooltip_craft_KF_Crucible|Shape a crucible by hand. The pottery wheel makes finer ones; this one only has to hold molten metal.|Façonner un creuset à la main. Le tour de potier en fait de plus fins ; celui-ci n'a qu'à tenir du métal en fusion. Le sable se creuse à la bêche, un sac vide en main : cousez-en un dans un drap.")
    i18n.append("Tooltip|Tooltip_craft_KF_CrucibleFire|Fire a crucible in the forge instead of a kiln. It opens the game's own scrap-melting recipes, which all demand one.|Cuire un creuset dans la forge plutôt qu'au four de potier. Il ouvre les recettes de refonte de ferraille du jeu, qui en réclament toutes un.")
    i18n.append("Tooltip|Tooltip_craft_KF_Scrap|Cut an ingot into chunks. Vanilla blacksmithing recipes, nails included, ask for chunks and never for ingots.|Débiter un lingot en chutes. Les recettes de forge du jeu, clous compris, réclament des chutes et jamais des lingots.")
    i18n.append("Tooltip|Tooltip_craft_KF_Outlet|Work an alloy that has no other use into something the world already knows.|Travailler un alliage sans autre usage pour en faire un objet que le monde connait deja.")
    i18n.append("Tooltip|Tooltip_craft_KF_Powder|Grind sulfur with charcoal into black powder. The only source that does not cost you a cartridge.|Broyer du soufre avec du charbon pour obtenir de la poudre noire. La seule source qui ne coute pas une cartouche.")

    blocks.append("}")
    OUT_ITEMS.write_text(
        "module Base\n{\n" + whet_item + "\n}\n", encoding="utf-8", newline="\n")
    OUT.write_text(kf_xp.rescale(kf_category.rebrand("\n".join(blocks).replace("\n\n}", "\n}"))) + "\n",
                   encoding="utf-8", newline="\n")
    I18N.write_text("\n".join(i18n) + "\n", encoding="utf-8", newline="\n")

    print(f"{len(OUTLETS) + len(SCRAP) + len(CRUCIBLES) + len(FIRING) + 1} recettes ecrites dans {OUT.relative_to(ROOT)}")
    print(f"  1 item ecrit dans {OUT_ITEMS.relative_to(ROOT)}")
    print(f"fragment de traduction : {I18N.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
