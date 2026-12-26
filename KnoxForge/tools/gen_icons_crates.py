#!/usr/bin/env python3
"""Genere l'icone d'inventaire des rangements deplacables (KF_*Crate).

Usage : python3 tools/gen_icons_crates.py
Un objet deplacable prend l'image de sa tuile une fois ReadFromWorldSprite
appele, mais l'apercu de recette et l'objet tout juste fabrique lisent
l'icone du script : sans fichier, l'atelier montre une case vide. L'icone
est la tuile elle-meme, reduite a 32 px, lue dans Tiles2x.pack.
"""
import io
import pathlib
import sys

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_icons as gi
from gen_kf_tiles import read_pack

PACK = gi.PZ / "Tiles2x.pack"
SIZE = 32

CRATES = {
    "KF_RusticCrate": "location_shop_greenes_01_35",
    "KF_PlankCrate": "carpentry_01_19",
    "KF_SheetMetalCrate": "constructedobjects_01_44",
}


def main():
    wanted = dict(CRATES)
    _, pages = read_pack(PACK)
    for page in pages:
        hits = [(name, vals) for name, vals in page["entries"] if name in wanted.values()]
        if not hits:
            continue
        sheet = Image.open(io.BytesIO(page["png"])).convert("RGBA")
        for name, vals in hits:
            x, y, w, h = vals[:4]
            tile = sheet.crop((x, y, x + w, y + h))
            side = max(tile.width, tile.height)
            canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
            canvas.paste(tile, ((side - tile.width) // 2, side - tile.height))
            icon = canvas.resize((SIZE, SIZE), Image.LANCZOS)
            for item, sprite in list(wanted.items()):
                if sprite == name:
                    icon.save(gi.OUT / f"Item_{item}.png")
                    del wanted[item]
    if wanted:
        sys.exit("gen_icons_crates : sprites introuvables %s" % sorted(wanted.values()))
    print(f"{len(CRATES)} icones de rangement generees dans {gi.OUT.name}/")


if __name__ == "__main__":
    main()
