#!/usr/bin/env python3
"""Genere les traitements d'armes : enduits consommables et forgeages permanents.

Deux familles, deux logiques :

  enduits    un pot fabriquable, applique sur une arme, donne N charges qui se
             decomptent au contact et produisent un effet sur le zombie touche.
             Cumulables entre eux.
  forgeages  appliques une fois a l'enclume, modifient les statistiques de
             l'arme pour de bon. Chaque arme n'a qu'un nombre limite
             d'emplacements, donne par la solidite de sa lame.

Ce fichier est la source unique : il ecrit les items, les recettes, le fragment
de traduction ET la table Lua que lisent les modules d'execution. Aucune de ces
quatre sorties ne doit etre editee a la main.

Les effets eux-memes vivent dans lua/client/KnoxForge_TreatEffects.lua ; ici ne
sont decrits que leurs parametres numeriques.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_category
import kf_xp

ROOT = pathlib.Path(__file__).resolve().parent.parent
MEDIA = ROOT / "Contents/mods/KnoxForge/42/media"
OUT_ITEMS = MEDIA / "scripts/items_kf_treat.txt"
OUT_RECIPES = MEDIA / "scripts/recipes_kf_treat.txt"
OUT_LUA = MEDIA / "lua/shared/KnoxForge_TreatData.lua"
I18N = ROOT / "tools/i18n/treat.txt"

STATION = "KnoxForgeAnvil;PrimitiveForge"

# --------------------------------------------------------------------------
# Enduits : le pot, sa recette, ses charges, ses parametres d'effet.
#
# « charges » est le nombre de coups portes avant que l'enduit ne parte. Les
# effets les plus lourds en ont le moins : le feu et l'electricite se paient.
# --------------------------------------------------------------------------
COATS = [
    dict(
        id="Fire", charges=12, color=(255, 140, 45),
        en="Incendiary Coating", fr="Enduit incendiaire",
        skill=2, time=250,
        inputs=["item 2 [Base.KF_SulfurChunk]",
                "item 2 tags[base:charcoal]",
                "item 2 [Base.Twine]"],
        # Probabilite par coup : a 100 % le premier zombie touche ramene le feu
        # dans la base. Le reste est une option de bac a sable.
        params={"chance": 0.35},
        en_tip="Sets struck zombies alight. Fire spreads: think before swinging indoors.",
        fr_tip="Embrase les zombies touchés. Le feu se propage : réfléchir avant de frapper à l'intérieur.",
    ),
    dict(
        id="Poison", charges=16, color=(120, 200, 70),
        en="Poison Coating", fr="Enduit toxique",
        skill=1, time=200,
        inputs=["item 2 [Base.RatPoison]",
                "item 1 [Base.KF_SulfurChunk]",
                "item 1 [Base.Twine]"],
        params={"damage": 0.55, "ticks": 6},
        en_tip="Struck zombies keep losing ground long after the blow. Quiet, and it finishes stragglers.",
        fr_tip="Le zombie touché continue de s'affaiblir bien après le coup. Silencieux, et ça achève les traînards.",
    ),
    dict(
        id="Shock", charges=10, color=(90, 170, 255),
        en="Shock Coating", fr="Enduit électrique",
        skill=3, time=250,
        inputs=["item 1 [Base.Battery]",
                "item 2 [Base.ElectricWire]",
                "item 2 [Base.CopperScrap]"],
        params={"staggerChance": 0.6, "knockChance": 0.25},
        en_tip="Throws the target back, and sometimes off its feet entirely.",
        fr_tip="Repousse la cible, et la met parfois complètement au sol.",
    ),
    dict(
        id="Frost", charges=10, color=(170, 225, 245),
        en="Freezing Coating", fr="Enduit givrant",
        skill=3, time=250,
        inputs=["item 3 [Base.Salt]",
                "item 1 [Base.KF_ZincIngot]",
                "item 1 [Base.Twine]"],
        # Le zombie ne ralentit pas : ses jambes lachent et il finit rampant.
        params={"crawlChance": 0.3},
        en_tip="Brittle legs give way: the target drops and crawls. The answer to sprinters.",
        fr_tip="Les jambes gelées cèdent : la cible s'effondre et rampe. La réponse aux sprinteurs.",
    ),
    dict(
        id="Acid", charges=12, color=(200, 220, 60),
        en="Corrosive Coating", fr="Enduit corrosif",
        skill=4, time=300,
        inputs=["item 3 [Base.KF_SulfurChunk]",
                "item 1 [Base.Bleach]",
                "item 1 [Base.Twine]"],
        # Ronge aussi la lame : c'est le prix du bonus de degats.
        params={"bonusDamage": 0.9, "selfWear": 0.2},
        en_tip="Bites deeper than steel should, and eats your own blade doing it.",
        fr_tip="Mord plus profond que l'acier ne devrait, et ronge ta propre lame au passage.",
    ),
]

# --------------------------------------------------------------------------
# Forgeages permanents : appliques a l'enclume, ils consomment un emplacement.
#
# « stat » nomme la methode HandWeapon touchee ; le module Lua sait comment
# l'appliquer. « cost » est le nombre d'emplacements pris (toujours 1
# aujourd'hui, mais la place est faite pour un traitement lourd).
# --------------------------------------------------------------------------
PERMS = [
    dict(
        id="Sharp", skill=2, cost=1,
        en="Honed", fr="Affûtage",
        inputs=["item 1 tags[base:whetstone] mode:keep flags[MayDegradeLight]",
                "item 1 tags[base:barstockquarter]"],
        params={"critical": 8},
        en_tip="Grinds the edge to a true bite: more critical hits.",
        fr_tip="Affûte le tranchant jusqu'au fil : plus de coups critiques.",
    ),
    dict(
        id="Sheath", skill=2, cost=1,
        en="Sheathed", fr="Gainage",
        inputs=["item 2 tags[base:barstockquarter]",
                "item 2 tags[base:charcoal]"],
        params={"durability": 1.6},
        en_tip="A forged collar around the weak point: the weapon lasts far longer.",
        fr_tip="Une virole forgée autour du point faible : l'arme dure bien plus longtemps.",
    ),
    dict(
        id="Hush", skill=3, cost=1,
        en="Muffled", fr="Feutrage",
        inputs=["item 2 [Base.LeatherStrips]",
                "item 2 [Base.RippedSheets]"],
        params={"noise": 0.5},
        en_tip="Leather and cloth swallow the impact. Kill without calling the street.",
        fr_tip="Le cuir et le tissu avalent l'impact. Tuer sans appeler toute la rue.",
    ),
    dict(
        id="Balance", skill=4, cost=1,
        en="Balanced", fr="Équilibrage",
        inputs=["item 1 tags[base:barstockquarter]",
                "item 2 [Base.Twine]"],
        params={"swing": 0.9, "endurance": 0.85},
        en_tip="Weight moved back toward the hand: faster swings, less fatigue.",
        fr_tip="La masse ramenée vers la main : frappes plus rapides, moins de fatigue.",
    ),
    dict(
        id="Reap", skill=6, cost=2,
        en="Reaping", fr="Fauchage",
        inputs=["item 3 tags[base:barstockquarter]",
                "item 3 tags[base:charcoal]"],
        params={"hits": 1},
        en_tip="A blade reworked to carry through: one swing reaches a second target.",
        fr_tip="Une lame retravaillée pour traverser : un balancement atteint une seconde cible.",
    ),

    # ----------------------------------------------------------------------
    # Sertissages de gemmes. Meme mecanique que les forgeages — permanents, un
    # emplacement, poses a l'enclume — mais rassembles dans leur propre
    # sous-menu, d'ou le drapeau « gem ».
    #
    # ⚠️ Ils ne touchent QUE des champs que la sauvegarde du moteur ecrit :
    # degats, portee, chance de toucher, solidite. Les cinq forgeages
    # ci-dessus, eux, portent sur des champs volatils et dependent de la
    # reapplication au balancement.
    #
    # Le mod taille deja les quatre gemmes brutes en gemmes vanilla, qui
    # n'avaient jusqu'ici aucun usage : ni le jeu de base ni aucun mod
    # installe n'en consomme une seule.
    # ----------------------------------------------------------------------
    dict(
        id="Ruby", skill=5, cost=1, gem=True,
        en="Ruby-set", fr="Serti de rubis",
        inputs=["item 1 [Base.Ruby]",
                "item 1 tags[base:barstockquarter]"],
        params={"damage": 1.15},
        en_tip="A ruby bedded into the head, and the weapon bites deeper.",
        fr_tip="Un rubis serti dans la tête, et l'arme mord plus profond.",
    ),
    dict(
        id="Sapphire", skill=5, cost=1, gem=True,
        en="Sapphire-set", fr="Serti de saphir",
        inputs=["item 1 [Base.Sapphire]",
                "item 1 tags[base:barstockquarter]"],
        params={"accuracy": 10},
        en_tip="A sapphire on the guard, cold against the wrist. The hand strays less.",
        fr_tip="Un saphir sur la garde, froid contre le poignet. La main s'égare moins.",
    ),
    dict(
        id="Emerald", skill=6, cost=1, gem=True,
        en="Emerald-set", fr="Serti d'émeraude",
        inputs=["item 1 [Base.Emerald]",
                "item 1 tags[base:barstockquarter]"],
        params={"range": 1.12},
        en_tip="An emerald at the pommel shifts the reach. You strike from a step further out.",
        fr_tip="Une émeraude au pommeau déplace l'allonge. On frappe d'un pas plus loin.",
    ),
    dict(
        id="Diamond", skill=8, cost=2, gem=True,
        en="Diamond-set", fr="Serti de diamant",
        inputs=["item 1 [Base.Diamond]",
                "item 2 tags[base:barstockquarter]",
                "item 2 tags[base:charcoal]"],
        params={"sturdy": 1.5},
        en_tip="Diamond dust worked into the edge. The piece outlasts everything around it.",
        fr_tip="De la poudre de diamant travaillée dans le fil. La pièce survit à tout ce qui l'entoure.",
    ),
]

# Emplacements disponibles selon la solidite de l'arme. Mesurer la piece plutot
# que tenir une liste d'armes evite d'avoir a la maintenir, et couvre du meme
# coup les armes des autres mods.
SLOT_TIERS = [(25, 4), (15, 3), (8, 2), (0, 1)]


def item_block(coat):
    return """    item KF_Coat_%(id)s
    {
        DisplayCategory = Material,
        ItemType = base:normal,
        DisplayName = %(en)s,
        Weight = 0.4,
        Icon = KF_Coat_%(id)s,
        StaticModel = ClayJar,
        WorldStaticModel = ClayJar,
        Tags = base:kfcoat,
        Tooltip = Tooltip_item_KF_Coat_%(id)s,
    }""" % coat


def recipe_block(coat):
    inputs = "\n".join("            %s," % line for line in coat["inputs"])
    return """    craftRecipe KF_Craft_Coat_%(id)s
    {
        time = %(time)d,
        SkillRequired = Blacksmith:%(skill)d,
        xpAward = Blacksmith:20,
        Tags = %(station)s,
        category = Metalworking,
        timedAction = Making,
        AllowBatchCraft = true,
        Tooltip = Tooltip_item_KF_Coat_%(id)s,
        inputs
        {
%(inputs)s
            item 1 tags[base:metalworkingpliers;base:tongs] mode:keep flags[Prop1;MayDegradeLight],
        }
        outputs
        {
            item 1 Base.KF_Coat_%(id)s,
        }
    }""" % dict(coat, station=STATION, inputs=inputs)


def lua_table(name, rows, extra):
    lines = ["KnoxForge.TreatData.%s = {" % name]
    for r in rows:
        params = ", ".join("%s = %s" % (k, v) for k, v in sorted(r["params"].items()))
        lines.append('    { id = "%s", %s params = { %s } },'
                     % (r["id"], extra(r), params))
    lines.append("}")
    return "\n".join(lines)


def lua_file():
    coats = lua_table(
        "Coats", COATS,
        lambda r: 'item = "Base.KF_Coat_%s", charges = %d, color = { %d, %d, %d },'
                  % (r["id"], r["charges"], *r["color"]))
    perms = lua_table(
        "Perms", PERMS,
        lambda r: 'skill = %d, cost = %d, gem = %s, inputs = %s,'
                  % (r["skill"], r["cost"],
                     "true" if r.get("gem") else "false",
                     lua_inputs(r["inputs"])))
    slots = ", ".join("{ %d, %d }" % row for row in SLOT_TIERS)
    return """--[[
    Knox Forge - Table des traitements d'armes (partage, GENERE)
    ------------------------------------------------------------
    Genere par tools/gen_kf_treat.py. Ne pas editer : relancer le generateur.

    Coats  enduits consommables : un pot donne « charges » coups.
    Perms  forgeages permanents : « cost » emplacements pris sur l'arme.
    Slots  (solidite minimale, emplacements) du plus exigeant au moins exigeant.
]]

if KnoxForge == nil then KnoxForge = {} end
KnoxForge.TreatData = {}

%s

%s

KnoxForge.TreatData.Slots = { %s }

return KnoxForge.TreatData
""" % (coats, perms, slots)


def lua_inputs(inputs):
    """Traduit les lignes de recette en couples lisibles par le module Lua.

    Les forgeages ne passent pas par une craftRecipe (elle perdrait la ModData
    de l'arme) : leurs ingredients sont preleves par l'action, il faut donc les
    decrire une seconde fois sous une forme que le Lua sait consommer.
    """
    out = []
    for line in inputs:
        parts = line.split()
        count = int(parts[1])
        keep = "mode:keep" in line
        if "tags[" in line:
            tag = line.split("tags[")[1].split("]")[0]
            out.append('{ tag = "%s", count = %d, keep = %s }'
                       % (tag, count, "true" if keep else "false"))
        else:
            full = line.split("[")[1].split("]")[0]
            out.append('{ item = "%s", count = %d, keep = %s }'
                       % (full, count, "true" if keep else "false"))
    return "{ " + ", ".join(out) + " }"


def i18n_lines():
    lines = ["# Traitements d'armes : enduits et forgeages (tools/gen_kf_treat.py)."]
    for c in COATS:
        lines.append("ItemName|ItemName_Base.KF_Coat_%(id)s|%(en)s|%(fr)s" % c)
        lines.append("Recipes|Recipe_KF_Craft_Coat_%(id)s|%(en)s|%(fr)s" % c)
        lines.append("Tooltip|Tooltip_item_KF_Coat_%(id)s|%(en_tip)s|%(fr_tip)s" % c)
        lines.append("IG_UI|IGUI_KF_Coat_%(id)s|%(en)s|%(fr)s" % c)
    for p in PERMS:
        lines.append("IG_UI|IGUI_KF_Perm_%(id)s|%(en)s|%(fr)s" % p)
        lines.append("IG_UI|IGUI_KF_PermTip_%(id)s|%(en_tip)s|%(fr_tip)s" % p)
    lines += [
        "ContextMenu|ContextMenu_KF_Coat|Apply coating|Appliquer un enduit",
        "ContextMenu|ContextMenu_KF_Perm|Rework at the anvil|Retravailler à l'enclume",
        "ContextMenu|ContextMenu_KF_Gem|Set a gem at the anvil|Sertir une gemme à l'enclume",
        "IG_UI|IGUI_KF_Treat_Charges|%1: %2 hits left|%1 : %2 coups restants",
        "IG_UI|IGUI_KF_Treat_Slots|Slots used: %1 / %2|Emplacements : %1 / %2",
        "IG_UI|IGUI_KF_Treat_NoSlot|No slot left on this weapon|Plus d'emplacement libre sur cette arme",
        "IG_UI|IGUI_KF_Treat_Already|Already applied|Déjà appliqué",
        "IG_UI|IGUI_KF_Treat_NoCoat|You have no jar of this coating|Aucun pot de cet enduit",
        "IG_UI|IGUI_KF_Treat_Missing|Missing materials|Matériaux manquants",
        "IG_UI|IGUI_KF_Treat_Skill|Blacksmith %1 required|Forgeron %1 requis",
        "IG_UI|IGUI_KF_Treat_NotWeapon|Melee weapons only|Armes de mêlée uniquement",
        "IG_UI|IGUI_KF_Treat_Done|%1 applied|%1 appliqué",
        "IG_UI|IGUI_KF_Treat_Worn|The coating on %1 has run out|L'enduit de %1 est épuisé",
        "IG_UI|IGUI_KF_Treat_NeedAnvil|Requires a Knox Forge anvil|Nécessite une enclume Knox Forge",
        "IG_UI|IGUI_KF_Handbook_S11_Title|Treating a weapon|Traiter une arme",
        "IG_UI|IGUI_KF_Handbook_S11|Right-click any melee weapon. Coatings are jars you craft and spend: they last a set number of hits and stack with each other. Reworks are done at the anvil, cost one slot each, and never come off. A weapon has one to four slots depending on how solid it is. ⚠️ The incendiary coating sets zombies alight and fire spreads: never swing it inside your own walls.|Clic droit sur n'importe quelle arme de mêlée. Les enduits sont des pots qu'on fabrique et qu'on dépense : ils durent un nombre de coups donné et se cumulent entre eux. Les forgeages se font à l'enclume, coûtent un emplacement chacun et ne partent jamais. Une arme a de un à quatre emplacements selon sa solidité. ⚠️ L'enduit incendiaire embrase les zombies et le feu se propage : ne jamais s'en servir entre ses propres murs.",
        "Sandbox|Sandbox_KnoxForge_TreatmentsEnabled|Weapon treatments|Traitements d'armes",
        "Sandbox|Sandbox_KnoxForge_TreatmentsEnabled_tooltip|Coatings and anvil reworks that add effects to melee weapons. Turn off to leave weapons untouched.|Enduits et forgeages qui ajoutent des effets aux armes de mêlée. Désactivez pour laisser les armes intactes.",
        "Sandbox|Sandbox_KnoxForge_FireOnHitPercent|Incendiary coating: ignition chance|Enduit incendiaire : chance d'embrasement",
        "Sandbox|Sandbox_KnoxForge_FireOnHitPercent_tooltip|Chance per hit that a struck zombie catches fire. Fire spreads to floors, walls and to you: raising this is a real risk, not just more damage.|Chance par coup qu'un zombie touché s'embrase. Le feu se propage aux sols, aux murs et à vous : augmenter cette valeur est un vrai risque, pas seulement plus de dégâts.",
    ]
    return lines


def main():
    items = ["module Base", "{"] + [item_block(c) + "\n" for c in COATS] + ["}"]
    OUT_ITEMS.write_text("\n".join(items).replace("\n\n}", "\n}") + "\n",
                         encoding="utf-8", newline="\n")

    recipes = ["module Base", "{"] + [recipe_block(c) + "\n" for c in COATS] + ["}"]
    text = "\n".join(recipes).replace("\n\n}", "\n}") + "\n"
    OUT_RECIPES.write_text(kf_xp.rescale(kf_category.rebrand(text)),
                           encoding="utf-8", newline="\n")

    OUT_LUA.write_text(lua_file(), encoding="utf-8", newline="\n")
    I18N.write_text("\n".join(i18n_lines()) + "\n", encoding="utf-8", newline="\n")

    print("%d enduits, %d forgeages" % (len(COATS), len(PERMS)))
    for p in (OUT_ITEMS, OUT_RECIPES, OUT_LUA, I18N):
        print("  ecrit %s" % p.relative_to(ROOT))


if __name__ == "__main__":
    main()
