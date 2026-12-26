#!/bin/bash
# Recense les tags de station du jeu de base : ce que declarent les composants
# CraftBench, CraftLogic et DryingCraftLogic de ses entites scriptees.
# Une recette qui porte un de ces tags trouve sa station sans que le mod
# n'ait rien a construire ; check_progression.py s'en sert pour ne pas
# declarer morte une recette qui vise un fourneau vanilla.
set -e
PZ="/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/scripts/generated/entities"
OUT="$(dirname "$0")/vanilla_station_tags.txt"

{
  echo "# Genere par scan_vanilla_station_tags.sh — ne pas editer a la main."
  echo "# Tags declares par les composants CraftBench/CraftLogic du jeu de base."
  grep -rh --include='*.txt' -E '^\s*Recipes\s*=' "$PZ" \
    | sed 's/.*=\s*//; s/,\s*$//' \
    | tr ';' '\n' \
    | tr -d ' \r' \
    | grep -v '^$' \
    | tr 'A-Z' 'a-z' \
    | sort -u
} > "$OUT"

echo "$(grep -vc '^#' "$OUT") tags de station vanilla -> $OUT"
