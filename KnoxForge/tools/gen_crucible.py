#!/usr/bin/env python3
"""Genere shared/KnoxForge_CrucibleData.lua et tools/i18n/ingots.txt depuis
tools/kf_metals.py. Ne jamais editer le Lua a la main : check_crucible.py
compare le fichier au rendu et rougit s'ils different.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_metals as km

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "Contents/mods/KnoxForge/42/media/lua/shared/KnoxForge_CrucibleData.lua"
I18N = ROOT / "tools/i18n/ingots.txt"


def q(s):
    return '"' + s + '"'


def render():
    lines = [
        "-- Genere par tools/gen_crucible.py depuis tools/kf_metals.py : ne pas editer.",
        "if KnoxForge == nil then KnoxForge = {} end",
        "KnoxForge.Crucible = KnoxForge.Crucible or {}",
        "local C = KnoxForge.Crucible",
        "",
        "C.MetalOrder = { " + ", ".join(q(m) for m in km.ORDER) + " }",
        "",
        "C.Metals = {",
    ]
    lines += [f"    {m} = {q(km.INGOT_OF[m])}," for m in km.ORDER]
    lines += ["}", "", "C.Meltables = {"]
    lines += [f"    [{q(ident)}] = {{ metal = {q(metal)}, twelfths = {tw}, level = {level} }},"
              for ident, metal, tw, level in km.meltables()]
    lines += ["}", "", "C.Alloys = {"]
    for ident, inputs, output, level in km.ALLOYS:
        parts = ", ".join(f"{{ {q(m)}, {n} }}" for m, n in inputs)
        lines.append(f"    {{ id = {q(ident)}, inputs = {{ {parts} }}, output = {output}, "
                     f"level = {level}, xp = {km.xp(level)} }},")
    lines += ["}", "", "C.Moulds = {"]
    for fam in km.moulds():
        extra = f", extra = {q(fam['extra'])}" if fam["extra"] else ""
        lines.append(f"    {{ id = {q(fam['id'])}, cost = {fam['cost']}{extra}, time = {fam['time']}, "
                     f"count = {fam['count']}, outputs = {{")
        lines += [f"        {{ metal = {q(metal)}, item = {q(item)}, level = {level}, xp = {points} }},"
                  for metal, item, level, points in fam["outputs"]]
        lines.append("    } },")
    lines += ["}", "", "C.TierPatterns = {"]
    lines += [f"    {{ {q(tier)}, {q(pattern)} }}," for tier, pattern in km.tier_patterns()]
    lines += ["}", "", "return C", ""]
    return "\n".join(lines)


def render_i18n():
    lines = ["# Lingots Knox Forge (tools/gen_crucible.py, depuis kf_metals.py)."]
    for metal in km.KF_INGOTS:
        lines.append(f"ItemName|ItemName_{km.INGOT_OF[metal]}|{km.NAME_EN[metal]}|{km.NAME_FR[metal]}")
    return "\n".join(lines) + "\n"


def main():
    OUT.write_bytes(render().encode("utf-8"))
    I18N.write_bytes(render_i18n().encode("utf-8"))
    n = sum(len(f["outputs"]) for f in km.moulds())
    print(f"{len(km.ORDER)} metaux, {len(km.ALLOYS)} alliages, {len(km.meltables())} fondables, "
          f"{n} moules -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
