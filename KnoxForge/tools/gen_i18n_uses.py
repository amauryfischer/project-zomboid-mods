#!/usr/bin/env python3
"""Genere tools/i18n/uses.txt : une infobulle par matiere Knox Forge (minerai,
gemme brute, lingot, barre) qui dit a quel poste elle sert et dans quelles
recettes. Le joueur qui clique « recettes utilisant cet objet » ne voit que
la fabrication a la main : sans ce texte, rien ne lui dit qu'un lingot
d'etain part a la forge.

Le texte de base de chaque famille vit dans tools/i18n/materials.txt ; les
usages sont lus dans les scripts generes, donc ce generateur passe en dernier
dans build.sh. Les moules du creuset (tools/kf_metals.py) comptent comme un
poste de plus, nommes d'apres leur sortie, vanilla comprise. Un nom de recette
ou d'objet introuvable arrete la generation : une cle brute dans une infobulle
passerait le lint sans bruit.
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_metals as km

PZ_TRANSLATE = pathlib.Path("/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/lua/shared/Translate")
ROOT = pathlib.Path(__file__).resolve().parent.parent
MEDIA = ROOT / "Contents/mods/KnoxForge/42/media"
SCRIPTS = MEDIA / "scripts"
TRANSLATE = MEDIA / "lua/shared/Translate"
I18N = ROOT / "tools/i18n"
OUT = I18N / "uses.txt"

FAMILIES = [
    (re.compile(r"^KF_SulfurChunk$"), "Tooltip_item_KF_Sulfur"),
    (re.compile(r"^KF_\w+Ore$"), "Tooltip_item_KF_Ore"),
    (re.compile(r"^KF_Raw\w+$"), "Tooltip_item_KF_RawGem"),
    (re.compile(r"^KF_\w+Ingot$"), "Tooltip_item_KF_Ingot"),
    (re.compile(r"^KF_\w+Bar(Half|Quarter)?$"), "Tooltip_item_KF_Bar"),
]
HAND_TAGS = {"AnySurfaceCraft", "InHandCraft"}
# Tags de station que seul le jeu de base dessert.
VANILLA_STATIONS = {
    "Forge": ("vanilla Forge II", "forge II vanilla"),
    "AdvancedForge": ("vanilla Forge III", "forge III vanilla"),
}
HAND = ("by hand", "à la main")
BUILD = ("Build menu", "menu Construire")
CRUCIBLE = ("Crucible", "Creuset")
MAX_NAMES = 4

BLOCK = re.compile(r"^    (craftRecipe|entity|item) (\w+)\s*\n    \{\n(.*?)\n    \}", re.M | re.S)
INPUTS = re.compile(r"inputs\s*\{(.*?)\}", re.S)


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def blocks(pattern):
    for path in sorted(SCRIPTS.glob(pattern)):
        for kind, name, body in BLOCK.findall(read(path)):
            yield kind, name, body


def fragments():
    """{table: {cle: (en, fr)}} depuis tools/i18n/*.txt, uses.txt exclu."""
    out = {}
    for path in sorted(I18N.glob("*.txt")):
        if path == OUT:
            continue
        for line in read(path).splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("|")
            if len(parts) != 4:
                continue
            out.setdefault(parts[0], {})[parts[1]] = (parts[2], parts[3])
    return out


def translations(table, base=TRANSLATE):
    out = {}
    for lang in ("EN", "FR"):
        path = base / lang / f"{table}.json"
        out[lang] = json.loads(read(path)) if path.exists() else {}
    return out


def consumed_ids(body, item_tags):
    """Identifiants KF consommes par un bloc inputs : les alternatives d'un
    meme item comptent toutes, les outils mode:keep jamais."""
    ids = set()
    for m in INPUTS.finditer(body):
        for line in m.group(1).splitlines():
            line = line.strip()
            if not line.startswith("item ") or "mode:keep" in line:
                continue
            line = re.sub(r"(flags|mappers)\[[^\]]*\]", "", line)
            tags = re.search(r"tags\[([^\]]*)\]", line)
            if tags:
                wanted = {t.strip().lower() for t in tags.group(1).split(";")}
                ids |= {i for i, t in item_tags.items() if t & wanted}
                continue
            spec = re.sub(r"^item\s+\S+\s*", "", line).strip(" ,[]")
            for alt in spec.split(";"):
                alt = alt.split(":")[-1].strip()
                if alt.startswith("Base.KF_"):
                    ids.add(alt[len("Base."):])
    return ids


def main():
    frags = fragments()
    recipe_names = dict(frags.get("Recipes", {}))
    rj = translations("Recipes")
    for key in set(rj["EN"]) | set(rj["FR"]):
        recipe_names.setdefault("Recipe_" + key, (rj["EN"].get(key, ""), rj["FR"].get(key, "")))
    ig = translations("IG_UI")
    for key, val in frags.get("IG_UI", {}).items():
        ig["EN"][key], ig["FR"][key] = val
    base_texts = frags.get("Tooltip", {})

    item_tags, materials = {}, {}
    for kind, name, body in blocks("items_*.txt"):
        if kind != "item":
            continue
        m = re.search(r"^\s*Tags\s*=\s*([^,\n]+)", body, re.M)
        item_tags[name] = {t.strip().lower() for t in m.group(1).split(";")} if m else set()
        for pattern, family in FAMILIES:
            if pattern.match(name):
                materials[name] = family

    # Tag de station -> poste Knox Forge qui le sert, premier declare gagnant.
    station_of, entity_label = {}, {}
    for kind, name, body in blocks("entities_*.txt"):
        if kind != "entity" or name.startswith("ES_"):
            continue
        for m in re.finditer(r"Recipes\s*=\s*([^,\n]+)", body):
            for tag in m.group(1).split(";"):
                station_of.setdefault(tag.strip(), name)
    # Les styles vivent sous « xuiSkin default », un cran plus profond que les
    # entites, et la fonderie imbrique ses onglets : le premier DisplayName
    # apres l'en-tete est celui du poste.
    for path in sorted(SCRIPTS.glob("entities_*_xuiSkin.txt")):
        for name, key in re.findall(r"entity\s+ES_(\w+)\s*\{.*?DisplayName\s*=\s*(\w+)", read(path), re.S):
            entity_label[name] = (ig["EN"].get(key, key), ig["FR"].get(key, key))

    def station_label(tags):
        for tag in tags:
            if tag in station_of:
                return entity_label.get(station_of[tag], (station_of[tag], station_of[tag]))
        for tag in tags:
            if tag in VANILLA_STATIONS:
                return VANILLA_STATIONS[tag]
        if not tags or tags & HAND_TAGS:
            return HAND
        sys.exit(f"gen_i18n_uses : tag de station inconnu {sorted(tags)}")

    uses = {m: {} for m in materials}
    missing = []
    for kind, name, body in blocks("recipes_*.txt"):
        if kind != "craftRecipe":
            continue
        m = re.search(r"^\s*Tags\s*=\s*([^,\n]+)", body, re.M)
        tags = {t.strip() for t in m.group(1).split(";")} if m else set()
        label = station_label(tags)
        names = recipe_names.get("Recipe_" + name)
        if not names or not names[0] or not names[1]:
            missing.append(name)
            continue
        for iid in consumed_ids(body, item_tags):
            if iid in uses:
                uses[iid].setdefault(label, set()).add(names)
    for kind, name, body in blocks("entities_*.txt"):
        if kind != "entity" or name.startswith("ES_"):
            continue
        names = entity_label.get(name)
        if names is None:
            continue
        for iid in consumed_ids(body, item_tags):
            if iid in uses:
                uses[iid].setdefault(BUILD, set()).add(names)
    if missing:
        sys.exit("gen_i18n_uses : recettes sans nom traduit : " + ", ".join(sorted(missing)))

    item_names = translations("ItemName", PZ_TRANSLATE)
    for lang, table in translations("ItemName").items():
        item_names[lang].update(table)
    for key, val in frags.get("ItemName", {}).items():
        item_names["EN"][key[len("ItemName_"):]], item_names["FR"][key[len("ItemName_"):]] = val
    for metal, items in km.outlets_by_metal().items():
        iid = km.INGOT_OF[metal][len("Base."):]
        if iid not in uses:
            continue
        for full in items:
            names = (item_names["EN"].get(full), item_names["FR"].get(full))
            if not names[0] or not names[1]:
                sys.exit(f"gen_i18n_uses : objet sans nom traduit : {full}")
            uses[iid].setdefault(CRUCIBLE, set()).add(names)

    def sentence(per_station, lang):
        parts = []
        for label, names in sorted(per_station.items(), key=lambda kv: (-len(kv[1]), kv[0][lang])):
            ordered = sorted(n[lang] for n in names)
            shown = ordered[:MAX_NAMES]
            if len(ordered) > MAX_NAMES:
                shown.append("+%d" % (len(ordered) - MAX_NAMES))
            parts.append("%s%s %s" % (label[lang], ":" if lang == 0 else " :", ", ".join(shown)))
        return (" Uses · " if lang == 0 else " Usages · ") + " · ".join(parts) + "."

    lines = ["# Genere par tools/gen_i18n_uses.py, ne pas editer : une infobulle par",
             "# matiere, texte de famille (materials.txt) plus les postes qui la consomment."]
    for iid in sorted(materials):
        base = base_texts.get(materials[iid])
        if base is None:
            sys.exit(f"gen_i18n_uses : texte de base absent de materials.txt : {materials[iid]}")
        en, fr = base
        if uses[iid]:
            en += sentence(uses[iid], 0)
            fr += sentence(uses[iid], 1)
        for text in (en, fr):
            if "|" in text:
                sys.exit(f"gen_i18n_uses : barre verticale dans le texte de {iid}")
        lines.append(f"Tooltip|Tooltip_item_{iid}|{en}|{fr}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    used = sum(1 for m in materials if uses[m])
    print(f"gen_i18n_uses : {len(materials)} matieres, {used} avec au moins un usage Knox Forge")


if __name__ == "__main__":
    main()
