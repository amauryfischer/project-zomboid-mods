#!/bin/bash
# Recense les numeros tiledef deja pris par les mods installes.
# Un doublon de numero fait que le moteur ecarte l'un des deux mods entiers.
# Lent (le Workshop Steam est volumineux) : a relancer apres installation de mods.
set -e
cd "$(dirname "$0")"
OUT=claimed_tiledefs.txt
WS="/mnt/c/Program Files (x86)/Steam/steamapps/workshop/content/108600"
LOCAL="/mnt/c/Users/YOUR_NAME/Zomboid/mods"
{
    for root in "$WS" "$LOCAL"; do
        [ -d "$root" ] || continue
        find "$root" -name mod.info -print0 2>/dev/null | while IFS= read -r -d '' f; do
            grep -h "^tiledef=" "$f" 2>/dev/null | while read -r line; do
                num=$(echo "$line" | awk '{print $NF}' | sed 's/^0*//')
                name=$(grep -h "^name=" "$f" 2>/dev/null | head -1 | cut -d= -f2-)
                [ -n "$num" ] && echo "$num ${name:-$(basename "$(dirname "$f")")}"
            done
        done
    done
} | grep -v "Knox Forge" | sort -n -u > "$OUT"
echo "$(wc -l < "$OUT") numeros tiledef recenses -> tools/$OUT"
