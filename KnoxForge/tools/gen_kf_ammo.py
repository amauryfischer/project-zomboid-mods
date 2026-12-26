#!/usr/bin/env python3
"""Genere la chaine de rechargement : douilles, amorces, plomb, cartouches.

Le jeu de base ne fabrique aucune munition. Il n'a ni douille, ni amorce, ni
projectile ; sa seule recette de munitions, GatherGunpowder, DEMONTE une
cartouche pour en tirer un dixieme de pot de poudre. Voir
docs/research/2026-09-06-vanilla-munitions.md.

⚠️ Contrainte qui commande tout le lot : `AmmoType` est un registre Java fige de
dix entrees, chacune liee a UN identifiant d'objet, et le rechargement compare
des identifiants EXACTS (`ISReloadWeaponAction`, `ISLoadBulletsInMagazine`).
Une cartouche `KF_Bullets9mm` ne serait jamais tirable, quels que soient ses
tags. Les recettes produisent donc litteralement `Base.Bullets9mm` et consorts.
C'est la doctrine de gen_kf_outlets.py : sortir du vanilla, pas un doublon.

⚠️ La poudre est un drainable a UseDelta 0.1 : `item 2 [Base.GunPowder]`
demande deux UTILISATIONS, soit un cinquieme de pot, pas deux pots.

Ce que Knox Forge apportait deja et qui ne servait a rien :
  laiton  (fusion au creuset -> Base.BrassIngot, orphelin en vanilla)
  plomb   (KF_Smelt_Lead  -> KF_LeadIngot, deux recettes d'alliage)
  poudre  (KF_Grind_BlackPowder -> Base.GunPowder, deux bombes vanilla)

Relancer apres modification des tables ; ne jamais editer les .txt a la main.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_ITEMS = ROOT / "Contents/mods/KnoxForge/42/media/scripts/items_kf_ammo.txt"
OUT_RECIPES = ROOT / "Contents/mods/KnoxForge/42/media/scripts/recipes_kf_ammo.txt"
OUT_LUA = ROOT / "Contents/mods/KnoxForge/42/media/lua/shared/KnoxForge_AmmoData.lua"
I18N = ROOT / "tools/i18n/ammo.txt"

ANVIL = "KnoxForgeAnvil;PrimitiveForge"
FURNACE = "KnoxForgeFurnace;PrimitiveFurnace"

# --------------------------------------------------------------------------
# Composants. Trois familles de douilles couvrent les neuf calibres : le jeu
# n'a que trois silhouettes de cartouche, inutile d'en modeler neuf.
# --------------------------------------------------------------------------
COMPONENTS = [
    dict(id="KF_BulletMold", icon="BulletMold", weight=1.2,
         en="Bullet Mould", fr="Moule à balles",
         tags="base:kfbulletmold", cond=80, cond_one_in=30,
         model="IronIngotMold",
         en_tip="Hinged iron mould. Pour lead in, tip the balls out, cast again.",
         fr_tip="Moule de fer à charnière. On y coule le plomb, on renverse, on recommence."),
    dict(id="KF_CasePistol", icon="KF_CasePistol", weight=0.004,
         en="Pistol Case", fr="Douille de poing",
         en_tip="Drawn brass, ready for a primer. Fits the five handgun calibres.",
         fr_tip="Laiton étiré, prêt à recevoir une amorce. Convient aux cinq calibres de poing."),
    dict(id="KF_CaseRifle", icon="KF_CaseRifle", weight=0.008,
         en="Rifle Case", fr="Douille de fusil",
         en_tip="A longer case with a thicker head: rifle pressures are not handgun pressures.",
         fr_tip="Une douille plus longue, à culot épais : la pression d'un fusil n'est pas celle d'un pistolet."),
    dict(id="KF_CaseShotgun", icon="KF_CaseShotgun", weight=0.012,
         en="Shotshell Hull", fr="Douille de chasse",
         en_tip="Brass head, paper body. Cheap, and it splits after a few reloads.",
         fr_tip="Culot de laiton, corps de papier. Peu cher, et ça se fend au bout de quelques recharges."),
    dict(id="KF_Primer", icon="KF_Primer", weight=0.001,
         en="Primer", fr="Amorce",
         en_tip="A copper cup with a pinch of powder. Without it the cartridge is inert.",
         fr_tip="Une coupelle de cuivre et une pincée de poudre. Sans elle la cartouche est inerte."),
    dict(id="KF_LeadShot", icon="KF_LeadShot", weight=0.006,
         en="Cast Shot", fr="Plomb coulé",
         en_tip="Lead balls straight from the mould, still warm.",
         fr_tip="Des balles de plomb sorties du moule, encore tièdes."),
]

# --------------------------------------------------------------------------
# Cartouches. « powder » compte des utilisations de drainable, pas des pots.
# --------------------------------------------------------------------------
PISTOL = ["Bullets9mm", "Bullets45", "Bullets38", "Bullets357", "Bullets44"]
RIFLE = ["308Bullets", "556Bullets", "3030Bullets"]

CARTRIDGES = [
    dict(id="KF_Load_9mm", out="Base.Bullets9mm", case="KF_CasePistol",
         qty=10, shot=10, powder=2, skill=5, time=400,
         en="Load 9mm Rounds", fr="Charger des cartouches 9 mm"),
    dict(id="KF_Load_45", out="Base.Bullets45", case="KF_CasePistol",
         qty=10, shot=12, powder=2, skill=5, time=400,
         en="Load .45 Rounds", fr="Charger des cartouches .45"),
    dict(id="KF_Load_38", out="Base.Bullets38", case="KF_CasePistol",
         qty=10, shot=8, powder=2, skill=5, time=400,
         en="Load .38 Rounds", fr="Charger des cartouches .38"),
    dict(id="KF_Load_357", out="Base.Bullets357", case="KF_CasePistol",
         qty=10, shot=10, powder=3, skill=6, time=420,
         en="Load .357 Rounds", fr="Charger des cartouches .357"),
    dict(id="KF_Load_44", out="Base.Bullets44", case="KF_CasePistol",
         qty=10, shot=14, powder=3, skill=6, time=420,
         en="Load .44 Rounds", fr="Charger des cartouches .44"),
    dict(id="KF_Load_308", out="Base.308Bullets", case="KF_CaseRifle",
         qty=10, shot=18, powder=4, skill=7, time=500,
         en="Load .308 Rounds", fr="Charger des cartouches .308"),
    dict(id="KF_Load_556", out="Base.556Bullets", case="KF_CaseRifle",
         qty=10, shot=14, powder=4, skill=7, time=500,
         en="Load 5.56 Rounds", fr="Charger des cartouches 5,56"),
    dict(id="KF_Load_3030", out="Base.3030Bullets", case="KF_CaseRifle",
         qty=10, shot=20, powder=5, skill=7, time=500,
         en="Load .30-30 Rounds", fr="Charger des cartouches .30-30"),
    dict(id="KF_Load_Shotgun", out="Base.ShotgunShells", case="KF_CaseShotgun",
         qty=10, shot=24, powder=5, skill=5, time=450,
         en="Load Shotgun Shells", fr="Charger des cartouches de chasse"),
]

# Demontage : le vanilla detruit la cartouche pour un dixieme de pot. Ici on
# recupere aussi la douille, ce qui est tout l'interet d'en avoir invente une.
PULLS = [
    dict(id="KF_Pull_Pistol", src=PISTOL, case="KF_CasePistol",
         qty=10, cases=8, powder=2, skill=3,
         en="Pull Handgun Rounds", fr="Démonter des cartouches de poing"),
    dict(id="KF_Pull_Rifle", src=RIFLE, case="KF_CaseRifle",
         qty=10, cases=8, powder=4, skill=4,
         en="Pull Rifle Rounds", fr="Démonter des cartouches de fusil"),
    dict(id="KF_Pull_Shotgun", src=["ShotgunShells"], case="KF_CaseShotgun",
         qty=10, cases=7, powder=4, skill=3,
         en="Pull Shotgun Shells", fr="Démonter des cartouches de chasse"),
]


def item_block(c):
    cond = ""
    if c.get("cond"):
        cond = (f"\n        ConditionMax = {c['cond']},"
                f"\n        ConditionLowerChanceOneIn = {c['cond_one_in']},")
    model = f"\n        WorldStaticModel = {c['model']}," if c.get("model") else ""
    tags = f"\n        Tags = {c['tags']},"if c.get("tags") else ""
    return f"""    item {c['id']}
    {{
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = {c['en']},
        Weight = {c['weight']},
        Icon = {c['icon']},{cond}{model}{tags}
        Tooltip = Tooltip_item_{c['id']},
    }}"""


def mould_recipe():
    return """    craftRecipe KF_Craft_BulletMold
    {
        time = 400,
        SkillRequired = Blacksmith:4,
        xpAward = Blacksmith:80,
        Tags = %s,
        category = Packing,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_item_KF_BulletMold,
        inputs
        {
            item 1 tags[base:smithinghammer;base:hammer] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:tongs] mode:keep flags[MayDegradeLight],
            item 2 tags[base:barstockhalf],
            item 1 tags[base:charcoal],
        }
        outputs
        {
            item 1 Base.KF_BulletMold,
        }
    }""" % ANVIL


def cast_recipe():
    """Couler le plomb. Au fourneau, pas a l'enclume : le plomb fond a 327 °C,
    on ne le martele pas."""
    return """    craftRecipe KF_Cast_LeadShot
    {
        time = 350,
        SkillRequired = Blacksmith:3,
        xpAward = Blacksmith:60,
        AllowBatchCraft = true,
        Tags = %s,
        category = Packing,
        timedAction = Making_With_Kiln,
        Tooltip = Tooltip_craft_KF_Cast,
        inputs
        {
            item 1 [Base.KF_BulletMold] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:tongs] mode:keep flags[MayDegradeLight],
            item 1 [Base.KF_LeadIngot;Base.KF_PewterIngot],
            item 2 tags[base:charcoal],
        }
        outputs
        {
            item 40 Base.KF_LeadShot,
        }
    }""" % FURNACE


CASES = [
    ("KF_Draw_CasePistol", "KF_CasePistol", 30, 5, 380,
     "Draw Pistol Cases", "Étirer des douilles de poing", ""),
    ("KF_Draw_CaseRifle", "KF_CaseRifle", 18, 6, 420,
     "Draw Rifle Cases", "Étirer des douilles de fusil", ""),
    ("KF_Draw_CaseShotgun", "KF_CaseShotgun", 16, 5, 380,
     "Roll Shotshell Hulls", "Rouler des douilles de chasse",
     "\n            item 2 [Base.SheetPaper2],"),
]


def case_recipe(rid, out, qty, skill, time, extra):
    return f"""    craftRecipe {rid}
    {{
        time = {time},
        SkillRequired = Blacksmith:{skill},
        xpAward = Blacksmith:{skill * 20},
        AllowBatchCraft = true,
        Tags = {ANVIL},
        category = Packing,
        timedAction = HammerMetalStanding,
        Tooltip = Tooltip_craft_KF_Case,
        inputs
        {{
            item 1 tags[base:smithinghammer;base:hammer] mode:keep flags[Prop1;MayDegradeLight],
            item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[MayDegradeLight],
            item 1 [Base.BrassIngot;Base.KF_CupronickelIngot],{extra}
        }}
        outputs
        {{
            item {qty} Base.{out},
        }}
    }}"""


def primer_recipe():
    return """    craftRecipe KF_Craft_Primer
    {
        time = 300,
        SkillRequired = Blacksmith:5,
        xpAward = Blacksmith:100,
        AllowBatchCraft = true,
        Tags = %s,
        category = Packing,
        timedAction = Making,
        Tooltip = Tooltip_craft_KF_Primer,
        inputs
        {
            item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop1;MayDegradeLight],
            item 1 [Base.CopperScrap;2:Base.CopperIngot],
            item 2 [Base.GunPowder],
        }
        outputs
        {
            item 24 Base.KF_Primer,
        }
    }""" % ANVIL


# ⚠️ Le chargement se fait sur une table, pas a l'enclume. Deux raisons : on
# n'a pas besoin de feu pour visser une balle dans une douille, et surtout
# KnoxForge_HeatHook refuse toute recette portant un tag chaud tant que la
# station est froide — une cartouche taguee KnoxForgeAnvil serait grisee devant
# une enclume eteinte, alors qu'elle devrait se monter n'importe ou.
def cartridge_recipe(c):
    return f"""    craftRecipe {c['id']}
    {{
        time = {c['time']},
        SkillRequired = Blacksmith:{c['skill']},
        xpAward = Blacksmith:{c['skill'] * 20},
        AllowBatchCraft = true,
        Tags = AnySurfaceCraft,
        category = Packing,
        timedAction = Making,
        Tooltip = Tooltip_craft_KF_Load,
        inputs
        {{
            item {c['qty']} [Base.{c['case']}],
            item {c['qty']} [Base.KF_Primer],
            item {c['shot']} [Base.KF_LeadShot],
            item {c['powder']} [Base.GunPowder],
        }}
        outputs
        {{
            item {c['qty']} {c['out']},
        }}
    }}"""


def pull_recipe(p):
    src = ";".join("Base." + s for s in p["src"])
    return f"""    craftRecipe {p['id']}
    {{
        time = 250,
        SkillRequired = Blacksmith:{p['skill']},
        xpAward = Blacksmith:{p['skill'] * 20},
        AllowBatchCraft = true,
        Tags = AnySurfaceCraft,
        category = Packing,
        timedAction = Making,
        Tooltip = Tooltip_craft_KF_Pull,
        inputs
        {{
            item 1 tags[base:metalworkingpliers;base:pliers;base:tongs] mode:keep flags[Prop1;MayDegradeLight],
            item {p['qty']} [{src}] mode:destroy,
        }}
        outputs
        {{
            item {p['cases']} Base.{p['case']},
            item {p['powder']} Base.GunPowder flags[HasOneUse],
        }}
    }}"""


def lua_file():
    """La table que lit le ramassage des douilles au tir.

    Un calibre par identifiant de munition : le hook lit `getAmmoType()` sur
    l'arme, en tire la cle de l'objet, et sait quelle douille rendre.
    """
    rows = []
    for name in PISTOL:
        rows.append(f'    ["Base.{name}"] = "Base.KF_CasePistol",')
    for name in RIFLE:
        rows.append(f'    ["Base.{name}"] = "Base.KF_CaseRifle",')
    rows.append('    ["Base.ShotgunShells"] = "Base.KF_CaseShotgun",')
    body = "\n".join(rows)
    return f"""--[[
    Knox Forge - Quelle douille laisse quelle cartouche (partage, GENERE)
    ---------------------------------------------------------------------
    Genere par tools/gen_kf_ammo.py. Ne pas editer : relancer le generateur.
]]

if KnoxForge == nil then KnoxForge = {{}} end
KnoxForge.AmmoData = {{}}

KnoxForge.AmmoData.CaseFor = {{
{body}
}}

return KnoxForge.AmmoData
"""


def i18n_lines():
    out = ["# Chaine de rechargement (tools/gen_kf_ammo.py)."]
    for c in COMPONENTS:
        out.append(f"ItemName|ItemName_Base.{c['id']}|{c['en']}|{c['fr']}")
        out.append(f"Tooltip|Tooltip_item_{c['id']}|{c['en_tip']}|{c['fr_tip']}")
    out.append("Recipes|Recipe_KF_Craft_BulletMold|Bullet Mould|Moule à balles")
    out.append("Recipes|Recipe_KF_Cast_LeadShot|Cast Shot|Couler du plomb")
    for rid, _, _, _, _, en, fr, _ in CASES:
        out.append(f"Recipes|Recipe_{rid}|{en}|{fr}")
    out.append("Recipes|Recipe_KF_Craft_Primer|Primers|Amorces")
    for c in CARTRIDGES:
        out.append(f"Recipes|Recipe_{c['id']}|{c['en']}|{c['fr']}")
    for p in PULLS:
        out.append(f"Recipes|Recipe_{p['id']}|{p['en']}|{p['fr']}")
    out += [
        "Tooltip|Tooltip_craft_KF_Cast|Pour molten lead into the mould. One ingot is worth "
        "forty balls, and the mould survives the pour.|Couler du plomb fondu dans le moule. "
        "Un lingot vaut quarante balles, et le moule survit à la coulée.",
        "Tooltip|Tooltip_craft_KF_Case|Draw brass into cases over the horn. The alloy the "
        "foundry makes and nothing else uses.|Étirer du laiton en douilles sur la bigorne. "
        "L'alliage que la fonderie produit et que rien d'autre ne consomme.",
        "Tooltip|Tooltip_craft_KF_Primer|Copper cups charged with a pinch of powder. "
        "Handle them gently.|Des coupelles de cuivre chargées d'une pincée de poudre. "
        "À manipuler doucement.",
        "Tooltip|Tooltip_craft_KF_Load|Case, primer, shot and a measure of powder. The "
        "rounds come out identical to the ones the world drops, because they are the same "
        "rounds.|Douille, amorce, plomb et une mesure de poudre. Les cartouches sortent "
        "identiques à celles qu'on ramasse, parce que ce sont les mêmes.",
        "Tooltip|Tooltip_craft_KF_Pull|Take a cartridge apart instead of firing it: the "
        "case comes back whole, and the powder with it.|Démonter une cartouche plutôt que "
        "la tirer : la douille revient entière, et la poudre avec.",
    ]
    return out


def main():
    items = ["module Base", "{"]
    for c in COMPONENTS:
        items.append(item_block(c))
        items.append("")
    items.append("}")

    blocks = ["module Base", "{", mould_recipe(), "", cast_recipe(), ""]
    for rid, out, qty, skill, time, _, _, extra in CASES:
        blocks.append(case_recipe(rid, out, qty, skill, time, extra))
        blocks.append("")
    blocks.append(primer_recipe())
    blocks.append("")
    for c in CARTRIDGES:
        blocks.append(cartridge_recipe(c))
        blocks.append("")
    for p in PULLS:
        blocks.append(pull_recipe(p))
        blocks.append("")
    blocks.append("}")

    OUT_ITEMS.write_text("\n".join(items).replace("\n\n}", "\n}") + "\n",
                         encoding="utf-8", newline="\n")
    OUT_RECIPES.write_text(
        kf_xp.rescale(kf_category.rebrand("\n".join(blocks).replace("\n\n}", "\n}"))) + "\n",
        encoding="utf-8", newline="\n")
    OUT_LUA.write_text(lua_file(), encoding="utf-8", newline="\n")
    I18N.write_text("\n".join(i18n_lines()) + "\n", encoding="utf-8", newline="\n")

    n = 2 + len(CASES) + 1 + len(CARTRIDGES) + len(PULLS)
    print(f"{len(COMPONENTS)} composants, {n} recettes")
    for f in (OUT_ITEMS, OUT_RECIPES, OUT_LUA, I18N):
        print(f"  ecrit {f.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
