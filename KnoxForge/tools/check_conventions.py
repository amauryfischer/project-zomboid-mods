#!/usr/bin/env python3
"""Confronte les scripts d'un mod aux conventions reelles du jeu de base.

Le lint verifie que les identifiants existent ; ce script verifie qu'on ecrit
les recettes comme le moteur les attend. Les trois bugs bloquants du 2026-09-03
ont tous ete trouves ainsi, a la main :

  - un sprite deja revendique par un mod -> le monde refuse de charger ;
  - AnySurfaceCraft et InHandCraft ensemble -> recette grise pour toujours ;
  - NeedToBeLearn sans rien pour l'enseigner -> recette inaccessible a vie.

Aucun n'aurait ete visible sans comparer au vanilla. Ce script automatise la
comparaison : tout ce que nous ecrivons et que le jeu de base n'ecrit jamais
est signale, a charge pour nous de justifier ou de corriger.

Usage : python3 tools/check_conventions.py [--mod knoxforge|diy] [--verbose]
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import modconf

PZ = pathlib.Path("/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/scripts")

problems = []


def warn(where, msg):
    problems.append(f"{where}: {msg}")


def read_all(paths):
    out = []
    for f in paths:
        try:
            out.append((f, f.read_text(encoding="utf-8", errors="replace")))
        except OSError:
            pass
    return out


def recipe_blocks(text):
    """(nom, corps) de chaque craftRecipe, accolades comptees."""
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


def entity_recipe_blocks(text):
    """(nom, corps) du component CraftRecipe de chaque entite scriptee.

    ⚠️ Une entite ecrit « component CraftRecipe », que recipe_blocks ne
    reconnait pas : les 24 recettes de pose des deux mods echappaient a tout
    controle de vocabulaire. Meme angle mort que celui corrige dans
    check_progression.py, et il faut decouper sur « entity X » pour le voir.
    """
    res, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        m = re.match(r"\s*entity\s+([A-Za-z0-9_]+)\s*$", lines[i])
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
        blob = "\n".join(body)
        for cm in re.finditer(r"component CraftRecipe\s*\n\s*\{", blob):
            start, depth, k = cm.end() - 1, 0, cm.end() - 1
            while k < len(blob):
                if blob[k] == "{":
                    depth += 1
                elif blob[k] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            res.append((m.group(1), blob[start:k + 1]))
        i = j
    return res


def collect(texts, pattern, group=1):
    out = set()
    for _, t in texts:
        for m in re.finditer(pattern, t, re.M):
            out.add(m.group(group).strip())
    return out


def main():
    mod = modconf.from_argv()
    verbose = "--verbose" in sys.argv
    if not PZ.exists():
        sys.exit(f"check_conventions: scripts vanilla introuvables ({PZ})")

    van = read_all(sorted(PZ.glob("**/*.txt")))
    ours = read_all(mod.script_files())

    # --- vocabulaire du jeu de base
    v_timed = collect(van, r"^\s*timedAction\s+([A-Za-z0-9_]+)\s*$")
    v_timed |= collect(van, r"timedAction\s*=\s*([A-Za-z0-9_]+)")
    v_cat = collect(van, r"^\s*category\s*=\s*([A-Za-z0-9_]+)")
    # Les categories propres au mod sont volontairement hors vocabulaire
    # vanilla : leur traduction est fournie par le mod lui-meme.
    v_cat |= mod.all_categories()
    v_keys = collect(van, r"^\s*([A-Za-z][A-Za-z0-9_]*)\s*=", 1)
    v_flags = set()
    for _, t in van:
        for m in re.finditer(r"flags\[([^\]]+)\]", t):
            v_flags |= {f.strip() for f in m.group(1).split(";")}
    v_ctx = set()
    for _, t in van:
        for name, body in recipe_blocks(t) + entity_recipe_blocks(t):
            m = re.search(r"^\s*Tags\s*=\s*(.+?),?$", body, re.M)
            if m:
                v_ctx.add(frozenset(x.strip() for x in m.group(1).split(";")))

    # tags portes par un item, vanilla ou du mod : une recette qui en reclame
    # un autre ne trouvera jamais d'ingredient.
    known_tags = set()
    for src in (van, ours):
        for _, t in src:
            for m in re.finditer(r"^\s*Tags\s*=\s*([^\n]+)$", t, re.M):
                for tag in m.group(1).rstrip(",").split(";"):
                    known_tags.add(tag.strip().lower())

    # recettes que quelque chose enseigne (magazine ou apprentissage auto)
    taught = set()
    for src in (van, ours):
        for _, t in src:
            for m in re.finditer(r"LearnedRecipes\s*=\s*([^\n]+)", t):
                for r in m.group(1).rstrip(",").split(";"):
                    taught.add(r.strip())

    # --- confrontation
    for f, t in ours:
        rel = mod.rel(f)
        for name, body in recipe_blocks(t) + entity_recipe_blocks(t):
            where = f"{rel} / {name}"

            m = re.search(r"timedAction\s*=\s*([A-Za-z0-9_]+)", body)
            if m and m.group(1) not in v_timed:
                warn(where, f"timedAction inconnue du jeu de base : {m.group(1)}")

            m = re.search(r"^\s*category\s*=\s*([A-Za-z0-9_]+)", body, re.M)
            if m and m.group(1) not in v_cat:
                warn(where, f"categorie inconnue : {m.group(1)}")

            m = re.search(r"^\s*Tags\s*=\s*(.+?),?$", body, re.M)
            if m:
                tags = frozenset(x.strip() for x in m.group(1).split(";"))
                ctx = tags & {"AnySurfaceCraft", "InHandCraft"}
                if len(ctx) > 1:
                    warn(where, "AnySurfaceCraft et InHandCraft combines : recette toujours grisee")

            if "NeedToBeLearn = true" in body:
                if "AutoLearn" not in body and name not in taught:
                    warn(where, "NeedToBeLearn sans AutoLearn ni magazine : recette inaccessible")

            for m in re.finditer(r"flags\[([^\]]+)\]", body):
                for flag in m.group(1).split(";"):
                    flag = flag.strip()
                    if flag and flag not in v_flags:
                        warn(where, f"flag inconnu : {flag}")

            for m in re.finditer(r"tags\[([^\]]+)\]", body):
                for tag in m.group(1).split(";"):
                    tag = tag.strip().lower()
                    if tag and tag not in known_tags:
                        warn(where, f"tag qu'aucun item ne porte : {tag}")

            for line in body.split("\n"):
                m = re.match(r"\s*([A-Za-z][A-Za-z0-9_]*)\s*=", line)
                if m and m.group(1) not in v_keys:
                    warn(where, f"champ inconnu : {m.group(1)}")

    seen, uniq = set(), []
    for p in problems:
        if p not in seen:
            seen.add(p)
            uniq.append(p)

    for p in uniq:
        print("ATTENTION " + p)
    if verbose:
        print(f"\nvocabulaire vanilla : {len(v_timed)} actions, {len(v_cat)} categories, "
              f"{len(v_flags)} flags, {len(known_tags)} tags d'items")
    print(f"\n{'OK' if not uniq else 'A VERIFIER'} : {len(uniq)} ecart(s) "
          f"aux conventions du jeu de base ({mod.label})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
