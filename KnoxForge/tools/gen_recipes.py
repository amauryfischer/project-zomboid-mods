#!/usr/bin/env python3
"""Genere media/scripts/recipes_knox_forge.txt depuis les tables ci-dessous.

Les recettes se branchent sur les stations vanilla via leur tag de CraftBench :
  PrimitiveFurnace  -> fourneaux I/II/III  (minerai -> lingot)
  Furnace           -> fourneaux II/III    (alliages)
  PrimitiveForge    -> forges I/II/III     (barres, outils, gemmes)
Les stations KF listent aussi ces tags vanilla dans leur composant CraftBench :
une recette taguee PrimitiveForge apparait donc a l'enclume KF comme a une forge
vanilla.

Le tag KnoxForgeFoundry n'appartient qu'a la fonderie du mod : rien d'autre, ni
vanilla ni KF, ne le declare. C'est la que va ce qu'un feu de pierres et
d'argile ne peut pas tenir en temperature — refractaires, aciers allies — et la
coulee en volume, qui rend a la fonderie l'investissement qu'elle demande. La
repartition suit les points de fusion reels : etain 232 C et bronze 950 C
restent a la forge, l'acier 1370 C et au-dela passent au four.
Les passerelles « lingot -> barre vanilla » sont ce qui rend les lames, tetes
d'outils et armures vanilla accessibles : ne pas les retirer.
Relancer apres toute modification ; ne jamais editer le .txt a la main.
"""
import pathlib

import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "Contents/mods/KnoxForge/42/media/scripts/recipes_knox_forge.txt"

TONGS = "            item 1 tags[base:tongs] mode:keep flags[MayDegradeLight],"
HAMMER_KEEP = "            item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],"
TONGS_P2 = "            item 1 tags[base:tongs] mode:keep flags[Prop2;MayDegradeLight],"

# Les deux paliers de chauffe. FURNACE_LOW est le feu de pierres et d'argile ;
# FOUNDRY n'est porte que par la fonderie Knox Forge.
FURNACE_LOW = "PrimitiveFurnace"
FOUNDRY = "KnoxForgeFoundry"

# La coulee chargee. Aucun CraftBench ne declare ce tag : ces recettes ne
# vivent que dans le composant CraftLogic de la fonderie, ou l'on charge, on
# lance, on s'en va, on revient chercher. Elles doublent les POURS sans les
# remplacer, parce que le champ `time` ne veut pas dire la meme chose des deux
# cotes : un CraftBench le compte en unites d'action (× 5 dans
# ISHandcraftAction:getDuration), un CraftLogic en secondes de jeu
# (CraftLogicSystem ajoute getGameSecondsPerTick a chaque tick). Une seule
# valeur ne peut pas servir les deux.
MELT = "KnoxForgeMelt"

# (id, skill, charbon, minerai, sortie, pinces, palier de chauffe)
# Le 6e champ dit si la recette exige des pinces : les metaux de base s'en
# passent, sinon la progression boucle (pinces -> enclume -> fer -> pinces).
SMELTS = [
    ("KF_Smelt_Iron", 0, "item 3 tags[base:charcoal],", "item 2 [Base.KF_IronOre;4:Base.IronOre],", "Base.IronIngot", False, FURNACE_LOW),
    ("KF_Smelt_Copper", 0, "item 3 tags[base:charcoal],", "item 2 [Base.KF_CopperOre;4:Base.CopperOre],", "Base.CopperIngot", False, FURNACE_LOW),
    ("KF_Smelt_Tin", 0, "item 3 tags[base:charcoal],", "item 2 [Base.KF_TinOre],", "Base.KF_TinIngot", False, FURNACE_LOW),
    ("KF_Smelt_Zinc", 0, "item 3 tags[base:charcoal],", "item 2 [Base.KF_ZincOre],", "Base.KF_ZincIngot", False, FURNACE_LOW),
    ("KF_Smelt_Lead", 0, "item 3 tags[base:charcoal],", "item 2 [Base.KF_LeadOre],", "Base.KF_LeadIngot", False, FURNACE_LOW),
    ("KF_Smelt_Nickel", 1, "item 4 tags[base:charcoal],", "item 2 [Base.KF_NickelOre],", "Base.KF_NickelIngot", True, FURNACE_LOW),
    ("KF_Smelt_Silver", 1, "item 4 tags[base:charcoal],", "item 2 [Base.KF_SilverOre],", "Base.KF_SilverIngot", True, FURNACE_LOW),
    ("KF_Smelt_Aluminum", 1, "item 4 tags[base:charcoal],", "item 2 [Base.KF_AluminumOre],", "Base.KF_AluminumIngot", True, FURNACE_LOW),
    ("KF_Smelt_Gold", 2, "item 4 tags[base:charcoal],", "item 2 [Base.KF_GoldOre],", "Base.KF_GoldIngot", True, FURNACE_LOW),
    # Titane 1668 C, tungstene 3422 C : hors de portee d'un foyer ouvert.
    ("KF_Smelt_Titanium", 4, "item 4 [Base.KF_Coal;Base.KF_CokedCoal],", "item 2 [Base.KF_TitaniumOre],", "Base.KF_TitaniumIngot", True, FOUNDRY),
    ("KF_Smelt_Tungsten", 6, "item 4 [Base.KF_CokedCoal],", "item 2 [Base.KF_TungstenOre],", "Base.KF_TungstenIngot", True, FOUNDRY),
]

# Coulee en volume : une seule chauffe traite ce qui prendrait quatre passes a
# la forge, avec un rendement superieur et du coke a la place du charbon. C'est
# ce qui paie la fonderie, sans ajouter un seul objet au mod.
# (id, skill, quantite entrante, source, coke, quantite sortante, sortie)
POURS = [
    ("KF_Pour_Iron", 2, 8, "Base.KF_IronOre;4:Base.IronOre", 6, 5, "Base.IronIngot"),
    ("KF_Pour_Copper", 2, 8, "Base.KF_CopperOre;4:Base.CopperOre", 6, 5, "Base.CopperIngot"),
]

# Les memes coulees, mais chargees dans la fonderie et laissees a elles-memes.
# Meme cout, meme rendement que la coulee surveillee : ce qui change est qu'on
# n'est plus devant. Le prix est le temps de jeu, compte en secondes.
#
# ⚠️ Exactement deux entrees par recette, jamais plus, jamais moins :
# ISWidgetCraftLogicInputControl apparie la case i du foyer avec l'entree i de
# la recette. Une troisieme entree (des pinces, par exemple) demanderait une
# troisieme case dans le composant Resources de la fonderie, sans quoi le
# panneau lit hors de la liste et ne s'ouvre plus.
# (id, skill, quantite entrante, source, coke, quantite sortante, sortie, secondes)
MELTS = [
    ("KF_Melt_Iron", 2, 8, "Base.KF_IronOre;4:Base.IronOre", 6, 5, "Base.IronIngot", 7200),
    ("KF_Melt_Copper", 2, 8, "Base.KF_CopperOre;4:Base.CopperOre", 6, 5, "Base.CopperIngot", 7200),
]

# Refonte de ferraille au bain, sans creuset : le jeu de base sait deja refondre
# la ferraille piece par piece, un creuset a chaque fois. La fonderie prend la
# benne entiere d'un coup.
#
# ⚠️ Les entrees sont nommees une a une, jamais par tag. Les tags base:smeltable*
# couvrent les quarts de barre et les chutes, et la chaine de l'enclume tire
# douze quarts d'un seul lingot : un bain qui les accepterait rendrait plus de
# metal qu'il n'en a coute, indefiniment. Tout ce qui figure ici a ete verifie
# comme introuvable autrement que dans le monde (fouille, butin, decoupe de pneu).
# (id, skill, quantite entrante, items acceptes, coke, quantite sortante, sortie)
REMELTS = [
    ("KF_Remelt_IronScrap", 3, 12, "Base.IronScrap;Base.ScrapMetal", 4, 2, "Base.IronIngot"),
    ("KF_Remelt_SteelScrap", 4, 12, "Base.SteelScrap", 4, 2, "Base.SteelIngot"),
    ("KF_Remelt_Heavy", 5, 4,
     "Base.Extinguisher;Base.Oxygen_Tank;Base.PropaneTank;Base.DumbBell;"
     "Base.CircularSawblade;Base.HeavyChainLink;Base.Bell", 6, 3, "Base.IronIngot"),
]

# (metal, skill, lingot, barre, demi, quart)
BAR_CHAINS = [
    ("Iron", 0, "Base.IronIngot", "Base.IronBar", "Base.IronBarHalf", "Base.IronBarQuarter"),
    ("Steel", 0, "Base.SteelIngot", "Base.SteelBar", "Base.SteelBarHalf", "Base.SteelBarQuarter"),
    ("Bronze", 1, "Base.KF_BronzeIngot", "Base.KF_BronzeBar", "Base.KF_BronzeBarHalf", "Base.KF_BronzeBarQuarter"),
    ("Titanium", 4, "Base.KF_TitaniumIngot", "Base.KF_TitaniumBar", "Base.KF_TitaniumBarHalf", "Base.KF_TitaniumBarQuarter"),
    ("Damascus", 6, "Base.KF_DamascusIngot", "Base.KF_DamascusBar", "Base.KF_DamascusBarHalf", "Base.KF_DamascusBarQuarter"),
    ("TungstenSteel", 7, "Base.KF_TungstenSteelIngot", "Base.KF_TungstenSteelBar", "Base.KF_TungstenSteelBarHalf", "Base.KF_TungstenSteelBarQuarter"),
    ("Stainless", 5, "Base.KF_StainlessIngot", "Base.KF_StainlessBar", "Base.KF_StainlessBarHalf", "Base.KF_StainlessBarQuarter"),
]

SKILL_BY_TIER = {0: 0, 1: 1, 2: 3, 3: 5, 4: 7}

# (recette, sortie, tier, lingots, manche)
# Palier 0 : le cuivre se martele a froid, sans pince — c'est lui qui les
# fournit. Le lingot est celui du jeu de base, que la forge produit deja.
TOOLS = [
    ("KF_Forge_CopperPickaxe", "Base.KF_CopperPickaxe", 0, ["item 2 [Base.CopperIngot],"], "Base.LongHandle"),
    ("KF_Forge_CopperAxe", "Base.KF_CopperAxe", 0, ["item 2 [Base.CopperIngot],"], "Base.LongHandle"),
    ("KF_Forge_CopperHammer", "Base.KF_CopperHammer", 0, ["item 2 [Base.CopperIngot],"], "Base.Handle"),
    ("KF_Forge_CopperChisel", "Base.KF_CopperChisel", 0, ["item 1 [Base.CopperIngot],"], None),
    ("KF_Forge_BronzePickaxe", "Base.KF_BronzePickaxe", 1, ["item 2 [Base.KF_BronzeIngot],"], "Base.LongHandle"),
    ("KF_Forge_IronPickaxe", "Base.KF_IronPickaxe", 1, ["item 2 [Base.IronIngot],"], "Base.LongHandle"),
    ("KF_Forge_SteelPickaxe", "Base.KF_SteelPickaxe", 2, ["item 2 [Base.SteelIngot],"], "Base.LongHandle"),
    ("KF_Forge_TitaniumPickaxe", "Base.KF_TitaniumPickaxe", 3, ["item 2 [Base.KF_TitaniumIngot],"], "Base.LongHandle"),
    ("KF_Forge_TungstenPickaxe", "Base.KF_TungstenPickaxe", 4, ["item 2 [Base.KF_TungstenSteelIngot],"], "Base.LongHandle"),
    ("KF_Forge_BronzeAxe", "Base.KF_BronzeAxe", 1, ["item 2 [Base.KF_BronzeIngot],"], "Base.LongHandle"),
    ("KF_Forge_IronAxe", "Base.KF_IronAxe", 1, ["item 2 [Base.IronIngot],"], "Base.LongHandle"),
    ("KF_Forge_SteelAxe", "Base.KF_SteelAxe", 2, ["item 2 [Base.SteelIngot],"], "Base.LongHandle"),
    ("KF_Forge_TitaniumAxe", "Base.KF_TitaniumAxe", 3, ["item 2 [Base.KF_TitaniumIngot],"], "Base.LongHandle"),
    ("KF_Forge_DamascusAxe", "Base.KF_DamascusAxe", 4, ["item 2 [Base.KF_DamascusIngot],"], "Base.LongHandle"),
    ("KF_Forge_TungstenAxe", "Base.KF_TungstenAxe", 4, ["item 2 [Base.KF_TungstenSteelIngot],"], "Base.LongHandle"),
    ("KF_Forge_BronzeHammer", "Base.KF_BronzeHammer", 1, ["item 2 [Base.KF_BronzeIngot],"], "Base.Handle"),
    ("KF_Forge_IronHammer", "Base.KF_IronHammer", 1, ["item 2 [Base.IronIngot],"], "Base.Handle"),
    ("KF_Forge_SteelHammer", "Base.KF_SteelHammer", 2, ["item 2 [Base.SteelIngot],"], "Base.Handle"),
    ("KF_Forge_TitaniumHammer", "Base.KF_TitaniumHammer", 3, ["item 2 [Base.KF_TitaniumIngot],"], "Base.Handle"),
    ("KF_Forge_MasterHammer", "Base.KF_MasterHammer", 4, ["item 2 [Base.KF_DamascusIngot],", "item 1 [Base.KF_ElectrumIngot],"], "Base.Handle"),
    ("KF_Forge_TungstenHammer", "Base.KF_TungstenHammer", 4, ["item 2 [Base.KF_TungstenSteelIngot],"], "Base.Handle"),
    ("KF_Forge_ProspectorHammer", "Base.KF_IronProspectorHammer", 1, ["item 1 [Base.IronIngot],"], "Base.Handle"),
    ("KF_Forge_BronzeChisel", "Base.KF_BronzeChisel", 1, ["item 1 [Base.KF_BronzeIngot],"], None),
    ("KF_Forge_IronChisel", "Base.KF_IronChisel", 1, ["item 1 [Base.IronIngot],"], None),
    ("KF_Forge_SteelChisel", "Base.KF_SteelChisel", 2, ["item 1 [Base.SteelIngot],"], None),
    ("KF_Forge_TitaniumChisel", "Base.KF_TitaniumChisel", 3, ["item 1 [Base.KF_TitaniumIngot],"], None),
    ("KF_Forge_TungstenChisel", "Base.KF_TungstenChisel", 4, ["item 1 [Base.KF_TungstenSteelIngot],"], None),
]

GEM_CUTS = [
    ("KF_Cut_Ruby", "Base.KF_RawRuby", "Base.Ruby", 2),
    ("KF_Cut_Sapphire", "Base.KF_RawSapphire", "Base.Sapphire", 2),
    ("KF_Cut_Emerald", "Base.KF_RawEmerald", "Base.Emerald", 3),
    ("KF_Cut_Diamond", "Base.KF_RawDiamond", "Base.Diamond", 4),
]

out = ["module Base", "{"]
count = {"A": 0, "B": 0, "D": 0, "E": 0, "F": 0}
recipe_ids = []


def emit(block, group):
    out.append(block.rstrip())
    out.append("")
    count[group] += 1


def recipe(rid, group, body):
    recipe_ids.append(rid)
    emit(f"    craftRecipe {rid}\n    {{\n{body}\n    }}", group)


# --- A. Outils de pierre -----------------------------------------------------
#
# Deux regimes, et la frontiere n'est pas arbitraire. Le marteau, le burin et
# la retaille se font a mains nues : ils fournissent les outils `mode:keep`
# qu'exigent six entites de construction et la pierre de taille du jeu de base,
# donc les mettre derriere l'atelier fermerait la boucle atelier <-> marteau.
# Les trois autres emmanchent une tete sur un manche : ce geste demande un plan
# de travail, elles visent l'atelier de fortune.
recipe("KF_CraftStonePickaxe", "A", """        time = 200,
        NeedToBeLearn = false,
        SkillRequired = Maintenance:0,
        xpAward = Maintenance:5,
        Tags = KnoxForgeWorkshop,
        category = Knapping,
        timedAction = CraftWeapon2H,
        Tooltip = Tooltip_craft_KF_StoneTool,
        inputs
        {
            item 1 [Base.TreeBranch2;Base.Plank;Base.LongHandle;Base.Handle] flags[Prop2;InheritCondition],
            item 2 [Base.Stone2] flags[Prop1],
            item 2 tags[base:simpleweaponbinding] flags[DontReplace],
        }
        outputs
        {
            item 1 Base.KF_StonePickaxe,
        }""")

recipe("KF_CraftStoneHammer", "A", """        time = 200,
        NeedToBeLearn = false,
        SkillRequired = Maintenance:0,
        xpAward = Maintenance:5,
        Tags = InHandCraft,
        category = Knapping,
        timedAction = CraftWeapon1H,
        Tooltip = Tooltip_craft_KF_StoneTool,
        inputs
        {
            item 1 [Base.TreeBranch2;Base.Plank;Base.LongHandle;Base.Handle] flags[Prop2;InheritCondition],
            item 1 [Base.Stone2] flags[Prop1],
            item 2 tags[base:simpleweaponbinding] flags[DontReplace],
        }
        outputs
        {
            item 1 Base.KF_StoneHammer,
        }""")

# La beche vanilla se taille au couteau et exige Menuiserie 4 : trop tard pour
# un joueur qui veut juste creuser du sable et se coudre un sac. Meme piece,
# meme recette, mais avec la pierre taillee qu'on a des le premier jour.
recipe("KF_CraftStoneSpade", "A", """        time = 250,
        NeedToBeLearn = false,
        SkillRequired = Maintenance:0,
        xpAward = Maintenance:5,
        Tags = KnoxForgeWorkshop,
        category = Knapping,
        timedAction = CraftWeapon2H,
        Tooltip = Tooltip_craft_KF_StoneSpade,
        inputs
        {
            item 1 tags[base:sharpknife;base:meatcleaver] mode:keep flags[Prop1;IsNotDull;MayDegradeLight],
            item 1 [Base.LargeBranch;Base.Plank] flags[Prop2;InheritCondition],
        }
        outputs
        {
            item 1 Base.SpadeWood,
        }""")

# Le premier outil du prospecteur, taille le jour ou on ramasse sa premiere
# pierre : sans lui, chercher un filon se resume a marcher au hasard.
recipe("KF_CraftStoneProspectorHammer", "A", """        time = 200,
        NeedToBeLearn = false,
        SkillRequired = Maintenance:0,
        xpAward = Maintenance:5,
        Tags = KnoxForgeWorkshop,
        category = Knapping,
        timedAction = CraftWeapon1H,
        Tooltip = Tooltip_craft_KF_Prospect,
        inputs
        {
            item 1 [Base.TreeBranch2;Base.Plank;Base.LongHandle;Base.Handle] flags[Prop2;InheritCondition],
            item 1 [Base.SharpedStone] flags[Prop1],
            item 2 tags[base:simpleweaponbinding] flags[DontReplace],
        }
        outputs
        {
            item 1 Base.KF_StoneProspectorHammer,
        }""")

recipe("KF_CraftStoneChisel", "A", """        time = 200,
        NeedToBeLearn = false,
        SkillRequired = Maintenance:0,
        xpAward = Maintenance:5,
        Tags = InHandCraft,
        category = Knapping,
        timedAction = HammerStoneStanding,
        Tooltip = Tooltip_craft_KF_StoneTool,
        inputs
        {
            item 2 [Base.SharpedStone] flags[Prop2],
            item 1 tags[base:hammerstone] mode:keep flags[Prop1;MayDegradeLight],
        }
        outputs
        {
            item 1 Base.KF_StoneChisel,
        }""")

# Premier rangement : une petite caisse liee a la ficelle, sans clou ni scie.
# OnCreate : la recette cree l'objet deplacable sans le ramassage vanilla,
# KnoxForge_Moveables.lua lui donne son image et sa tuile (ReadFromWorldSprite).
recipe("KF_CraftRusticCrate", "A", """        time = 300,
        NeedToBeLearn = false,
        SkillRequired = Woodwork:0,
        xpAward = Woodwork:15,
        OnCreate = KnoxForge.Moveables.onCreate,
        Tags = KnoxForgeWorkshop,
        category = Furniture,
        Tooltip = Tooltip_craft_KF_RusticCrate,
        inputs
        {
            item 8 [Base.TreeBranch2;Base.WoodenStick2],
            item 2 tags[base:simpleweaponbinding] flags[DontReplace],
        }
        outputs
        {
            item 1 Base.KF_RusticCrate,
        }""")

recipe("KF_CraftPlankCrate", "A", """        time = 400,
        NeedToBeLearn = false,
        SkillRequired = Woodwork:1,
        xpAward = Woodwork:25,
        OnCreate = KnoxForge.Moveables.onCreate,
        Tags = KnoxForgeWorkshop,
        category = Furniture,
        Tooltip = Tooltip_craft_KF_PlankCrate,
        inputs
        {
            item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],
            item 4 [Base.Plank],
            item 4 [Base.Nails],
        }
        outputs
        {
            item 1 Base.KF_PlankCrate,
        }""")

recipe("KF_CraftSheetMetalCrate", "A", """        time = 500,
        NeedToBeLearn = false,
        SkillRequired = Woodwork:2,
        xpAward = Woodwork:30,
        OnCreate = KnoxForge.Moveables.onCreate,
        Tags = KnoxForgeWorkshop,
        category = Furniture,
        Tooltip = Tooltip_craft_KF_SheetMetalCrate,
        inputs
        {
            item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],
            item 4 [Base.SheetMetal],
            item 2 [Base.IronBar],
            item 4 [Base.Nails],
        }
        outputs
        {
            item 1 Base.KF_SheetMetalCrate,
        }""")

# --- B. Fonte ----------------------------------------------------------------
for rid, skill, fuel, ore, result, needs_tongs, station in SMELTS:
    tongs_line = TONGS + "\n" if needs_tongs else ""
    recipe(rid, "B", f"""        time = 200,
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:10,
        AllowBatchCraft = true,
        Tags = {station},
        category = Metalworking,
        timedAction = Making_With_Kiln,
        Tooltip = Tooltip_craft_KF_Smelt,
        inputs
        {{
{tongs_line}            {fuel}
            {ore}
        }}
        outputs
        {{
            item 1 {result},
        }}""")

recipe("KF_MakeCoke", "B", f"""        time = 150,
        SkillRequired = Blacksmith:1,
        xpAward = Blacksmith:10,
        AllowBatchCraft = true,
        Tags = {FURNACE_LOW},
        category = Metalworking,
        timedAction = Making_With_Kiln,
        Tooltip = Tooltip_craft_KF_Smelt,
        inputs
        {{
            item 4 [Base.KF_Coal],
        }}
        outputs
        {{
            item 3 Base.KF_CokedCoal,
        }}""")

# --- E. Fonderie : coulee en volume ------------------------------------------
# Toutes ces recettes brulent du coke et non du charbon : c'est le seul
# combustible qui tient la temperature d'un bain, et il se cuit a la forge.
for rid, skill, qty_in, source, coke, qty_out, result in POURS:
    recipe(rid, "E", f"""        time = 600,
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:20,
        AllowBatchCraft = true,
        Tags = {FOUNDRY},
        category = Metalworking,
        timedAction = Making_With_Kiln,
        Tooltip = Tooltip_craft_KF_Pour,
        inputs
        {{
{TONGS}
            item {coke} [Base.KF_CokedCoal],
            item {qty_in} [{source}],
        }}
        outputs
        {{
            item {qty_out} {result},
        }}""")

for rid, skill, qty_in, accepted, coke, qty_out, result in REMELTS:
    recipe(rid, "E", f"""        time = 600,
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:20,
        AllowBatchCraft = true,
        Tags = {FOUNDRY},
        category = Metalworking,
        timedAction = Making_With_Kiln,
        Tooltip = Tooltip_craft_KF_Remelt,
        inputs
        {{
{TONGS}
            item {coke} [Base.KF_CokedCoal],
            item {qty_in} [{accepted}] mode:destroy flags[ItemCount;AllowDestroyedItem],
        }}
        outputs
        {{
            item {qty_out} {result},
        }}""")

# La fonderie boit deux fois plus vite qu'une forge : elle doit pouvoir cuire
# sa propre reserve, sinon son cout de fonctionnement la condamne.
recipe("KF_Coke_Batch", "E", f"""        time = 500,
        SkillRequired = Blacksmith:2,
        xpAward = Blacksmith:20,
        AllowBatchCraft = true,
        Tags = {FOUNDRY},
        category = Metalworking,
        timedAction = Making_With_Kiln,
        Tooltip = Tooltip_craft_KF_CokeBatch,
        inputs
        {{
            item 16 [Base.KF_Coal],
        }}
        outputs
        {{
            item 15 Base.KF_CokedCoal,
        }}""")

# --- D. Enclume : barres, outils, gemmes -------------------------------------
# Pas d'XP : le creuset refond les barres sans perte, la boucle serait infinie.
for metal, skill, ingot, bar, half, quarter in BAR_CHAINS:
    for prefix, source, qty, result in (("KF_Bars", ingot, 3, bar),
                                        ("KF_HalfBars", bar, 2, half),
                                        ("KF_QuarterBars", half, 2, quarter)):
        recipe(f"{prefix}_{metal}", "D", f"""        time = 300,
        SkillRequired = Blacksmith:{skill},
        AllowBatchCraft = true,
        Tags = PrimitiveForge,
        category = Metalworking,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_craft_KF_Bar,
        inputs
        {{
{HAMMER_KEEP}
{TONGS_P2}
            item 2 tags[base:charcoal],
            item 1 [{source}],
        }}
        outputs
        {{
            item {qty} {result},
        }}""")

for rid, result, tier, ingots, handle in TOOLS:
    ingot_block = "\n".join(f"            {line}" for line in ingots)
    handle_line = f"\n            item 1 [{handle}] flags[InheritCondition]," if handle else ""
    tongs_line = f"{TONGS_P2}\n" if tier >= 1 else ""
    recipe(rid, "D", f"""        time = 400,
        SkillRequired = Blacksmith:{SKILL_BY_TIER[tier]},
        xpAward = Blacksmith:20,
        Tags = PrimitiveForge,
        category = Tools,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_craft_KF_Tool,
        inputs
        {{
            item 1 tags[base:kfhammert{max(tier - 1, 0)}] mode:keep flags[Prop1;MayDegradeLight],
{tongs_line}            item 3 tags[base:charcoal],
{ingot_block}{handle_line}
        }}
        outputs
        {{
            item 1 {result},
        }}""")

# Les seules pinces qui ne demandent pas de pinces : sans elles, aucune recette
# qui en exige ne serait jamais accessible.
recipe("KF_Forge_Tongs", "D", f"""        time = 250,
        SkillRequired = Blacksmith:0,
        xpAward = Blacksmith:20,
        Tags = PrimitiveForge,
        category = Tools,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_craft_KF_Tool,
        inputs
        {{
{HAMMER_KEEP}
            item 2 tags[base:charcoal],
            item 1 [Base.CopperIngot;Base.KF_BronzeIngot;Base.IronBarQuarter],
        }}
        outputs
        {{
            item 1 Base.KF_Tongs,
        }}""")

for rid, raw, cut, skill in GEM_CUTS:
    recipe(rid, "D", f"""        time = 150,
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:20,
        AllowBatchCraft = true,
        Tags = PrimitiveForge,
        category = Masonry,
        timedAction = HammerStoneStanding,
        Tooltip = Tooltip_craft_KF_Gem,
        inputs
        {{
            item 1 tags[base:kfchisel] mode:keep flags[Prop1;MayDegradeLight],
            item 1 [{raw}] flags[Prop2],
        }}
        outputs
        {{
            item 1 {cut},
        }}""")

# --- F. Fonderie : la coulee qu'on charge et qu'on vient chercher ------------
# Pas de timedAction ni d'AllowBatchCraft : rien de tout cela n'est lu par un
# CraftLogic, qui n'a pas de barre de progression a jouer devant le joueur.
# overlayStyle est en revanche indispensable : sans lui le foyer garde le
# calque de chauffe et une coulee a mi-course afficherait des braises froides.
for rid, skill, qty_in, source, coke, qty_out, result, seconds in MELTS:
    recipe(rid, "F", f"""        time = {seconds},
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:20,
        Tags = {MELT},
        category = Metalworking,
        overlayStyle = KFMelt,
        Tooltip = Tooltip_craft_KF_Melt,
        inputs
        {{
            item {qty_in} [{source}],
            item {coke} [Base.KF_CokedCoal],
        }}
        outputs
        {{
            item {qty_out} {result},
        }}""")

out.append("}")
text = kf_xp.rescale(kf_category.rebrand("\n".join(out).replace("\n\n}", "\n}")))
OUT.write_text(text + "\n", encoding="utf-8", newline="\n")

print(f"{len(recipe_ids)} recettes ecrites dans {OUT.relative_to(ROOT)}")
print("  " + "  ".join(f"{g}={n}" for g, n in sorted(count.items())))
