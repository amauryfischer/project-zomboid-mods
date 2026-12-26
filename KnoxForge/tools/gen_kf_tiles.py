#!/usr/bin/env python3
"""Genere les tilesheets du mod : gisements colores et pieces de construction.

Deux feuilles dans un seul pack et un seul .tiles, parce que mod.info ne
declare qu'un numero de tiledef par fichier et que ce numero doit rester
unique parmi les mods installes. La feuille des gisements reste en premiere
position : son index fige les identifiants de tuile des mondes deja joues.

Les seuls rochers vanilla utilisables sont boulders_0..7 et 40..47 — les seuls
sans CustomName, qui declencherait le minage vanilla en parallele du notre. Ils
sont tous gris et identiques : rien ne distingue un filon de titane d'un tas de
cailloux sans clic droit. On teinte donc quatre rochers par gisement et on les
empaquette dans notre propre tilesheet.

Les deux formats binaires ont ete valides par relecture-reecriture au bit pres
sur tous les mods installes (10 fichiers .tiles, 8 fichiers .pack) :

  .tiles : "tdef" i32:version i32:nSheets
           puis par sheet : nom\\n png\\n i32:cols i32:rows i32:id i32:nTiles
           puis par tuile : i32:nProps puis nProps x (cle\\n valeur\\n)

  .pack  : "PZPK" i32:version i32:nPages
           puis par page : str:nom i32:nEntrees i32:flag
           puis par entree : str:nom 8xi32 (x y w h offx offy largeur hauteur)
           puis i32:taillePng + le PNG

Usage : python3 tools/gen_kf_tiles.py
"""
import io
import pathlib
import struct
import sys

from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_icons as gi  # noqa: E402  (palette de metaux partagee)

MEDIA = ROOT / "Contents/mods/KnoxForge/42/media"
# ⚠️ Le .tiles ne se charge PAS depuis le dossier de version : tous les mods
# de tuiles qui fonctionnent le posent sous common/media, et le moteur ne dit
# rien quand il ne le trouve pas — les sprites restent simplement anonymes.
COMMON = ROOT / "Contents/mods/KnoxForge/common/media"
PZ_PACKS = pathlib.Path(
    "/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/texturepacks")

PACK = "knoxforge_tiles"
SHEET = "knoxforge_ore"
COLS = 8
VARIANTS = 4          # quatre rochers par gisement : assez pour ne pas voir la repetition
SOURCES = [f"boulders_{i}" for i in range(VARIANTS)]

# Teinte par gisement. La pierre garde un gris neutre : c'est le rocher banal,
# il doit rester banal.
ORES = [
    ("KF_StoneDeposit",  (160, 158, 152)),
    ("KF_CoalSeam",      (58, 56, 60)),
    ("KF_CopperVein",    gi.CUIVRE),
    ("KF_TinVein",       gi.ETAIN),
    ("KF_IronVein",      (145, 95, 68)),
    ("KF_SulfurDeposit", (214, 194, 72)),
    ("KF_ZincVein",      gi.ZINC),
    ("KF_LeadVein",      gi.PLOMB),
    ("KF_NickelVein",    gi.NICKEL),
    ("KF_SilverVein",    gi.ARGENT),
    ("KF_AluminumVein",  gi.ALU),
    ("KF_GoldVein",      gi.OR),
    ("KF_GemDeposit",    (170, 110, 200)),
    ("KF_TitaniumVein",  gi.TITANE),
    ("KF_TungstenVein",  gi.TUNGSTENE),
]

# Recopiees de boulders_0..7 : sans elles le rocher se traverse ou ne se pose pas.
TILE_PROPS = [
    ("BlocksPlacement", ""),
    ("GenericCraftingSurface", "true"),
    ("IsLow", ""),
    ("Surface", "12"),
    ("fireRequirement", "900000"),
    ("solidtrans", ""),
]

# --- Pieces de construction par palier -------------------------------------
# ⚠️ IsoBarricade.chooseSprite est cable en dur sur constructedobjects_01 et
# carpentry_01, et sa resistance vient de trois constantes Java
# (PLANK_HEALTH 1000, METAL_BAR_HEALTH 3000, METAL_HEALTH 5000) choisies sur le
# type de l'objet consomme. Une vraie IsoBarricade ne peut donc ni changer de
# sprite ni changer de resistance : nos paliers sont des panneaux muraux poses
# dans l'ouverture, d'ou les proprietes de mur ci-dessous.
BUILD_SHEET = "knoxforge_build"
BUILD_COLS = 8

# role -> ((face, sprite source, drapeau de mur), ...)
BUILD_PARTS = {
    "barricade": (("W", "constructedobjects_01_24", "WallW"),
                  ("N", "constructedobjects_01_25", "WallN")),
    "wall": (("W", "constructedobjects_01_48", "WallW"),
             ("N", "constructedobjects_01_49", "WallN"),
             ("corner", "constructedobjects_01_51", "WallSE")),
}

# (palier, teinte, materiau, roles) — l'ordre fige les index de tuile.
BUILD_TIERS = [
    ("Stone", gi.PIERRE, "Stone", ("barricade",)),
    ("Bronze", gi.BRONZE, "Metal", ("barricade", "wall")),
    ("Titanium", gi.TITANE, "Metal", ("barricade", "wall")),
    ("TungstenSteel", gi.ACIER_TUNGSTENE, "Metal", ("barricade", "wall")),
    # ⚠️ Toujours ajouter en fin de liste : l'ordre fige les index de tuile, et
    # inserer plus haut changerait le sprite des constructions deja posees.
    ("Steel", gi.ACIER, "Metal", ("wall",)),
]


# --- Foyers allumes et eteints ---------------------------------------------
# Le sprite vanilla d'une forge montre deja des braises : l'etat de chauffe ne
# se lit donc pas sur la base, seulement sur ce qu'on pose par-dessus. Deux
# calques par face : les braises noyees de cendre pour le foyer froid, les
# memes portees au jaune avec leur halo pour le foyer chaud.
# ⚠️ Ajouter toute nouvelle tuile en FIN de table : l'ordre fige les index.
HEARTH_SHEET = "knoxforge_hearth"
HEARTH_COLS = 4

# (station, face, etat, sprite source)
HEARTH_TILES = [
    ("KF_Forge", "S", "cold", "crafted_02_12"),
    ("KF_Forge", "S", "hot", "crafted_02_12"),
    ("KF_Forge", "E", "cold", "crafted_02_13"),
    ("KF_Forge", "E", "hot", "crafted_02_13"),
    ("KF_Foundry", "S", "cold", "crafted_02_31"),
    ("KF_Foundry", "S", "hot", "crafted_02_31"),
    ("KF_Foundry", "E", "cold", "crafted_02_28"),
    ("KF_Foundry", "E", "hot", "crafted_02_28"),
    # Le bain de coulee, plus clair et plus large qu'un simple foyer chaud :
    # c'est le calque du style KFMelt, pose par CraftLogic pendant une coulee
    # chargee. La forge n'en a pas : elle ne porte pas de recette de coulee.
    ("KF_Foundry", "S", "melt", "crafted_02_31"),
    ("KF_Foundry", "E", "melt", "crafted_02_28"),
]

# Table lue par gen_kf_stations.py : (station, face, etat) -> nom de sprite.
HEARTH_SPRITES = {(st, face, state): f"{HEARTH_SHEET}_{i}"
                  for i, (st, face, state, _) in enumerate(HEARTH_TILES)}


def ember_mask(img):
    """Niveau de braise par pixel : ce qui tire nettement vers le rouge et
    n'est pas dans l'ombre. Le reste de la pierre doit rester intact, sinon
    l'overlay repeint la station entiere."""
    px = img.load()
    mask = Image.new("L", img.size, 0)
    mp = mask.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            warm = r - b
            if warm >= 45 and r >= 90:
                mp[x, y] = min(255, (warm - 45) * 5 + 60)
    return mask


def hearth_cold(img):
    """Braises eteintes : la meme forme, en cendre grise."""
    mask = ember_mask(img).load()
    px = img.load()
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    op = out.load()
    for y in range(img.height):
        for x in range(img.width):
            if mask[x, y] == 0:
                continue
            r, g, b, a = px[x, y]
            v = max(0, int((0.299 * r + 0.587 * g + 0.114 * b) * 0.34))
            op[x, y] = (v + 8, v + 7, v + 7, a)
    return out


def hearth_hot(img):
    """Braises vives. Le halo deborde sur la pierre : c'est lui qui rend la
    chauffe lisible de loin, la lucarne d'une forge ne faisant que quelques
    pixels."""
    mask = ember_mask(img)
    glow = mask.filter(ImageFilter.GaussianBlur(4.0))
    mp, gp = mask.load(), glow.load()
    px = img.load()
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    op = out.load()
    for y in range(img.height):
        for x in range(img.width):
            core, halo = mp[x, y], gp[x, y]
            if core == 0 and halo < 10:
                continue
            if core > 0:
                r, g, b, _ = px[x, y]
                k = core / 255.0
                op[x, y] = (min(255, int(r * 0.7 + 255 * 0.55 * k)),
                            min(255, int(g * 0.7 + 190 * 0.62 * k)),
                            min(255, int(b * 0.7 + 60 * 0.5 * k)), 255)
            else:
                op[x, y] = (255, 150, 50, int(150 * min(1.0, halo / 110.0)))
    return out


def hearth_melt(img):
    """Bain de coulee : le metal liquide porte le foyer au blanc, et le halo
    deborde plus loin qu'une simple chauffe. C'est ce qui distingue une coulee
    en cours d'un foyer simplement allume."""
    mask = ember_mask(img)
    glow = mask.filter(ImageFilter.GaussianBlur(6.5))
    mp, gp = mask.load(), glow.load()
    px = img.load()
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    op = out.load()
    for y in range(img.height):
        for x in range(img.width):
            core, halo = mp[x, y], gp[x, y]
            if core == 0 and halo < 8:
                continue
            if core > 0:
                r, g, b, _ = px[x, y]
                k = core / 255.0
                op[x, y] = (min(255, int(r * 0.45 + 255 * 0.85 * k)),
                            min(255, int(g * 0.45 + 250 * 0.85 * k)),
                            min(255, int(b * 0.45 + 205 * 0.75 * k)), 255)
            else:
                op[x, y] = (255, 205, 120, int(190 * min(1.0, halo / 95.0)))
    return out


HEARTH_RENDER = {"cold": hearth_cold, "hot": hearth_hot, "melt": hearth_melt}


def _build_tiles():
    """[(cle, sprite source, teinte, proprietes)] dans l'ordre des index."""
    out = []
    for tier, rgb, material, roles in BUILD_TIERS:
        for role in roles:
            for face, source, wall_flag in BUILD_PARTS[role]:
                if material == "Stone":
                    mtype = "Stone"
                else:
                    mtype = "Metal_Large" if role == "wall" else "Metal_Solid"
                props = [("MaterialType", mtype), ("NoWallLighting", ""),
                         (wall_flag, ""), ("wall", "")]
                out.append(((tier, role, face), source, rgb, props))
    return out


BUILD_TILES = _build_tiles()
# Table lue par gen_kf_build.py : (palier, role, face) -> nom de sprite.
BUILD_SPRITES = {key: f"{BUILD_SHEET}_{i}"
                 for i, (key, _, _, _) in enumerate(BUILD_TILES)}


def read_pack(path):
    d = path.read_bytes()
    assert d[:4] == b"PZPK", path
    o = 4
    ver, = struct.unpack_from("<i", d, o); o += 4
    n, = struct.unpack_from("<i", d, o); o += 4

    def rstr(o):
        k, = struct.unpack_from("<i", d, o); o += 4
        return d[o:o + k].decode("utf-8"), o + k

    pages = []
    for _ in range(n):
        name, o = rstr(o)
        count, = struct.unpack_from("<i", d, o); o += 4
        flag, = struct.unpack_from("<i", d, o); o += 4
        entries = []
        for _ in range(count):
            en, o = rstr(o)
            vals = struct.unpack_from("<8i", d, o); o += 32
            entries.append((en, list(vals)))
        plen, = struct.unpack_from("<i", d, o); o += 4
        png = d[o:o + plen]; o += plen
        pages.append(dict(name=name, flag=flag, entries=entries, png=png))
    return ver, pages


def write_pack(path, pages, ver=1):
    out = bytearray(b"PZPK")
    out += struct.pack("<ii", ver, len(pages))
    for p in pages:
        nb = p["name"].encode("utf-8")
        out += struct.pack("<i", len(nb)) + nb
        out += struct.pack("<ii", len(p["entries"]), p["flag"])
        for en, vals in p["entries"]:
            eb = en.encode("utf-8")
            out += struct.pack("<i", len(eb)) + eb
            out += struct.pack("<8i", *vals)
        out += struct.pack("<i", len(p["png"])) + p["png"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(out))


def write_tiles(path, sheets, ver=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    out = bytearray(b"tdef")
    out += struct.pack("<ii", ver, len(sheets))
    for i, s in enumerate(sheets, start=1):
        out += s["name"].encode("utf-8") + b"\n"
        out += s["png"].encode("utf-8") + b"\n"
        out += struct.pack("<4i", s["cols"], s["rows"], i, len(s["tiles"]))
        for props in s["tiles"]:
            out += struct.pack("<i", len(props))
            for k, v in props:
                out += k.encode("utf-8") + b"\n" + v.encode("utf-8") + b"\n"
    path.write_bytes(bytes(out))


def tint_image(img, rgb):
    """Meme courbe que les icones du mod : la luminosite du pixel pilote la
    teinte, les zones tres sombres (ombre portee) restent noires."""
    img = img.convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < 40:
                continue
            k = lum / 150.0
            px[x, y] = (min(255, int(rgb[0] * k)),
                        min(255, int(rgb[1] * k)),
                        min(255, int(rgb[2] * k)), a)
    return img


def extract(pack_path, names):
    """Recompose chaque sprite source dans une tuile pleine, offset applique."""
    wanted = set(names)
    _, pages = read_pack(pack_path)
    found = {}
    for p in pages:
        if not any(e[0] in wanted for e in p["entries"]):
            continue
        sheet = Image.open(io.BytesIO(p["png"])).convert("RGBA")
        for en, (x, y, w, h, ox, oy, ow, oh) in p["entries"]:
            if en in wanted:
                canvas = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
                canvas.paste(sheet.crop((x, y, x + w, y + h)), (ox, oy))
                found[en] = canvas
    missing = wanted - set(found)
    if missing:
        sys.exit(f"gen_kf_tiles: sprites source introuvables dans {pack_path.name} : {sorted(missing)}")
    return found


def pack_page(sheet, page_name, images, cols):
    """Range les images en grille et rend (page du pack, nombre de lignes)."""
    tw, th = images[0].size
    rows = (len(images) + cols - 1) // cols
    atlas = Image.new("RGBA", (cols * tw, rows * th), (0, 0, 0, 0))
    entries = []
    for i, img in enumerate(images):
        cx, cy = (i % cols) * tw, (i // cols) * th
        atlas.paste(img, (cx, cy))
        entries.append((f"{sheet}_{i}", [cx, cy, tw, th, 0, 0, tw, th]))
    buf = io.BytesIO()
    atlas.save(buf, format="PNG", optimize=True)
    return dict(name=page_name, flag=1, entries=entries, png=buf.getvalue()), rows


def grid_props(props, used, cols, rows):
    """Les cellules de fin de grille n'existent pas dans le pack : sans propriete."""
    return [list(props) if i < used else [] for i in range(cols * rows)]


def build(pack_file):
    """Rend (pages du pack, feuilles du .tiles) pour l'echelle demandee."""
    sources = extract(PZ_PACKS / pack_file,
                      SOURCES + [src for _, src, _, _ in BUILD_TILES]
                      + [src for _, _, _, src in HEARTH_TILES])

    ore_images = [tint_image(sources[src].copy(), rgb)
                  for _, rgb in ORES for src in SOURCES]
    build_images = [tint_image(sources[src].copy(), rgb)
                    for _, src, rgb, _ in BUILD_TILES]
    hearth_images = [HEARTH_RENDER[state](sources[src])
                     for _, _, state, src in HEARTH_TILES]

    # Le nom de page suit le nom du pack + un index, comme les mods de tuiles
    # qui fonctionnent ; ce sont les entrees qui portent le nom de la feuille.
    ore_page, ore_rows = pack_page(SHEET, f"{PACK}2x0", ore_images, COLS)
    build_page, build_rows = pack_page(BUILD_SHEET, f"{PACK}2x1", build_images, BUILD_COLS)
    hearth_page, hearth_rows = pack_page(HEARTH_SHEET, f"{PACK}2x2", hearth_images,
                                         HEARTH_COLS)

    build_grid = [[] for _ in range(BUILD_COLS * build_rows)]
    for i, (_, _, _, props) in enumerate(BUILD_TILES):
        build_grid[i] = props

    sheets = [
        dict(name=SHEET, png=f"{SHEET}.png", cols=COLS, rows=ore_rows,
             tiles=grid_props(TILE_PROPS, len(ore_images), COLS, ore_rows)),
        dict(name=BUILD_SHEET, png=f"{BUILD_SHEET}.png", cols=BUILD_COLS,
             rows=build_rows, tiles=build_grid),
        # Un calque pose par-dessus la station ne se pose pas lui-meme : les
        # tuiles d'overlay vanilla n'ont aucune propriete, celles-ci non plus.
        dict(name=HEARTH_SHEET, png=f"{HEARTH_SHEET}.png", cols=HEARTH_COLS,
             rows=hearth_rows, tiles=[[] for _ in range(HEARTH_COLS * hearth_rows)]),
    ]
    return ([ore_page, build_page, hearth_page], sheets,
            len(ore_images), len(build_images), len(hearth_images))


def main():
    # Les rochers sources n'existent qu'en 2x dans le jeu de base : les deux
    # packs sont donc batis depuis Tiles2x.pack.
    pages, sheets, n_ore, n_build, n_hearth = build("Tiles2x.pack")

    write_pack(COMMON / "texturepacks" / f"{PACK}2x.pack", pages)
    # ⚠️ Le moteur cherche d'abord <pack>.pack : sans ce fichier il abandonne le
    # pack entier (« pack file not found ») et les entites perdent leur sprite.
    # Les mods de tuiles qui fonctionnent livrent les deux, contenu identique,
    # seul le nom des pages perd le suffixe d'echelle.
    pages_1x = [dict(pg, name=pg["name"].replace(f"{PACK}2x", PACK, 1)) for pg in pages]
    write_pack(COMMON / "texturepacks" / f"{PACK}.pack", pages_1x)
    write_tiles(COMMON / "knoxforge_tiles.tiles", sheets)

    lua = ["-- Genere par tools/gen_kf_tiles.py : ne pas editer a la main.",
           "-- Un rocher teinte par gisement, quatre variantes chacun.",
           "if KnoxForge == nil then KnoxForge = {} end",
           "KnoxForge.OreSprites = {"]
    for k, (ore, _) in enumerate(ORES):
        names = ", ".join(f'"{SHEET}_{k * VARIANTS + v}"' for v in range(VARIANTS))
        lua.append(f'    {ore} = {{ {names} }},')
    lua.append("}")
    lua.append("")
    lua.append("return KnoxForge.OreSprites")
    (MEDIA / "lua/shared/KnoxForge_OreSprites.lua").write_text(
        "\n".join(lua) + "\n", encoding="utf-8", newline="\n")

    print(f"{n_ore} tuiles de gisement ({len(ORES)} gisements x {VARIANTS} variantes)")
    print(f"{n_build} tuiles de construction ({len(BUILD_TIERS)} paliers)")
    print(f"{n_hearth} tuiles de foyer (froid, chaud, coulee)")
    print(f"  -> common/media/knoxforge_tiles.tiles, texturepacks/{PACK}.pack + {PACK}2x.pack")
    print(f"  -> lua/shared/KnoxForge_OreSprites.lua")


if __name__ == "__main__":
    main()
