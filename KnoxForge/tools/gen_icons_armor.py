#!/usr/bin/env python3
"""Genere les icones d'armure KF_* en teintant des icones vanilla (UI2.pack).

Reutilise gen_icons.py (tint, is_grey, palette) sans le modifier : les bases
vanilla necessaires ici (pieces d'armure, toles) ne font pas partie de son
WANTED_BASES, donc l'extraction depuis UI2.pack est refaite ici avec sa
fonction interne _extract_pack, dans le meme cache tools/_vanilla_cache.

Usage : python3 tools/gen_icons_armor.py
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import gen_icons as gi  # noqa: E402

OUT = ROOT.parent / "Contents/mods/KnoxForge/42/media/textures"
ITEMS_FILE = ROOT.parent / "Contents/mods/KnoxForge/42/media/scripts/items_kf_armor.txt"

# Base vanilla (nom d'entree UI2.pack, sans le prefixe "Item_") -> pour chaque
# racine d'icone KF_<Metal><Piece>.
ARMOR_BASES = {
    "VambraceFull": "Onepiece_ForearmArmour",
    "Greave": "Vambrace",  # Greave_Left/Right utilisent bien l'icone vanilla "Vambrace".
    "ShinGuard": "Articulated_KneeShinArmour",
    "ThighGuard": "Articulated_ThighArmour",
    "Codpiece": "Codpiece_Metal",
    "Gorget": "Gorget_Metal",
    "Gloves": "FingerlessGloves_Metal",
    "Sheet": "SheetMetal",
    "SmallSheet": "MetalSheetSmall",
}

PALETTE = {"Bronze": gi.BRONZE, "Stainless": gi.INOX, "Titanium": gi.TITANE, "TungstenSteel": gi.ACIER_TUNGSTENE}


def ensure_cache_armor():
    wanted = {f"Item_{base}" for base in set(ARMOR_BASES.values())}
    gi.CACHE.mkdir(exist_ok=True)
    found = {n for n in wanted if (gi.CACHE / f"{n}.png").exists()}
    missing = wanted - found
    if not missing:
        return
    all_names = set()
    for pack in ("UI2.pack", "UI.pack"):
        try:
            gi._extract_pack(gi.PZ / pack, missing, found, all_names)
        except ValueError as e:
            print(f"gen_icons_armor: {e}", file=sys.stderr)
        missing = wanted - found
        if not missing:
            return
    for name in sorted(missing):
        keyword = name.split("_")[-1]
        hits = sorted(n for n in all_names if keyword.lower() in n.lower())
        print(f"gen_icons_armor: base introuvable {name} ; candidats : {hits}", file=sys.stderr)
    sys.exit(f"gen_icons_armor: {len(missing)} base(s) vanilla introuvable(s)")


def main():
    ensure_cache_armor()
    text = ITEMS_FILE.read_text(encoding="utf-8")
    wanted_icons = set(re.findall(r"^\s*Icon = (KF_\w+)", text, re.M))

    own_names = {f"KF_{metal}{piece}" for metal in PALETTE for piece in ARMOR_BASES}
    for old in OUT.glob("Item_KF_*.png"):
        stem = old.stem[len("Item_"):]
        if stem in own_names and stem not in wanted_icons:
            old.unlink()
            print(f"supprime : {old.name}")

    done = set()
    for name in sorted(wanted_icons):
        for metal, rgb in PALETTE.items():
            for piece, base in ARMOR_BASES.items():
                if name == f"KF_{metal}{piece}":
                    gi.tint(f"Item_{base}", rgb, 1.0, gi.is_grey).save(OUT / f"Item_{name}.png")
                    done.add(name)

    missing = wanted_icons - done
    print(f"{len(done)} icones generees sur {len(wanted_icons)} demandees.")
    if missing:
        print(f"manquantes (hors perimetre armure ?) : {sorted(missing)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
