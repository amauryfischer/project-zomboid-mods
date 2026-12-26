#!/bin/bash
# Reconstruit tools/claimed_entity_sprites.txt : tout sprite deja revendique par
# un « row = » de SpriteConfig, dans le jeu de base comme dans les mods installes.
# A relancer apres l'installation d'un mod de construction.
#
# ⚠️ Une ligne « row = a b, » declare DEUX sprites. Les separer, jamais coller
# leurs espaces : une version precedente produisait des jetons du genre
# « camping_03_0camping_03_1 » et rendait le filet aveugle sur 34 % des entrees.
# ⚠️ Ne pas filtrer sur un dossier nomme « entities » : tous les mods ne rangent
# pas leurs entites la, et Zomboid/mods contient des mods hors Workshop.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PZ="/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/scripts"
WS="/mnt/c/Program Files (x86)/Steam/steamapps/workshop/content/108600"
LOCAL="/mnt/c/Users/YOUR_NAME/Zomboid/mods"
OUT="$ROOT/tools/claimed_entity_sprites.txt"
TMP="$(mktemp)"

for root in "$PZ" "$WS" "$LOCAL"; do
    [ -d "$root" ] || continue
    # ⚠️ Exclure les mods de l'auteur : le registre balaie aussi Zomboid/mods,
    # ou ils sont deployes — sans cela chacun se signale lui-meme en conflit.
    grep -rh --include='*.txt' --exclude-dir=KnoxForge --exclude-dir=DIYSurvivalCraft \
        "row *=" "$root" 2>/dev/null >> "$TMP"
done

sed 's/.*row *= *//; s/,.*$//; s/\r//g' "$TMP" \
    | tr ' \t' '\n\n' \
    | grep -E '^[A-Za-z][A-Za-z0-9_]*_[0-9]+$' \
    | sort -u > "$OUT"
rm -f "$TMP"
echo "$(wc -l < "$OUT") sprites revendiques -> $OUT"
