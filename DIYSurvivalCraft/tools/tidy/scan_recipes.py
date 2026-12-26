#!/usr/bin/env python3
"""Extrait toutes les craftRecipe installees vers un TSV, corpus de test du classement.

Sortie : nom, categorie, modID, nombre de sorties. Le TSV est versionne : il fige le parc
sur lequel la repartition de reference (voir tools/tidy/test_rules.lua) a ete mesuree.

Agregation par nom de recette, comme le fait le moteur PZ qui fusionne les blocs de meme
nom : un patch (ex. un itemMapper sans inputs/outputs qui complete une recette vanilla) ne
doit jamais, a lui seul, faire tomber le nombre de sorties a zero ni dupliquer la recette
sous une autre categorie.
"""
import os
import re
import sys

ROOTS = [
    ("vanilla", "/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/scripts"),
    ("workshop", "/mnt/c/Program Files (x86)/Steam/steamapps/workshop/content/108600"),
    ("local", "/mnt/c/Users/YOUR_NAME/Zomboid/mods"),
]

BLOCK = re.compile(r'\bcraftRecipe\s+([^\n{]+?)\s*\{')
MOD_INFO_ID = re.compile(r'(?m)^id\s*=\s*(.*?)\s*$')

_mod_id_cache = {}


def blocks(txt):
    for m in BLOCK.finditer(txt):
        i, depth = m.end(), 1
        while depth and i < len(txt):
            if txt[i] == '{':
                depth += 1
            elif txt[i] == '}':
                depth -= 1
            i += 1
        # Un nom multi-mots (mods a conteneurs/vehicules) peut porter des espaces
        # internes irreguliers : on les normalise en un seul espace.
        name = re.sub(r'\s+', ' ', m.group(1).strip())
        yield name, txt[m.end():i - 1]


def outputs_count(body):
    m = re.search(r'outputs\s*\{(.*?)\n\s*\}', body, re.S)
    if not m:
        return 0
    return len([l for l in m.group(1).splitlines() if l.strip()])


def has_inputs_or_outputs(body):
    return bool(re.search(r'\binputs\s*\{', body)) or bool(re.search(r'\boutputs\s*\{', body))


def mod_id_for(path, root):
    """id= du mod.info le plus proche du fichier en remontant les dossiers parents.

    C'est ce que rend getModID() en jeu, pas le numero de dossier Steam. Un dossier
    Workshop peut contenir plusieurs mods sous mods/<Nom>/, d'ou la remontee jusqu'au
    plus proche plutot que jusqu'a la racine du dossier Workshop.
    """
    d = os.path.dirname(path)
    if d in _mod_id_cache:
        return _mod_id_cache[d]

    root_norm = os.path.normpath(root)
    cur = d
    found = None
    while True:
        info = os.path.join(cur, 'mod.info')
        if os.path.isfile(info):
            try:
                text = open(info, encoding='utf-8-sig', errors='replace').read()
                m = MOD_INFO_ID.search(text)
                found = m.group(1) if m else None
            except OSError:
                found = None
            break
        if os.path.normpath(cur) == root_norm:
            break
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent

    if not found:
        # Aucun mod.info trouvable : repli sur le nom du premier dossier sous root.
        rel = path[len(root):].lstrip('/').split('/')
        found = rel[0] if rel and rel[0] else os.path.basename(root)

    _mod_id_cache[d] = found
    return found


def scan():
    agg = {}
    for origin, root in ROOTS:
        if not os.path.isdir(root):
            continue
        for dirpath, _dirs, files in os.walk(root):
            for fn in files:
                if not fn.endswith('.txt'):
                    continue
                p = os.path.join(dirpath, fn)
                try:
                    if os.path.getsize(p) > 8_000_000:
                        continue
                    txt = open(p, encoding='utf-8', errors='replace').read()
                except OSError:
                    continue
                if 'craftRecipe' not in txt:
                    continue
                mod = 'vanilla' if origin == 'vanilla' else mod_id_for(p, root)
                for name, body in blocks(txt):
                    cat_m = re.search(r'category\s*=\s*(\w+)', body)
                    cat = cat_m.group(1) if cat_m else ''
                    nout = outputs_count(body)
                    io = has_inputs_or_outputs(body)

                    entry = agg.setdefault(name, {'cat': '', 'nout': 0, 'mod_io': None, 'mod_first': None})
                    if not entry['cat'] and cat:
                        entry['cat'] = cat
                    if nout > entry['nout']:
                        entry['nout'] = nout
                    if entry['mod_first'] is None:
                        entry['mod_first'] = mod
                    if io and entry['mod_io'] is None:
                        entry['mod_io'] = mod
    rows = []
    for name, e in agg.items():
        mod = e['mod_io'] if e['mod_io'] is not None else e['mod_first']
        rows.append((name, e['cat'], mod, e['nout']))
    return sorted(rows)


if __name__ == '__main__':
    rows = scan()
    out = sys.argv[1] if len(sys.argv) > 1 else 'tools/tidy/corpus.tsv'
    with open(out, 'w', encoding='utf-8') as f:
        for name, cat, mod, nout in rows:
            f.write(f"{name}\t{cat}\t{mod}\t{nout}\n")
    print(f"{len(rows)} recettes -> {out}")
