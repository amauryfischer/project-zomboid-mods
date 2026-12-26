#!/bin/bash
# Passe les controles sur un mod, sans rien regenerer.
#
# Usage : tools/check.sh [knoxforge|diy]
#
# build.sh regenere Knox Forge puis appelle ce script : les generateurs sont
# propres a la forge, les controles ne le sont plus. check_progression.py reste
# absent d'ici pour DIY — il lit trois fichiers Lua propres a Knox Forge.
set -e
cd "$(dirname "$0")/.."
MOD="${1:-knoxforge}"

echo "== controles ($MOD) =="
python3 tools/lint_mod.py --mod "$MOD"
python3 tools/check_conventions.py --mod "$MOD" | tail -1
python3 tools/check_skill_curve.py --mod "$MOD" | tail -1
if [ "$MOD" = "knoxforge" ]; then
    python3 tools/check_progression.py | tail -1
    python3 tools/check_crucible.py
    python3 tools/check_outlets.py
fi
