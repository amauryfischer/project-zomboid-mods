#!/usr/bin/env python3
"""Génère les icônes d'inventaire KF_* en teintant des icônes vanilla extraites de UI2.pack.

Usage : python3 tools/gen_icons.py
Voir docs/research/2026-09-03-textures-icones.md (§2 format .pack, §4 table des couleurs).
"""
import colorsys
import io
import pathlib
import re
import struct
import sys

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kf_metals as km

PZ = pathlib.Path("/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/texturepacks")
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "Contents/mods/KnoxForge/42/media/textures"
CACHE = ROOT / "tools/_vanilla_cache"
SCRIPTS = ROOT / "Contents/mods/KnoxForge/42/media/scripts"

WANTED_BASES = {
    "Item_Ingot_Iron", "Item_Ingot_Gold", "Item_IronOre", "Item_PickAxe", "Item_Pickaxe_Forged",
    "Item_AxeStone", "Item_Axe_Forged", "Item_HammerStone", "Item_Hammer_Forged", "Item_Charcoal",
    "Item_StoneChisel", "Item_Chisel_Forged", "Item_BlacksmithTongs",
    "Item_IronBar_Whole", "Item_IronBar_Half", "Item_IronBar_Quarter",
}


def _extract_pack(pack_path, wanted, found, all_names):
    data = pack_path.read_bytes()
    pos = 0

    def rint():
        nonlocal pos
        v = struct.unpack_from("<i", data, pos)[0]
        pos += 4
        return v

    def rstr():
        nonlocal pos
        n = rint()
        s = data[pos:pos + n].decode("latin1")
        pos += n
        return s

    if data[:4] != b"PZPK":
        raise ValueError(f"{pack_path.name} : pas au format PZPK (ignoré)")
    pos = 4
    rint()  # version
    npages = rint()
    for _ in range(npages):
        rstr()  # nom de page
        n = rint()
        rint()  # toujours 1
        entries = [(rstr(), [rint() for _ in range(8)]) for _ in range(n)]
        rint()
        end = data.index(b"IEND", pos) + 8
        todo = [e for e in entries if e[0] in wanted and e[0] not in found]
        if todo:
            page = Image.open(io.BytesIO(data[pos:end])).convert("RGBA")
            for name, (x, y, w, h, ox, oy, ow, oh) in todo:
                canvas = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
                canvas.paste(page.crop((x, y, x + w, y + h)), (ox, oy))
                canvas.save(CACHE / f"{name}.png")
                found.add(name)
        all_names.update(e[0] for e in entries)
        pos = end


def ensure_cache():
    CACHE.mkdir(exist_ok=True)
    found = {n for n in WANTED_BASES if (CACHE / f"{n}.png").exists()}
    missing = WANTED_BASES - found
    if not missing:
        return
    all_names = set()
    for pack in ("UI2.pack", "UI.pack"):
        try:
            _extract_pack(PZ / pack, missing, found, all_names)
        except ValueError as e:
            print(f"gen_icons: {e}", file=sys.stderr)
        missing = WANTED_BASES - found
        if not missing:
            return
    for name in sorted(missing):
        keyword = name.split("_")[-1]
        hits = sorted(n for n in all_names if keyword.lower() in n.lower())
        print(f"gen_icons: base introuvable {name} ; candidats contenant « {keyword} » : {hits}", file=sys.stderr)
    sys.exit(f"gen_icons: {len(missing)} base(s) vanilla introuvable(s), voir ci-dessus")


def is_grey(r, g, b, L):
    _, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return s < 0.18 and L > 60


def is_vein(r, g, b, L):
    _, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return s > 0.25


def tint(base_name, rgb, gamma=1.0, mask=None):
    img = Image.open(CACHE / f"{base_name}.png").convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            L = 0.299 * r + 0.587 * g + 0.114 * b
            if L < 40:
                continue
            if mask and not mask(r, g, b, L):
                continue
            k = (L / 150.0) ** gamma
            px[x, y] = (min(255, int(rgb[0] * k)), min(255, int(rgb[1] * k)), min(255, int(rgb[2] * k)), a)
    return img


FER = km.TINT["Iron"]
ACIER = km.TINT["Steel"]
INOX = km.TINT["Stainless"]
DAMAS = km.TINT["Damascus"]
ZINC = km.TINT["Zinc"]
CUIVRE = km.TINT["Copper"]
ETAIN = km.TINT["Tin"]
PLOMB = km.TINT["Lead"]
NICKEL = km.TINT["Nickel"]
ARGENT = km.TINT["Silver"]
OR = km.TINT["Gold"]
ALU = km.TINT["Aluminum"]
TITANE = km.TINT["Titanium"]
TUNGSTENE = km.TINT["Tungsten"]
BRONZE = km.TINT["Bronze"]
ACIER_TUNGSTENE = km.TINT["TungstenSteel"]
CHARBON = (35, 35, 40)
COKE = (60, 45, 70)
SOUFRE = (220, 200, 60)
PIERRE = (140, 140, 140)
MAITRE = (240, 200, 70)
RUBIS = (200, 30, 50)
SAPHIR = (30, 70, 200)
EMERAUDE = (30, 160, 90)
DIAMANT = (200, 235, 250)
# Marteaux de sondage : teintes chaudes, pour qu'ils ne se confondent pas avec
# le marteau de forge du même palier dans l'inventaire.
OCRE = (170, 130, 85)
LAITON = km.TINT["Brass"]

ORE_BASE = "Item_IronOre"
INGOT_COLD = "Item_Ingot_Iron"
INGOT_HOT = "Item_Ingot_Gold"

ORES = {  # nom : (rgb du filon, gamma)
    "KF_AluminumOre": (ALU, 1.0), "KF_CopperOre": (CUIVRE, 1.0), "KF_GoldOre": (OR, 1.0),
    "KF_IronOre": (FER, 1.0), "KF_LeadOre": (PLOMB, 1.0), "KF_NickelOre": (NICKEL, 1.0),
    "KF_SilverOre": (ARGENT, 1.0), "KF_TinOre": (ETAIN, 1.0), "KF_TitaniumOre": (TITANE, 1.0),
    "KF_TungstenOre": (TUNGSTENE, 1.4), "KF_ZincOre": (ZINC, 1.0),
    "KF_SulfurChunk": (SOUFRE, 1.0), "KF_RawRuby": (RUBIS, 1.0), "KF_RawSapphire": (SAPHIR, 1.0),
    "KF_RawEmerald": (EMERAUDE, 1.0), "KF_RawDiamond": (DIAMANT, 1.0),
}

# Le tungstene est sombre : gamma releve pour garder le relief du lingot.
GAMMA = {"Tungsten": 1.4}
INGOTS = {f"KF_{m}Ingot": (INGOT_HOT if m in km.HOT else INGOT_COLD, km.TINT[m], GAMMA.get(m, 1.0))
          for m in km.KF_INGOTS}

BAR_METALS = {m: km.TINT[m] for m in km.KF_BAR_METALS}
BAR_BASES = {"Bar": "Item_IronBar_Whole", "BarHalf": "Item_IronBar_Half", "BarQuarter": "Item_IronBar_Quarter"}

PICKAXES = {  # T0-T1 sur PickAxe, T2+ sur Pickaxe_Forged
    "Stone": ("Item_PickAxe", PIERRE, 1.0), "Copper": ("Item_PickAxe", CUIVRE, 1.0),
    "Bronze": ("Item_PickAxe", BRONZE, 1.0),
    "Iron": ("Item_Pickaxe_Forged", FER, 1.0), "Steel": ("Item_Pickaxe_Forged", ACIER, 1.0),
    "Titanium": ("Item_Pickaxe_Forged", TITANE, 1.0), "Tungsten": ("Item_Pickaxe_Forged", TUNGSTENE, 1.4),
}

AXES = {"Copper": CUIVRE, "Bronze": BRONZE, "Iron": FER, "Steel": ACIER, "Titanium": TITANE, "Damascus": DAMAS,
        "Tungsten": TUNGSTENE}

HAMMERS = {  # T0 sur HammerStone, le reste sur Hammer_Forged
    "Stone": ("Item_HammerStone", PIERRE), "Copper": ("Item_Hammer_Forged", CUIVRE),
    "Bronze": ("Item_Hammer_Forged", BRONZE), "Iron": ("Item_Hammer_Forged", FER),
    "Steel": ("Item_Hammer_Forged", ACIER), "Titanium": ("Item_Hammer_Forged", TITANE),
    "Master": ("Item_Hammer_Forged", MAITRE), "Tungsten": ("Item_Hammer_Forged", TUNGSTENE),
}

CHISELS = {  # pierre sur StoneChisel, le reste sur Chisel_Forged
    "Stone": ("Item_StoneChisel", PIERRE), "Copper": ("Item_Chisel_Forged", CUIVRE),
    "Bronze": ("Item_Chisel_Forged", BRONZE), "Iron": ("Item_Chisel_Forged", FER),
    "Steel": ("Item_Chisel_Forged", ACIER), "Titanium": ("Item_Chisel_Forged", TITANE),
    "Tungsten": ("Item_Chisel_Forged", TUNGSTENE),
}

JOBS = []
JOBS += [(name, ORE_BASE, rgb, gamma, is_vein) for name, (rgb, gamma) in ORES.items()]
JOBS += [(name, base, rgb, gamma, None) for name, (base, rgb, gamma) in INGOTS.items()]
JOBS += [(f"KF_{metal}{suffix}", base, rgb, 1.0, None)
         for metal, rgb in BAR_METALS.items() for suffix, base in BAR_BASES.items()]
JOBS += [(f"KF_{metal}Pickaxe", base, rgb, gamma, is_grey) for metal, (base, rgb, gamma) in PICKAXES.items()]
JOBS += [(f"KF_{metal}Axe", "Item_Axe_Forged", rgb, 1.0, is_grey) for metal, rgb in AXES.items()]
JOBS += [(f"KF_{metal}Hammer", base, rgb, 1.0, is_grey) for metal, (base, rgb) in HAMMERS.items()]
JOBS += [(f"KF_{metal}Chisel", base, rgb, 1.0, is_grey) for metal, (base, rgb) in CHISELS.items()]
JOBS.append(("KF_StoneProspectorHammer", "Item_HammerStone", OCRE, 1.0, is_grey))
JOBS.append(("KF_IronProspectorHammer", "Item_Hammer_Forged", LAITON, 1.0, is_grey))
JOBS.append(("KF_Tongs", "Item_BlacksmithTongs", FER, 1.0, None))
JOBS.append(("KF_Coal", "Item_Charcoal", CHARBON, 1.5, None))
JOBS.append(("KF_CokedCoal", "Item_Charcoal", COKE, 1.2, None))


def main():
    ensure_cache()
    # Tous les fichiers d'items, pas seulement le principal : les icones des
    # generateurs satellites (armures, armes, enduits, rechargement) sont
    # declarees ailleurs, et ne lire qu'un fichier les effaçait ici.
    wanted_icons = set()
    for path in sorted(SCRIPTS.glob("items_*.txt")):
        wanted_icons |= set(re.findall(r"^\s*Icon = (KF_\w+)",
                                       path.read_text(encoding="utf-8"), re.M))

    for old in OUT.glob("Item_KF_*.png"):
        if old.stem[len("Item_"):] not in wanted_icons:
            old.unlink()
            print(f"supprimé : {old.name}")

    jobs_by_name = {name: (base, rgb, gamma, mask) for name, base, rgb, gamma, mask in JOBS}

    done = set()
    for name in sorted(wanted_icons):
        job = jobs_by_name.get(name)
        if not job:
            continue
        base, rgb, gamma, mask = job
        tint(base, rgb, gamma, mask).save(OUT / f"Item_{name}.png")
        done.add(name)

    # Une icone deja posee vient d'un generateur satellite (armures, armes,
    # enduits, rechargement) : ce n'est pas une icone manquante.
    missing = {n for n in wanted_icons - done
               if not (OUT / f"Item_{n}.png").exists()}
    print(f"{len(done)} icônes générées, {len(wanted_icons) - len(done) - len(missing)}"
          f" laissées aux générateurs satellites.")
    if missing:
        print(f"manquantes : {sorted(missing)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
