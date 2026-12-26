#!/usr/bin/env python3
"""Genere la conservation de la viande : sel, sechoir, fumoir, salaison.

Le jeu de base ne seche que des grains et des herbes. Il n'a aucun sechage de
viande, de poisson ni de fruit, aucun fumage, et son sel ne se produit nulle
part : `Base.Salt` n'apparait que comme ingredient, sept fois, jamais en
sortie. Voir docs/research/2026-09-06-conservation-mecanique.md.

Trois mecaniques, toutes verifiees dans le jeu de base :

  imputrescible   omettre DaysFresh et DaysTotallyRotten. Il n'existe AUCUN
                  champ « NeverRots » : c'est ainsi que le jerky du jeu tient.
  semi-conserve   le patron CannedRoe, 30 jours frais et 60 avant pourriture,
                  plus le tag base:preservedfood.
  sechage         component DryingCraftLogic, cinq champs, pas de timedAction
                  sur les recettes, et des quantites variable[1:20] des deux
                  cotes. ⚠️ Sa duree est modulee par la meteo, en Java : le
                  « time » ecrit ici n'est pas le temps reel.

Le fumoir, lui, prend un CraftLogic ordinaire — celui de la coulee de
fonderie — et depend de la chaleur du foyer via KnoxForge_HeatHook.

Le sel arrive par un seizieme gisement, la halite : c'est le pont naturel
entre le minage, qui existe deja, et une cuisine qui n'avait aucune source.

Relancer apres modification des tables ; ne jamais editer les .txt a la main.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp

ROOT = pathlib.Path(__file__).resolve().parent.parent
MEDIA = ROOT / "Contents/mods/KnoxForge/42/media"
OUT_ITEMS = MEDIA / "scripts/items_kf_preserve.txt"
OUT_RECIPES = MEDIA / "scripts/recipes_kf_preserve.txt"
OUT_ENTITIES = MEDIA / "scripts/entities_kf_preserve.txt"
OUT_XUI = MEDIA / "scripts/entities_kf_preserve_xuiSkin.txt"
I18N = ROOT / "tools/i18n/preserve.txt"

DRY_TAG = "KnoxForgeDry"
SMOKE_TAG = "KnoxForgeSmoke"

# Les viandes crues du jeu de base. Pas de jambon ni de bacon : ils sont deja
# sales, les fumer une seconde fois n'a pas de sens.
RAW_MEAT = ["Steak", "Venison", "Rabbitmeat", "Smallanimalmeat",
            "Smallbirdmeat", "MeatPatty", "MincedMeat"]
RAW_FISH = ["FishFillet", "Salmon"]

# --------------------------------------------------------------------------
# Objets. Les trois premiers n'ont NI DaysFresh NI DaysTotallyRotten : c'est
# ce qui les rend imputrescibles, il n'existe pas de champ pour le dire.
# --------------------------------------------------------------------------
FOODS = [
    dict(id="KF_DriedMeat", icon="DehydratedMeatStick", weight=0.15,
         en="Dried Meat", fr="Viande séchée",
         hunger=-18, cal=290, prot=34, lip=7, carb=0, keeps=None,
         en_tip="Meat dried to leather on the rack. It keeps indefinitely and asks for water.",
         fr_tip="De la viande séchée jusqu'au cuir sur la claie. Elle se garde indéfiniment et donne soif."),
    dict(id="KF_SmokedMeat", icon="DehydratedMeatStick", weight=0.2,
         en="Smoked Meat", fr="Viande fumée",
         hunger=-26, cal=380, prot=31, lip=18, carb=0, keeps=None,
         en_tip="Cold smoke and time. Richer than dried meat, and it keeps just as long.",
         fr_tip="De la fumée froide et du temps. Plus nourrissante que la viande séchée, et elle tient aussi longtemps."),
    dict(id="KF_DriedFish", icon="FishFillet", weight=0.12,
         en="Dried Fish", fr="Poisson séché",
         hunger=-14, cal=230, prot=38, lip=3, carb=0, keeps=None,
         en_tip="Split, salted lightly, hung until stiff. Ugly, and it will see you through winter.",
         fr_tip="Ouvert, légèrement salé, pendu jusqu'à durcir. C'est laid, et ça passe l'hiver."),
    dict(id="KF_SmokedFish", icon="FishFillet", weight=0.14,
         en="Smoked Fish", fr="Poisson fumé",
         hunger=-20, cal=300, prot=35, lip=11, carb=0, keeps=None,
         en_tip="Fillets hung over embers until the flesh goes amber. Oily, salty, lasting.",
         fr_tip="Des filets pendus sur les braises jusqu'à l'ambre. Gras, salé, durable."),
    dict(id="KF_SaltedMeat", icon="Jar_Full", weight=0.9,
         en="Salted Meat", fr="Viande en saumure",
         hunger=-40, cal=520, prot=42, lip=22, carb=0, keeps=(30, 60),
         en_tip="A month in the jar, salt doing the work. Rinse it before you cook it.",
         fr_tip="Un mois en bocal, le sel travaille tout seul. Rincez-la avant de la cuire."),
]

ORE = dict(id="KF_RockSalt", icon="Salt", weight=0.5,
           en="Rock Salt", fr="Sel gemme",
           en_tip="A block of halite straight from the seam. Grind it and it seasons, cures and preserves.",
           fr_tip="Un bloc de halite sorti du filon. Broyé, il assaisonne, saumure et conserve.")


def food_item(f):
    keeps = ""
    if f["keeps"]:
        keeps = (f"\n        DaysFresh = {f['keeps'][0]},"
                 f"\n        DaysTotallyRotten = {f['keeps'][1]},"
                 f"\n        Tags = base:preservedfood;base:driedfood,")
    else:
        # Sans DaysFresh ni DaysTotallyRotten, le moteur ne fait jamais
        # pourrir l'objet. C'est le mecanisme du jerky du jeu de base.
        keeps = "\n        Tags = base:driedfood,"
    return f"""    item {f['id']}
    {{
        DisplayCategory = Food,
        ItemType = base:food,
        DisplayName = {f['en']},
        Weight = {f['weight']},
        Icon = {f['icon']},
        HungerChange = {f['hunger']}.0,
        Calories = {f['cal']}.0,
        Proteins = {f['prot']}.0,
        Lipids = {f['lip']}.0,
        Carbohydrates = {f['carb']}.0,
        ThirstChange = 8,
        FoodType = NoExplicit,{keeps}
        Tooltip = Tooltip_item_{f['id']},
    }}"""


def ore_item():
    return f"""    item {ORE['id']}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {ORE['en']},
        Weight = {ORE['weight']},
        Icon = {ORE['icon']},
        WorldStaticModel = Stone,
        Tags = base:kfrocksalt,
        Tooltip = Tooltip_item_{ORE['id']},
    }}"""


def grind_salt():
    """Broyer la halite. Au mortier, sur n'importe quelle surface : c'est le
    geste le plus simple de toute la chaine, et le sel est la porte d'entree."""
    return """    craftRecipe KF_Grind_Salt
    {
        time = 120,
        xpAward = Cooking:5,
        AllowBatchCraft = true,
        Tags = AnySurfaceCraft,
        category = Cooking,
        timedAction = Making,
        Tooltip = Tooltip_craft_KF_Salt,
        inputs
        {
            item 1 tags[base:mortarpestle;base:hammerstone] mode:keep flags[Prop1;MayDegradeLight],
            item 1 [Base.KF_RockSalt] flags[Prop2],
        }
        outputs
        {
            item 3 Base.Salt,
        }
    }"""


def dry_recipe(rid, sources, out, time, en, fr):
    """Une recette de sechoir : pas de timedAction, des quantites variables des
    deux cotes, et le nombre de creneaux du composant Resources en plafond."""
    src = ";".join("Base." + s for s in sources)
    return f"""    craftRecipe {rid}
    {{
        time = {time},
        Tags = {DRY_TAG},
        category = Cooking,
        Tooltip = Tooltip_craft_KF_Dry,
        inputs
        {{
            item variable[1:12] [{src}] flags[ItemCount] mode:destroy,
        }}
        outputs
        {{
            item variable[1:12] Base.{out},
        }}
    }}"""


def smoke_recipe(rid, sources, out, time, en, fr):
    src = ";".join("Base." + s for s in sources)
    return f"""    craftRecipe {rid}
    {{
        time = {time},
        Tags = {SMOKE_TAG},
        category = Cooking,
        Tooltip = Tooltip_craft_KF_Smoke,
        inputs
        {{
            item variable[1:10] [{src}] flags[ItemCount] mode:destroy,
        }}
        outputs
        {{
            item variable[1:10] Base.{out},
        }}
    }}"""


def salt_recipe():
    src = ";".join("Base." + s for s in RAW_MEAT)
    return f"""    craftRecipe KF_Salt_Meat
    {{
        time = 400,
        SkillRequired = Cooking:2,
        xpAward = Cooking:20,
        AllowBatchCraft = true,
        Tags = AnySurfaceCraft,
        category = Cooking,
        timedAction = Making,
        Tooltip = Tooltip_craft_KF_Salted,
        inputs
        {{
            item 2 [{src}] mode:destroy,
            item 2 [Base.Salt;Base.SeasoningSalt],
            item 1 tags[base:jar],
            item 1 [Base.JarLid],
        }}
        outputs
        {{
            item 1 Base.KF_SaltedMeat,
        }}
    }}"""


# --------------------------------------------------------------------------
# Les deux stations.
# --------------------------------------------------------------------------
ENTITIES = [
    dict(
        id="KF_DryingRack", style="ES_KF_DryingRack", icon="Build_DryingFrameLarge",
        en="Drying Rack", fr="Claie de séchage",
        component="DryingCraftLogic", recipes=DRY_TAG, slots=12, hoppers=1,
        anim="Untie_High",
        # Quatre orientations d'une peau tendue, une case chacune. Verifiees
        # libres contre les 1522 sprites revendiques, les 996 du jeu de base et
        # les 46 du mod, que scan_claimed_sprites.sh s'exclut lui-meme.
        faces=[("S", "crafted_05_120"), ("E", "crafted_05_121"),
               ("N", "crafted_05_122"), ("W", "crafted_05_123")],
        health=50, skill_health=10, time=60, skill=None, xp="Woodwork:10",
        action="BuildByTyingHigh",
        inputs=["item 4 [Base.TreeBranch2;Base.WoodenStick2],",
                "item 4 tags[base:simpleweaponbinding],"],
        en_tip="Four branches and a length of cord. What hangs here dries in the open air, "
               "and rain slows it down.",
        fr_tip="Quatre branches et de la ficelle. Ce qui pend ici sèche à l'air libre, "
               "et la pluie ralentit tout."),
    dict(
        id="KF_Smokehouse", style="ES_KF_Smokehouse", icon="Build_BarrelOven",
        en="Smokehouse", fr="Fumoir",
        component="CraftLogic", recipes=SMOKE_TAG, slots=10, hoppers=1,
        anim="Loot",
        faces=[("SINGLE", "crafted_05_58")],
        health=120, skill_health=30, time=90, skill="Masonry:1", xp="Masonry:20",
        action="Make_With_Brick_Low",
        inputs=["item 1 [Base.MetalDrum;Base.Mov_OrangeBarrel;Base.Mov_DarkGreenBarrel;Base.Mov_LightGreenBarrel],",
                "item 6 [Base.Stone2],",
                "item 4 [Base.Clay],"],
        en_tip="A drum, some stone and a slow fire. Load it, light it, come back tomorrow.",
        fr_tip="Un fût, de la pierre et un feu lent. On charge, on allume, on revient demain."),
]


def entity_block(e):
    faces = "\n".join(
        "            face %s\n            {\n"
        "                layer\n                {\n"
        "                    row = %s,\n"
        "                }\n            }" % (f, sprite) for f, sprite in e["faces"])
    hoppers = "\n".join("                Item@Input@%d," % e["slots"]
                        for _ in range(e["hoppers"]))
    skill = f"\n            SkillRequired = {e['skill']}," if e["skill"] else ""
    inputs = "\n".join(f"                {line}" for line in e["inputs"])
    return f"""    entity {e['id']}
    {{
        component UiConfig
        {{
            xuiSkin = default,
            entityStyle = {e['style']},
            uiEnabled = true,
        }}
        component Resources
        {{
            group craft_inputs
            {{
{hoppers}
            }}
            group craft_outputs
            {{
                Item@Output@{e['slots']}@StackAny,
            }}
        }}
        component {e['component']}
        {{
            Recipes = {e['recipes']},
            StartMode = Manual,
            inputGroup = craft_inputs,
            outputGroup = craft_outputs,
            actionAnim = {e['anim']},
        }}
        component SpriteConfig
        {{
            health = {e['health']},
            skillBaseHealth = {e['skill_health']},
{faces}
        }}
        component CraftRecipe
        {{
            timedAction = {e['action']},
            time = {e['time']},
            category = {kf_category.BUILD_CATEGORY},{skill}
            xpAward = {e['xp']},
            Tooltip = Tooltip_craft_{e['id']},
            inputs
            {{
{inputs}
            }}
        }}
    }}"""


def style_block(e):
    return f"""        entity {e['style']}
        {{
            LuaWindowClass = ISEntityWindow,
            DisplayName = IGUI_{e['id']},
            Icon = {e['icon']},
        }}"""


def i18n_lines():
    out = ["# Conservation de la viande (tools/gen_kf_preserve.py)."]
    for f in FOODS:
        out.append(f"ItemName|ItemName_Base.{f['id']}|{f['en']}|{f['fr']}")
        out.append(f"Tooltip|Tooltip_item_{f['id']}|{f['en_tip']}|{f['fr_tip']}")
    out.append(f"ItemName|ItemName_Base.{ORE['id']}|{ORE['en']}|{ORE['fr']}")
    out.append(f"Tooltip|Tooltip_item_{ORE['id']}|{ORE['en_tip']}|{ORE['fr_tip']}")
    for e in ENTITIES:
        out.append(f"IG_UI|IGUI_{e['id']}|{e['en']}|{e['fr']}")
        out.append(f"Tooltip|Tooltip_craft_{e['id']}|{e['en_tip']}|{e['fr_tip']}")
    out += [
        "Recipes|Recipe_KF_Grind_Salt|Grind Rock Salt|Broyer du sel gemme",
        "Recipes|Recipe_KF_Dry_Meat|Dry Meat|Sécher de la viande",
        "Recipes|Recipe_KF_Dry_Fish|Dry Fish|Sécher du poisson",
        "Recipes|Recipe_KF_Smoke_Meat|Smoke Meat|Fumer de la viande",
        "Recipes|Recipe_KF_Smoke_Fish|Smoke Fish|Fumer du poisson",
        "Recipes|Recipe_KF_Salt_Meat|Salt Meat|Mettre de la viande en saumure",
        "Tooltip|Tooltip_craft_KF_Salt|Grind a block of halite into table salt. Three "
        "measures per block, and it never spoils.|Broyer un bloc de halite en sel de table. "
        "Trois mesures par bloc, et ça ne s'abîme jamais.",
        "Tooltip|Tooltip_craft_KF_Dry|Hang it and wait. Rain and cold slow the rack down; "
        "a dry spell finishes it early.|Pendre et attendre. La pluie et le froid ralentissent "
        "la claie ; une période sèche l'achève plus tôt.",
        "Tooltip|Tooltip_craft_KF_Smoke|Cold smoke over embers. The smokehouse must be lit, "
        "and it eats charcoal.|De la fumée froide sur des braises. Le fumoir doit être "
        "allumé, et il consomme du charbon.",
        "Tooltip|Tooltip_craft_KF_Salted|Pack meat in salt inside a sealed jar. A month "
        "before it turns, against two days for the raw cut.|Emballer la viande dans le sel, "
        "en bocal fermé. Un mois avant qu'elle tourne, contre deux jours pour le morceau cru.",
        "IG_UI|IGUI_KF_SaltVein|Halite Seam|Filon de halite",
    ]
    return out


def main():
    items = ["module Base", "{", ore_item(), ""]
    for f in FOODS:
        items.append(food_item(f))
        items.append("")
    items.append("}")

    blocks = ["module Base", "{", grind_salt(), "",
              dry_recipe("KF_Dry_Meat", RAW_MEAT, "KF_DriedMeat", 86400,
                         "Dry Meat", "Sécher de la viande"), "",
              dry_recipe("KF_Dry_Fish", RAW_FISH, "KF_DriedFish", 64800,
                         "Dry Fish", "Sécher du poisson"), "",
              smoke_recipe("KF_Smoke_Meat", RAW_MEAT, "KF_SmokedMeat", 43200,
                           "Smoke Meat", "Fumer de la viande"), "",
              smoke_recipe("KF_Smoke_Fish", RAW_FISH, "KF_SmokedFish", 32400,
                           "Smoke Fish", "Fumer du poisson"), "",
              salt_recipe(), "", "}"]

    ents = ["module Base", "{"]
    for e in ENTITIES:
        ents.append(entity_block(e))
        ents.append("")
    ents.append("}")

    xui = ["module Base", "{", "    xuiSkin default", "    {"]
    for e in ENTITIES:
        xui.append(style_block(e))
    xui += ["    }", "}"]

    OUT_ITEMS.write_text("\n".join(items).replace("\n\n}", "\n}") + "\n",
                         encoding="utf-8", newline="\n")
    OUT_RECIPES.write_text(
        kf_xp.rescale(kf_category.rebrand("\n".join(blocks).replace("\n\n}", "\n}"))) + "\n",
        encoding="utf-8", newline="\n")
    OUT_ENTITIES.write_text(
        kf_category.rebrand("\n".join(ents).replace("\n\n}", "\n}")) + "\n",
        encoding="utf-8", newline="\n")
    OUT_XUI.write_text("\n".join(xui) + "\n", encoding="utf-8", newline="\n")
    I18N.write_text("\n".join(i18n_lines()) + "\n", encoding="utf-8", newline="\n")

    print(f"{len(FOODS) + 1} objets, 6 recettes, {len(ENTITIES)} entites")
    for f in (OUT_ITEMS, OUT_RECIPES, OUT_ENTITIES, OUT_XUI, I18N):
        print(f"  ecrit {f.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
