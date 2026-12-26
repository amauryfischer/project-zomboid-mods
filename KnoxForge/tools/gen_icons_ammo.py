#!/usr/bin/env python3
"""Genere les icones des composants de rechargement (KF_Case*, KF_Primer, KF_LeadShot).

Usage : python3 tools/gen_icons_ammo.py
Le jeu de base n'a d'icone ni pour une douille vide ni pour une amorce : sans
teinte, une douille de 9 mm porterait l'icone de la cartouche pleine et le
joueur ne distinguerait pas les deux dans son sac. Chaque composant part donc
d'une base differente, poussee vers un laiton terni.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gen_icons as gi

LAITON_TERNI = (168, 138, 62)
CUIVRE_AMORCE = (196, 122, 58)
ETUI_ROUGE = (172, 62, 52)

# ⚠️ Item_ShotgunAmmo dort dans UI.pack, que _extract_pack ne sait pas lire :
# la douille de chasse emprunte la silhouette du .223 et se distingue a la
# couleur, celle de son etui plastique.
PIECES = [
    ("KF_CasePistol", "Item_PistolAmmo", LAITON_TERNI, 1.15),
    ("KF_CaseRifle", "Item_RifleAmmo308loose", LAITON_TERNI, 1.15),
    ("KF_CaseShotgun", "Item_RifleAmmo223loose", ETUI_ROUGE, 1.0),
    ("KF_Primer", "Item_SnapCap", CUIVRE_AMORCE, 1.0),
    ("KF_LeadShot", "Item_IronRod_Slug", gi.PLOMB, 1.0),
]


def ensure_cache():
    wanted = {base for _, base, _, _ in PIECES}
    found = {n for n in wanted if (gi.CACHE / f"{n}.png").exists()}
    missing = wanted - found
    if not missing:
        return
    gi.CACHE.mkdir(exist_ok=True)
    all_names = set()
    for pack in ("UI2.pack", "UI.pack"):
        gi._extract_pack(gi.PZ / pack, missing, found, all_names)
        missing = wanted - found
        if not missing:
            return
    sys.exit("gen_icons_ammo: bases vanilla introuvables %s" % sorted(missing))


def main():
    ensure_cache()
    for name, base, rgb, gamma in PIECES:
        gi.tint(base, rgb, gamma).save(gi.OUT / f"Item_{name}.png")
    print(f"{len(PIECES)} icones de rechargement generees dans {gi.OUT.name}/")


if __name__ == "__main__":
    main()
