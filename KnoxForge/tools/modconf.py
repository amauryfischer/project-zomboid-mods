#!/usr/bin/env python3
"""Ce qu'un controle doit savoir d'un mod pour tourner dessus.

Les verificateurs de ce depot ont ete ecrits pour Knox Forge, puis pointes sur
DIY Survival Craft, dont l'arborescence et le vocabulaire different. Tout ce
qui differe d'un mod a l'autre vit ici, et nulle part ailleurs : un outil qui
code en dur un chemin, un prefixe ou un nom de categorie a rate sa cible.

Usage dans un outil :

    import modconf
    mod = modconf.from_argv()          # --mod knoxforge (defaut) | diy
    for path in mod.script_files():
        ...

Les listes de reference (vanilla_ids.txt, vanilla_icons.txt, claimed_*.txt)
sont des donnees valables pour la machine entiere, pas par mod : elles restent
au meme endroit et ne figurent pas ici.
"""
import argparse
import os
import pathlib
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
# Les deux mods sont voisins dans un meme dossier, dont ce depot est un enfant.
# PZ_MODS_ROOT le deplace sans toucher au code : les depots doivent quitter
# /mnt/c pour ext4, ou git status coute cent fois moins cher.
WORKSHOP = pathlib.Path(os.environ.get("PZ_MODS_ROOT", ROOT.parent)).resolve()


class Mod:
    def __init__(self, key, label, root, media, module, generated,
                 i18n_purges_legacy, extra_icons=(), categories=(),
                 skill_sources=None, requires=(), vanilla_overrides=()):
        self.key = key
        self.label = label
        self.root = root
        self.media = media
        self.module = module
        # Un mod genere ses scripts depuis tools/ : une erreur s'y corrige dans
        # le generateur, jamais dans le .txt. Les messages le disent.
        self.generated = generated
        # merge_i18n supprime les .txt de traduction B41 qu'il a relus. Vrai
        # chez Knox Forge, ou l'heritage a ete converti ; faux ailleurs, ou
        # cela detruirait des fichiers que personne n'a demande a convertir.
        self.i18n_purges_legacy = i18n_purges_legacy
        self.extra_icons = set(extra_icons)
        self.categories = set(categories)
        # Competences qu'un mod requis fait monter : sans elles, un controle qui
        # ne voit qu'un mod crie au mur sur un palier que la dependance ouvre.
        self.skill_sources = dict(skill_sources or {})
        # Ce que declare le require= du mod.info : les objets de ces mods-la
        # existent au chargement, une recette a le droit de les nommer.
        self.requires = tuple(requires)
        # Objets du jeu de base que ce mod redefinit volontairement. Le lint
        # l'interdit par defaut, et il a raison : c'est le seul moyen d'ajouter
        # un tag a un objet vanilla, mais chaque nom doit etre un choix ecrit.
        self.vanilla_overrides = set(vanilla_overrides)

    @property
    def scripts(self):
        return self.media / "scripts"

    @property
    def textures(self):
        return self.media / "textures"

    @property
    def lua(self):
        return self.media / "lua"

    @property
    def translate(self):
        return self.media / "lua/shared/Translate"

    @property
    def i18n_frags(self):
        return self.root / "tools/i18n"

    # ⚠️ Recursifs : DIY range ses entites dans scripts/entities/, que les
    # globs plats d'origine rataient en silence.
    def script_files(self):
        return sorted(self.scripts.glob("**/*.txt"))

    def item_files(self):
        return sorted(self.scripts.glob("**/items_*.txt"))

    def xui_files(self):
        return sorted(self.scripts.glob("**/*_xuiSkin.txt"))

    def lua_files(self):
        return sorted(self.lua.glob("**/*.lua"))

    # Une categorie d'artisanat est legitime si le mod la traduit : c'est ce que
    # le joueur verra. Non traduite, le menu affiche la cle brute — un defaut a
    # signaler, pas un nom a autoriser. Seules les categories du menu Construire
    # echappent a la regle : le moteur les affiche telles quelles, sans cle.
    def all_categories(self):
        import json
        found = set(self.categories)
        for lang in ("EN", "FR"):
            path = self.translate / lang / "IG_UI.json"
            if not path.is_file():
                continue
            try:
                keys = json.loads(path.read_text(encoding="utf-8"))
            except ValueError:
                continue
            prefix = "IGUI_CraftingCategories_"
            found |= {k[len(prefix):] for k in keys if k.startswith(prefix)}
        return found

    # Identifiants declares par les mods requis, prefixe compris. Un seul
    # niveau : une dependance de dependance n'existe pas ici, et la recursion
    # ouvrirait une boucle sur deux mods qui se reclament l'un l'autre.
    def required_item_ids(self):
        import re
        ids = set()
        for key in self.requires:
            other = BUILDERS.get(key)
            if other is None:
                continue
            dep = other()
            if not dep.media.is_dir():
                continue
            for path in dep.item_files():
                text = path.read_text(encoding="utf-8", errors="replace")
                for name in re.findall(r"^\s*item\s+([A-Za-z0-9_]+)", text, re.M):
                    ids.add(dep.module + "." + name)
        return ids

    def rel(self, path):
        """Chemin lisible dans un message, meme si le fichier sort de la racine."""
        try:
            return str(pathlib.Path(path).relative_to(self.root))
        except ValueError:
            return str(path)

    def __repr__(self):
        return f"<Mod {self.key}>"


# Les categories d'artisanat se decouvrent dans IG_UI.json, cf all_categories :
# n'est liste ici que le tiroir du menu Construire, que le moteur affiche tel
# quel, sans passer par une cle de traduction.
BUILD_MENU = {"Ateliers"}


def _knoxforge():
    root = WORKSHOP / "KnoxForge"
    return Mod(
        key="knoxforge", label="Knox Forge", root=root,
        media=root / "Contents/mods/KnoxForge/42/media",
        module="Base", generated=True, i18n_purges_legacy=True,
        categories=BUILD_MENU,
    )


def _diy():
    root = WORKSHOP / "DIYSurvivalCraft"
    return Mod(
        key="diy", label="DIY Survival Craft", root=root,
        media=root / "Contents/mods/DIYSurvivalCraft/42/media",
        module="Base", generated=False, i18n_purges_legacy=False,
        # La paillasse de chimie se range dans le meme tiroir du menu
        # Construire que les stations de Knox Forge, dont elle depend.
        categories=BUILD_MENU,
        skill_sources={"Blacksmith": "Knox Forge, declare en require"},
        requires=("knoxforge",),
        vanilla_overrides={"String", "Rope", "Lipstick"},
    )


BUILDERS = {"knoxforge": _knoxforge, "diy": _diy}
DEFAULT = "knoxforge"


def get(key=DEFAULT):
    build = BUILDERS.get(key)
    if build is None:
        sys.exit("modconf: mod inconnu %r ; connus : %s"
                 % (key, ", ".join(sorted(BUILDERS))))
    mod = build()
    if not mod.media.is_dir():
        sys.exit("modconf: media introuvable pour %s : %s" % (mod.label, mod.media))
    return mod


def add_arg(parser):
    parser.add_argument("--mod", default=DEFAULT, choices=sorted(BUILDERS),
                        help="mod a controler (defaut : %s)" % DEFAULT)
    return parser


def from_argv(argv=None):
    """Lit --mod sans se plaindre des autres arguments de l'outil appelant."""
    parser = add_arg(argparse.ArgumentParser(add_help=False))
    known, _ = parser.parse_known_args(sys.argv[1:] if argv is None else argv)
    return get(known.mod)


if __name__ == "__main__":
    for key in sorted(BUILDERS):
        m = get(key)
        print(f"{m.key:10s} {m.label:22s} {len(m.script_files()):3d} scripts, "
              f"{len(m.lua_files()):3d} lua, genere={m.generated}")
