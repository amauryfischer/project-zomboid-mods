#!/bin/bash
# Recense les noms d'icones que le jeu de base fournit, pour que le lint cesse
# de dependre d'une liste blanche ecrite a la main.
#
# Deux sources : les champs Icon = des scripts vanilla (toute icone qu'un objet
# du jeu utilise existe forcement) et les noms de textures des paquets. Le
# parseur de paquets est celui de gen_icons.py : ecrire le second aurait
# introduit un second bug, le premier essai en ratait neuf.
# Sortie : tools/vanilla_icons.txt, un nom par ligne.
set -e
cd "$(dirname "$0")/.."
PZ="/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media"
OUT="tools/vanilla_icons.txt"

if [ ! -d "$PZ/scripts" ]; then
    echo "scan_vanilla_icons: jeu introuvable sous $PZ" >&2
    exit 1
fi

{
    grep -rhoP '^\s*Icon\s*=\s*\K[A-Za-z0-9_]+' "$PZ/scripts"
    python3 - <<'PY'
import pathlib, sys
sys.path.insert(0, "tools")
import gen_icons as gi

found, all_names = set(), set()
for pack in sorted(gi.PZ.glob("*.pack")):
    try:
        gi._extract_pack(pack, set(), found, all_names)
    except Exception:
        continue          # UI.pack est au format herite, sans nombre magique
for name in all_names:
    if name.startswith("Item_"):
        print(name[len("Item_"):])
PY
} | sort -u > "$OUT"

echo "$(wc -l < "$OUT") icones du jeu de base -> $OUT"
