#!/usr/bin/env python3
"""Verificateur d'accessibilite de la chaine de progression Knox Forge.

Repond a trois questions que le lint statique ne couvre pas :
  1. impasses    : un item KF produit par une recette et consomme par aucune,
                   sans etre utilisable tel quel (arme, vetement, outil).
  2. inaccessible: un item KF qu'aucune chaine de recettes ne relie aux
                   sources du monde (minage, fouille, loot vanilla).
  3. recette morte: une recette dont un ingredient n'est jamais accessible.
  4. station     : une recette qui vise un poste de travail que rien ne permet
                   de construire, ou qui boucle avec lui.

Usage : python3 tools/check_progression.py [--verbose]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "Contents/mods/KnoxForge/42/media/scripts"
LUA = ROOT / "Contents/mods/KnoxForge/42/media/lua"

# Un item de ces types se justifie sans consommateur aval : on l'equipe,
# on le lit ou on le mange.
# Un objet deplacable se pose au sol : il est sa propre fin.
TERMINAL_TYPES = {"base:weapon", "base:clothing", "base:literature", "base:food", "base:moveable"}
# Idem pour un item porteur d'un de ces tags : c'est un outil, pas un demi-produit.
TERMINAL_TAGS = {
    "base:pickaxe", "base:axe", "base:shovel", "base:hammer",
    "base:smithinghammer", "base:ballpeenhammer", "base:tongs",
    "base:metalworkingpliers", "base:chisel", "base:file", "base:crowbar",
    "base:saw", "base:screwdriver", "base:knife", "base:sharpknife",
    # Une pierre a aiguiser s'use en affutant : aucune recette ne la consomme,
    # elle sert pourtant a chaque passage sur une lame.
    "base:whetstone",
    # Un burin porte les tags que les recettes vanilla reclament : il sert au
    # joueur meme si aucune recette Knox Forge ne le consomme.
    "base:crudechisel", "base:masonschisel", "base:metalworkingchisel",
    "base:carpentrychisel",
    # Les marteaux de sondage sont lus par l'action de prospection en Lua :
    # aucune recette ne les consomme, ils servent pourtant a chaque coup.
    "base:kfprospectt0", "base:kfprospectt1",
    # Les pots d'enduit sont consommes par ISKFTreatAction, pas par une
    # recette : le graphe des recettes ne peut pas les voir aboutir.
    "base:kfcoat",
}


# Un craft en main ne demande aucun poste de travail.
FREE_STATION_TAGS = {"inhandcraft"}
# Les tags de station du jeu de base, recenses par scan_vanilla_station_tags.sh.
VANILLA_STATION_TAGS = {
    line.strip().lower()
    for line in (ROOT / "tools/vanilla_station_tags.txt").read_text(
        encoding="utf-8").split("\n")
    if line.strip() and not line.startswith("#")
} if (ROOT / "tools/vanilla_station_tags.txt").exists() else set()


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def parse_items():
    """id -> {type, tags, name, file}"""
    items = {}
    for path in sorted(SCRIPTS.glob("items_*.txt")):
        cur, body = None, []
        for line in read(path).split("\n"):
            m = re.match(r"\s*item\s+([A-Za-z0-9_]+)\s*$", line)
            if m:
                cur, body = m.group(1), []
                continue
            if cur is None:
                continue
            if line.strip() == "}":
                blob = "\n".join(body)
                t = re.search(r"ItemType\s*=\s*([^,\n]+)", blob)
                tg = re.search(r"^\s*Tags\s*=\s*([^,\n]+)", blob, re.M)
                dn = re.search(r"DisplayName\s*=\s*([^,\n]+)", blob)
                items[cur] = {
                    "type": t.group(1).strip() if t else "base:normal",
                    "tags": {x.strip().lower() for x in tg.group(1).split(";")} if tg else set(),
                    "name": dn.group(1).strip() if dn else cur,
                    "file": path.name,
                    "digtype": "DigType" in blob,
                }
                cur = None
                continue
            body.append(line)
    return items


def parse_entities():
    """[{name, body, serves}] : une entree par entite scriptee.

    « body » est le corps de son component CraftRecipe (ce qu'il faut pour la
    poser) et « serves » les tags de station qu'elle dessert. Le decoupage se
    fait sur « entity X » et non sur « craftRecipe » : une entite ecrit
    « component CraftRecipe », que split_recipes ne reconnait pas.
    """
    ents = []
    for path in sorted(SCRIPTS.glob("entities_*.txt")):
        # Les *_xuiSkin.txt declarent des styles d'interface, pas des entites
        # du monde : leurs blocs « entity ES_… » n'ont rien a poser au sol.
        if path.stem.endswith("_xuiSkin"):
            continue
        lines = read(path).split("\n")
        i = 0
        while i < len(lines):
            m = re.match(r"\s*entity\s+([A-Za-z0-9_]+)\s*$", lines[i])
            if not m:
                i += 1
                continue
            name = m.group(1)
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
            serves = set()
            for cm in re.finditer(
                    r"component\s+(?:CraftBench|CraftLogic|DryingCraftLogic)\s*\{(.*?)\n\s*\}",
                    blob, re.S):
                rm = re.search(r"Recipes\s*=\s*([^,\n]+)", cm.group(1))
                if rm:
                    serves |= {t.strip().lower() for t in rm.group(1).split(";") if t.strip()}
            cr = re.search(r"component\s+CraftRecipe\s*\{(.*)", blob, re.S)
            ents.append({
                "name": name,
                "body": cr.group(1) if cr else "",
                "serves": serves,
            })
            i = j
    return ents


def split_recipes(blob):
    """Decoupe un blob en (nom, corps) par craftRecipe, accolades comptees."""
    res = []
    lines = blob.split("\n")
    i = 0
    while i < len(lines):
        m = re.match(r"\s*craftRecipe\s+([A-Za-z0-9_]+)", lines[i])
        if not m:
            i += 1
            continue
        name = m.group(1)
        depth, body, j = 0, [], i
        started = False
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            if "{" in lines[j]:
                started = True
            body.append(lines[j])
            j += 1
            if started and depth <= 0:
                break
        res.append((name, "\n".join(body)))
        i = j
    return res


def section(body, kw):
    """Renvoie les lignes de la section inputs/outputs d'une recette."""
    m = re.search(kw + r"\s*\{(.*?)\n\s*\}", body, re.S)
    return m.group(1) if m else ""


def parse_body(name, body, items_tags_index):
    """Un corps de recette -> {name, inputs, consumes, outputs, stations}."""
    mappers = {}
    for mm in re.finditer(r"itemMapper\s+(\w+)\s*\{(.*?)\n\s*\}", body, re.S):
        vals = set()
        for line in mm.group(2).split("\n"):
            mv = re.match(r"\s*([A-Za-z0-9_.]+)\s*=\s*([A-Za-z0-9_.]+)", line)
            if mv:
                vals.add(mv.group(1).split(".")[-1])
        mappers[mm.group(1)] = vals

    inputs, consumes, input_mappers = [], [], set()
    for line in section(body, "inputs").split("\n"):
        s = line.strip()
        if not s.startswith("item"):
            continue
        keep = "mode:keep" in s
        alts = set()
        for tg in re.findall(r"tags\[([^\]]+)\]", s):
            for t in tg.split(";"):
                alts |= items_tags_index.get(t.strip().lower(), {"__vanilla__"})
        for grp in re.findall(r"\[([^\]]+)\]", s):
            if "tags[" + grp + "]" in s or "flags[" + grp + "]" in s:
                continue
            for it in grp.split(";"):
                it = it.strip()
                # « item variable[1:12] » laisse le groupe « 1:12 » derriere lui.
                if re.match(r"^\d+:\d+$", it):
                    continue
                if it and not re.match(r"^(Prop\d|Inherit|May|Is)", it):
                    alts.add(it.split(".")[-1])
        bare = re.match(r"item\s+(?:variable\[\d+:\d+\]|[\d.]+)\s+(Base\.[A-Za-z0-9_]+)", s)
        if bare:
            alts.add(bare.group(1).split(".")[-1])
        if not alts:
            continue
        inputs.append(alts)
        if not keep:
            consumes.append(alts)
        for mp in re.findall(r"mappers\[(\w+)\]", s):
            input_mappers.add(mp)

    outputs = set()
    for line in section(body, "outputs").split("\n"):
        s = line.strip()
        if not s.startswith("item"):
            continue
        mp = re.search(r"mapper:(\w+)", s)
        if mp:
            # Un mapper cite des deux cotes conserve l'identite de l'objet : la
            # recette repare ce qu'on lui donne, elle ne cree rien. Sans cette
            # exception une retaille d'outil « produirait » une pioche a partir
            # d'un burin, et masquerait une vraie boucle en amont.
            if mp.group(1) not in input_mappers:
                outputs |= mappers.get(mp.group(1), set())
            continue
        mo = re.match(r"item\s+(?:variable\[\d+:\d+\]|[\d.]+)\s+([A-Za-z0-9_.]+)", s)
        if mo:
            outputs.add(mo.group(1).split(".")[-1])

    st = re.search(r"^\s*Tags\s*=\s*([^,\n]+)", body, re.M)
    tags = {t.strip().lower() for t in st.group(1).split(";")} if st else set()
    return {
        "name": name,
        "inputs": inputs,
        "consumes": consumes,
        "outputs": outputs,
        "stations": {t for t in tags if t},
    }


def parse_recipes(items_tags_index):
    """Les recettes des fichiers recipes_*, plus la pose de chaque entite.

    Poser une entite produit le pseudo-item « station:<ID> » : c'est ce qui
    permet a la fermeture transitive de refuser une recette dont le poste de
    travail n'est pas constructible, et de voir les boucles station <-> outil.
    """
    recipes = []
    for path in sorted(SCRIPTS.glob("recipes_*.txt")):
        for name, body in split_recipes(read(path)):
            recipes.append(parse_body(name, body, items_tags_index))
    for ent in parse_entities():
        r = parse_body(ent["name"], ent["body"], items_tags_index)
        # Une entite se pose sur le sol : elle n'exige aucun poste de travail.
        r["stations"] = set()
        if ent["serves"]:
            r["outputs"] = {"station:" + ent["name"]}
        recipes.append(r)
    recipes.extend(crucible_recipes())
    return recipes


def crucible_recipes():
    """Les fusions du creuset, seules productrices des lingots d'alliage, et ses
    moules, seuls consommateurs de la plupart d'entre eux.

    Ils vivent dans tools/kf_metals.py, pas dans un fichier de recettes : sans
    eux, chaque alliage passerait pour inaccessible puis pour une impasse.
    Le foyer n'est pas exige ici, les lingots d'entree l'exigent deja.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from check_crucible import tables
    t = tables()
    out = []
    for alloy, inputs, _, _, _ in t["alloys"]:
        alts = [{t["metals"][metal].split(".")[-1]} for metal in inputs]
        out.append({
            "name": "Crucible_" + alloy,
            "inputs": alts,
            "consumes": alts,
            "outputs": {t["metals"][alloy].split(".")[-1]},
            "stations": set(),
        })
    for (mould, _), metal, item, _, _ in t["moulds"]:
        ingot = {t["metals"][metal].split(".")[-1]}
        out.append({
            "name": f"Crucible_{mould}_{metal}",
            "inputs": [ingot],
            "consumes": [ingot],
            "outputs": {item.split(".")[-1]},
            "stations": set(),
        })
    return out


def station_index(entities):
    """tag de station -> ids des entites du mod qui le desservent."""
    idx = {}
    for ent in entities:
        for tag in ent["serves"]:
            idx.setdefault(tag, set()).add(ent["name"])
    return idx


def parse_world_sources():
    """Items que le monde fournit sans recette : minage et fouille boostee."""
    src = set()
    consts = read(LUA / "shared/KnoxForge_Constants.lua")
    for m in re.finditer(r'item\s*=\s*"Base\.([A-Za-z0-9_]+)"', consts):
        src.add(m.group(1))
    for m in re.finditer(r'\["Base\.([A-Za-z0-9_]+)"\]\s*=', consts):
        src.add(m.group(1))
    # Items que le Lua distribue directement, sans passer par une recette.
    for rel in ("shared/KnoxForge_Foraging.lua", "client/KnoxForge_Handbook.lua"):
        f = LUA / rel
        if f.exists():
            for m in re.finditer(r'"Base\.([A-Za-z0-9_]+)"', read(f)):
                src.add(m.group(1))
    return src


def main():
    verbose = "--verbose" in sys.argv
    items = parse_items()
    kf = set(items)

    tag_index = {}
    for iid, meta in items.items():
        for t in meta["tags"]:
            tag_index.setdefault(t, set()).add(iid)

    entities = parse_entities()
    recipes = parse_recipes(tag_index)
    world = parse_world_sources()
    served_by = station_index(entities)

    def station_ready(r, have):
        """La recette trouve-t-elle un poste de travail ?"""
        if not r["stations"]:
            return True
        for tag in r["stations"]:
            if tag in FREE_STATION_TAGS or tag in VANILLA_STATION_TAGS:
                return True
            if any("station:" + e in have for e in served_by.get(tag, ())):
                return True
        return False

    # Fermeture transitive : tout ce qui n'est pas un item KF est suppose
    # disponible dans le monde vanilla (loot, demontage, agriculture).
    have = {i for i in world if i in kf}
    changed = True
    unlocked = set()
    while changed:
        changed = False
        for r in recipes:
            if r["name"] in unlocked:
                continue
            if not station_ready(r, have):
                continue
            ok = True
            for alts in r["inputs"]:
                if not any((a not in kf) or (a in have) for a in alts):
                    ok = False
                    break
            if ok:
                unlocked.add(r["name"])
                for o in r["outputs"]:
                    if o.startswith("station:") and o not in have:
                        have.add(o)
                        changed = True
                    elif o in kf and o not in have:
                        have.add(o)
                        changed = True

    produced = set()
    consumed = set()
    # Un objet reclame en « mode:keep » est un outil : aucune recette ne le
    # consommera jamais, et ce n'est pas pour autant une impasse. Le compter
    # comme utilise evite d'allonger indefiniment la liste des tags terminaux.
    kept = set()
    for r in recipes:
        produced |= {o for o in r["outputs"] if o in kf}
        for alts in r["consumes"]:
            consumed |= {a for a in alts if a in kf}
        consuming = [a for alts in r["consumes"] for a in alts]
        for alts in r["inputs"]:
            for a in alts:
                if a in kf and a not in consuming:
                    kept.add(a)

    def terminal(iid):
        m = items[iid]
        return (m["type"] in TERMINAL_TYPES
                or m["digtype"]
                or bool(m["tags"] & TERMINAL_TAGS))

    candidates = produced | {i for i in world if i in kf}
    dead_ends = sorted(i for i in candidates
                       if i not in consumed and i not in kept and not terminal(i))
    unreachable = sorted(i for i in kf if i not in have and i not in world)
    dead_recipes = sorted(r["name"] for r in recipes if r["name"] not in unlocked)

    # Une recette bloquee par son poste de travail plutot que par un
    # ingredient : c'est presque toujours une boucle station <-> outil.
    blocked_by_station = sorted(
        f"{r['name']:<32} vise {'/'.join(sorted(r['stations']))}"
        for r in recipes
        if r["name"] not in unlocked and not station_ready(r, have))
    # Un tag de station que ni le jeu de base ni aucune entite du mod ne sert.
    orphan_tags = sorted({
        tag
        for r in recipes for tag in r["stations"]
        if tag not in FREE_STATION_TAGS
        and tag not in VANILLA_STATION_TAGS
        and tag not in served_by})

    print(f"{len(items)} items KF, {len(recipes)} recettes "
          f"(dont {len(entities)} entites), {len(world & kf)} sources monde")
    print()

    def block(title, rows, fmt):
        print(f"--- {title} ({len(rows)}) ---")
        for r in rows:
            print("  " + fmt(r))
        if not rows:
            print("  aucun")
        print()

    block("IMPASSES : produits, jamais consommes, pas utilisables tels quels",
          dead_ends, lambda i: f"{i:<28} {items[i]['name']}")
    block("INACCESSIBLES : aucune chaine depuis les sources du monde",
          unreachable, lambda i: f"{i:<28} {items[i]['name']}")
    block("RECETTES MORTES : un ingredient n'est jamais accessible",
          dead_recipes, lambda n: n)
    block("POSTE INATTEIGNABLE : la station elle-meme n'est pas constructible",
          blocked_by_station, lambda n: n)
    block("TAG DE STATION ORPHELIN : aucune entite ne le dessert",
          orphan_tags, lambda n: n)

    if verbose:
        block("Sources du monde", sorted(world & kf), lambda i: i)

    total = (len(dead_ends) + len(unreachable) + len(dead_recipes)
             + len(orphan_tags))
    print(f"{'OK' if total == 0 else 'A TRAITER'} : {total} problemes de progression")
    return 0


if __name__ == "__main__":
    sys.exit(main())
