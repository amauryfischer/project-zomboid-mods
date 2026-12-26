#!/usr/bin/env python3
"""Genere les icones des pots d'enduit (KF_Coat_*.png) en teintant un bocal vanilla.

Usage : python3 tools/gen_icons_treat.py
Les couleurs viennent de gen_kf_treat.COATS : une seule table decide de la
teinte du pot, de celle du nom de l'arme enduite et de celle de son icone.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_icons as gi
import gen_kf_treat as treat

BASE = "Item_Jar_Full"


def ensure_cache():
    if (gi.CACHE / f"{BASE}.png").exists():
        return
    found, all_names = set(), set()
    gi._extract_pack(gi.PZ / "UI2.pack", {BASE}, found, all_names)
    if BASE not in found:
        sys.exit(f"gen_icons_treat: base vanilla introuvable {BASE}")


def main():
    ensure_cache()
    for coat in treat.COATS:
        name = f"KF_Coat_{coat['id']}"
        # Sans masque : tout le bocal prend la couleur de son contenu, seul
        # moyen de distinguer cinq pots identiques a la taille d'une icone.
        gi.tint(BASE, coat["color"], 1.0).save(gi.OUT / f"Item_{name}.png")
    print(f"{len(treat.COATS)} icones d'enduit generees dans {gi.OUT.name}/")


if __name__ == "__main__":
    main()
