#!/usr/bin/env python3
"""Confronte les tables du creuset (tools/kf_metals.py) aux scripts.

Le creuset ne passe par aucune craftRecipe : ses tables citent des objets et
portent des niveaux. Ce controle garantit que :

  - shared/KnoxForge_CrucibleData.lua est bien le rendu de kf_metals.py ;
  - chaque « Base.X » cite existe dans les items du mod ou du jeu de base ;
  - chaque metal cite (fondable, alliage, moule) est un metal declare ;
  - chaque minerai KF reprend le niveau de KF_Smelt_<metal> ;
  - chaque moule vers un objet KF sort d'une recette existante dont l'entree
    metal est celle declaree, au meme niveau et a la meme XP. Les objets
    vanilla portent l'echelle propre de la conception : existence seule.

Les alliages n'ont plus de recette d'origine : les fusions du creuset les
remplacent, et tables() les expose aux controles de progression.

Usage : python3 tools/check_crucible.py
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_crucible
import kf_metals as km
import modconf
from check_conventions import recipe_blocks

TOOLS = pathlib.Path(__file__).resolve().parent
VANILLA_FILE = TOOLS / "vanilla_ids.txt"

errors = []


def err(msg):
    errors.append("ERREUR creuset : " + msg)


def tables(mod=None):
    """{metals: {metal: ingot}, meltables: {id: (metal, douziemes, niveau)},
    alloys: [(id, {metal: lingots}, sortie, niveau, xp)],
    moulds: [((id, extra), metal, item, niveau, xp)]}"""
    moulds = [((fam["id"], fam["extra"]), metal, item, level, points)
              for fam in km.moulds() for metal, item, level, points in fam["outputs"]]
    return {
        "metals": dict(km.INGOT_OF),
        "meltables": {ident: (metal, tw, level) for ident, metal, tw, level in km.meltables()},
        "alloys": [(ident, dict(inputs), output, level, km.xp(level)) for ident, inputs, output, level in km.ALLOYS],
        "moulds": moulds,
    }


def recipe_info(body):
    """(sorties [(id, n)], entrees {id}, niveau, xp)."""
    outputs, inputs, skill, xp = [], set(), 0, 0
    section = None
    for line in body.split("\n"):
        s = line.strip()
        if s.startswith("inputs"):
            section = "in"
        elif s.startswith("outputs"):
            section = "out"
        elif s == "}":
            section = None
        elif section == "in" and s.startswith("item") and "mode:keep" not in s:
            m = re.search(r"\[([^\]]+)\]", s)
            if m:
                inputs |= {re.sub(r"^\d+:", "", t.strip()) for t in m.group(1).split(";")}
        elif section == "out":
            m = re.match(r"item\s+(\d+)\s+([A-Za-z0-9_.]+)", s)
            if m:
                ident = m.group(2) if "." in m.group(2) else "Base." + m.group(2)
                outputs.append((ident, int(m.group(1))))
        m = re.match(r"SkillRequired\s*=\s*Blacksmith:(\d+)", s)
        if m:
            skill = int(m.group(1))
        m = re.match(r"xpAward\s*=\s*Blacksmith:(\d+)", s)
        if m:
            xp = int(m.group(1))
    return outputs, inputs, skill, xp


def main():
    mod = modconf.get("knoxforge")
    lua = gen_crucible.OUT
    text = lua.read_text(encoding="utf-8") if lua.exists() else ""
    if text != gen_crucible.render():
        err("%s n'est pas le rendu de kf_metals.py : relancer tools/gen_crucible.py" % mod.rel(lua))
    t = tables(mod)
    metals, meltables, alloys, moulds = t["metals"], t["meltables"], t["alloys"], t["moulds"]

    known = {line.split(" ", 1)[1].strip() for line in VANILLA_FILE.read_text(encoding="utf-8").splitlines()
             if line.startswith("item ")}
    recipes = {}
    for path in mod.script_files():
        content = path.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"^\s*item ([A-Za-z0-9_]+)\s*$", content, re.M):
            known.add(mod.module + "." + m.group(1))
        for name, body in recipe_blocks(content):
            recipes[name] = recipe_info(body)

    for ident in sorted(set(re.findall(r'"(Base\.\w+)"', text))):
        if ident not in known:
            err("objet inconnu %s" % ident)

    metal_inputs = {metal: {ingot} for metal, ingot in metals.items()}
    for ident, (metal, _, level) in meltables.items():
        if metal not in metals:
            err("fondable %s : metal inconnu %s" % (ident, metal))
            continue
        metal_inputs[metal].add(ident)
        if ident.startswith("Base.KF_") and ident.endswith("Ore"):
            rec = recipes.get("KF_Smelt_" + metal)
            if rec is None:
                err("fondable %s : recette KF_Smelt_%s introuvable" % (ident, metal))
            elif rec[2] != level:
                err("fondable %s : niveau %d, la recette dit %d" % (ident, level, rec[2]))

    for ident, inputs, output, level, xp in alloys:
        if ident not in metals or any(m not in metals for m in inputs):
            err("alliage %s : metal inconnu" % ident)
        if output > sum(inputs.values()):
            err("alliage %s : la fusion cree du metal" % ident)

    for (mould_id, extra), metal, item, level, xp in moulds:
        if metal not in metals:
            err("moule %s : metal inconnu %s" % (item, metal))
            continue
        if not item.startswith("Base.KF_"):
            continue
        found = [(n, r) for n, r in sorted(recipes.items()) if any(o == item for o, _ in r[0])]
        if not found:
            err("moule %s (%s) : aucune recette ne le produit" % (item, mould_id))
            continue
        name, (_, inputs, rec_level, rec_xp) = found[0]
        if not inputs & metal_inputs[metal]:
            err("moule %s : %s n'entre pas de %s (entrees %s)" % (item, name, metal, sorted(inputs)))
        if extra and extra not in inputs:
            err("moule %s : %s ne demande pas %s" % (item, name, extra))
        expected_xp = 0 if item in meltables else xp
        if rec_level != level or rec_xp != expected_xp:
            err("moule %s : niveau %d / XP %d, %s dit %d / %d" % (item, level, expected_xp, name, rec_level, rec_xp))

    if errors:
        print("\n".join(errors))
        return 1
    print("OK creuset : %d fondables, %d alliages, %d moules" % (len(meltables), len(alloys), len(moulds)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
