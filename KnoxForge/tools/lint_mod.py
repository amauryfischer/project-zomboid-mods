#!/usr/bin/env python3
"""Lint statique d'un mod : encodage, syntaxe, IDs, icônes, traductions.

Usage : python3 tools/lint_mod.py [--mod knoxforge|diy] [--quiet]
Sortie : lignes « ERREUR fichier:ligne message », exit 1 si au moins une erreur.
"""
import argparse
import json
import re
import sys
import pathlib

import modconf

# Les listes de reference decrivent le jeu et les mods installes, pas le mod
# controle : elles restent dans le tools/ de ce depot quel que soit --mod.
TOOLS = pathlib.Path(__file__).resolve().parent
VANILLA_FILE = TOOLS / "vanilla_ids.txt"
SPRITES_FILE = TOOLS / "vanilla_entity_sprites.txt"
# Sprites revendiques par le vanilla ET par les mods installes : un conflit
# avec un mod tiers casse le chargement du monde aussi surement qu'un
# conflit vanilla. Regenere par tools/scan_claimed_sprites.sh.
CLAIMED_FILE = TOOLS / "claimed_entity_sprites.txt"
# Tags de station du jeu de base, regeneres par scan_vanilla_station_tags.sh.
STATION_TAGS_FILE = TOOLS / "vanilla_station_tags.txt"
# Icônes vanilla référençables sans fournir de PNG : le balayage automatique
# (scan_vanilla_icons.sh) plus les quelques noms qu'il ne peut pas voir.
ICONS_FILE = TOOLS / "vanilla_icons.txt"
ICONS_EXTRA_FILE = TOOLS / "vanilla_icons_extra.txt"
TAGS_FILE = TOOLS / "vanilla_tags.txt"
TILEDEFS_FILE = TOOLS / "claimed_tiledefs.txt"

errors = []
mod = None


def err(path, line, msg):
    rel = mod.rel(path) if path else "?"
    errors.append(f"ERREUR {rel}:{line} {msg}")


def read_names(path):
    if not path.exists():
        return set()
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")}


def load_vanilla():
    kinds = {"item": set(), "recipe": set(), "timedAction": set(), "model": set(), "entity": set()}
    if not VANILLA_FILE.exists():
        print("ERREUR tools/vanilla_ids.txt absent : relancer l'étape 1 de la tâche 0", file=sys.stderr)
        sys.exit(2)
    for raw in VANILLA_FILE.read_text(encoding="utf-8").splitlines():
        if " " not in raw:
            continue
        kind, name = raw.split(" ", 1)
        if kind in kinds:
            kinds[kind].add(name.strip())
    return kinds


def load_vanilla_icons():
    return read_names(ICONS_FILE) | read_names(ICONS_EXTRA_FILE) | mod.extra_icons


def strip_comments(text):
    """Retire /* */ (en gardant le compte de lignes) puis //."""
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def check_encoding(path):
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        err(path, 1, "BOM UTF-8 interdit")
    if b"\r\n" in raw:
        err(path, 1, "fins de ligne CRLF interdites")
    if b"\xc3\xa2\xe2\x82\xac" in raw or b"\xc3\x83" in raw:
        err(path, 1, "mojibake detecte (double encodage UTF-8)")
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        err(path, 1, f"fichier non UTF-8 ({exc})")


def check_braces(path, text):
    depth = 0
    for i, line in enumerate(text.split("\n"), 1):
        depth += line.count("{") - line.count("}")
        if depth < 0:
            err(path, i, "accolade fermante en trop")
            return
    if depth != 0:
        err(path, 0, f"accolades non equilibrees (delta {depth})")


# Références d'items : crochets NON précédés de flags/tags/mappers/variable.
ITEM_REF = re.compile(r"(?<!flags)(?<!tags)(?<!mappers)(?<!variable)\[([^\]]*)\]")
OUTPUT_REF = re.compile(r"^\s*item\s+(?:\d+|variable\[[^\]]*\])\s+([A-Za-z][A-Za-z0-9_.]*)\s*(?:flags\[|mappers\[|,|$)")


def icon_exists(name, textures, vanilla_icons):
    """Le moteur cherche la texture Item_<nom>, et <nom> tel quel a defaut.

    ⚠️ Le jeu de base ecrit lui-meme « Icon = Item_Anvil_Forged » : refuser un
    nom deja prefixe signalait a tort la paillasse de chimie de DIY, dont
    l'icone Item_GlassJar existe bel et bien. Aucune texture a double prefixe
    n'existe nulle part, dans le jeu comme dans les mods.
    """
    for candidate in (name, name[len("Item_"):] if name.startswith("Item_") else None):
        if candidate and (candidate in textures or candidate in vanilla_icons):
            return True
    return False


def collect_ids(scripts):
    items, recipes, entities = {}, {}, {}
    texts, entity_files = {}, set()
    for p in scripts:
        check_encoding(p)
        text = strip_comments(p.read_text(encoding="utf-8", errors="replace"))
        texts[p] = text
        check_braces(p, text)
        for m in re.finditer(r"^\s*item ([A-Za-z0-9_]+)\s*$", text, re.M):
            items.setdefault(m.group(1), []).append(p)
        for m in re.finditer(r"^\s*craftRecipe ([A-Za-z0-9_]+)", text, re.M):
            recipes.setdefault(m.group(1), []).append(p)
        for m in re.finditer(r"^\s*entity ([A-Za-z0-9_]+)", text, re.M):
            entity_files.add(p)
            if not m.group(1).startswith("ES_"):
                entities.setdefault(m.group(1), []).append(p)
    return items, recipes, entities, texts, entity_files


# Les tags qui decrivent le contexte de craft plutot qu'un poste de travail.
CONTEXT_TAGS = {"AnySurfaceCraft", "InHandCraft", "CanBeDoneFromFloor",
                "CanBeDoneInDark", "AutoRotate", "RightClickOnly",
                "CannotBeResearched", "CanAlwaysBeResearched",
                "RemoveResultItems", "EntityRecipe"}


def check_craft_tags(scripts, texts, station_tags):
    """Deux combinaisons de tags que le jeu de base n'ecrit jamais.

    AnySurfaceCraft avec InHandCraft : les tags de contexte se cumulent, exiger
    a la fois une surface et le craft en main donne une recette grise pour
    toujours, ingredients verts compris.

    InHandCraft avec un tag de station : le contexte l'emporte, la recette
    reste faisable depuis l'inventaire et le poste de travail ne sert a rien.
    C'est la faute type d'une bascule vers une station ou l'on a ajoute le
    nouveau tag sans retirer l'ancien.
    """
    for p in scripts:
        for i, line in enumerate(texts[p].split("\n"), 1):
            m = re.match(r"Tags\s*=\s*(.+?),?$", line.strip())
            if not m:
                continue
            tags = {t.strip() for t in m.group(1).split(";")}
            if "AnySurfaceCraft" in tags and "InHandCraft" in tags:
                err(p, i, "AnySurfaceCraft et InHandCraft combines : recette toujours grisee")
            if "InHandCraft" in tags:
                stations = sorted(t for t in tags - CONTEXT_TAGS
                                  if t.lower() in station_tags)
                if stations:
                    err(p, i, "InHandCraft avec un tag de station (%s) : "
                              "la recette reste faisable en inventaire"
                        % ";".join(stations))


def station_tags(texts, entity_files):
    """Les tags qui designent un poste de travail : ceux du jeu de base et ceux
    que les entites du mod declarent dans leurs composants de craft."""
    tags = read_names(STATION_TAGS_FILE)
    for p in entity_files:
        for m in re.finditer(r"^\s*Recipes\s*=\s*([^,\n]+)", texts[p], re.M):
            for t in m.group(1).split(";"):
                if t.strip():
                    tags.add(t.strip())
    # Le moteur normalise les tags en minuscules ; le fichier du jeu de base
    # l'est deja, les scripts sont en casse mixte. On compare en minuscules.
    return {t.lower() for t in tags}


def check_entity_sprites(scripts, texts):
    """Un sprite de SpriteConfig ne peut etre revendique que par une seule entite.

    SpriteConfigManager leve « Sprite X is duplicate » et le SpriteConfig entier
    est perdu : la station devient invisible ou non posable.
    """
    claimed = read_names(SPRITES_FILE) | read_names(CLAIMED_FILE)
    seen = {}
    for p in scripts:
        for i, line in enumerate(texts[p].split("\n"), 1):
            m = re.match(r"row\s*=\s*(.+?),?$", line.strip())
            if not m:
                continue
            for sprite in m.group(1).split():
                if sprite in claimed:
                    err(p, i, f"sprite {sprite} deja revendique par une autre entite (vanilla ou mod installe)")
                elif sprite in seen:
                    err(p, i, f"sprite {sprite} deja utilise ligne {seen[sprite]}")
                else:
                    seen[sprite] = i


def load_json(path):
    """Un fichier de langue absent ou casse ne doit pas masquer les cles manquantes."""
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return {}


def main():
    global mod
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modconf.add_arg(parser)
    parser.add_argument("--quiet", action="store_true",
                        help="ne rien afficher quand tout est vert")
    args = parser.parse_args()
    mod = modconf.get(args.mod)

    vanilla = load_vanilla()
    vanilla_icons = load_vanilla_icons()
    prefix = mod.module + "."
    scripts = mod.script_files()
    if not scripts:
        err(mod.scripts, 0, "aucun script trouve sous media/scripts")
    items, recipes, entities, texts, entity_files = collect_ids(scripts)
    item_files = set(mod.item_files())

    for name, paths in list(items.items()):
        if len(paths) > 1:
            err(paths[1], 0, f"item duplique : {name}")
        if prefix + name in vanilla["item"] and name not in mod.vanilla_overrides:
            err(paths[0], 0, f"redefinition d'un item vanilla interdite : {name}")
    for name, paths in list(recipes.items()):
        if len(paths) > 1:
            err(paths[1], 0, f"recette dupliquee : {name}")
        if name in vanilla["recipe"]:
            err(paths[0], 0, f"redefinition d'une recette vanilla interdite : {name}")
    for name, paths in list(entities.items()):
        if name in vanilla["entity"]:
            err(paths[0], 0, f"redefinition d'une entite vanilla interdite : {name}")

    check_entity_sprites(scripts, texts)
    check_craft_tags(scripts, texts, station_tags(texts, entity_files))

    known_items = ({prefix + k for k in items} | vanilla["item"]
                   | mod.required_item_ids())
    textures = {p.stem[len("Item_"):] for p in mod.textures.glob("**/Item_*.png")}

    for p in scripts:
        for i, line in enumerate(texts[p].split("\n"), 1):
            stripped = line.strip()

            for ref in ITEM_REF.findall(line):
                for alt in ref.split(";"):
                    alt = alt.strip()
                    if not alt:
                        continue
                    if ":" in alt:            # « 4:Base.IronOre » = ratio
                        alt = alt.split(":", 1)[1].strip()
                    if not alt.startswith(prefix):
                        continue
                    if alt not in known_items:
                        err(p, i, f"item inconnu {alt}")

            m = OUTPUT_REF.match(line)
            if m:
                out = m.group(1)
                if out.startswith(prefix) and out not in known_items:
                    err(p, i, f"output inconnu {out}")

            m = re.search(r"timedAction\s*=\s*([A-Za-z0-9_]+)", line)
            if m and m.group(1) not in vanilla["timedAction"]:
                err(p, i, f"timedAction inconnu {m.group(1)}")

            m = re.search(r"(?:WorldStaticModel|StaticModel|WeaponSprite)\s*=\s*([A-Za-z0-9_]+)", line)
            if m and m.group(1) not in vanilla["model"]:
                err(p, i, f"modele inconnu {m.group(1)}")

            m = re.match(r"Icon\s*=\s*([A-Za-z0-9_]+)", stripped)
            if m and not icon_exists(m.group(1), textures, vanilla_icons):
                err(p, i, f"icone sans texture {m.group(1)}")

            if re.search(r"category\s*=\s*Hidden", line):
                err(p, i, "category = Hidden n'existe pas en B42")

            if p in item_files:
                m = re.match(r"Tags\s*=\s*([^,]+)", stripped)
                if m:
                    for tag in m.group(1).split(";"):
                        tag = tag.strip()
                        if tag and not tag.startswith("base:"):
                            err(p, i, f"tag d'item sans namespace base: -> {tag}")

    # Tags exiges par les recettes : doivent etre portes par un item vanilla ou du mod.
    if TAGS_FILE.exists():
        known_tags = read_names(TAGS_FILE)
        for p in item_files:
            for m in re.finditer(r"^\s*Tags = ([^,]+)", texts[p], re.M):
                known_tags.update(t.strip() for t in m.group(1).split(";") if t.strip())
        for p in scripts:
            for i, line in enumerate(texts[p].split("\n"), 1):
                for m in re.finditer(r"tags\[([^\]]+)\]", line):
                    for tag in m.group(1).split(";"):
                        tag = tag.strip()
                        if tag and tag not in known_tags:
                            err(p, i, f"tag exige mais porte par aucun item : {tag}")

    # Traductions : une cle par item et par recette, dans les deux langues.
    # Une cle presente dans un fragment tools/i18n/*.txt compte comme fournie :
    # merge_i18n.py les integrera aux fichiers de langue.
    pending = set()
    for frag in sorted(mod.i18n_frags.glob("*.txt")):
        for line in frag.read_text(encoding="utf-8", errors="replace").split("\n"):
            parts = line.split("|")
            if len(parts) == 4 and not line.strip().startswith("#"):
                pending.add(parts[1].strip())

    for lang in ("EN", "FR"):
        tdir = mod.translate / lang
        if not tdir.exists():
            err(mod.media, 0, f"dossier de traduction manquant : {mod.rel(tdir)}")
            continue
        # ⚠️ B42 ne lit que le JSON : un Translate/*.txt restant serait ignore
        # en silence et afficherait l'identifiant brut en jeu.
        for stale in tdir.glob("*.txt"):
            err(stale, 0, "traduction au format B41 : B42 ne lit que les .json")
        names_path = tdir / "ItemName.json"
        recs_path = tdir / "Recipes.json"
        names = load_json(names_path)
        recs = load_json(recs_path)
        for it in sorted(items):
            # Un objet vanilla redefini garde le nom que le jeu lui donne.
            if it in mod.vanilla_overrides:
                continue
            if f"ItemName_{prefix}{it}" in pending or prefix + it in names:
                continue
            err(names_path, 0, f"traduction manquante {prefix}{it}")
        for r in sorted(recipes):
            if f"Recipe_{r}" in pending or r in recs:
                continue
            err(recs_path, 0, f"traduction manquante {r}")

    # Le nom d'une entite posee vient du DisplayName de son entityStyle, pas
    # d'une cle Recipes : sans traduction, le menu Construire affiche la cle.
    style_keys = set()
    for p_ in mod.xui_files():
        style_keys |= set(re.findall(r"DisplayName = (\w+)", p_.read_text(encoding="utf-8", errors="replace")))
    for lang in ("EN", "FR"):
        ig_path = mod.translate / lang / "IG_UI.json"
        ig = load_json(ig_path)
        for key in sorted(style_keys):
            if key not in ig and key not in pending:
                err(ig_path, 0, f"nom d'entite non traduit : {key}")

    # mod.info : une seule ligne invalide ici et le moteur ecarte le mod
    # ENTIER au demarrage, sans rien afficher en jeu. Vecu le 2026-09-04 avec
    # « tiledef=knoxforge_tiles 15840 file number must be from 100 to 8189 » :
    # plus aucune forge, aucune recette, aucun minerai pendant une journee.
    info_path = mod.media.parent / "mod.info"
    if not info_path.exists():
        err(info_path, 0, "mod.info introuvable")
    else:
        info = info_path.read_text(encoding="utf-8", errors="replace")
        for field in ("name", "id"):
            if not re.search(rf"^{field}=\S", info, re.M):
                err(info_path, 0, f"champ obligatoire absent : {field}")

        claimed = {}
        if TILEDEFS_FILE.exists():
            for line in TILEDEFS_FILE.read_text(encoding="utf-8").split("\n"):
                parts = line.split(None, 1)
                if len(parts) == 2 and parts[0].isdigit():
                    claimed[int(parts[0])] = parts[1]

        for m in re.finditer(r"^tiledef=(\S+)\s+(\S+)\s*$", info, re.M):
            name, number = m.group(1), m.group(2)
            if not number.isdigit():
                err(info_path, 0, f"tiledef {name} : numero non entier ({number})")
            elif not 100 <= int(number) <= 8189:
                err(info_path, 0, f"tiledef {name} : {number} hors des bornes 100-8189 "
                                  "-> le moteur rejette le mod entier")
            elif int(number) in claimed:
                err(info_path, 0, f"tiledef {name} : {number} deja pris par "
                                  f"{claimed[int(number)]}")
            # ⚠️ Un .tiles pose sous le dossier de version n'est jamais lu, et le
            # moteur ne dit rien : les sprites du mod restent anonymes et le clic
            # droit du jeu de base plante sur la case. Tous les mods de tuiles qui
            # fonctionnent le posent sous common/media, jamais sous 42/media.
            common = mod.media.parent.parent / "common/media" / f"{name}.tiles"
            if not common.exists():
                if (mod.media / f"{name}.tiles").exists():
                    err(info_path, 0, f"tiledef {name} : {name}.tiles est sous "
                                      "42/media, ou le moteur ne le lit pas ; "
                                      "le poser sous common/media")
                else:
                    err(info_path, 0, f"tiledef {name} : common/media/{name}.tiles "
                                      "introuvable")

        # Les deux echelles sont exigees : sans <name>.pack le moteur abandonne
        # le pack entier, meme si la version 2x est presente.
        for m in re.finditer(r"^pack=(\S+)\s*$", info, re.M):
            name = m.group(1)
            for suffix in ("", "2x"):
                stem = f"{name}{suffix}.pack"
                places = [mod.media / "texturepacks" / stem,
                          mod.media.parent.parent / "common/media/texturepacks" / stem]
                if not any(f.exists() for f in places):
                    err(info_path, 0, f"pack {name} : texturepacks/{stem} introuvable, "
                                      "ni sous 42/media ni sous common/media")

    # Lua : encodage + equilibre grossier des blocs.
    lua_files = mod.lua_files()
    for p in lua_files:
        check_encoding(p)
        s = p.read_text(encoding="utf-8", errors="replace")
        s = re.sub(r"--\[\[.*?\]\]", "", s, flags=re.S)
        s = re.sub(r"--[^\n]*", "", s)
        s = re.sub(r'"(?:\\.|[^"\\])*"', '""', s)
        s = re.sub(r"'(?:\\.|[^'\\])*'", "''", s)
        # \bif\b ne matche pas dans « elseif » : rien a soustraire.
        opens = len(re.findall(r"\b(?:function|if|for|while)\b", s))
        ends = len(re.findall(r"\bend\b", s))
        if opens != ends:
            err(p, 0, f"blocs Lua desequilibres ({opens} ouvertures / {ends} end)")

    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} erreur(s)")
        # Seuls les .txt de media/scripts sont regeneres : les fragments i18n et
        # le Lua se corrigent a la main, meme chez un mod genere.
        scripts_rel = mod.rel(mod.scripts) + "/"
        if mod.generated and any(e.startswith(f"ERREUR {scripts_rel}") for e in errors):
            print(f"{mod.label} genere media/scripts : une erreur dans un .txt de ce "
                  "dossier se corrige dans tools/gen_*.py puis tools/build.sh.")
        return 1
    if not args.quiet:
        print(f"OK : {len(items)} items, {len(recipes)} recettes, {len(entities)} entites, "
              f"{len(textures)} textures, {len(lua_files)} fichiers Lua")
    return 0


if __name__ == "__main__":
    sys.exit(main())
