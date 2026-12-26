#!/usr/bin/env python3
"""Indexe la recompense d'experience sur le palier de competence exige.

Mesure du 2026-09-03 : les recettes du palier 0 donnaient 12 points en moyenne,
celles du palier 10 en donnaient 30 — un facteur 2,5 sur toute la progression,
alors que le cout d'un niveau double a peu pres a chaque palier. Les derniers
paliers etaient donc atteignables sur le papier et hors de portee en pratique.

La regle ne retire jamais d'experience : elle releve un plancher.

Importe par les generateurs, qui passent leur texte a rescale() avant de
l'ecrire. Toute la logique vit ici pour qu'un seul endroit decide du rythme.
"""
import re

FLOOR_BASE = 20
FLOOR_PER_LEVEL = 20


def floor_for(level):
    return FLOOR_BASE + FLOOR_PER_LEVEL * level


def _blocks(text):
    """(debut, fin) de chaque bloc de recette, accolades comptees."""
    lines = text.split("\n")
    spans, i = [], 0
    while i < len(lines):
        if not re.match(r"\s*(craftRecipe\s+\w+|component\s+CraftRecipe)\s*$", lines[i]):
            i += 1
            continue
        depth, j, started = 0, i, False
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            if "{" in lines[j]:
                started = True
            j += 1
            if started and depth <= 0:
                break
        spans.append((i, j))
        i = j
    return spans


def rescale(text):
    """Releve la recompense de la competence principale de chaque recette.

    Une recette peut en exiger plusieurs (« Blacksmith:8;Tailoring:4 ») : seule
    la premiere, la competence du metier, suit le palier. Les secondaires
    gardent leur montant, volontairement modeste — six points de couture pour
    une paire de gants forges, c'est ce que ca vaut.
    """
    lines = text.split("\n")
    for start, end in _blocks(text):
        chunk = "\n".join(lines[start:end])
        req = re.search(r"SkillRequired\s*=\s*([^\n,]+)", chunk)
        if not req:
            continue
        first = req.group(1).split(";")[0].strip()
        m = re.match(r"(\w+):(\d+)", first)
        if not m:
            continue
        skill, floor = m.group(1), floor_for(int(m.group(2)))

        for k in range(start, end):
            aw = re.match(r"(\s*xpAward\s*=\s*)([^\n]*?)(,?)\s*$", lines[k])
            if not aw:
                continue
            parts = []
            changed = False
            for piece in aw.group(2).split(";"):
                pm = re.match(r"(\w+):(\d+)$", piece.strip())
                if pm and pm.group(1) == skill and int(pm.group(2)) < floor:
                    parts.append(f"{skill}:{floor}")
                    changed = True
                else:
                    parts.append(piece.strip())
            if changed:
                lines[k] = f"{aw.group(1)}{';'.join(parts)}{aw.group(3)}"
    return "\n".join(lines)
