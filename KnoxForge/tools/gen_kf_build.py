#!/usr/bin/env python3
"""Genere la construction a niveaux Knox Forge (coffres, murs, porte) depuis les
tables ci-dessous : media/scripts/entities_kf_build.txt,
entities_kf_build_xuiSkin.txt.

Aucun nouvel item ni aucune recette de station n'est necessaire pour ce lot :
tout se construit via le composant CraftRecipe embarque dans chaque entite (menu
Construire), avec des materiaux deja existants (vanilla + barres KF). Les deux
fichiers items/recipes restent donc des modules vides, generes pour respecter le
layout attendu plutot que pour porter du contenu.

Contrainte de sprite (voir docs/research/2026-09-03-construction-b42.md) : un
sprite ne peut etre revendique que par une seule entite dans tout le jeu. Chaque
sprite utilise ici a ete verifie libre (aucune entite vanilla ni entities_knox_forge.txt
ne le declare) au moment de l'ecriture ; relancer la verification si de nouvelles
entites sont ajoutees ailleurs dans le mod.

Relancer apres toute modification des tables ; ne jamais editer les .txt a la main.
"""
import io
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_kf_tiles
import kf_xp
import struct
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
MEDIA = ROOT / "Contents/mods/KnoxForge/42/media"
OUT_ENTITIES = MEDIA / "scripts/entities_kf_build.txt"
OUT_XUISKIN = MEDIA / "scripts/entities_kf_build_xuiSkin.txt"
TEXTURES = MEDIA / "textures"

# Sprites teintes produits par gen_kf_tiles.py : (palier, role, face) -> nom.
SPRITE = gen_kf_tiles.BUILD_SPRITES

PZ_PACKS = pathlib.Path("/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/texturepacks")

# --- Coffres --------------------------------------------------------------
# (entite, sprite libre, capacite tuile (documentation), skill, niveau,
#  xp, timedAction, tags recette, materiaux, icone construction, tooltip)
CHESTS = [
    dict(
        id="KF_IronCrate", display="Iron-Bound Crate", display_fr="Caisse cerclée de fer",
        sprite="location_military_generic_01_0", capacity=50,
        skill="Woodwork", level=2, tags="Carpentry", timed="BuildWoodenStructureMedium",
        health=200, skill_health=20,
        inputs=[
            "item 1 tags[base:hammer] mode:keep flags[Prop1;MayDegradeVeryLight],",
            "item 4 [Base.Plank],",
            "item 4 [Base.Nails],",
            "item 2 [Base.IronBar],",
        ],
        icon="Build_CrateMetal", tooltip="Tooltip_craft_crateDesc",
    ),
    dict(
        id="KF_SteelChest", display="Steel Chest", display_fr="Coffre en acier",
        sprite="carpentry_02_104", capacity=60,
        skill="MetalWelding", level=5, tags="Welding", timed="BuildMetalStructureMedium",
        health=280, skill_health=30,
        inputs=[
            "item 4 [Base.BlowTorch] flags[DontRecordInput],",
            "item 6 [Base.SteelBar],",
            "item 4 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        icon="Build_CrateMetal", tooltip="Tooltip_craft_crateDesc",
    ),
    dict(
        id="KF_TitaniumVault", display="Titanium Vault", display_fr="Coffre blindé en titane",
        sprite="crafted_05_46", capacity=60,
        skill="MetalWelding", level=8, tags="Welding", timed="BuildMetalStructureMedium",
        health=500, skill_health=60,
        inputs=[
            "item 4 [Base.BlowTorch] flags[DontRecordInput],",
            "item 8 [Base.KF_TitaniumBar],",
            "item 4 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        icon="Build_GunLocker", tooltip="Tooltip_craft_crateDesc",
    ),
]

# --- Murs -------------------------------------------------------------------
WALLS = [
    # Palier d'entree : le seul mur allie qui ne demande ni ossature prealable ni
    # chalumeau. Deux barres clouees sur des planches, la ou le mur metallique
    # vanilla reclame une ossature, trois toles, du chalumeau et des baguettes.
    # `base:barstock` accepte toute barre pleine, vanilla comme fonderie KF ;
    # les demi et quarts de barre portent un autre tag et sont donc exclus.
    dict(
        id="KF_ReinforcedWoodWall", display="Plated Wood Wall", display_fr="Mur en bois bardé de métal",
        face_w="walls_exterior_wooden_01_0", face_n="walls_exterior_wooden_01_1",
        corner="walls_exterior_wooden_01_27",
        health=600, skill_health=30, previous_stage=None,
        skill="Woodwork", level=2, tags=None, category="Carpentry", timed="BuildWallHammer",
        need_to_be_learn=False,
        inputs=[
            "item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 3 [Base.Plank],",
            "item 4 [Base.Nails],",
            "item 2 tags[base:barstock],",
        ],
        icon="Build_WallWood", tooltip="Tooltip_craft_KF_ReinforcedWoodWall",
    ),
    # Palier bas : la seule construction en dur que la chaine miniere alimente
    # entierement. Les murs vanilla de meme niveau reclament du ciment, qui ne se
    # fabrique pas ; ceux d'en dessous sont en bois et demandent des clous.
    dict(
        id="KF_DryStoneWall", display="Dry Stone Wall", display_fr="Mur en pierre sèche",
        face_w="walls_exterior_house_02_0", face_n="walls_exterior_house_02_1",
        corner="walls_exterior_house_02_2",
        health=350, skill_health=60, previous_stage=None,
        skill="Masonry", level=2, tags=None, category="Masonry", timed="BuildWallHammer",
        need_to_be_learn=False,
        inputs=[
            "item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:crudechisel;base:masonschisel] mode:keep flags[Prop2;MayDegradeLight],",
            "item 3 [Base.StoneBlock],",
        ],
        icon="Build_WallStone", tooltip="Tooltip_craft_KF_DryStone",
    ),
    dict(
        id="KF_DryStoneDoorFrame", display="Dry Stone Door Frame", display_fr="Cadre de porte en pierre sèche",
        face_w="walls_exterior_house_02_10", face_n="walls_exterior_house_02_11",
        corner="walls_exterior_house_02_2",
        health=350, skill_health=60, previous_stage=None,
        skill="Masonry", level=2, tags=None, category="Masonry", timed="BuildWallHammer",
        need_to_be_learn=False,
        inputs=[
            "item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:crudechisel;base:masonschisel] mode:keep flags[Prop2;MayDegradeLight],",
            "item 2 [Base.StoneBlock],",
        ],
        icon="Build_WallStone", tooltip="Tooltip_craft_KF_DryStoneFrame",
    ),
    dict(
        id="KF_DryStoneWindowFrame", display="Dry Stone Window Frame", display_fr="Cadre de fenêtre en pierre sèche",
        face_w="walls_exterior_house_02_8", face_n="walls_exterior_house_02_9",
        corner="walls_exterior_house_02_2",
        health=350, skill_health=60, previous_stage=None,
        skill="Masonry", level=2, tags=None, category="Masonry", timed="BuildWallHammer",
        need_to_be_learn=False,
        inputs=[
            "item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:crudechisel;base:masonschisel] mode:keep flags[Prop2;MayDegradeLight],",
            "item 2 [Base.StoneBlock],",
        ],
        icon="Build_WallStone", tooltip="Tooltip_craft_KF_DryStoneFrame",
    ),
    dict(
        id="KF_StoneWall", display="Reinforced Stone Wall", display_fr="Mur en pierre taillée renforcé",
        face_w="walls_exterior_house_01_0", face_n="walls_exterior_house_01_1",
        corner="walls_exterior_house_01_2",
        health=850, skill_health=100, previous_stage=None,
        skill="Masonry", level=6, tags=None, category="Masonry", timed="BuildWallNoTool",
        need_to_be_learn=False,
        inputs=[
            "item 1 tags[base:masonstrowel] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:concrete] flags[DontRecordInput],",
            "item 4 [Base.StoneBlock],",
        ],
        icon="Build_WallStone", tooltip="Tooltip_craft_stoneWallDesc",
    ),
    dict(
        id="KF_MetalWall", display="Reinforced Metal Wall", display_fr="Mur métallique renforcé",
        face_w=SPRITE["Steel", "wall", "W"], face_n=SPRITE["Steel", "wall", "N"],
        corner=SPRITE["Steel", "wall", "corner"],
        health=900, skill_health=30,
        previous_stage="WoodenWallFrame;MetalWallFrame;MetalWallLvl1;MetalWallLvl2",
        skill="MetalWelding", level=8, tags=None, category="Welding", timed="BuildWallMetal",
        need_to_be_learn=True,
        inputs=[
            "item 2 [Base.BlowTorch] flags[DontRecordInput],",
            "item 3 [Base.SteelBar],",
            "item 2 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        icon="Build_WallMetal", tooltip="Tooltip_craft_NeedsWallframeDesc",
    ),
    dict(
        id="KF_BronzeWall", display="Bronze Wall", display_fr="Mur en bronze",
        face_w=SPRITE["Bronze", "wall", "W"], face_n=SPRITE["Bronze", "wall", "N"],
        corner=SPRITE["Bronze", "wall", "corner"],
        health=750, skill_health=25, previous_stage=None,
        skill="MetalWelding", level=5, tags=None, category="Welding", timed="BuildWallMetal",
        need_to_be_learn=False,
        inputs=[
            "item 2 [Base.BlowTorch] flags[DontRecordInput],",
            "item 2 [Base.KF_BronzeBar],",
            "item 2 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        icon="Build_WallMetal", tooltip="Tooltip_craft_KF_BronzeWall",
    ),
    dict(
        id="KF_TitaniumWall", display="Titanium Wall", display_fr="Mur en titane",
        face_w=SPRITE["Titanium", "wall", "W"], face_n=SPRITE["Titanium", "wall", "N"],
        corner=SPRITE["Titanium", "wall", "corner"],
        health=1300, skill_health=45, previous_stage=None,
        skill="MetalWelding", level=9, tags=None, category="Welding", timed="BuildWallMetal",
        need_to_be_learn=False,
        inputs=[
            "item 2 [Base.BlowTorch] flags[DontRecordInput],",
            "item 3 [Base.KF_TitaniumBar],",
            "item 2 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        icon="Build_WallMetal", tooltip="Tooltip_craft_KF_TitaniumWall",
    ),
    dict(
        id="KF_TungstenSteelWall", display="Tungsten Steel Wall", display_fr="Mur en acier au tungstène",
        face_w=SPRITE["TungstenSteel", "wall", "W"], face_n=SPRITE["TungstenSteel", "wall", "N"],
        corner=SPRITE["TungstenSteel", "wall", "corner"],
        health=1700, skill_health=60, previous_stage=None,
        skill="MetalWelding", level=10, tags=None, category="Welding", timed="BuildWallMetal",
        need_to_be_learn=False,
        inputs=[
            "item 3 [Base.BlowTorch] flags[DontRecordInput],",
            "item 4 [Base.KF_TungstenSteelBar],",
            "item 3 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        icon="Build_WallMetal", tooltip="Tooltip_craft_KF_TungstenSteelWall",
    ),
]

# --- Blindages d'ouverture -------------------------------------------------
# ⚠️ Ce ne sont pas des IsoBarricade : le moteur choisit lui-meme le sprite
# (IsoBarricade.chooseSprite est cable sur constructedobjects_01/carpentry_01)
# et la resistance d'une vraie barricade vient de constantes Java liees au type
# de l'objet consomme — bois 1000, barres 3000, tole 5000. Un palier maison n'y
# a acces ni par le sprite ni par la resistance. On garde donc le thumpable que
# le jeu vient de poser, avec notre sprite et notre sante, et on ne reutilise du
# code vanilla que les deux validateurs de pose sur fenetre ou porte.
# Consequence assumee : faces W et N seulement, la ou vanilla en propose quatre.
# Les faces E et S posent l'objet sur la case du joueur alors que l'ouverture est
# sur la case voisine, et un drapeau de mur ne s'applique qu'aux aretes ouest et
# nord de sa propre case.
BARRICADES = [
    dict(
        id="KF_StoneBarricade", display="Stone Slab Barricade", display_fr="Blindage en dalles de pierre",
        face_w=SPRITE["Stone", "barricade", "W"], face_n=SPRITE["Stone", "barricade", "N"],
        health=2000, skill_health=50,
        skill="Masonry", level=2, timed="BuildWallHammer",
        inputs=[
            "item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:crudechisel;base:masonschisel] mode:keep flags[Prop2;MayDegradeLight],",
            "item 2 [Base.StoneBlock],",
        ],
        tooltip="Tooltip_craft_KF_StoneBarricade",
    ),
    dict(
        id="KF_BronzeBarricade", display="Bronze Barricade", display_fr="Blindage en bronze",
        face_w=SPRITE["Bronze", "barricade", "W"], face_n=SPRITE["Bronze", "barricade", "N"],
        health=3500, skill_health=90,
        skill="MetalWelding", level=4, timed="BuildWallMetal",
        inputs=[
            "item 2 [Base.BlowTorch] flags[DontRecordInput],",
            "item 3 [Base.KF_BronzeBar],",
            "item 2 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        tooltip="Tooltip_craft_KF_BronzeBarricade",
    ),
    dict(
        id="KF_TitaniumBarricade", display="Titanium Barricade", display_fr="Blindage en titane",
        face_w=SPRITE["Titanium", "barricade", "W"], face_n=SPRITE["Titanium", "barricade", "N"],
        health=7000, skill_health=175,
        skill="MetalWelding", level=7, timed="BuildWallMetal",
        inputs=[
            "item 3 [Base.BlowTorch] flags[DontRecordInput],",
            "item 3 [Base.KF_TitaniumBar],",
            "item 3 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        tooltip="Tooltip_craft_KF_TitaniumBarricade",
    ),
    dict(
        id="KF_TungstenSteelBarricade", display="Tungsten Steel Barricade",
        display_fr="Blindage en acier au tungstène",
        face_w=SPRITE["TungstenSteel", "barricade", "W"],
        face_n=SPRITE["TungstenSteel", "barricade", "N"],
        health=9000, skill_health=225,
        skill="MetalWelding", level=9, timed="BuildWallMetal",
        inputs=[
            "item 4 [Base.BlowTorch] flags[DontRecordInput],",
            "item 4 [Base.KF_TungstenSteelBar],",
            "item 4 [Base.WeldingRods] flags[DontRecordInput],",
        ],
        tooltip="Tooltip_craft_KF_TungstenSteelBarricade",
    ),
]

# --- Porte --------------------------------------------------------------
# Un sol en dur qui ne passe ni par le four du potier (tuiles d'argile) ni par
# le mortier : le pendant au sol du mur en pierre seche.
FLOORS = [
    dict(
        id="KF_DryStoneFloor", display="Dry Stone Floor", display_fr="Sol en pierre sèche",
        sprite="floors_exterior_tilesandstone_01_7",
        skill="Masonry", level=1,
        inputs=[
            "item 1 tags[base:hammer;base:clubhammer] mode:keep flags[Prop1;MayDegradeLight],",
            "item 1 tags[base:crudechisel;base:masonschisel] mode:keep flags[Prop2;MayDegradeLight],",
            "item 2 [Base.StoneBlock],",
        ],
        icon="Build_FloorTilePorcelain", tooltip="Tooltip_craft_KF_DryStoneFloor",
    ),
]

DOOR = dict(
    id="KF_MetalDoor", display="Reinforced Metal Door", display_fr="Porte métallique renforcée",
    face_w="fixtures_doors_01_32", face_n="fixtures_doors_01_33",
    face_w_open="fixtures_doors_01_34", face_n_open="fixtures_doors_01_35",
    skill_health=400,
    skill="MetalWelding", level=8, category="Welding", timed="BuildWallMetal",
    inputs=[
        "item 4 [Base.BlowTorch] flags[DontRecordInput],",
        "item 5 [Base.SteelBar],",
        "item 4 [Base.WeldingRods] flags[DontRecordInput],",
        "item 2 [Base.Hinge],",
        "item 1 [Base.Doorknob],",
    ],
    icon="Build_DoorWeldedMetal", tooltip="Tooltip_craft_metalDoorDesc",
)

# Icones de construction a extraire de UI2.pack/UI.pack (memes atlas que
# gen_icons.py, extraction en lecture seule, aucun fichier hors de mon perimetre
# n'est touche).
BUILD_ICONS = {"Build_CrateMetal", "Build_GunLocker", "Build_DoorWeldedMetal",
               "Build_BarricadeWindow_Sheet"}


def ensure_build_icons():
    """Extrait les icones de menu Construire depuis UI2.pack.

    Ces icones vivent dans l'atlas SANS prefixe (« Build_CrateMetal »), a la
    difference des icones d'objets (« Item_Ingot_Iron ») utilisees par
    gen_icons.py. Le fichier ecrit garde le prefixe Item_ car c'est ce que
    lint_mod.py attend pour retrouver l'icone (`Item_<Icon>.png`).
    """
    missing = {b for b in BUILD_ICONS if not (TEXTURES / f"Item_{b}.png").exists()}
    if not missing:
        return
    found = {}
    pack_path = PZ_PACKS / "UI2.pack"
    data = pack_path.read_bytes()
    pos_holder = [4]

    def rint():
        v = struct.unpack_from("<i", data, pos_holder[0])[0]
        pos_holder[0] += 4
        return v

    def rstr():
        n = rint()
        s = data[pos_holder[0]:pos_holder[0] + n].decode("latin1")
        pos_holder[0] += n
        return s

    if data[:4] != b"PZPK":
        sys.exit("gen_kf_build: UI2.pack n'est pas au format PZPK")
    rint()  # version
    npages = rint()
    for _ in range(npages):
        rstr()
        n = rint()
        rint()
        entries = [(rstr(), [rint() for _ in range(8)]) for _ in range(n)]
        rint()
        end = data.index(b"IEND", pos_holder[0]) + 8
        todo = [e for e in entries if e[0] in (missing - found.keys())]
        if todo:
            page = Image.open(io.BytesIO(data[pos_holder[0]:end])).convert("RGBA")
            for name, (x, y, w, h, ox, oy, ow, oh) in todo:
                canvas = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
                canvas.paste(page.crop((x, y, x + w, y + h)), (ox, oy))
                found[name] = canvas
        pos_holder[0] = end
    for name, img in found.items():
        img.save(TEXTURES / f"Item_{name}.png")
    still_missing = missing - found.keys()
    if still_missing:
        sys.exit(f"gen_kf_build: icone(s) introuvable(s) dans UI2.pack : {sorted(still_missing)}")


def gen_entities():
    lines = ["module Base", "{"]

    for c in CHESTS:
        lines.append(f"""    entity {c['id']}
    {{
        component UiConfig
        {{
            xuiSkin = default,
            entityStyle = ES_{c['id']},
            uiEnabled = false,
        }}
        component SpriteConfig
        {{
            health = {c['health']},
            skillBaseHealth = {c['skill_health']},
            canBePadlocked = true,
            face S
            {{
                layer
                {{
                    row = {c['sprite']},
                }}
            }}
        }}
        component CraftRecipe
        {{
            timedAction = {c['timed']},
            time = 50,
            category = Furniture,
            Tags = {c['tags']},
            NeedToBeLearn = true,
            AutoLearnAll = {c['skill']}:{c['level']},
            SkillRequired = {c['skill']}:{c['level']},
            xpAward = {c['skill']}:{c['level'] * 10},
            Tooltip = {c['tooltip']},
            inputs
            {{
{chr(10).join('                ' + i for i in c['inputs'])}
            }}
        }}
    }}
""")

    for w in WALLS:
        prev = f"\n            previousStage = {w['previous_stage']}," if w["previous_stage"] else ""
        # Une recette « a apprendre » que rien n'enseigne n'apparait jamais :
        # le palier de competence exige vaut apprentissage.
        need = (f"\n            NeedToBeLearn = true,"
                f"\n            AutoLearnAll = {w['skill']}:{w['level']},") if w["need_to_be_learn"] else ""
        lines.append(f"""    entity {w['id']}
    {{
        component UiConfig
        {{
            xuiSkin = default,
            entityStyle = ES_{w['id']},
            uiEnabled = false,
        }}
        component SpriteConfig
        {{
            LogicClass = WoodenWall,
            health = {w['health']},
            skillBaseHealth = {w['skill_health']},{prev}
            face W
            {{
                layer
                {{
                    row = {w['face_w']},
                }}
            }}
            face N
            {{
                layer
                {{
                    row = {w['face_n']},
                }}
            }}
            corner = {w['corner']},
        }}
        component CraftRecipe
        {{
            timedAction = {w['timed']},
            time = 200,
            category = {w['category']},{need}
            SkillRequired = {w['skill']}:{w['level']},
            xpAward = {w['skill']}:{w['level'] * 10},
            Tooltip = {w['tooltip']},
            inputs
            {{
{chr(10).join('                ' + i for i in w['inputs'])}
            }}
        }}
    }}
""")

    for b in BARRICADES:
        lines.append(f"""    entity {b['id']}
    {{
        component UiConfig
        {{
            xuiSkin = default,
            entityStyle = ES_{b['id']},
            uiEnabled = false,
        }}
        component SpriteConfig
        {{
            LogicClass = WoodenWall,
            health = {b['health']},
            skillBaseHealth = {b['skill_health']},
            OnIsValid = BuildRecipeCode.barricade.OnIsValid,
            TimedActionOnIsValid = BuildRecipeCode.barricade.TimedActionOnIsValid,
            face W
            {{
                layer
                {{
                    row = {b['face_w']},
                }}
            }}
            face N
            {{
                layer
                {{
                    row = {b['face_n']},
                }}
            }}
        }}
        component CraftRecipe
        {{
            timedAction = {b['timed']},
            time = 200,
            category = Barricades,
            SkillRequired = {b['skill']}:{b['level']},
            xpAward = {b['skill']}:{b['level'] * 10},
            Tooltip = {b['tooltip']},
            inputs
            {{
{chr(10).join('                ' + i for i in b['inputs'])}
            }}
        }}
    }}
""")

    for fl in FLOORS:
        lines.append(f"""    entity {fl['id']}
    {{
        component UiConfig
        {{
            xuiSkin = default,
            entityStyle = ES_{fl['id']},
            uiEnabled = false,
        }}
        component SpriteConfig
        {{
            isThumpable = false,
            OnIsValid = BuildRecipeCode.floor.OnIsValid,
            OnCreate = BuildRecipeCode.floor.OnCreate,
            face W
            {{
                layer
                {{
                    row = {fl['sprite']},
                }}
            }}
        }}
        component CraftRecipe
        {{
            timedAction = BuildLowNoTool,
            time = 150,
            category = Masonry,
            SkillRequired = {fl['skill']}:{fl['level']},
            xpAward = {fl['skill']}:{fl['level'] * 10},
            Tooltip = {fl['tooltip']},
            inputs
            {{
{chr(10).join('                ' + i for i in fl['inputs'])}
            }}
        }}
    }}
""")

    d = DOOR
    lines.append(f"""    entity {d['id']}
    {{
        component UiConfig
        {{
            xuiSkin = default,
            entityStyle = ES_{d['id']},
            uiEnabled = false,
        }}
        component SpriteConfig
        {{
            skillBaseHealth = {d['skill_health']},
            BreakSound = BreakDoor,
            face W
            {{
                layer
                {{
                    row = {d['face_w']},
                }}
            }}
            face N
            {{
                layer
                {{
                    row = {d['face_n']},
                }}
            }}
            face W_OPEN
            {{
                layer
                {{
                    row = {d['face_w_open']},
                }}
            }}
            face N_OPEN
            {{
                layer
                {{
                    row = {d['face_n_open']},
                }}
            }}
        }}
        component CraftRecipe
        {{
            timedAction = {d['timed']},
            time = 200,
            category = {d['category']},
            SkillRequired = {d['skill']}:{d['level']},
            xpAward = {d['skill']}:{d['level'] * 10},
            Tooltip = {d['tooltip']},
            inputs
            {{
{chr(10).join('                ' + i for i in d['inputs'])}
            }}
        }}
    }}
}}
""")
    OUT_ENTITIES.write_text(kf_xp.rescale("\n".join(lines)) + "\n", encoding="utf-8")


def gen_xuiskin():
    lines = ["module Base", "{", "    xuiSkin default", "    {"]
    for c in CHESTS:
        lines.append(f"""        entity ES_{c['id']}
        {{
            LuaWindowClass = ISEntityWindow,
            DisplayName = IGUI_{c['id']},
            Icon = {c['icon']},
        }}""")
    for w in WALLS:
        lines.append(f"""        entity ES_{w['id']}
        {{
            LuaWindowClass = ISEntityWindow,
            DisplayName = IGUI_{w['id']},
            Icon = {w['icon']},
        }}""")
    for b in BARRICADES:
        lines.append(f"""        entity ES_{b['id']}
        {{
            LuaWindowClass = ISEntityWindow,
            DisplayName = IGUI_{b['id']},
            Icon = Build_BarricadeWindow_Sheet,
        }}""")
    for fl in FLOORS:
        lines.append(f"""        entity ES_{fl['id']}
        {{
            LuaWindowClass = ISEntityWindow,
            DisplayName = IGUI_{fl['id']},
            Icon = {fl['icon']},
        }}""")
    d = DOOR
    lines.append(f"""        entity ES_{d['id']}
        {{
            LuaWindowClass = ISEntityWindow,
            DisplayName = IGUI_{d['id']},
            Icon = {d['icon']},
        }}""")
    lines.append("    }")
    lines.append("}")
    OUT_XUISKIN.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ensure_build_icons()
    gen_entities()
    gen_xuiskin()
    print(f"OK : {len(CHESTS)} coffres, {len(WALLS)} murs, {len(BARRICADES)} blindages, "
          f"{len(FLOORS)} sol, 1 porte -> {OUT_ENTITIES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
