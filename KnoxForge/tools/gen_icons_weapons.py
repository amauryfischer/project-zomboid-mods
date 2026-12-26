#!/usr/bin/env python3
"""Genere les icones des armes de melee en alliages (KF_<Metal><Arme/Lame>.png)
en teintant les icones vanilla de reference extraites de UI2.pack.

Usage : python3 tools/gen_icons_weapons.py
Reutilise gen_icons.py (tint, is_grey, palette) sans le modifier ; seules les
bases vanilla propres aux armes (non listees dans gen_icons.WANTED_BASES) sont
extraites ici, dans le meme cache tools/_vanilla_cache.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_icons as gi

OUT = gi.OUT
ITEMS_FILE = pathlib.Path(__file__).resolve().parent.parent / \
    "Contents/mods/KnoxForge/42/media/scripts/items_kf_weapons.txt"

METALS = ["Bronze", "Stainless", "Titanium", "Damascus", "TungstenSteel"]

# Base vanilla (nom d'entree UI2.pack) par type d'arme/lame ; le manche/grip
# reste dans sa couleur d'origine grace au masque is_grey (seul l'acier teinte).
BASES = {
    "HuntingKnifeBlade": "Item_HuntingKnifeBlade_Forged",
    "ShortSwordBlade": "Item_SwordBlade_Forged_Short",
    "SwordBlade": "Item_SwordBlade_Forged_02",
    "MacheteBlade": "Item_MacheteBlade_Forged",
    "HuntingKnifeForged": "Item_HuntingKnife_Forged",
    "ShortSword": "Item_Sword_Forged_Short",
    "Sword": "Item_Sword_Forged_02",
    "MacheteForged": "Item_Machete_Forged",
    "KatanaBlade": "Item_KatanaBlade",
    "Katana": "Item_Katana",
}

# Meme teinte que la barre/lingot du metal (coherence visuelle stock -> arme).
METAL_COLORS = {
    "Bronze": gi.BRONZE,
    "Stainless": gi.INOX,
    "Titanium": gi.TITANE,
    "Damascus": gi.DAMAS,
    "TungstenSteel": gi.ACIER_TUNGSTENE,
}


def ensure_cache_weapons():
    wanted = set(BASES.values())
    found = {n for n in wanted if (gi.CACHE / f"{n}.png").exists()}
    missing = wanted - found
    if not missing:
        return
    all_names = set()
    for pack in ("UI2.pack", "UI.pack"):
        try:
            gi._extract_pack(gi.PZ / pack, missing, found, all_names)
        except ValueError as e:
            print(f"gen_icons_weapons: {e}", file=sys.stderr)
        missing = wanted - found
        if not missing:
            return
    for name in sorted(missing):
        keyword = name.split("_")[-1]
        hits = sorted(n for n in all_names if keyword.lower() in n.lower())
        print(f"gen_icons_weapons: base introuvable {name} ; candidats : {hits}", file=sys.stderr)
    sys.exit(f"gen_icons_weapons: {len(missing)} base(s) vanilla introuvable(s), voir ci-dessus")


def main():
    ensure_cache_weapons()
    text = ITEMS_FILE.read_text(encoding="utf-8")
    wanted_icons = set(re.findall(r"^\s*Icon = (KF_\w+)", text, re.M))

    done = set()
    for metal in METALS:
        rgb = METAL_COLORS[metal]
        for suffix, base in BASES.items():
            name = f"KF_{metal}{suffix}"
            if name not in wanted_icons:
                continue
            gi.tint(base, rgb, 1.0, gi.is_grey).save(OUT / f"Item_{name}.png")
            done.add(name)

    missing = wanted_icons - done
    print(f"{len(done)} icones generees sur {len(wanted_icons)} demandees.")
    if missing:
        print(f"manquantes : {sorted(missing)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
