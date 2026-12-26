#!/bin/bash
# Regenere Knox Forge, fusionne ses traductions, puis passe les controles via
# tools/check.sh. A lancer apres toute modification d'un generateur ou d'un
# fragment i18n ; ne deploie vers le jeu que si tout est vert.
# Les generateurs sont propres a la forge ; pour ne controler qu'un mod, sans
# rien regenerer, appeler tools/check.sh directement.
set -e
cd "$(dirname "$0")/.."

echo "== generation =="
for g in kf_category gen_items gen_recipes gen_kf_weapons gen_kf_armor gen_kf_build \
         gen_kf_stations gen_kf_outlets gen_kf_repair gen_kf_vehicle \
         gen_kf_ammo gen_kf_preserve gen_kf_tiles gen_crucible gen_i18n_uses; do
    python3 "tools/$g.py" > /dev/null
    echo "  $g"
done

echo "== traductions =="
python3 tools/merge_i18n.py

bash tools/check.sh knoxforge

echo
../sync.sh KnoxForge
