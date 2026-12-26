#!/usr/bin/env python3
"""Extrait recettes, objets et entites des DEUX mods vers un seul JSON.

Sert a alimenter la page « Etabli de Knox County », qui rejoue le menu
d'artisanat du jeu : on choisit un poste de travail, on voit les categories
et les recettes qui s'y ouvrent.

  python3 tools/dump_mods_json.py

Le JSON sort dans le repertoire de travail de la session, pas dans le depot :
c'est une vue, pas une source.
"""
import json, re, pathlib, io

MODS_ROOT = pathlib.Path(__file__).resolve().parents[2]
MODS = {
    "Knox Forge": MODS_ROOT / "KnoxForge/Contents/mods/KnoxForge/42/media",
    "DIY Survival Craft": MODS_ROOT / "DIYSurvivalCraft/Contents/mods/DIYSurvivalCraft/42/media",
}

def strip_comments(t):
    return re.sub(r"/\*.*?\*/", "", t, flags=re.S)

def blocks(text, kw):
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = re.match(r"\s*" + kw + r"\s+([A-Za-z0-9_]+)\s*$", lines[i])
        if not m:
            i += 1
            continue
        name, depth, body, j, started = m.group(1), 0, [], i, False
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            if "{" in lines[j]:
                started = True
            body.append(lines[j])
            j += 1
            if started and depth <= 0:
                break
        out.append((name, "\n".join(body)))
        i = j
    return out

def field(body, name):
    m = re.search(r"^\s*" + name + r"\s*=\s*([^,\n]+)", body, re.M)
    return m.group(1).strip() if m else None

def section(body, kw):
    m = re.search(kw + r"\s*\{(.*?)\n\s*\}", body, re.S)
    return m.group(1) if m else ""

def parse_items(body_text):
    lines = []
    for line in section(body_text, "inputs").split("\n"):
        s = line.strip().rstrip(",")
        if not s.startswith("item"):
            continue
        keep = "mode:keep" in s
        qty = re.match(r"item\s+(variable\[[^\]]+\]|[\d.]+)", s)
        names = []
        for tg in re.findall(r"tags\[([^\]]+)\]", s):
            names += ["#" + t.strip() for t in tg.split(";")]
        rest = re.sub(r"tags\[[^\]]+\]|flags\[[^\]]+\]|mappers\[[^\]]+\]", "", s)
        for grp in re.findall(r"\[([^\]]+)\]", rest):
            names += [x.strip().split(".")[-1] for x in grp.split(";") if x.strip()]
        bare = re.match(r"item\s+[\d.]+\s+(Base\.[A-Za-z0-9_]+)", rest)
        if bare:
            names.append(bare.group(1).split(".")[-1])
        if names:
            lines.append({"qty": qty.group(1) if qty else "1",
                          "names": names[:4], "keep": keep})
    return lines

def parse_outputs(body_text):
    out = []
    for line in section(body_text, "outputs").split("\n"):
        s = line.strip().rstrip(",")
        if not s.startswith("item"):
            continue
        m = re.match(r"item\s+(variable\[[^\]]+\]|[\d.]+)\s+([A-Za-z0-9_.:]+)", s)
        if m:
            out.append({"qty": m.group(1), "name": m.group(2).split(".")[-1]})
    return out

def load_i18n(media, table):
    for lang in ("FR", "EN"):
        p = media / f"lua/shared/Translate/{lang}/{table}.json"
        if p.exists():
            try:
                return json.loads(io.open(p, encoding="utf-8").read())
            except Exception:
                pass
    return {}

data = {"mods": []}
for mod, media in MODS.items():
    tr_r = load_i18n(media, "Recipes")
    tr_i = load_i18n(media, "ItemName")
    tr_u = load_i18n(media, "IG_UI")
    recipes, entities, items = [], [], {}

    for p in sorted((media / "scripts").rglob("*.txt")):
        text = strip_comments(io.open(p, encoding="utf-8", errors="replace").read())
        if p.name.startswith("items"):
            for name, body in blocks(text, "item"):
                items[name] = {
                    "name": tr_i.get("Base." + name) or field(body, "DisplayName") or name,
                    "cat": field(body, "DisplayCategory") or "",
                    "tags": (field(body, "Tags") or "").split(";") if field(body, "Tags") else [],
                }
        for name, body in blocks(text, "craftRecipe"):
            tags = (field(body, "Tags") or "").split(";")
            recipes.append({
                "id": name,
                "name": tr_r.get(name, name),
                "cat": field(body, "category") or "?",
                "tags": [t.strip() for t in tags if t.strip()],
                "skill": field(body, "SkillRequired") or "",
                "xp": field(body, "xpAward") or "",
                "time": field(body, "time") or "",
                "inputs": parse_items(body),
                "outputs": parse_outputs(body),
                "file": p.name,
            })
        if (p.name.startswith("entities") or p.name.startswith("entity")) \
                and not p.stem.endswith("_xuiSkin"):
            for name, body in blocks(text, "entity"):
                serves = []
                for cm in re.finditer(r"component\s+(CraftBench|CraftLogic|DryingCraftLogic)\s*\{(.*?)\n\s*\}", body, re.S):
                    rm = re.search(r"Recipes\s*=\s*([^,\n]+)", cm.group(2))
                    if rm:
                        serves += [t.strip() for t in rm.group(1).split(";")]
                cr = re.search(r"component\s+CraftRecipe\s*\{(.*)", body, re.S)
                crbody = cr.group(1) if cr else ""
                entities.append({
                    "id": name,
                    "name": tr_u.get("IGUI_" + name) or name,
                    "cat": field(crbody, "category") or "?",
                    "serves": serves,
                    "skill": field(crbody, "SkillRequired") or "",
                    "inputs": parse_items(crbody),
                    "station": bool(serves),
                })
    data["mods"].append({"mod": mod, "recipes": recipes,
                         "entities": entities, "items": items})

out = pathlib.Path("/tmp/claude-1000/-home-ange/f2b8cf79-270d-4eaa-a1a0-e8c60550a9bb/scratchpad/mods_data.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")),
               encoding="utf-8")
for m in data["mods"]:
    print(f"{m['mod']}: {len(m['recipes'])} recettes, {len(m['entities'])} entites, {len(m['items'])} items")
print("->", out, f"{out.stat().st_size // 1024} Ko")
