#!/usr/bin/env python3
"""Source unique des metaux du creuset : metaux, alliages, fondables, moules.

Lu par gen_crucible.py (KnoxForge_CrucibleData.lua et tools/i18n/ingots.txt),
gen_items.py (lingots, barres), gen_icons.py (teintes), gen_i18n_uses.py,
check_crucible.py et check_outlets.py. Aucun effet de bord a l'import.

Un moule s'ecrit par famille : une sortie (gabarit « {m} » = identifiant du
metal, ou variante par metal), un cout en douziemes de lingot, la liste des
metaux. Un metal s'ecrit "Iron" (niveau de l'echelle, XP plancher de kf_xp),
("Iron", 3) ou ("Iron", 3, 90) quand la recette d'origine impose autre chose.
"""
INGOT = 12


def xp(level):
    return 20 + 20 * level


# (id, lingot, niveau Forgeron des moules, nom EN, nom FR, palier d'onglet,
#  teinte d'icone, lingot chaud sur l'icone dore)
# Les metaux purs absents de l'echelle de la conception prennent le niveau de
# leur fonte KF_Smelt_*.
METALS = [
    ("Copper", "Base.CopperIngot", 0, "Copper Ingot", "Lingot de cuivre", "copper", (184, 115, 51), False),
    ("Tin", "Base.KF_TinIngot", 0, "Tin Ingot", "Lingot d'étain", None, (185, 183, 175), False),
    ("Zinc", "Base.KF_ZincIngot", 0, "Zinc Ingot", "Lingot de zinc", None, (165, 180, 195), False),
    ("Lead", "Base.KF_LeadIngot", 0, "Lead Ingot", "Lingot de plomb", None, (85, 88, 100), False),
    ("Iron", "Base.IronIngot", 1, "Iron Ingot", "Lingot de fer", "iron", (110, 115, 125), False),
    ("Steel", "Base.SteelIngot", 3, "Steel Ingot", "Lingot d'acier", "steel", (150, 160, 175), False),
    ("Nickel", "Base.KF_NickelIngot", 1, "Nickel Ingot", "Lingot de nickel", None, (175, 168, 150), False),
    ("Silver", "Base.KF_SilverIngot", 1, "Silver Ingot", "Lingot d'argent", None, (225, 225, 235), False),
    ("Gold", "Base.KF_GoldIngot", 2, "Gold Ingot", "Lingot d'or", None, (230, 185, 50), True),
    ("Aluminum", "Base.KF_AluminumIngot", 2, "Aluminum Ingot", "Lingot d'aluminium", "alloy", (195, 200, 200), False),
    ("Titanium", "Base.KF_TitaniumIngot", 5, "Titanium Ingot", "Lingot de titane", "titanium", (110, 120, 140), False),
    ("Tungsten", "Base.KF_TungstenIngot", 6, "Tungsten Ingot", "Lingot de tungstène", "tungsten", (60, 62, 70), False),
    ("Bronze", "Base.KF_BronzeIngot", 1, "Bronze Ingot", "Lingot de bronze", "bronze", (195, 135, 65), True),
    ("Brass", "Base.BrassIngot", 2, "Brass Ingot", "Lingot de laiton", "alloy", (195, 155, 90), True),
    ("Pewter", "Base.KF_PewterIngot", 2, "Pewter Ingot", "Lingot d'étain-plomb", "alloy", (135, 140, 145), False),
    ("Cupronickel", "Base.KF_CupronickelIngot", 3, "Cupronickel Ingot", "Lingot de cupronickel", "alloy", (195, 170, 150), True),
    ("Electrum", "Base.KF_ElectrumIngot", 4, "Electrum Ingot", "Lingot d'électrum", "alloy", (230, 210, 150), True),
    ("NickelSilver", "Base.KF_NickelSilverIngot", 4, "Nickel Silver Ingot", "Lingot de maillechort", "alloy", (205, 195, 160), False),
    ("Stainless", "Base.KF_StainlessIngot", 5, "Stainless Steel Ingot", "Lingot d'inox", "alloy", (200, 208, 218), False),
    ("Damascus", "Base.KF_DamascusIngot", 6, "Damascus Steel Ingot", "Lingot d'acier de Damas", "alloy", (70, 75, 95), False),
    ("TungstenSteel", "Base.KF_TungstenSteelIngot", 7, "Tungsten Steel Ingot", "Lingot d'acier au tungstène", "tungsten", (90, 95, 110), False),
    ("CastIron", "Base.KF_CastIronIngot", 1, "Cast Iron Ingot", "Lingot de fonte", "iron", (75, 78, 82), False),
    ("AluminumBronze", "Base.KF_AluminumBronzeIngot", 2, "Aluminum Bronze Ingot", "Lingot de bronze d'aluminium", "alloy", (210, 165, 110), True),
    ("Zamak", "Base.KF_ZamakIngot", 2, "Zamak Ingot", "Lingot de zamak", "alloy", (175, 185, 205), False),
    ("Sterling", "Base.KF_SterlingIngot", 2, "Sterling Silver Ingot", "Lingot d'argent sterling", "alloy", (240, 240, 245), False),
    ("RoseGold", "Base.KF_RoseGoldIngot", 3, "Rose Gold Ingot", "Lingot d'or rose", "alloy", (225, 160, 140), True),
    ("Duralumin", "Base.KF_DuraluminIngot", 3, "Duralumin Ingot", "Lingot de duralumin", "alloy", (205, 200, 185), False),
    ("Monel", "Base.KF_MonelIngot", 4, "Monel Ingot", "Lingot de monel", "alloy", (150, 160, 145), False),
]

ORDER = [m[0] for m in METALS]
INGOT_OF = {m[0]: m[1] for m in METALS}
LEVEL = {m[0]: m[2] for m in METALS}
NAME_EN = {m[0]: m[3] for m in METALS}
NAME_FR = {m[0]: m[4] for m in METALS}
TIER = {m[0]: m[5] for m in METALS}
TINT = {m[0]: m[6] for m in METALS}
HOT = {m[0] for m in METALS if m[7]}
KF_INGOTS = [m[0] for m in METALS if m[1].startswith("Base.KF_")]

# (id, entrees en lingots, sortie en lingots, niveau) ; XP = plancher du niveau.
# Aucune fusion ne cree du metal : la fonte rend deux lingots pour deux.
ALLOYS = [
    ("Bronze", [("Copper", 3), ("Tin", 1)], 4, 1),
    ("Brass", [("Copper", 2), ("Zinc", 1)], 3, 1),
    ("Pewter", [("Tin", 3), ("Lead", 1)], 4, 1),
    ("CastIron", [("Iron", 2)], 2, 1),
    ("Steel", [("Iron", 2)], 2, 2),
    ("Cupronickel", [("Copper", 3), ("Nickel", 1)], 4, 2),
    ("AluminumBronze", [("Copper", 3), ("Aluminum", 1)], 4, 2),
    ("Zamak", [("Zinc", 2), ("Aluminum", 1), ("Copper", 1)], 4, 2),
    ("Sterling", [("Silver", 3), ("Copper", 1)], 4, 2),
    ("Electrum", [("Gold", 1), ("Silver", 1)], 2, 3),
    ("NickelSilver", [("Copper", 2), ("Nickel", 1), ("Zinc", 1)], 4, 3),
    ("RoseGold", [("Gold", 3), ("Copper", 1)], 4, 3),
    ("Duralumin", [("Aluminum", 3), ("Copper", 1)], 4, 3),
    ("Monel", [("Nickel", 2), ("Copper", 1)], 3, 4),
    ("Stainless", [("Steel", 3), ("Nickel", 1)], 4, 5),
    ("Damascus", [("Steel", 2), ("Iron", 2)], 2, 6),
    ("TungstenSteel", [("Steel", 2), ("Tungsten", 1)], 2, 7),
]
ALLOY_IDS = {a[0] for a in ALLOYS}

# Metaux qui ont des barres de stock ; le fer et l'acier ont celles du jeu.
BAR_METALS = ["Iron", "Steel", "Bronze", "Titanium", "Damascus", "TungstenSteel", "Stainless"]
KF_BAR_METALS = [m for m in BAR_METALS if INGOT_OF[m].startswith("Base.KF_")]
BAR_SUFFIXES = [("Bar", 4), ("BarHalf", 2), ("BarQuarter", 1)]


def bar_id(metal, suffix):
    prefix = "Base.KF_" if metal in KF_BAR_METALS else "Base."
    return f"{prefix}{metal}{suffix}"


def bars(metal):
    if metal not in BAR_METALS:
        return []
    return [bar_id(metal, suffix) for suffix, _ in BAR_SUFFIXES]


# Minerai KF -> niveau de KF_Smelt_<metal>.
ORE_LEVEL = {
    "Iron": 0, "Copper": 0, "Tin": 0, "Zinc": 0, "Lead": 0,
    "Nickel": 1, "Silver": 1, "Aluminum": 1, "Gold": 2, "Titanium": 4, "Tungsten": 6,
}
VANILLA_ORES = [("Base.IronOre", "Iron"), ("Base.CopperOre", "Copper")]
SCRAP = [("Base.IronScrap", "Iron"), ("Base.ScrapMetal", "Iron"), ("Base.SteelScrap", "Steel")]


def meltables():
    """[(id, metal, douziemes, niveau)] dans l'ordre d'affichage."""
    out = [(INGOT_OF[m], m, INGOT, 0) for m in ORDER]
    for metal in BAR_METALS:
        out += [(bar_id(metal, suffix), metal, twelfths, 0) for suffix, twelfths in BAR_SUFFIXES]
    out += [(f"Base.KF_{m}Ore", m, 6, level) for m, level in ORE_LEVEL.items()]
    out += [(ident, m, 3, 0) for ident, m in VANILLA_ORES]
    out += [(ident, m, 2, 0) for ident, m in SCRAP]
    return out


# Familles de moules. Les niveaux explicites reprennent la recette KF_Forge_*
# d'origine ; les lames vanilla gardent l'echelle propre de la conception.
TOOL_TIME = 150
BLADE_TIME = 100
MOULDS = [
    dict(id="Pickaxe", item="Base.KF_{m}Pickaxe", cost=24, extra="Base.LongHandle", time=TOOL_TIME,
         variants={"TungstenSteel": "Base.KF_TungstenPickaxe"},
         metals=["Copper", "Bronze", "Iron", "Steel", "Titanium", "TungstenSteel"]),
    dict(id="Axe", item="Base.KF_{m}Axe", cost=24, extra="Base.LongHandle", time=TOOL_TIME,
         variants={"TungstenSteel": "Base.KF_TungstenAxe"},
         metals=["Copper", "Bronze", "Iron", "Steel", "Titanium", ("Damascus", 7), "TungstenSteel"]),
    dict(id="Hammer", item="Base.KF_{m}Hammer", cost=24, extra="Base.Handle", time=TOOL_TIME,
         variants={"TungstenSteel": "Base.KF_TungstenHammer"},
         metals=["Copper", "Bronze", "Iron", "Steel", "Titanium", "TungstenSteel"]),
    dict(id="Chisel", item="Base.KF_{m}Chisel", cost=12, time=TOOL_TIME,
         variants={"TungstenSteel": "Base.KF_TungstenChisel"},
         metals=["Copper", "Bronze", "Iron", "Steel", "Titanium", "TungstenSteel"]),
    # Barres de stock sans passer par l'enclume ; niveaux des recettes KF_Bars_*.
    dict(id="Bar", item="Base.KF_{m}Bar", cost=4, variants={"Iron": "Base.IronBar", "Steel": "Base.SteelBar"},
         metals=[("Iron", 0), ("Steel", 0), "Bronze", ("Titanium", 4), "Stainless", "Damascus", "TungstenSteel"]),
    dict(id="BarHalf", item="Base.KF_{m}BarHalf", cost=2,
         variants={"Iron": "Base.IronBarHalf", "Steel": "Base.SteelBarHalf"},
         metals=[("Iron", 0), ("Steel", 0), "Bronze", ("Titanium", 4), "Stainless", "Damascus", "TungstenSteel"]),
    dict(id="BarQuarter", item="Base.KF_{m}BarQuarter", cost=1,
         variants={"Iron": "Base.IronBarQuarter", "Steel": "Base.SteelBarQuarter"},
         metals=[("Iron", 0), ("Steel", 0), "Bronze", ("Titanium", 4), "Stainless", "Damascus", "TungstenSteel"]),
    dict(id="HuntingKnifeBlade", item="Base.KF_{m}HuntingKnifeBlade", cost=1, time=BLADE_TIME,
         variants={"Steel": "Base.HuntingKnifeBlade"},
         metals=[("Bronze", 0), ("Stainless", 1), ("Steel", 4, 50), ("Titanium", 2), ("Damascus", 4),
                 ("TungstenSteel", 5)]),
    dict(id="ShortSwordBlade", item="Base.KF_{m}ShortSwordBlade", cost=2, time=BLADE_TIME,
         variants={"Iron": "Base.CrudeShortSwordBlade", "Steel": "Base.ShortSwordBlade"},
         metals=[("Bronze", 0, 30), ("Iron", 3, 60), ("Stainless", 3), ("Steel", 4, 75), ("Titanium", 4),
                 ("Damascus", 6), ("TungstenSteel", 7)]),
    dict(id="SwordBlade", item="Base.KF_{m}SwordBlade", cost=4, time=BLADE_TIME,
         variants={"Iron": "Base.CrudeSwordBlade", "Steel": "Base.SwordBlade"},
         metals=[("Bronze", 2), ("Iron", 3, 90), ("Steel", 4, 100), "Stainless", ("Titanium", 6),
                 ("Damascus", 8), ("TungstenSteel", 9)]),
    dict(id="MacheteBlade", item="Base.KF_{m}MacheteBlade", cost=4, time=BLADE_TIME,
         variants={"Steel": "Base.MacheteBlade"},
         metals=[("Bronze", 2), ("Steel", 4, 100), "Stainless", ("Titanium", 6), ("Damascus", 8),
                 ("TungstenSteel", 9)]),
    dict(id="KatanaBlade", item="Base.KF_{m}KatanaBlade", cost=4, time=BLADE_TIME,
         metals=[("Bronze", 2), "Stainless", ("Titanium", 6), ("Damascus", 8), ("TungstenSteel", 9)]),

]

# Metaux doux et decoratifs : moules vers des objets vanilla, proprietes reelles
# d'abord (l'etain fait des boites et de la soudure, le zinc galvanise et fait
# des piles, le plomb des plombs et des batteries, le tungstene des filaments).
GOLD_LOOK = ["Gold", "RoseGold", "Electrum", "Brass", "Bronze", "Copper", "AluminumBronze"]
SILVER_LOOK = ["Silver", "Sterling", "NickelSilver", "Zamak", "Pewter", "Tin", "Aluminum", "Duralumin",
               "Nickel", "Monel", "Cupronickel", "Tungsten"]
JEWEL = ["Silver", "Sterling", "NickelSilver", "Gold", "RoseGold", "Electrum", "Tungsten", "Zamak", "Pewter",
         "Copper"]
PRECIOUS = ["Silver", "Sterling", "NickelSilver", "Gold", "RoseGold", "Electrum"]
TABLE = ["Pewter", "Tin", "Aluminum", "Copper", "Brass", "Stainless", "NickelSilver", "Cupronickel", "Zamak",
         "Sterling", "Silver", "Duralumin"]
COOK = ["CastIron", "Iron", "Steel", "Stainless", "Copper", "Aluminum", "Duralumin", "Monel", "Cupronickel"]
CUTLERY = ["Pewter", "Tin", "Aluminum", "Stainless", "Brass", "Cupronickel", "Zamak", "Steel", "Iron", "Silver",
           "Sterling", "NickelSilver", "Gold", "RoseGold", "Electrum", "Duralumin"]
LIGHT = ["Aluminum", "Duralumin", "Steel", "Stainless", "Tin"]
TOOL_STEEL = ["Iron", "Steel", "Stainless", "Titanium"]
EDGE = TOOL_STEEL + ["Damascus", "TungstenSteel"]
BLADE = ["Steel", "Stainless", "Iron", "Damascus", "Titanium", "Bronze", "TungstenSteel"]
HAND_TOOL = ["Steel", "Iron", "Stainless", "Titanium", "AluminumBronze", "Bronze"]
HARDWARE = ["Iron", "Steel", "Brass", "Zamak", "Bronze", "Zinc", "Copper", "AluminumBronze", "Aluminum", "Monel",
            "Duralumin", "Nickel"]
SMALL_METAL = ["Brass", "Zamak", "Silver", "Sterling", "NickelSilver", "Copper", "Aluminum", "Pewter", "Tin",
               "Zinc", "Cupronickel", "Nickel", "Gold", "RoseGold", "Electrum", "Duralumin", "AluminumBronze",
               "Monel"]
BRASSWIND = ["Brass", "NickelSilver", "Cupronickel", "Sterling", "Silver", "Copper", "AluminumBronze", "Gold",
             "RoseGold", "Electrum", "Zamak", "Pewter", "Monel", "Nickel"]
SHEET = ["Iron", "Steel", "Zinc", "Aluminum", "Copper", "Brass", "Tin", "Stainless", "Duralumin", "Titanium",
         "Monel", "Cupronickel", "Nickel", "Lead", "Zamak", "Tungsten"]
FORGED = ["Iron", "Steel"]


def look(item, gold=None, silver=None, forged=None):
    """Variantes d'un objet vanilla decline en dore, argente ou forge."""
    out = {}
    if gold:
        out.update({m: gold for m in GOLD_LOOK})
    if silver:
        out.update({m: silver for m in PRECIOUS[:3]})
    if forged:
        out.update({m: forged for m in FORGED})
    return out


MOULDS += [
    # Cuisine et table.
    dict(id="Pot", item="Base.Pot", cost=12, metals=COOK,
         variants={m: "Base.PotForged" for m in FORGED + ["Stainless", "Titanium"]}),
    dict(id="Pan", item="Base.Pan", cost=8, metals=COOK,
         variants={m: "Base.PanForged" for m in FORGED + ["Stainless", "Titanium"]}),
    dict(id="Saucepan", item="Base.Saucepan", cost=8, variants={"Copper": "Base.SaucepanCopper"},
         metals=COOK + ["Tin"]),
    dict(id="Kettle", item="Base.Kettle", cost=8, variants={"Copper": "Base.Kettle_Copper"},
         metals=COOK + ["Tin", "NickelSilver", "Sterling", "Silver"]),
    dict(id="RoastingPan", item="Base.RoastingPan", cost=10,
         metals=["CastIron", "Steel", "Stainless", "Aluminum", "Iron", "Copper"]),
    dict(id="BakingPan", item="Base.BakingPan", cost=6, metals=LIGHT + ["CastIron"]),
    dict(id="BakingTray", item="Base.BakingTray", cost=6, metals=LIGHT),
    dict(id="MuffinTray", item="Base.MuffinTray", cost=6, metals=LIGHT),
    dict(id="Bowl", item="Base.Bowl", cost=4, metals=TABLE + ["CastIron"]),
    dict(id="Plate", item="Base.Plate", cost=4, metals=TABLE),
    dict(id="Goblet", item="Base.Goblet", cost=3, metals=[m for m in CUTLERY if m != "Iron"],
         variants=look("Base.Goblet", gold="Base.Goblet_Gold", silver="Base.Goblet_Silver")),
    dict(id="Spoon", item="Base.Spoon", cost=1, count=2, metals=CUTLERY,
         variants=look("Base.Spoon", gold="Base.Spoon_Gold", silver="Base.Spoon_Silver", forged="Base.SpoonForged")),
    dict(id="Fork", item="Base.Fork", cost=1, count=2, metals=CUTLERY,
         variants=look("Base.Fork", gold="Base.Fork_Gold", silver="Base.Fork_Silver", forged="Base.ForkForged")),
    dict(id="ButterKnife", item="Base.ButterKnife", cost=1, count=2,
         metals=[m for m in CUTLERY if m not in GOLD_LOOK[:3] + ["Iron"]]),
    dict(id="KitchenKnife", item="Base.KitchenKnife", cost=2, metals=BLADE + ["Tungsten"]),
    dict(id="KnifeParing", item="Base.KnifeParing", cost=1, metals=BLADE),
    dict(id="KnifeFillet", item="Base.KnifeFillet", cost=2, metals=["Stainless", "Steel", "Damascus", "Titanium", "TungstenSteel"]),
    dict(id="MeatCleaver", item="Base.MeatCleaver", cost=4, metals=BLADE + ["CastIron"]),
    dict(id="Ladle", item="Base.Ladle", cost=2, metals=TABLE),
    dict(id="Whisk", item="Base.Whisk", cost=2,
         metals=["Cupronickel", "Stainless", "Steel", "Aluminum", "Copper", "Brass", "Zamak", "Monel", "Duralumin"]),
    dict(id="Spatula", item="Base.Spatula", cost=2,
         metals=["Stainless", "Steel", "Aluminum", "Copper", "Brass", "Cupronickel", "Zamak", "Duralumin"]),
    dict(id="Tongs", item="Base.Tongs", cost=6, metals=EDGE + ["Bronze"]),
    dict(id="BottleOpener", item="Base.BottleOpener", cost=1,
         metals=["Zamak", "Steel", "Stainless", "Brass", "Aluminum", "Zinc", "AluminumBronze", "NickelSilver",
                 "Duralumin", "Cupronickel", "Sterling", "Pewter"]),
    dict(id="Corkscrew", item="Base.Corkscrew", cost=1,
         metals=["Steel", "Stainless", "Zamak", "Brass", "AluminumBronze", "NickelSilver", "Cupronickel", "Sterling"]),
    dict(id="Flask", item="Base.Flask", cost=3,
         metals=["Stainless", "Pewter", "Sterling", "Silver", "NickelSilver", "Aluminum", "Titanium", "Cupronickel",
                 "Duralumin", "Zamak", "Tin", "Monel", "Gold", "RoseGold", "Electrum"]),
    dict(id="Canteen", item="Base.Canteen", cost=4,
         metals=["Aluminum", "Duralumin", "Stainless", "Titanium", "Tin", "Monel", "Cupronickel", "Zinc"]),
    dict(id="Bucket", item="Base.Bucket", cost=12, variants={m: "Base.BucketForged" for m in FORGED},
         metals=["Aluminum", "Duralumin", "Steel", "Iron", "Zinc", "Tin", "Stainless", "Copper", "Monel", "CastIron"]),
    dict(id="TinCan", item="Base.TinCanEmpty", cost=1, count=4,
         metals=["Tin", "Steel", "Aluminum", "Zinc", "Duralumin"]),
    dict(id="Lantern", item="Base.Lantern_Hurricane_Forged", cost=8,
         variants=look("Base.Lantern_Hurricane_Forged", gold="Base.Lantern_Hurricane_Gold",
                       silver="Base.Lantern_Hurricane_Silver") | {"Copper": "Base.Lantern_Hurricane_Copper"},
         metals=["Iron", "Steel", "Tin", "Zinc", "Copper", "Silver", "Sterling", "NickelSilver", "Gold", "RoseGold",
                 "Electrum", "Monel", "CastIron"]),

    # Quincaillerie et electricite.
    dict(id="Nails", item="Base.Nails", cost=1, count=10, metals=HARDWARE + ["CastIron", "Stainless"]),
    dict(id="Screws", item="Base.Screws", cost=1, count=8,
         metals=[m for m in HARDWARE if m != "Copper"] + ["Stainless", "NickelSilver"]),
    dict(id="Hinge", item="Base.Hinge", cost=2, count=2, metals=HARDWARE + ["CastIron", "Stainless"]),
    dict(id="Doorknob", item="Base.Doorknob", cost=3,
         metals=HARDWARE + ["CastIron", "NickelSilver", "Sterling", "Silver", "Gold", "RoseGold", "Electrum", "Pewter"]),
    dict(id="KeyBlank", item="Base.Key_Blank", cost=1, count=2,
         metals=[m for m in HARDWARE if m not in ("Copper", "Bronze")] + ["NickelSilver", "Silver", "Sterling",
                                                                          "Cupronickel"]),
    dict(id="FishingHook", item="Base.FishingHook", cost=1, count=5,
         metals=["Steel", "Stainless", "Iron", "Bronze", "Brass", "Monel", "Titanium", "Nickel", "Zamak", "Cupronickel",
                 "Tungsten", "Zinc", "NickelSilver", "Lead"]),
    dict(id="Wire", item="Base.Wire", cost=2,
         metals=[m for m in ORDER if m not in ("CastIron", "Damascus", "TungstenSteel", "Titanium", "Stainless")]),
    dict(id="ElectricWire", item="Base.ElectricWire", cost=2,
         metals=["Copper", "Aluminum", "Silver", "Gold", "Nickel", "Electrum", "Sterling", "Duralumin", "Cupronickel",
                 "Tin", "Lead"]),
    dict(id="BarbedWire", item="Base.BarbedWire", cost=4, metals=["Steel", "Iron", "Zinc", "Stainless", "Aluminum"]),
    dict(id="Buckle", item="Base.Buckle", cost=1, count=2, metals=SMALL_METAL + ["Lead"]),
    dict(id="Thimble", item="Base.Thimble", cost=1, metals=SMALL_METAL + ["Lead"]),
    dict(id="Needle", item="Base.Needle", cost=1, count=3,
         variants={"Iron": "Base.Needle_Forged", "Steel": "Base.Needle_Forged", "Brass": "Base.Needle_Brass"},
         metals=SMALL_METAL + ["Tungsten", "Steel", "Iron", "Bronze"]),
    dict(id="Pipe", item="Base.MetalPipe", cost=8, variants={"Lead": "Base.LeadPipe"},
         metals=["Iron", "Steel", "Copper", "Lead", "Brass", "Stainless", "Aluminum", "CastIron", "Zinc", "Monel",
                 "Cupronickel", "Titanium", "Duralumin", "Tin", "Nickel", "Bronze"]),
    dict(id="MetalBar", item="Base.MetalBar", cost=12,
         metals=["Iron", "Steel", "Bronze", "CastIron", "Aluminum", "Brass", "Copper", "Duralumin", "Lead"]),
    dict(id="ChainLink", item="Base.HeavyChainLink", cost=4,
         metals=["Iron", "Steel", "Stainless", "Titanium", "Monel", "Bronze", "TungstenSteel", "Zinc", "Brass", "Nickel"]),
    dict(id="Bell", item="Base.Bell", cost=12,
         metals=["Bronze", "Brass", "CastIron", "Iron", "Steel", "AluminumBronze", "NickelSilver", "Sterling", "Silver",
                 "Zamak", "Cupronickel", "Electrum", "Gold", "RoseGold", "Copper", "Tin", "Pewter", "Aluminum",
                 "Titanium", "Monel", "Nickel"]),
    dict(id="DumbBell", item="Base.DumbBell", cost=24, variants={m: "Base.DumbBell_Forged" for m in FORGED},
         metals=["CastIron", "Iron", "Steel", "Lead", "Tungsten", "Stainless", "TungstenSteel", "Zinc", "Brass"]),
    dict(id="BarBell", item="Base.BarBell", cost=36, variants={m: "Base.BarBell_Forged" for m in FORGED},
         metals=["CastIron", "Iron", "Steel", "Lead", "Tungsten", "Stainless", "TungstenSteel"]),
    dict(id="Battery", item="Base.Battery", cost=4, metals=["Zinc", "Lead", "Nickel", "Silver"]),
    dict(id="LightBulb", item="Base.LightBulb", cost=1, metals=["Tungsten", "Nickel"]),
    dict(id="Torch", item="Base.Torch", cost=6,
         metals=["Aluminum", "Duralumin", "Zamak", "Steel", "Brass", "Titanium", "Tin", "Zinc", "Nickel", "Monel",
                 "Cupronickel", "AluminumBronze", "Sterling"]),
    dict(id="Lighter", item="Base.Lighter", cost=2, metals=SMALL_METAL),
    dict(id="Mirror", item="Base.Mirror", cost=4,
         metals=["Silver", "Sterling", "Aluminum", "Tin", "Nickel", "Bronze", "Brass", "Stainless", "NickelSilver",
                 "Cupronickel", "Pewter", "Zamak", "Copper", "Duralumin", "Monel", "Zinc", "Electrum", "Lead"]),
    dict(id="Comb", item="Base.Comb", cost=1, metals=SMALL_METAL + ["Lead"]),
    dict(id="WeldingRods", item="Base.WeldingRods", cost=1, count=4,
         metals=["Steel", "Iron", "Stainless", "Tungsten", "Nickel", "Monel", "Bronze", "Copper", "Aluminum",
                 "Cupronickel", "AluminumBronze", "Silver", "Brass", "Tin", "Lead", "Pewter", "Zinc", "Duralumin"]),
    dict(id="SheetMetal", item="Base.SheetMetal", cost=12, metals=SHEET),
    dict(id="SmallSheetMetal", item="Base.SmallSheetMetal", cost=3, metals=SHEET),

    # Musique, distinctions, bijoux.
    dict(id="Whistle", item="Base.Whistle", cost=1, metals=SMALL_METAL + ["Lead"]),
    dict(id="Harmonica", item="Base.Harmonica", cost=3, metals=BRASSWIND),
    dict(id="Trumpet", item="Base.Trumpet", cost=12, metals=BRASSWIND),
    dict(id="Flute", item="Base.Flute", cost=6, metals=BRASSWIND),
    dict(id="Saxophone", item="Base.Saxophone", cost=24, metals=BRASSWIND[:11]),
    dict(id="Medal", item="Base.Medal_Silver", cost=2,
         variants=look("Base.Medal_Silver", gold="Base.Medal_Gold") | {m: "Base.Medal_Bronze" for m in GOLD_LOOK[3:]},
         metals=SILVER_LOOK + GOLD_LOOK + ["Zinc", "Lead"]),
    dict(id="Trophy", item="Base.TrophySilver", cost=8,
         variants=look("Base.TrophySilver", gold="Base.TrophyGold") | {m: "Base.TrophyBronze" for m in GOLD_LOOK[3:]},
         metals=SILVER_LOOK + GOLD_LOOK + ["Zinc", "Lead"]),
    dict(id="Compass", item="Base.CompassDirectional", cost=3,
         metals=[m for m in SILVER_LOOK + GOLD_LOOK if m not in ("Nickel", "Monel")] + ["Zinc"]),
    dict(id="Locket", item="Base.Locket", cost=2, metals=SILVER_LOOK + GOLD_LOOK + ["Zinc", "Lead"]),
    dict(id="KeyRing", item="Base.KeyRing_Forged", cost=1,
         variants=look("Base.KeyRing_Forged", gold="Base.KeyRing_Forged_Gold", silver="Base.KeyRing_Forged_Silver"),
         metals=SILVER_LOOK + GOLD_LOOK + ["Iron", "Steel", "Zinc", "Lead"]),
    dict(id="DogTag", item="Base.Necklace_DogTag", cost=1,
         metals=SILVER_LOOK + GOLD_LOOK + ["Steel", "Stainless", "Titanium", "Zinc"]),
    dict(id="WristWatch", item="Base.WristWatch_Right_ClassicGold", cost=3, metals=GOLD_LOOK),
    dict(id="Necklace", item="Base.Necklace_Silver", cost=2, metals=SILVER_LOOK + GOLD_LOOK,
         variants=look("Base.Necklace_Silver", gold="Base.Necklace_Gold")),
    dict(id="NecklaceLong", item="Base.NecklaceLong_Silver", cost=3, metals=SILVER_LOOK + GOLD_LOOK,
         variants=look("Base.NecklaceLong_Silver", gold="Base.NecklaceLong_Gold")),
    dict(id="Crucifix", item="Base.Necklace_SilverCrucifix", cost=2, metals=SILVER_LOOK + GOLD_LOOK,
         variants=look("Base.Necklace_SilverCrucifix", gold="Base.Necklace_Crucifix")),
    dict(id="RingLeft", item="Base.Ring_Left_RingFinger_Silver", cost=1, metals=JEWEL,
         variants=look("Base.Ring_Left_RingFinger_Silver", gold="Base.Ring_Left_RingFinger_Gold")),
    dict(id="RingRight", item="Base.Ring_Right_RingFinger_Silver", cost=1, metals=JEWEL,
         variants=look("Base.Ring_Right_RingFinger_Silver", gold="Base.Ring_Right_RingFinger_Gold")),
    dict(id="BangleLeft", item="Base.Bracelet_BangleLeftSilver", cost=2, metals=JEWEL,
         variants=look("Base.Bracelet_BangleLeftSilver", gold="Base.Bracelet_BangleLeftGold")),
    dict(id="ChainRight", item="Base.Bracelet_ChainRightSilver", cost=2, metals=JEWEL,
         variants=look("Base.Bracelet_ChainRightSilver", gold="Base.Bracelet_ChainRightGold")),
    dict(id="EarringStud", item="Base.Earring_Stud_Silver", cost=1, count=2, metals=JEWEL,
         variants=look("Base.Earring_Stud_Silver", gold="Base.Earring_Stud_Gold")),
    dict(id="EarringLoop", item="Base.Earring_LoopMed_Silver", cost=1, count=2, metals=JEWEL,
         variants=look("Base.Earring_LoopMed_Silver", gold="Base.Earring_LoopMed_Gold")),
    dict(id="NoseRing", item="Base.NoseRing_Silver", cost=1, metals=JEWEL,
         variants=look("Base.NoseRing_Silver", gold="Base.NoseRing_Gold")),
    dict(id="BellyRing", item="Base.BellyButton_RingSilver", cost=1, metals=JEWEL,
         variants=look("Base.BellyButton_RingSilver", gold="Base.BellyButton_RingGold")),

    # Outillage vanilla et mecanique.
    dict(id="Crowbar", item="Base.CrowbarForged", cost=12, metals=HAND_TOOL),
    dict(id="Wrench", item="Base.Wrench", cost=8, metals=HAND_TOOL),
    dict(id="PipeWrench", item="Base.PipeWrench", cost=12,
         metals=["Steel", "Iron", "CastIron", "Titanium", "AluminumBronze", "Stainless", "TungstenSteel"]),
    dict(id="LugWrench", item="Base.LugWrench", cost=10,
         metals=["Steel", "Iron", "Titanium", "AluminumBronze", "Stainless", "TungstenSteel", "Damascus"]),
    dict(id="Screwdriver", item="Base.Screwdriver", cost=2, metals=HAND_TOOL),
    dict(id="Pliers", item="Base.Pliers", cost=4, metals=HAND_TOOL),
    dict(id="Sledgehammer", item="Base.SledgehammerForged", cost=36, extra="Base.LongHandle",
         metals=EDGE + ["CastIron", "Tungsten"]),
    dict(id="HandAxe", item="Base.HandAxe", cost=12, extra="Base.Handle", metals=EDGE + ["Bronze", "Copper"]),
    dict(id="Shovel", item="Base.Shovel2", cost=16, extra="Base.LongHandle",
         metals=["Iron", "Steel", "Titanium", "Stainless", "Aluminum", "Duralumin"]),
    dict(id="GardenHoe", item="Base.GardenHoe", cost=12, extra="Base.LongHandle",
         metals=["Iron", "Steel", "Bronze", "Titanium", "Stainless"]),
    dict(id="Rake", item="Base.Rake", cost=12, extra="Base.LongHandle",
         metals=["Iron", "Steel", "Aluminum", "Titanium", "Stainless", "Duralumin"]),
    dict(id="Scythe", item="Base.Scythe", cost=12, extra="Base.LongHandle", metals=EDGE + ["Bronze"]),
    dict(id="Saw", item="Base.Saw", cost=8, metals=EDGE + ["Tungsten"]),
    dict(id="File", item="Base.File", cost=4, metals=EDGE + ["Tungsten"]),
    dict(id="HeadingTool", item="Base.HeadingTool", cost=6, metals=TOOL_STEEL + ["Bronze"]),
    dict(id="IcePick", item="Base.IcePick", cost=4, metals=EDGE + ["Tungsten"]),
    dict(id="Scissors", item="Base.ScissorsForged", cost=3, metals=EDGE),
    dict(id="Tweezers", item="Base.Tweezers_Forged", cost=1,
         metals=["Steel", "Stainless", "Titanium", "Brass", "Silver", "Sterling", "Bronze", "NickelSilver", "Zamak",
                 "Nickel", "Monel", "Cupronickel", "Tungsten", "Gold", "Duralumin", "AluminumBronze"]),
    dict(id="Scalpel", item="Base.Scalpel", cost=1,
         metals=["Stainless", "Steel", "Titanium", "Damascus", "TungstenSteel", "Bronze", "Tungsten"]),
    dict(id="Razor", item="Base.Razor", cost=1, metals=BLADE + ["Tungsten"]),
    dict(id="Jack", item="Base.Jack", cost=24,
         metals=["Steel", "Duralumin", "Iron", "Titanium", "Stainless", "CastIron", "TungstenSteel", "Aluminum"]),
    dict(id="EngineParts", item="Base.EngineParts", cost=12,
         metals=["Steel", "Iron", "CastIron", "Aluminum", "Duralumin", "Monel", "Titanium", "Stainless", "TungstenSteel",
                 "Cupronickel", "Nickel", "Bronze", "AluminumBronze"]),
    dict(id="TrapCage", item="Base.TrapCage", cost=12,
         metals=["Steel", "Iron", "Zinc", "Aluminum", "Brass", "Duralumin", "Monel"]),
    dict(id="CircularSawblade", item="Base.CircularSawblade", cost=8,
         metals=["Steel", "Stainless", "Tungsten", "TungstenSteel", "Titanium", "Damascus", "Iron"]),
    dict(id="BrakeDisc", item="Base.OldBrake1", cost=12,
         variants={"Steel": "Base.NormalBrake2", "Stainless": "Base.NormalBrake2", "Titanium": "Base.ModernBrake3",
                   "TungstenSteel": "Base.ModernBrake3"},
         metals=["CastIron", "Iron", "Steel", "Stainless", "Titanium", "TungstenSteel"]),
    dict(id="Suspension", item="Base.NormalSuspension1", cost=12,
         variants={"Stainless": "Base.NormalSuspension2", "Titanium": "Base.ModernSuspension3",
                   "TungstenSteel": "Base.ModernSuspension3"},
         metals=["Iron", "Steel", "Stainless", "Titanium", "TungstenSteel"]),
]


def _entry(spec):
    if isinstance(spec, str):
        spec = (spec,)
    metal = spec[0]
    level = spec[1] if len(spec) > 1 else LEVEL[metal]
    return metal, level, spec[2] if len(spec) > 2 else xp(level)


def moulds():
    """[dict(id, cost, extra, time, count, outputs=[(metal, item, level, xp)])]."""
    out = []
    for fam in MOULDS:
        outputs = []
        for spec in fam["metals"]:
            metal, level, points = _entry(spec)
            item = fam.get("variants", {}).get(metal) or fam["item"].format(m=metal)
            outputs.append((metal, item, level, points))
        out.append(dict(id=fam["id"], cost=fam["cost"], extra=fam.get("extra"),
                        time=fam.get("time", 50 + 4 * fam["cost"]), count=fam.get("count", 1),
                        outputs=outputs))
    return out


def tier_patterns():
    """[(palier, motif)] : le nom le plus long d'abord, TungstenSteel avant Steel."""
    named = [(TIER[m], m) for m in ORDER if TIER[m]]
    return sorted(named, key=lambda p: (-len(p[1]), p[1]))


def outlets_by_metal():
    """{metal: [sortie de moule, ...]}."""
    out = {m: [] for m in ORDER}
    for fam in moulds():
        for metal, item, _, _ in fam["outputs"]:
            out[metal].append(item)
    return out


if __name__ == "__main__":
    print(f"{len(METALS)} metaux, {len(ALLOYS)} alliages, {len(meltables())} fondables, "
          f"{sum(len(f['outputs']) for f in moulds())} moules")
    for metal, items in outlets_by_metal().items():
        print(f"  {metal:15s} {len(items):3d}")
