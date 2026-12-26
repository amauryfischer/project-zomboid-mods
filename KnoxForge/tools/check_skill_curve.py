#!/usr/bin/env python3
"""Verifie qu'on peut atteindre chaque palier de competence exige par le mod.

Les seuils d'experience sont en dur dans le moteur, donc incalculables ici. Mais
la question qui compte se tranche sans eux : a chaque palier exige par une
recette, existe-t-il au moins une recette repetable, deja accessible, qui donne
de l'experience dans cette competence ? Si non, le palier est un mur : le
contenu au-dela est ecrit pour rien.

Usage : python3 tools/check_skill_curve.py [--mod knoxforge|diy] [--verbose]
"""
import re
import sys
import pathlib
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import modconf

# Ce que le jeu de base offre deja pour monter, hors mod : sans cette nuance on
# crierait au mur sur des competences que le vanilla fait progresser tres bien.
VANILLA_SOURCES = {
    "Woodwork": "menuiserie vanilla",
    "Maintenance": "entretien d'armes vanilla",
    "MetalWelding": "constructions metalliques vanilla",
    "Pottery": "poterie vanilla",
    # Reparer un vetement ou decouper un drap donne de la couture des le jour 1.
    "Tailoring": "couture vanilla",
}


def recipe_blocks(text):
    res, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        m = re.match(r"\s*craftRecipe\s+([A-Za-z0-9_]+)", lines[i])
        if not m:
            i += 1
            continue
        depth, body, j, started = 0, [], i, False
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            if "{" in lines[j]:
                started = True
            body.append(lines[j])
            j += 1
            if started and depth <= 0:
                break
        res.append((m.group(1), "\n".join(body)))
        i = j
    return res


def entity_recipes(text):
    """Les entites portent leur recette dans un component, sans craftRecipe."""
    out = []
    for m in re.finditer(r"entity (\w+)\s*\{(.*?)\n    \}", text, re.S):
        body = m.group(2)
        if "component CraftRecipe" in body:
            out.append((m.group(1), body))
    return out


def main():
    mod = modconf.from_argv()
    # Un mod requis fait monter des competences que celui-ci n'enseigne pas.
    hors_mod = dict(VANILLA_SOURCES, **mod.skill_sources)
    verbose = "--verbose" in sys.argv
    recipes = []
    for f in mod.script_files():
        t = f.read_text(encoding="utf-8", errors="replace")
        blocks = recipe_blocks(t) + entity_recipes(t)
        for name, body in blocks:
            req = re.search(r"SkillRequired\s*=\s*(\w+):(\d+)", body)
            awards = re.findall(r"xpAward\s*=\s*(\w+):(\d+)", body)
            recipes.append({
                "name": name,
                "req_skill": req.group(1) if req else None,
                "req_level": int(req.group(2)) if req else 0,
                "awards": [(a, int(b)) for a, b in awards],
            })

    # Les fusions et les moules du creuset donnent de l'XP Forgeron sans passer
    # par une recette : ils remplacent les anciens KF_Alloy_* dans la courbe.
    if mod.key == "knoxforge":
        from check_crucible import tables
        t = tables(mod)
        for alloy, _, _, level, xp in t["alloys"]:
            recipes.append({"name": "Crucible_" + alloy, "req_skill": "Blacksmith",
                            "req_level": level, "awards": [("Blacksmith", xp)]})
        for (mould, _), metal, _, level, xp in t["moulds"]:
            recipes.append({"name": f"Crucible_{mould}_{metal}", "req_skill": "Blacksmith",
                            "req_level": level, "awards": [("Blacksmith", xp)]})

    # paliers exiges et sources d'xp, par competence
    levels = defaultdict(set)
    givers = defaultdict(list)
    for r in recipes:
        if r["req_skill"]:
            levels[r["req_skill"]].add(r["req_level"])
        for skill, xp in r["awards"]:
            givers[skill].append((r["req_level"] if r["req_skill"] == skill else 0, xp, r["name"]))

    walls = 0
    for skill in sorted(set(levels) | set(givers)):
        print(f"--- {skill} ---")
        sources = sorted(givers.get(skill, []))
        if not sources:
            origin = hors_mod.get(skill)
            print(f"  aucune recette du mod ne donne d'XP ({origin or 'AUCUNE source connue'})")
        for lvl in sorted(levels.get(skill, [])):
            if lvl == 0:
                continue
            usable = [s for s in sources if s[0] < lvl]
            best = max((s[1] for s in usable), default=0)
            demanding = [r["name"] for r in recipes
                         if r["req_skill"] == skill and r["req_level"] == lvl]
            if usable:
                print(f"  palier {lvl:>2} : {len(usable):>3} recettes en dessous en donnent "
                      f"(meilleure : {best} xp) -> {len(demanding)} recette(s) debloquee(s)")
            elif hors_mod.get(skill):
                print(f"  palier {lvl:>2} : rien dans le mod en dessous, "
                      f"repose sur {hors_mod[skill]} -> {len(demanding)} recette(s)")
            else:
                walls += 1
                print(f"  MUR palier {lvl:>2} : aucune source d'XP accessible en dessous, "
                      f"{len(demanding)} recette(s) hors d'atteinte : {', '.join(demanding[:4])}")
        if verbose and sources:
            for lvl, xp, name in sources[:8]:
                print(f"      donne {xp:>3} xp (accessible des {lvl}) : {name}")
        print()

    print(f"{'OK' if walls == 0 else 'A TRAITER'} : {walls} palier(s) inatteignable(s) "
          f"({mod.label})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
