#!/usr/bin/env python3
"""Genere les trois stations du mod : media/scripts/entities_knox_forge.txt et
entities_knox_forge_xuiSkin.txt.

Les stations n'avaient pas de generateur : les deux fichiers etaient les seuls
scripts du mod ecrits a la main, donc les seuls ou une retouche pouvait diverger
de la table qui la justifie. Ils sont produits ici, depuis STATIONS.

Ce que chaque station accepte se lit dans son champ `recipes` :

  KF_Forge    KnoxForgeFurnace;PrimitiveFurnace
              Le feu de pierres et d'argile : minerais courants, alliages a bas
              point de fusion, cuisson des creusets.
  KF_Foundry  KnoxForgeFoundry;PrimitiveFurnace;Furnace
              Tout ce que fait la forge, plus ce qu'elle ne peut pas monter en
              temperature : refractaires, aciers allies, coulees en volume.
              Le tag KnoxForgeFoundry est ce qui lui appartient en propre.
  KF_Anvil    KnoxForgeAnvil;PrimitiveForge
              Le martelage a froid relatif : barres, outils, gemmes, armes.

La fonderie porte en plus un couple Resources + CraftLogic : deux tremies
d'entree, un bac de sortie, et une coulee qui avance seule pendant que le
joueur est ailleurs. C'est un ajout au CraftBench, pas un remplacement — les
deux onglets cohabitent, d'ou le bloc `components` de l'entityStyle.

⚠️ Une tremie par entree de recette, exactement : ISWidgetCraftLogicInputControl
apparie la case i du foyer avec l'entree i de la recette et lit hors de la liste
si le foyer en declare moins. Les recettes taguees KnoxForgeMelt ont deux
entrees ; melt_inputs vaut donc 2.

Deux composants portent l'identite sensible de chaque station :

  SpriteOverlayConfig  le calque pose sur le sprite de base. Le style KFHeat
                       tient l'etat de chauffe : progress 0 = braises noyees de
                       cendre, progress 100 = foyer vif. C'est KnoxForge_Hearth
                       qui l'applique, depuis Heat.isHot().
  CraftBenchSounds     les sons de la station. AddInput / RemoveInput /
                       StartCraft sont lus par le jeu de base ; AddFuel /
                       LightFire / Running ne le sont par rien en B42 et sont
                       lus par KnoxForge_Hearth.

⚠️ Pas de `_` dans un nom de style : CraftLogic.getBestStyle decoupe la cle
`style_progress` sur ce caractere pour en relire le palier.

⚠️ Un sprite de SpriteConfig n'appartient qu'a une seule entite dans tout le jeu,
mods tiers compris : verifier tout nouveau `row` contre
tools/claimed_entity_sprites.txt avant de l'ajouter.

Relancer apres toute modification des tables ; ne jamais editer les .txt a la main.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_kf_tiles
import kf_category
import kf_xp

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "Contents/mods/KnoxForge/42/media/scripts"
OUT_ENTITIES = SCRIPTS / "entities_knox_forge.txt"
OUT_XUISKIN = SCRIPTS / "entities_knox_forge_xuiSkin.txt"
I18N = ROOT / "tools/i18n/stations.txt"

STATIONS = [
    dict(
        id="KF_Workshop", icon="Build_StickTable",
        name_en="Rough Workshop", name_fr="Atelier de fortune",
        # AnySurfaceCraft donne d'emblee toute la taille de pierre du jeu de
        # base : ses 22 recettes le portent deja. KnoxForgeWorkshop recoit
        # celles du mod et servira de socle au cumul d'un palier superieur,
        # comme les forges vanilla listent PrimitiveForge;Forge;AdvancedForge.
        recipes="AnySurfaceCraft;KnoxForgeWorkshop", overlay=False,
        # L'etabli de branchages du jeu, quatre orientations, deux cases
        # chacune. Son tiledef porte deja GenericCraftingSurface.
        grid_s=["crafted_04_96 crafted_04_97"],
        grid_e=["crafted_04_99", "crafted_04_98"],
        grid_n=["crafted_04_100 crafted_04_101"],
        grid_w=["crafted_04_103", "crafted_04_102"],
        sounds={"StartCraft": "BuildWoodenStructureSmall"},
        health=60, skill_health=10,
        # ⚠️ Aucun outil mode:keep et aucun SkillRequired : le marteau de
        # pierre se fabrique a mains nues et rien ne doit exiger l'atelier
        # pour le faire, sinon la premiere heure de jeu boucle.
        action="BuildLowNoTool",
        time=40, skill=None, xp="Woodwork:10",
        inputs=[
            "item 2 [Base.TreeBranch2;Base.WoodenStick2],",
            "item 2 [Base.Stone2],",
        ],
        tooltip_en="Two branches, two stones and a length of patience. It is not much "
                   "of a bench, but a shaped stone needs somewhere to rest while you work "
                   "it. Everything the bare hands could knap, this holds steady.",
        tooltip_fr="Deux branches, deux pierres et un peu de patience. Ce n'est pas "
                   "vraiment un établi, mais une pierre taillée a besoin de reposer "
                   "quelque part pendant qu'on la travaille. Tout ce que les mains nues "
                   "savaient tailler, il le tient d'aplomb.",
    ),
    dict(
        id="KF_Forge", icon="Build_PrimitiveFurnace",
        name_en="Forge", name_fr="Forge",
        recipes="KnoxForgeFurnace;PrimitiveFurnace", overlay=False,
        # ⚠️ crafted_02_12..15 sont les quatre quarts d'un meme foyer, pas
        # quatre orientations : en declarer un seul par face n'en montrait
        # qu'un quart. Meme grille que le fourneau III vanilla (8..11 froids).
        grid=["crafted_02_15 crafted_02_13", "crafted_02_12 crafted_02_14"],
        sprite_s="crafted_02_12", sprite_e="crafted_02_13",
        # Foyer ouvert : le feu craque a l'air libre.
        sounds={"AddFuel": "CampfireAddFuel", "LightFire": "CampfireLight",
                "Running": "CampfireRunning", "StartCraft": "SmithingHammerHit"},
        health=150, skill_health=50,
        time=50, skill=None, xp="Masonry:15",
        inputs=[
            "item 8 [Base.Stone2],",
            "item 4 [Base.Clay],",
        ],
        tooltip_en="A hearth of stone and clay. It smelts common ores, casts the "
                   "low-melting alloys and fires crucibles. Feed it charcoal before working. "
                   "Its mouth glows while the coals last, and the fire crackles in the open.",
        tooltip_fr="Un foyer de pierre et d'argile. Il fond les minerais courants, "
                   "coule les alliages à bas point de fusion et cuit les creusets. "
                   "Alimentez-le en charbon avant de travailler. Sa gueule rougeoie tant "
                   "que les braises tiennent, et le feu y craque à l'air libre.",
    ),
    dict(
        id="KF_Foundry", icon="Build_SmeltingFurnace",
        name_en="Foundry", name_fr="Fonderie",
        recipes="KnoxForgeFoundry;PrimitiveFurnace;Furnace", overlay=True,
        melt="KnoxForgeMelt", melt_inputs=2,
        sprite_s="crafted_02_31", sprite_e="crafted_02_28",
        # Four ferme a fort tirage : le feu y ronfle au lieu de craquer.
        sounds={"AddFuel": "FireplaceAddFuel", "LightFire": "FireplaceLight",
                "Running": "FireplaceRunning", "StartCraft": "SmithingHammerHit"},
        health=200, skill_health=60,
        time=80, skill="Masonry:2", xp="Masonry:30",
        inputs=[
            "item 1 tags[base:concrete] flags[DontRecordInput],",
            "item 20 [Base.StoneBlock],",
            "item 2 [Base.IronIngot],",
        ],
        tooltip_en="A tall furnace with a deep draught. It reaches temperatures the "
                   "forge never will: refractory metals, alloy steels, and whole "
                   "batches poured in one heat. It drinks fuel twice as fast, and coke "
                   "is what it wants. Its bed of coals blazes while it is lit, and the "
                   "draught roars behind the stone.",
        tooltip_fr="Un four haut, à fort tirage. Il atteint des températures que la "
                   "forge n'atteindra jamais : métaux réfractaires, aciers alliés, et "
                   "des charges entières coulées d'une seule chauffe. Il boit son "
                   "combustible deux fois plus vite, et c'est du coke qu'il réclame. Son "
                   "lit de braises flambe tant qu'elle est allumée, et le tirage ronfle "
                   "derrière la pierre.",
    ),
    dict(
        id="KF_Anvil", icon="Build_ForgeAdvanced",
        name_en="Anvil", name_fr="Enclume",
        recipes="KnoxForgeAnvil;PrimitiveForge",
        # crafted_02_0/1 et _3/2 sont les moities d'un meme etabli dessine sur
        # deux cases (SpriteGridPos le dit). N'en declarer qu'une n'affichait
        # qu'une demi-table.
        grid_s=["crafted_02_0 crafted_02_1"],
        grid_e=["crafted_02_3", "crafted_02_2"],
        # Pas de feu sur une enclume : elle se signale au marteau.
        sounds={"StartCraft": "SmithingHammerHit", "AddInput": "MetalBarDrop",
                "RemoveInput": "MetalBarDrop"},
        health=180, skill_health=60,
        time=70, skill="Masonry:1", xp="Masonry:20",
        inputs=[
            "item 6 [Base.Stone2],",
            "item 1 [Base.LargeStone],",
            "item 2 [Base.IronIngot],",
        ],
        tooltip_en="A block to hammer on. Bars, tools, blades and gems are shaped here, "
                   "never melted. It never lights: it answers with the ring of the hammer.",
        tooltip_fr="Un bloc sur lequel frapper. Barres, outils, lames et gemmes s'y "
                   "façonnent, jamais ne s'y fondent. Elle ne s'allume jamais : elle "
                   "répond au marteau.",
    ),
]


# Le calque de chauffe est pose par KnoxForge_Hearth.lua, qui compose la cle
# `<style>_<progress>` attendue par SpriteOverlayConfig.setStyle().
HEAT_STYLE = "KFHeat"
HEAT_PROGRESS = {"cold": 0, "hot": 100}

# Le calque d'une coulee en cours. CraftLogic le pose lui-meme depuis
# l'overlayStyle de la recette, en composant `KFMelt_<progression>` : un seul
# palier suffit, getBestStyle retient toujours le plus haut sous la progression
# courante. Le foyer reste donc au blanc du debut a la fin de la coulee, au
# lieu de retomber sur les braises froides de KFHeat.
MELT_STYLE = "KFMelt"


def _faces(st, state):
    out = []
    for face in ("S", "E"):
        row = gen_kf_tiles.HEARTH_SPRITES[(st["id"], face, state)]
        out.append(f"""                    face {face}
                    {{
                        layer
                        {{
                            row = {row},
                        }}
                    }}""")
    return "\n".join(out)


def _step(progress, faces):
    return "                progress %d\n                {\n%s\n                }" % (progress, faces)


def _style(name, steps):
    return (f"            style {name}\n            {{\n"
            + "\n".join(steps) + "\n            }")


def overlay(st):
    """Le bloc SpriteOverlayConfig d'une station a foyer, vide pour les autres."""
    if not st.get("overlay"):
        return ""
    heat = [_step(progress, _faces(st, state))
            for state, progress in sorted(HEAT_PROGRESS.items(), key=lambda kv: kv[1])]
    styles = [_style(HEAT_STYLE, heat)]
    if st.get("melt"):
        styles.append(_style(MELT_STYLE, [_step(0, _faces(st, "melt"))]))
    return ("\n        component SpriteOverlayConfig\n        {\n"
            + "\n".join(styles) + "\n        }")


def melt(st):
    """Le couple Resources + CraftLogic de la coulee chargee.

    Le groupe d'entree compte une tremie par entree de recette : le panneau
    apparie les deux listes par index. Le groupe de sortie n'en a qu'une, en
    StackAny, parce que rien n'y apparie quoi que ce soit et qu'une coulee peut
    rendre plus d'un type d'objet.
    """
    if not st.get("melt"):
        return ""
    hoppers = "\n".join("                Item@Input@20," for _ in range(st["melt_inputs"]))
    return f"""
        component Resources
        {{
            group craft_inputs
            {{
{hoppers}
            }}
            group craft_outputs
            {{
                Item@Output@20@StackAny,
            }}
        }}
        component CraftLogic
        {{
            Recipes = {st['melt']},
            StartMode = Manual,
            inputGroup = craft_inputs,
            outputGroup = craft_outputs,
            actionAnim = Loot,
        }}"""


def sounds(st):
    """Le bloc CraftBenchSounds. Les cles sont libres : le jeu de base ne lit
    que AddInput, RemoveInput et StartCraft, le mod lit les trois autres."""
    entries = st.get("sounds") or {}
    if not entries:
        return ""
    lines = "\n".join(f"            {k} = {v}," for k, v in sorted(entries.items()))
    return "\n        component CraftBenchSounds\n        {\n" + lines + "\n        }"


# Une station tient sur une case et regarde vers le sud ou vers l'est, sauf
# celles dont l'art vanilla est dessine sur plusieurs cases : celles-la n'ont
# pas d'orientation et se declarent en grille, une ligne par rangee de cases.
# C'est ce que fait le fourneau III du jeu de base avec ce meme jeu de sprites.
def faces(st):
    def block(face, rows):
        body = "\n".join(f"                    row = {row}," for row in rows)
        return ("            face %s\n            {\n"
                "                layer\n                {\n%s\n"
                "                }\n            }" % (face, body))

    grid = st.get("grid")
    if grid:
        return block("SINGLE", grid)
    # Une orientation peut elle-meme tenir sur plusieurs cases : « grid_s » et
    # « grid_e » donnent alors une ligne par rangee. L'ordre suit SpriteGridPos,
    # ou X est le rang du jeton dans la ligne et Y le rang de la ligne.
    return "\n".join(
        block(face, st.get("grid_" + face.lower()) or [st["sprite_" + face.lower()]])
        for face in ("S", "E", "N", "W")
        if st.get("grid_" + face.lower()) or st.get("sprite_" + face.lower()))


def entity(st):
    skill = f"\n            SkillRequired = {st['skill']}," if st["skill"] else ""
    inputs = "\n".join(f"                {line}" for line in st["inputs"])
    return f"""    entity {st['id']}
    {{
        component UiConfig
        {{
            xuiSkin = default,
            entityStyle = ES_{st['id']},
            uiEnabled = true,
        }}
        component CraftBench
        {{
            Recipes = {st['recipes']},
        }}{melt(st)}
        component SpriteConfig
        {{
            health = {st['health']},
            skillBaseHealth = {st['skill_health']},
{faces(st)}
        }}{overlay(st)}{sounds(st)}
        component CraftRecipe
        {{
            timedAction = {st.get('action', 'Make_With_Brick_Low')},
            time = {st['time']},
            category = {kf_category.BUILD_CATEGORY},{skill}
            xpAward = {st['xp']},
            Tooltip = Tooltip_craft_{st['id']},
            inputs
            {{
{inputs}
            }}
        }}
    }}"""


# Sans ce bloc, les deux composants d'artisanat heritent du style d'entite par
# defaut (media/scripts/xui/defaultskin/x_entity.txt), qui les nomme tous les
# deux EC_Workstation : la fenetre de la fonderie afficherait deux onglets
# homonymes. On ne redeclare que ce qui doit changer, le reste est copie.
COMPONENT_TABS = """
            components
            {{
                CraftBench
                {{
                    LuaPanelClass = ISCraftBenchPanel,
                    DisplayName = IGUI_KF_Tab_Bench,
                    Icon = {icon},
                    Enabled = true,
                    ListOrderZ = 1000,
                }}
                CraftLogic
                {{
                    LuaPanelClass = ISCraftLogicPanel,
                    DisplayName = IGUI_KF_Tab_Melt,
                    Icon = Build_FurnaceAdvanced,
                    Enabled = true,
                    ListOrderZ = 1100,
                }}
            }}"""


def style(st):
    tabs = COMPONENT_TABS.format(icon=st["icon"]) if st.get("melt") else ""
    return f"""        entity ES_{st['id']}
        {{
            LuaWindowClass = ISEntityWindow,
            DisplayName = IGUI_{st['id']},
            Icon = {st['icon']},{tabs}
        }}"""


def main():
    entities = ["module Base", "{"]
    for st in STATIONS:
        entities.append(entity(st))
        entities.append("")
    entities.append("}")
    OUT_ENTITIES.write_text(
        kf_xp.rescale("\n".join(entities).replace("\n\n}", "\n}")) + "\n",
        encoding="utf-8", newline="\n")

    skin = ["module Base", "{", "    xuiSkin default", "    {"]
    for st in STATIONS:
        skin.append(style(st))
    skin += ["    }", "}"]
    OUT_XUISKIN.write_text("\n".join(skin) + "\n", encoding="utf-8", newline="\n")

    i18n = ["# Noms et infobulles des trois stations (tools/gen_kf_stations.py).",
            "# Le nom pose vient du DisplayName de l'entityStyle, pas d'une cle Recipes."]
    for st in STATIONS:
        i18n.append(f"IG_UI|IGUI_{st['id']}|{st['name_en']}|{st['name_fr']}")
        i18n.append(f"Tooltip|Tooltip_craft_{st['id']}|{st['tooltip_en']}|{st['tooltip_fr']}")
    I18N.write_text("\n".join(i18n) + "\n", encoding="utf-8", newline="\n")

    print(f"{len(STATIONS)} stations ecrites dans {OUT_ENTITIES.relative_to(ROOT)}")
    print(f"fragment de traduction : {I18N.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
