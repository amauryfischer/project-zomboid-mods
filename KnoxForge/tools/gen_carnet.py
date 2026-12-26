#!/usr/bin/env python3
"""Genere docs/carnet-metaux.html, le carnet des metaux publie comme artefact.

Lit tools/kf_metals.py et les traductions FR du jeu ; un chemin de sortie peut
etre passe en argument. Ne jamais editer le HTML a la main.
"""
import json, sys, glob, html
from fractions import Fraction

import pathlib
REPO = str(pathlib.Path(__file__).resolve().parent.parent)
OUT = sys.argv[1] if len(sys.argv) > 1 else REPO + "/docs/carnet-metaux.html"
sys.path.insert(0, REPO + "/tools")
import kf_metals as K

names = {}
for f in glob.glob("/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/lua/shared/Translate/FR/ItemName*.json"):
    try:
        names.update(json.load(open(f, encoding="utf-8")))
    except Exception:
        pass
names.update(json.load(open(REPO + "/Contents/mods/KnoxForge/42/media/lua/shared/Translate/FR/ItemName.json", encoding="utf-8")))
nm = lambda i: names.get(i) or names.get("ItemName_" + i) or i.split(".")[-1]

GROUPS = [
    ("outil", "Outils et armes", ["Axe","Pickaxe","Hammer","Chisel","HandAxe","Sledgehammer","Crowbar","Wrench","PipeWrench","LugWrench","Pliers","Screwdriver","Saw","File","Scissors","Razor","Scalpel","Tweezers","Needle","Thimble","IcePick","GardenHoe","Rake","Shovel","Scythe","HeadingTool","Tongs","CircularSawblade","SwordBlade","ShortSwordBlade","MacheteBlade","KatanaBlade","HuntingKnifeBlade","KitchenKnife","KnifeFillet","KnifeParing","MeatCleaver","TrapCage","BarbedWire"]),
    ("cuisine", "Cuisine et table", ["Pot","Pan","Saucepan","Kettle","RoastingPan","BakingPan","BakingTray","MuffinTray","Bowl","Plate","Goblet","Spoon","Fork","ButterKnife","Ladle","Whisk","Spatula","BottleOpener","Corkscrew","Flask","Canteen","TinCan","Bucket"]),
    ("quinc", "Quincaillerie et matière", ["Nails","Screws","Hinge","Doorknob","KeyBlank","KeyRing","ChainLink","Wire","MetalBar","Bar","BarHalf","BarQuarter","SheetMetal","SmallSheetMetal","Pipe","WeldingRods","Buckle","FishingHook","Mirror","Lantern","Torch","Lighter","Comb"]),
    ("bijou", "Bijoux, musique et fin", ["Necklace","NecklaceLong","Crucifix","DogTag","Locket","RingLeft","RingRight","BangleLeft","ChainRight","EarringLoop","EarringStud","BellyRing","NoseRing","WristWatch","Medal","Trophy","Bell","Whistle","Flute","Harmonica","Trumpet","Saxophone","Compass"]),
    ("meca", "Véhicule, sport, électricité", ["EngineParts","BrakeDisc","Suspension","Jack","Battery","LightBulb","ElectricWire","DumbBell","BarBell"]),
]
fam2grp = {f: k for k, _, fams in GROUPS for f in fams}

def cost_label(c):
    f = Fraction(c, 12)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"

by_metal = {}
for fam in K.moulds():
    for metal, item, level, _pts in fam["outputs"]:
        extra = fam["extra"]
        by_metal.setdefault(metal, []).append({
            "n": nm(item), "l": level, "c": cost_label(fam["cost"]), "q": fam["count"],
            "x": "manche long" if extra == "Base.LongHandle" else ("manche" if extra == "Base.Handle" else None),
            "g": fam2grp[fam["id"]],
        })

DATA = {}
for m in K.ORDER:
    items = sorted(by_metal.get(m, []), key=lambda i: (i["g"], i["l"], i["n"]))
    DATA[m] = {"fr": K.NAME_FR[m], "t": "#%02x%02x%02x" % K.TINT[m], "a": m in K.ALLOY_IDS,
               "items": items}

ALLOY = {a[0]: {"inputs": a[1], "out": a[2], "lvl": a[3]} for a in K.ALLOYS}

def samples(metal, k=4):
    items = DATA[metal]["items"]
    seen, picks = set(), []
    for g, _, _ in GROUPS:
        for it in items:
            if it["g"] == g and it["n"] not in seen:
                picks.append(it["n"]); seen.add(it["n"]); break
    for it in items:
        if len(picks) >= k: break
        if it["n"] not in seen:
            picks.append(it["n"]); seen.add(it["n"])
    return picks[:k]

# ---------------------------------------------------------------- métaux de base
TIERS = [
    ("Palier 0", "Roche de surface, partout. Les trois métaux du premier outil.", ["Copper", "Tin", "Iron"]),
    ("Palier 1", "Un peu à l'écart des routes. Métaux d'alliage et de vaisselle.", ["Zinc", "Lead", "Nickel", "Silver"]),
    ("Palier 2", "Loin des villes. Les métaux qu'on cherche exprès.", ["Aluminum", "Gold"]),
    ("Paliers 3 et 4", "Filons rares, vite épuisés (25 et 20 coups). Le sommet de l'arbre.", ["Titanium", "Tungsten"]),
]
ORE = {
    "Copper": ("Filon de cuivre · poids 12", "minerai vanilla accepté"),
    "Tin": ("Filon d'étain · poids 8", None),
    "Iron": ("Filon de fer · poids 10", "minerai vanilla accepté"),
    "Zinc": ("Filon de zinc · poids 4", None),
    "Lead": ("Filon de plomb · poids 3", None),
    "Nickel": ("Filon de nickel · poids 3", None),
    "Silver": ("Filon d'argent · poids 2", None),
    "Aluminum": ("Filon d'aluminium · poids 3", None),
    "Gold": ("Filon d'or · poids 1,5", None),
    "Titanium": ("Filon de titane · poids 1", "palier 3"),
    "Tungsten": ("Filon de tungstène · poids 0,5", "palier 4"),
}
TRAIT = {
    "Copper": "Se travaille froid, conduit tout. Le premier métal outillé.",
    "Tin": "Fond très bas. Seul il n'est qu'une boîte de conserve.",
    "Iron": "Le métal de structure : barres, lames brutes, base de l'acier.",
    "Zinc": "Protège les autres de la rouille, et fait des piles.",
    "Lead": "Lourd, mou, toxique : plombs de chasse et haltères.",
    "Nickel": "Résiste à la corrosion, durcit l'acier en inox.",
    "Silver": "Le plus conducteur de tous, et le plus décoratif.",
    "Aluminum": "Léger et inoxydable, idéal en cuisine et en portage.",
    "Gold": "Inaltérable. Bijoux, contacts, sertissage des gemmes.",
    "Titanium": "Aussi solide que l'acier pour moitié moins lourd.",
    "Tungsten": "Le plus réfractaire. Seul il casse, allié il taille tout.",
}

def metal_card(m):
    info = DATA[m]
    ore, tag = ORE[m]
    lvl = K.ORE_LEVEL.get(m, 0)
    pill = f'<span class="pill zero">Forgeron 0</span>' if lvl == 0 else f'<span class="pill lvl">Forgeron {lvl}</span>'
    alloys = [a for a in K.ALLOYS if m in [i[0] for i in a[1]]]
    ch = "".join(f'<span class="chip"><span class="ingot sm" style="background:{DATA[a[0]]["t"]}"></span>{html.escape(DATA[a[0]]["fr"].replace("Lingot d", "").replace("Lingot de ", "").replace("e ", "", 1).strip("' "))}</span>' for a in alloys)
    chips = f'<span class="v chips">{ch}</span>' if alloys else '<span class="v none">aucun</span>'
    return f"""      <article class="card">
        <div class="card-top"><span class="ingot" style="background:{info['t']}"></span><div><h3>{html.escape(info['fr'].replace('Lingot d','').replace('Lingot de ','').replace('e ','',1).strip("' ").capitalize())}</h3><div class="ore">{html.escape(ore)}{' · ' + tag if tag else ''}</div></div></div>
        <p class="trait">{html.escape(TRAIT[m])}</p>
        <div class="facts">
          <span class="k">Fonte</span><span class="v">{pill}</span>
          <span class="k">Débouchés</span><span class="v"><button class="linkish" data-metal="{m}">{len(info['items'])} objets</button> · {html.escape(', '.join(samples(m, 3)).lower())}…</span>
          <span class="k">Alliages</span>{chips}
        </div>
      </article>"""

tiers_html = []
for label, desc, metals in TIERS:
    cards = "\n".join(metal_card(m) for m in metals)
    tiers_html.append(f"""  <div class="tier">
    <div class="tier-label"><div class="t">{label}</div><div class="d">{desc}</div></div>
    <div class="cards" style="--cols:{len(metals)}">
{cards}
    </div>
  </div>""")

# ---------------------------------------------------------------- alliages
ALLOY_NOTE = {
    "Bronze": "Le premier alliage : plus dur que le cuivre, il coule bien.",
    "Brass": "Jaune, usinable, increvable en douille de cartouche.",
    "Pewter": "Fond au feu de camp. La vaisselle des tavernes.",
    "CastIron": "Coule dans tous les creux, garde la chaleur, casse au choc.",
    "Steel": "Deux lingots de fer et du feu : tout le reste en découle.",
    "Cupronickel": "Ne corrode pas à l'eau salée, et sonne juste.",
    "AluminumBronze": "Dur et antiétincelle : l'outillage à main du mécano.",
    "Zamak": "Fond bas, moule fin : toute la quincaillerie moderne.",
    "Sterling": "Argent tenu par du cuivre : bijoux et couverts qui durent.",
    "Electrum": "Or et argent mêlés, le métal des médailles.",
    "NickelSilver": "Ni nickel ni argent à l'œil : couverts et harmonicas.",
    "RoseGold": "Or chaud de cuivre, pour les bagues et les montres.",
    "Duralumin": "Léger comme l'aluminium, résistant comme l'acier doux.",
    "Monel": "Ne rouille ni à l'eau ni à l'acide : raccords et hameçons.",
    "Stainless": "L'acier qui ne rouille pas : lames de cuisine et marmites.",
    "Damascus": "Fer et acier repliés : les meilleures lames du mod.",
    "TungstenSteel": "Le bout de la chaîne : tout ce qui doit trancher l'acier.",
}
rows = []
for a in K.ALLOYS:
    mid = a[0]
    info = DATA[mid]
    ins = "".join(
        f'<span class="in"><span class="ingot sm" style="background:{DATA[i[0]]["t"]}"></span>{i[1]} {html.escape(DATA[i[0]]["fr"].replace("Lingot d","").replace("Lingot de ","").replace("e ","",1).strip("\' ").lower())}</span>'
        + ('<span class="op">+</span>' if j < len(a[1]) - 1 else '')
        for j, i in enumerate(a[1]))
    name = html.escape(info["fr"].replace("Lingot d", "").replace("Lingot de ", "").replace("e ", "", 1).strip("' ").capitalize())
    rows.append(f"""      <tr>
        <td class="name"><div class="n"><span class="ingot" style="background:{info['t']}"></span>{name}</div><div class="id">{html.escape(ALLOY_NOTE[mid])}</div></td>
        <td><div class="formula">{ins}<span class="op">→</span><span class="out">{a[2]} {name.lower()}</span></div></td>
        <td class="num">Forgeron {a[3]}</td>
        <td class="num"><button class="linkish" data-metal="{mid}">{len(info['items'])}</button></td>
        <td class="uses">{html.escape(', '.join(samples(mid, 4)))}</td>
      </tr>""")

payload = json.dumps({m: {"fr": DATA[m]["fr"], "t": DATA[m]["t"], "a": DATA[m]["a"], "items": DATA[m]["items"]} for m in K.ORDER},
                     ensure_ascii=False, separators=(",", ":"))
groups_json = json.dumps([[k, l] for k, l, _ in GROUPS], ensure_ascii=False)
order_json = json.dumps(K.ORDER)
total = sum(len(DATA[m]["items"]) for m in K.ORDER)

HTML = f"""<title>Carnet des métaux Knox Forge</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
:root{{
  --bg:#eef0f2;--surface:#ffffff;--surface-2:#f6f7f9;--line:#d3d8de;--line-strong:#b9c1c9;
  --text:#1b1d21;--muted:#5d646d;--faint:#8a919a;
  --ember:#c4601a;--ember-soft:#f4dcc8;--ember-ink:#7a3a0c;
  --good:#2f8f4e;--good-soft:#d9efdf;
  --shadow:0 1px 2px rgba(20,24,30,.06),0 6px 20px rgba(20,24,30,.06);
}}
@media (prefers-color-scheme: dark){{
  :root:not([data-theme="light"]){{
    --bg:#141312;--surface:#1e1c1a;--surface-2:#252220;--line:#332f2b;--line-strong:#4a443e;
    --text:#ece6de;--muted:#a49b90;--faint:#6f685f;
    --ember:#f08a24;--ember-soft:#3a2513;--ember-ink:#ffc48a;
    --good:#7bd389;--good-soft:#1c3324;
    --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.35);
  }}
}}
:root[data-theme="dark"]{{
  --bg:#141312;--surface:#1e1c1a;--surface-2:#252220;--line:#332f2b;--line-strong:#4a443e;
  --text:#ece6de;--muted:#a49b90;--faint:#6f685f;
  --ember:#f08a24;--ember-soft:#3a2513;--ember-ink:#ffc48a;
  --good:#7bd389;--good-soft:#1c3324;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.35);
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font-family:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;font-size:15px;line-height:1.5}}
h1,h2,h3{{font-family:"Barlow Condensed","Arial Narrow",Impact,sans-serif;font-weight:700;text-wrap:balance;margin:0}}
.mono{{font-family:"IBM Plex Mono",ui-monospace,Menlo,monospace;font-variant-numeric:tabular-nums}}
.page{{max-width:1140px;margin:0 auto;padding:36px 24px 72px}}
header.top{{display:grid;grid-template-columns:1fr auto;gap:24px;align-items:end;padding-bottom:20px;border-bottom:2px solid var(--line-strong)}}
.eyebrow{{font-family:"IBM Plex Mono",monospace;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--ember)}}
h1{{font-size:52px;line-height:.98;margin-top:6px}}
.lede{{max-width:62ch;color:var(--muted);margin:12px 0 0;font-size:16px}}
nav.jump{{display:flex;gap:8px;flex-wrap:wrap}}
nav.jump a{{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:18px;letter-spacing:.02em;text-transform:uppercase;text-decoration:none;color:var(--text);padding:8px 14px;border:1px solid var(--line-strong);border-radius:3px;background:var(--surface)}}
nav.jump a:hover,nav.jump a:focus-visible{{border-color:var(--ember);color:var(--ember);outline:none}}
.rules{{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin-top:24px}}
.rule{{background:var(--surface);padding:14px 16px}}
.rule .k{{font-family:"IBM Plex Mono",monospace;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--faint)}}
.rule .v{{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:26px;line-height:1.1;margin-top:4px}}
.rule .s{{color:var(--muted);font-size:13px;margin-top:2px}}
section{{margin-top:56px}}
.sec-head{{display:flex;align-items:baseline;gap:16px;border-bottom:1px solid var(--line-strong);padding-bottom:10px;margin-bottom:22px;flex-wrap:wrap}}
.sec-head h2{{font-size:34px;text-transform:uppercase;letter-spacing:.02em}}
.sec-head .count{{font-family:"IBM Plex Mono",monospace;color:var(--muted);font-size:13px}}
.sec-head .hint{{margin-left:auto;color:var(--muted);font-size:13px;max-width:46ch;text-align:right}}
.tier{{display:grid;grid-template-columns:150px 1fr;gap:20px;padding:18px 0;border-top:1px dashed var(--line)}}
.tier:first-of-type{{border-top:0;padding-top:0}}
.tier-label .t{{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:22px;line-height:1.1}}
.tier-label .d{{color:var(--muted);font-size:13px;margin-top:4px}}
.cards{{display:grid;grid-template-columns:repeat(var(--cols,3),1fr);gap:14px}}
.card{{background:var(--surface);border:1px solid var(--line);border-radius:4px;box-shadow:var(--shadow);padding:14px 16px 16px;display:grid;grid-template-rows:auto auto 1fr;gap:9px;min-width:0}}
.card-top{{display:flex;align-items:center;gap:12px}}
.ingot{{width:44px;height:26px;border-radius:3px;flex:none;position:relative;box-shadow:inset 0 -6px 8px rgba(0,0,0,.28),inset 0 6px 8px rgba(255,255,255,.28),0 1px 1px rgba(0,0,0,.35)}}
.ingot::after{{content:"";position:absolute;left:6px;right:6px;top:4px;height:3px;border-radius:2px;background:rgba(255,255,255,.35)}}
.ingot.sm{{width:16px;height:10px;box-shadow:inset 0 -2px 3px rgba(0,0,0,.3),inset 0 2px 3px rgba(255,255,255,.3)}}
.ingot.sm::after{{left:3px;right:3px;top:1px;height:2px}}
.card h3{{font-size:24px;line-height:1}}
.card .ore{{color:var(--muted);font-size:12.5px}}
.trait{{margin:0;color:var(--muted);font-size:13.5px}}
.facts{{display:grid;grid-template-columns:auto 1fr;gap:3px 10px;font-size:13px;align-content:start}}
.facts .k{{color:var(--faint);font-family:"IBM Plex Mono",monospace;font-size:11px;letter-spacing:.06em;text-transform:uppercase;padding-top:3px}}
.facts .v{{min-width:0}}
.pill{{display:inline-block;font-family:"IBM Plex Mono",monospace;font-size:11.5px;padding:1px 7px;border-radius:2px;background:var(--surface-2);border:1px solid var(--line);white-space:nowrap}}
.pill.lvl{{background:var(--ember-soft);border-color:transparent;color:var(--ember-ink)}}
.pill.zero{{background:var(--good-soft);color:var(--good);border-color:transparent}}
.none{{color:var(--faint);font-style:italic}}
.chips{{display:flex;flex-wrap:wrap;gap:4px 6px;align-items:center}}
.chip{{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;padding:1px 7px 1px 4px;border:1px solid var(--line);border-radius:12px;background:var(--surface-2);white-space:nowrap}}
.linkish{{font:inherit;color:var(--ember);background:none;border:0;border-bottom:1px dotted currentColor;padding:0;cursor:pointer}}
.linkish:hover,.linkish:focus-visible{{color:var(--ember-ink);outline:none;border-bottom-style:solid}}
.tbl-wrap{{overflow-x:auto;border:1px solid var(--line);background:var(--surface);box-shadow:var(--shadow);border-radius:4px}}
table{{border-collapse:collapse;width:100%;min-width:920px;font-size:14px}}
th{{font-family:"IBM Plex Mono",monospace;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--faint);text-align:left;font-weight:500;padding:12px 14px;border-bottom:1px solid var(--line-strong);background:var(--surface-2)}}
td{{padding:11px 14px;border-bottom:1px solid var(--line);vertical-align:top}}
tr:last-child td{{border-bottom:0}}
td.name{{white-space:nowrap}}
td.name .n{{display:flex;align-items:center;gap:10px;font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:21px;line-height:1}}
td.name .id{{font-size:12.5px;color:var(--muted);margin-top:4px;padding-left:54px;white-space:normal;max-width:34ch}}
.formula{{display:flex;align-items:center;flex-wrap:wrap;gap:6px;font-family:"IBM Plex Mono",monospace;font-size:13px}}
.formula .op{{color:var(--faint)}}
.formula .out{{font-weight:500;color:var(--ember)}}
.formula .in{{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}}
td.num{{font-family:"IBM Plex Mono",monospace;font-variant-numeric:tabular-nums;white-space:nowrap}}
td.uses{{color:var(--muted);max-width:34ch}}
.explorer{{display:grid;grid-template-columns:230px 1fr;gap:20px;align-items:start}}
.metal-list{{display:flex;flex-direction:column;gap:2px;border:1px solid var(--line);background:var(--surface);border-radius:4px;padding:6px}}
.metal-btn{{display:flex;align-items:center;gap:9px;width:100%;text-align:left;font:inherit;font-size:13.5px;color:var(--text);background:none;border:0;border-radius:3px;padding:5px 8px;cursor:pointer}}
.metal-btn:hover{{background:var(--surface-2)}}
.metal-btn[aria-pressed="true"]{{background:var(--ember-soft);color:var(--ember-ink);font-weight:600}}
.metal-btn .c{{margin-left:auto;font-family:"IBM Plex Mono",monospace;font-size:11.5px;color:var(--faint)}}
.metal-btn[aria-pressed="true"] .c{{color:var(--ember-ink)}}
.results{{min-width:0}}
.search-row{{display:flex;gap:10px;align-items:center;margin-bottom:14px;flex-wrap:wrap}}
input[type="search"]{{font:inherit;padding:9px 12px;border:1px solid var(--line-strong);border-radius:3px;background:var(--surface);color:var(--text);min-width:260px;flex:1}}
input[type="search"]:focus-visible{{outline:2px solid var(--ember);outline-offset:1px}}
.result-head{{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:26px;display:flex;align-items:center;gap:10px}}
.gname{{font-family:"IBM Plex Mono",monospace;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--ember);margin:16px 0 6px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:6px 14px}}
.item{{display:flex;align-items:baseline;gap:8px;font-size:13.5px;padding:3px 0;border-bottom:1px solid var(--line)}}
.item .nm{{min-width:0;overflow-wrap:anywhere}}
.item .meta{{margin-left:auto;font-family:"IBM Plex Mono",monospace;font-size:11.5px;color:var(--faint);white-space:nowrap}}
.empty{{color:var(--faint);font-style:italic;padding:20px 0}}
footer{{margin-top:56px;padding-top:16px;border-top:1px solid var(--line);color:var(--faint);font-size:12.5px;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}}
@media (max-width:980px){{
  header.top{{grid-template-columns:1fr}} h1{{font-size:42px}}
  .rules{{grid-template-columns:repeat(2,1fr)}}
  .tier{{grid-template-columns:1fr;gap:10px}}
  .cards{{grid-template-columns:repeat(2,1fr)}}
  .sec-head .hint{{margin-left:0;text-align:left;max-width:none}}
  .explorer{{grid-template-columns:1fr}} .metal-list{{max-height:200px;flex-direction:row;flex-wrap:wrap}}
  .metal-btn{{width:auto}} .metal-btn .c{{margin-left:6px}}
}}
@media (max-width:600px){{.cards{{grid-template-columns:1fr}}}}
</style>

<div class="page">
<header class="top">
  <div>
    <div class="eyebrow">Knox Forge · creuset</div>
    <h1>Carnet des métaux</h1>
    <p class="lede">Onze métaux sortent des filons, dix-sept alliages sortent du bain, et chacun coule au moins vingt objets. Ce carnet dit où trouver un métal, à quel niveau il fond, et ce qu'on en tire.</p>
  </div>
  <nav class="jump" aria-label="Sections">
    <a href="#base">Métaux</a><a href="#alliages">Alliages</a><a href="#debouches">Débouchés</a>
  </nav>
</header>

<div class="rules" aria-label="Règles du bain">
  <div class="rule"><div class="k">Unité du bain</div><div class="v">1 lingot = 12</div><div class="s">barre 4 · demi 2 · quart 1 · minerai 6 · ferraille 2</div></div>
  <div class="rule"><div class="k">Plafond</div><div class="v">24 lingots</div><div class="s">par station, toutes matières confondues</div></div>
  <div class="rule"><div class="k">Seule condition</div><div class="v">Forge chaude</div><div class="s">ni pince, ni houille, ni coke, ni marteau</div></div>
  <div class="rule"><div class="k">Fusion</div><div class="v">Au clic, ×1 ou ×max</div><div class="s">rien ne fusionne tout seul dans le bain</div></div>
</div>

<section id="base">
  <div class="sec-head">
    <h2>Métaux de base</h2>
    <span class="count mono">11 métaux · 4 paliers de prospection</span>
    <span class="hint">Le poids est la fréquence relative du filon au marteau de prospecteur. Le niveau est celui qu'il faut pour fondre le minerai ; un lingot trouvé fond toujours.</span>
  </div>
{chr(10).join(tiers_html)}
</section>

<section id="alliages">
  <div class="sec-head">
    <h2>Alliages</h2>
    <span class="count mono">17 fusions · Forgeron 1 à 7</span>
    <span class="hint">Proportions en lingots, au creuset de la forge. La ligne passe au vert dès que le bain contient les entrées.</span>
  </div>
  <div class="tbl-wrap">
  <table>
    <thead><tr><th>Alliage</th><th>Fusion</th><th>Niveau</th><th>Débouchés</th><th>Par exemple</th></tr></thead>
    <tbody>
{chr(10).join(rows)}
    </tbody>
  </table>
  </div>
</section>

<section id="debouches">
  <div class="sec-head">
    <h2>Débouchés</h2>
    <span class="count mono">{total} moules · 28 métaux</span>
    <span class="hint">Coût en lingots, niveau Forgeron requis. Les outils emmanchés consomment aussi un manche de l'inventaire.</span>
  </div>
  <div class="explorer">
    <div class="metal-list" id="metals" role="group" aria-label="Choisir un métal"></div>
    <div class="results">
      <div class="search-row">
        <input type="search" id="q" placeholder="Chercher un objet : marmite, hameçon, katana…" aria-label="Chercher un objet">
        <div class="result-head" id="rhead"></div>
      </div>
      <div id="out"></div>
    </div>
  </div>
</section>

<footer>
  <span>Tables du creuset (tools/kf_metals.py) et des gisements (KnoxForge_Constants.lua), Knox Forge du 11 septembre 2026.</span>
  <span class="mono">1 lingot = 12 douzièmes</span>
</footer>
</div>

<script>
const D={payload};
const G={groups_json};
const ORDER={order_json};
const listEl=document.getElementById('metals'),outEl=document.getElementById('out'),qEl=document.getElementById('q'),headEl=document.getElementById('rhead');
let current='Iron';
const nameOf=m=>D[m].fr.replace(/^Lingot d(e |')?/,'');
const capit=s=>s.charAt(0).toUpperCase()+s.slice(1);
ORDER.forEach(m=>{{
  const b=document.createElement('button');
  b.className='metal-btn';b.type='button';b.dataset.metal=m;b.setAttribute('aria-pressed',String(m===current));
  b.innerHTML='<span class="ingot sm" style="background:'+D[m].t+'"></span><span>'+nameOf(m)+'</span><span class="c">'+D[m].items.length+'</span>';
  b.addEventListener('click',()=>{{qEl.value='';select(m);}});
  listEl.appendChild(b);
}});
function render(groups,title,sub){{
  headEl.innerHTML=title;
  let h='';
  for(const [key,label] of G){{
    const items=groups[key];
    if(!items||!items.length)continue;
    h+='<div class="gname">'+label+' · '+items.length+'</div><div class="grid">';
    for(const it of items){{
      const meta=it.c+(it.q>1?' → '+it.q:'')+' · niv. '+it.l+(it.x?' · '+it.x:'');
      h+='<div class="item"><span class="nm">'+(it.m?'<span class="ingot sm" style="background:'+D[it.m].t+'"></span> ':'')+it.n+'</span><span class="meta">'+meta+'</span></div>';
    }}
    h+='</div>';
  }}
  outEl.innerHTML=h||'<p class="empty">Aucun objet ne correspond.</p>';
}}
function select(m){{
  current=m;
  listEl.querySelectorAll('.metal-btn').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.metal===m)));
  const groups={{}};
  D[m].items.forEach(it=>{{(groups[it.g]=groups[it.g]||[]).push(it);}});
  render(groups,'<span class="ingot" style="background:'+D[m].t+'"></span>'+nameOf(m)+' · '+D[m].items.length+' objets');
}}
function search(q){{
  const s=q.trim().toLowerCase();
  if(!s){{select(current);return;}}
  const groups={{}};let n=0;
  for(const m of ORDER)for(const it of D[m].items){{
    if(it.n.toLowerCase().includes(s)){{(groups[it.g]=groups[it.g]||[]).push(Object.assign({{m}},it));n++;}}
  }}
  listEl.querySelectorAll('.metal-btn').forEach(b=>b.setAttribute('aria-pressed','false'));
  render(groups,'« '+q.trim()+' » · '+n+' résultat'+(n>1?'s':''));
}}
qEl.addEventListener('input',e=>search(e.target.value));
document.querySelectorAll('.linkish[data-metal]').forEach(b=>b.addEventListener('click',()=>{{
  qEl.value='';select(b.dataset.metal);
  document.getElementById('debouches').scrollIntoView({{behavior:'smooth',block:'start'}});
}}));
select(current);
</script>
"""
open(OUT, "w", encoding="utf-8").write(HTML)
print("écrit", OUT, len(HTML), "octets ·", total, "moules")
