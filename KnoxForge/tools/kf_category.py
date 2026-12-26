#!/usr/bin/env python3
"""Range toutes les recettes du mod dans sept categories qui lui sont propres.

Reparties dans les categories du jeu de base, les recettes Knox Forge se
noyaient parmi les centaines de recettes vanilla : rien ne signalait au joueur
ce qui venait du mod ni ou le chercher. Les sept categories ci-dessous portent
toutes le meme prefixe, donc se suivent dans la liste triee.

La categorie vanilla d'origine sert de source : le classement par nature
(lame, armure, maconnerie) est conserve, seul le tiroir change. Les entites de
construction ne passent pas par ici — elles alimentent le menu Construire, ou
les categories du jeu de base sont les bonnes.
"""
import pathlib
import re

# categorie vanilla -> categorie Knox Forge
MAPPING = {
    "Metalworking": "KnoxForgeMetal",
    "Welding": "KnoxForgeMetal",
    "Blacksmithing": "KnoxForgeMetal",
    "Blade": "KnoxForgeWeapons",
    "Weaponry": "KnoxForgeWeapons",
    "Armor": "KnoxForgeArmor",
    "Masonry": "KnoxForgeBuild",
    # Les seules recettes de taille de pierre du mod sont des outils (pioche,
    # marteau, burin, retaille) : le joueur les cherche dans Outils.
    "Knapping": "KnoxForgeTools",
    "Carving": "KnoxForgeBuild",
    "Furniture": "KnoxForgeBuild",
    "Pottery": "KnoxForgeBuild",
    "Tools": "KnoxForgeTools",
    "Tailoring": "KnoxForgeTools",
    "Repair": "KnoxForgeTools",
    "Cookware": "KnoxForgeTools",
    "Assembly": "KnoxForgeTools",
    # Packing ne sert qu'au rechargement, Cooking qu'a la conservation : deux
    # categories vanilla reservees pour que le tri reste automatique.
    "Packing": "KnoxForgeAmmo",
    "Cooking": "KnoxForgeFood",
}

LABELS = [
    ("KnoxForgeMetal", "Knox Forge - Metals", "Knox Forge - Métaux"),
    ("KnoxForgeWeapons", "Knox Forge - Weapons", "Knox Forge - Armes"),
    ("KnoxForgeArmor", "Knox Forge - Armor", "Knox Forge - Armures"),
    ("KnoxForgeBuild", "Knox Forge - Construction", "Knox Forge - Construction"),
    ("KnoxForgeTools", "Knox Forge - Tools", "Knox Forge - Outils"),
    ("KnoxForgeAmmo", "Knox Forge - Ammunition", "Knox Forge - Munitions"),
    ("KnoxForgeFood", "Knox Forge - Preserving", "Knox Forge - Conservation"),
]

# Categorie du menu Construire regroupant les stations qui ouvrent une fenetre
# d'artisanat. Le moteur affiche ce nom tel quel : ISEntityBuildMenu appelle
# getText(category) et aucune categorie de construction vanilla n'est traduite.
BUILD_CATEGORY = "Ateliers"

FALLBACK = "KnoxForgeMetal"


def rebrand(text):
    def swap(m):
        return "category = %s," % MAPPING.get(m.group(1), FALLBACK)
    return re.sub(r"category = (\w+),", swap, text)


def i18n_lines():
    return ["# Categories d'artisanat propres au mod (tools/kf_category.py)."] + [
        "IG_UI|IGUI_CraftingCategories_%s|%s|%s" % row for row in LABELS
    ]


I18N = pathlib.Path(__file__).resolve().parent / "i18n/categories.txt"


def main():
    I18N.write_text("\n".join(i18n_lines()) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(LABELS)} categories")
    print(f"  ecrit tools/i18n/{I18N.name}")


if __name__ == "__main__":
    main()
