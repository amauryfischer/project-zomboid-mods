#!/usr/bin/env python3
"""Fusionne les fragments de traduction tools/i18n/*.txt dans les fichiers du jeu.

Format d'un fragment, une entree par ligne :

    TABLE|CLE_COMPLETE|texte anglais|texte francais

TABLE est l'un de : ItemName Recipes Tooltip IG_UI ContextMenu Sandbox.

⚠️ B42 lit les traductions en JSON (Translate/<LANG>/<Table>.json), plus dans
les Translate/<LANG>/<Table>_<LANG>.txt de B41 : un fichier .txt est ignore en
silence, ce qui affiche l'identifiant brut de chaque recette en jeu. Les cles
perdent aussi leurs prefixes historiques : ItemName_Base.X devient Base.X et
Recipe_KF_X devient KF_X ; les autres tables gardent le leur.

Les .txt encore presents sont relus comme heritage, pour ne perdre aucune
traduction ecrite avant la bascule. Ils ne sont supprimes que si le profil du
mod l'autorise (modconf : i18n_purges_legacy) ; --purge-legacy et --keep-legacy
forcent la decision dans un sens ou dans l'autre. Ceux qui sont conserves sont
annonces en fin de fusion.

Chaque fragment vit dans son propre fichier : plusieurs agents peuvent ecrire
en parallele sans se marcher dessus.

--dry-run detaille ce que la fusion produirait sans ouvrir un seul fichier en
ecriture, utile pour pointer l'outil sur un mod sans risquer son arborescence.
"""
import argparse
import json
import os
import re
import sys

import modconf

TABLES = ["ItemName", "Recipes", "Tooltip", "IG_UI", "ContextMenu", "Sandbox"]
LANGS = ["EN", "FR"]

STRIP_PREFIX = {"ItemName": "ItemName_", "Recipes": "Recipe_"}


def normalise(table, key):
    prefix = STRIP_PREFIX.get(table)
    if prefix and key.startswith(prefix):
        return key[len(prefix):]
    return key


def parse_fragments(frag_dir):
    entries = {}
    if not os.path.isdir(frag_dir):
        return entries
    for name in sorted(os.listdir(frag_dir)):
        if not name.endswith(".txt"):
            continue
        with open(os.path.join(frag_dir, name), encoding="utf-8") as fh:
            for lineno, raw in enumerate(fh, 1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split("|")
                if len(parts) != 4:
                    sys.exit("%s:%d : %d champs au lieu de 4" % (name, lineno, len(parts)))
                table, key, en, fr = (p.strip() for p in parts)
                if table not in TABLES:
                    sys.exit("%s:%d : table inconnue %r" % (name, lineno, table))
                if '"' in en or '"' in fr:
                    sys.exit("%s:%d : guillemet double interdit" % (name, lineno))
                entries.setdefault(table, {})[normalise(table, key)] = (en, fr)
    return entries


def read_legacy(tr_dir, table, lang):
    """Traductions du format B41, a recuperer avant de toucher au fichier."""
    path = os.path.join(tr_dir, lang, "%s_%s.txt" % (table, lang))
    if not os.path.exists(path):
        return {}, None
    with open(path, encoding="utf-8-sig") as fh:
        body = fh.read()
    found = {}
    for key, value in re.findall(r'^\s*([\w.]+)\s*=\s*"(.*)",?\s*$', body, re.M):
        found[normalise(table, key)] = value
    return found, path


def read_json(tr_dir, table, lang):
    path = os.path.join(tr_dir, lang, "%s.json" % table)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(tr_dir, table, lang, data):
    path = os.path.join(tr_dir, lang, "%s.json" % table)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=4)
        fh.write("\n")


def run(mod, purge, dry_run=False):
    fragments = parse_fragments(mod.i18n_frags)
    tables = sorted(set(fragments) | set(TABLES))
    written, files, dropped, kept = 0, 0, 0, 0
    for table in tables:
        for lang in LANGS:
            data = read_json(mod.translate, table, lang)
            legacy, legacy_path = read_legacy(mod.translate, table, lang)
            data.update(legacy)
            for key, (en, fr) in fragments.get(table, {}).items():
                data[key] = en if lang == "EN" else fr
            if not data:
                continue
            if dry_run:
                print("  %s/%s.json : %d cles" % (lang, table, len(data)))
            else:
                write_json(mod.translate, table, lang, dict(sorted(data.items())))
            written += len(data)
            files += 1
            if legacy_path:
                if purge:
                    if not dry_run:
                        os.remove(legacy_path)
                    dropped += 1
                else:
                    kept += 1
    if dry_run:
        print("i18n %s (a blanc, rien ecrit) : %d cles dans %d fichiers JSON, "
              "%d fichiers .txt B41 a supprimer" % (mod.label, written, files, dropped))
    else:
        print("i18n %s : %d cles ecrites en JSON, %d fichiers .txt B41 supprimes"
              % (mod.label, written, dropped))
    if kept:
        print("  %d fichiers .txt B41 relus mais conserves : --purge-legacy "
              "les supprimerait" % kept)
    return written, files, dropped, kept


def main():
    parser = argparse.ArgumentParser(
        description="Fusionne tools/i18n/*.txt dans les Translate/<LANG>/*.json du mod.")
    modconf.add_arg(parser)
    purge = parser.add_mutually_exclusive_group()
    purge.add_argument("--purge-legacy", dest="purge", action="store_const", const=True,
                       help="supprime les .txt de traduction B41 une fois relus")
    purge.add_argument("--keep-legacy", dest="purge", action="store_const", const=False,
                       help="conserve les .txt B41 relus, meme sur un mod qui les purge")
    parser.add_argument("--dry-run", action="store_true",
                        help="detaille la fusion sans ecrire ni supprimer quoi que ce soit")
    parser.set_defaults(purge=None)
    args = parser.parse_args()
    mod = modconf.get(args.mod)
    run(mod, mod.i18n_purges_legacy if args.purge is None else args.purge,
        args.dry_run)


if __name__ == "__main__":
    main()
