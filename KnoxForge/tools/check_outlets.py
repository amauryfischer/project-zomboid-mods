#!/usr/bin/env python3
"""Compte les debouches de chaque metal du creuset et echoue sous vingt.

Un debouche est un moule du creuset dont le metal d'entree est ce metal, ou
une recette script du mod (recipes_*.txt, composant CraftRecipe d'une entite)
qui consomme son lingot ou une de ses barres, en entree directe, en
alternative ou par un tag que porte une barre KF. Les fusions ne comptent pas.

Usage : python3 tools/check_outlets.py [--verbose]
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_progression as cp
import kf_metals as km

MINIMUM = 20


def outlets():
    """{metal: [nom de debouche]}."""
    out = {m: [] for m in km.ORDER}
    for fam in km.moulds():
        for metal, item, _, _ in fam["outputs"]:
            out[metal].append(f"moule {fam['id']} -> {item}")
    items = cp.parse_items()
    tags = {}
    for iid, meta in items.items():
        for t in meta["tags"]:
            tags.setdefault(t, set()).add(iid)
    stock = {}
    for metal in km.ORDER:
        for ident in [km.INGOT_OF[metal]] + km.bars(metal):
            stock[ident[len("Base."):]] = metal
    for recipe in cp.parse_recipes(tags):
        if recipe["name"].startswith("Crucible_"):
            continue
        for metal in {stock[a] for alts in recipe["consumes"] for a in alts if a in stock}:
            out[metal].append("recette " + recipe["name"])
    return out


def main():
    verbose = "--verbose" in sys.argv
    short = []
    for metal, names in outlets().items():
        print(f"  {metal:15s} {len(names):3d}")
        if verbose:
            for name in sorted(names):
                print(f"      {name}")
        if len(names) < MINIMUM:
            short.append(metal)
    if short:
        print(f"A TRAITER : {len(short)} metal(aux) sous {MINIMUM} debouches : {', '.join(short)}")
        return 1
    print(f"OK : {len(km.ORDER)} metaux a {MINIMUM} debouches ou plus")
    return 0


if __name__ == "__main__":
    sys.exit(main())
