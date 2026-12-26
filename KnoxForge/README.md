# Knox Forge 1.0.0

Mod Project Zomboid Build 42 : on mine des cailloux avec une chance de minerai selon le palier de pioche, on fond et on allie ce minerai dans trois stations natives, et les barres qui en sortent alimentent directement les recettes d'armes, d'outils et d'armures du forgeron vanilla.

## Le flow

5 paliers, du silex au tungstène :

| Palier | Débloqué par | Outils | Minerais accessibles au minage | Station |
|---|---|---|---|---|
| T0 Pierre | 2 cailloux + 1 branche | `KF_StonePickaxe`, hache/marteau pierre vanilla ; puis `KF_Copper*` (pioche, hache, marteau, burin) forgés sans pince | pierre, silex, charbon, cuivre, étain, fer (rare) | Forge de Knox |
| T1 Fer/Bronze | fondre du fer ou du bronze | pioche/hache/marteau fer et bronze KF | + zinc, plomb, nickel, argent, soufre | Fonderie |
| T2 Acier | allier fer + charbon | pioche/hache/marteau acier KF | + or, aluminium, gemmes brutes | Enclume |
| T3 Titane | fondre du titane (T2 requis) | pioche titane KF | + tungstène, diamant | — |
| T4 Maître | alliages tungstène/damas | pioche tungstène, hache damas, marteau de maître | tout, taux ×1,5 | — |

Compétences vanilla utilisées : `Blacksmith` (fonte, alliages, outils), `Masonry` (stations, XP de minage), `Maintenance` (assemblage), `FlintKnapping` (T0). Aucune compétence custom.

## Les trois stations

| Station vanilla | Construction | Ce qu'on y fait |
|---|---|---|
| Fourneau primitif, à fondre, haut fourneau | recettes vanilla | fonte du minerai en lingots, cokéfaction |
| Fourneau à fondre, haut fourneau | recettes vanilla | alliages (bronze, laiton, acier, damas…) |
| Forge primitive, forge, forge avancée | recettes vanilla | barres, outils à paliers, taille des gemmes |

Knox Forge n'ajoute aucune station : ses recettes portent les tags `CraftBench` du vanilla (`PrimitiveFurnace`, `Furnace`, `PrimitiveForge`) et apparaissent donc dans les fourneaux et forges déjà posés, à côté des recettes vanilla.

## Branchement sur le vanilla

Les recettes « barres » de l'Enclume convertissent `Base.IronIngot` en `Base.IronBar` et `Base.SteelIngot` en `Base.SteelBar` (puis en demi- et quart-barres) — ce sont les IDs vanilla, pas des doublons KF. Le forgeron vanilla lit ces barres pour ses recettes de lames, têtes d'outils et armures : tout son catalogue devient donc accessible dès qu'on a du fer ou de l'acier, sans qu'aucune recette Knox Forge ne duplique une recette vanilla.

## Minage

- Des gisements sont posés par `KnoxForge_DepositSpawner.lua` dans les zones forestières (Forest/DeepForest/Vegitation/FarmLand ≥ 40 %), 3 à 6 par cellule de 300×300, persistants via `ModData`.
- Chaque gisement a des PV (`KF_HP`) et un palier requis (`KF_RequiredTier`) : miner avec une pioche trop faible est refusé.
- Après le drop principal du gisement, un jet de drop bonus pioche dans une table filtrée sur les minerais dont le palier est ≤ celui de la pioche équipée.
- `KnoxForge_VanillaMiningHook.lua` enveloppe `ISPickAxeGroundCoverItem.complete` : miner un rocher **vanilla** (fer, cuivre, silex, calcaire) avec une pioche Knox Forge déclenche le même jet de drop bonus.

## Options sandbox

| Option | Type | Bornes | Défaut |
|---|---|---|---|
| `DepositDensity` | double | 0,25 – 4,0 | 1,0 |
| `BonusDropMultiplier` | double | 0,5 – 3,0 | 1,0 |
| `EnableVanillaMiningHook` | bool | — | true |

## Structure des fichiers

```
Contents/mods/KnoxForge/42/media/
├── lua/
│   ├── client/
│   │   ├── KnoxForge_ContextMenu.lua              (menu clic-droit sur un gisement)
│   │   └── KnoxForge_TimedActions/
│   │       └── ISKFMineDepositAction.lua          (action de minage)
│   ├── server/
│   │   └── KnoxForge_DepositSpawner.lua           (spawn et persistance des gisements)
│   └── shared/
│       ├── KnoxForge_Constants.lua                (tables minerais / paliers / drops)
│       ├── KnoxForge_Mining.lua                   (jet de drop bonus, lecture sandbox)
│       ├── KnoxForge_Tags.lua                     (palier de la pioche équipée)
│       ├── KnoxForge_VanillaMiningHook.lua        (hook sur le minage vanilla)
│       └── Translate/EN|FR/                       (ContextMenu, IG_UI, ItemName, Recipes, Sandbox)
├── sandbox-options.txt
├── scripts/
│   ├── entities_knox_forge.txt                    (3 stations)
│   ├── entities_knox_forge_xuiSkin.txt            (habillage UI des stations)
│   ├── items_knox_forge.txt                       (67 items)
│   └── recipes_knox_forge.txt                     (64 recettes)
└── textures/                                      (67 icônes)
```

## Outils du dépôt

- `tools/lint_mod.py` — lint statique (encodage, syntaxe, IDs, icônes, traductions). À lancer après toute modification.
- `tools/gen_items.py` et `tools/gen_recipes.py` — génèrent `items_knox_forge.txt` et `recipes_knox_forge.txt` depuis des tables Python. Ne jamais éditer ces `.txt` à la main.
- `tools/gen_icons.py` — génère les icônes `KF_*` en teintant les icônes vanilla extraites de `UI2.pack`.
- `tools/merge_i18n.py` — fusionne les fragments `tools/i18n/*.txt` dans `media/lua/shared/Translate/{EN,FR}/`. ⚠️ Le fragment fait autorité : il **écrase** la valeur déjà présente dans le JSON. Une retouche faite directement dans un fichier de langue est donc annulée à la fusion suivante — corriger le fragment.
- `tools/modconf.py` — ce qui distingue un mod d'un autre (racine, media, catégories, dépendances). `lint_mod.py`, `check_conventions.py`, `check_skill_curve.py` et `merge_i18n.py` prennent `--mod knoxforge|diy`.
- `tools/check.sh [mod]` — passe les contrôles sans rien régénérer ; `build.sh` l'appelle pour la forge.

### Nommage des recettes (`Recipe_KF_*`)

Le menu d'artisanat B42 trie sur le libellé affiché : un nom qui commence par un verbe empile toutes les recettes sous la même lettre. Convention appliquée aux 144 recettes, en EN comme en FR :

`<objet produit> (<matériau>[, <qualificatif>])` — jamais de verbe, jamais d'article.

Le qualificatif ne sert qu'à départager deux recettes produisant le même objet (`Petite tôle (bronze)` forgée vs `Petite tôle (bronze, découpe)`) ou à porter la latéralité (`Protège-bras (bronze, gauche)`). Parenthèse en minuscules en FR, en Title Case en EN. Un objet sans variante n'a pas de parenthèse (`Coke`, `Pinces de forgeron`).
- `sync.sh KnoxForge` (script personnel, non publié) — déploie le dépôt vers `Zomboid/Workshop/KnoxForge`, la copie que le jeu charge ; `build.sh` le lance quand tout est vert.
- `tools/generate_textures.ps1` — régénère uniquement `poster.png` et `preview.png` (fiche Workshop) ; la génération des icônes d'items est passée à `gen_icons.py`.

## Comment tester en jeu

1. Ramasser 2 cailloux + 1 branche, fabriquer `KF_StonePickaxe` en main.
2. Trouver un rocher Knox Forge en forêt, le miner : pierre + parfois cuivre/étain/charbon ; un rocher de fer vanilla donne aussi un bonus.
3. Construire une Forge de Knox (8 pierres + 4 argile), y fondre 2 cuivre + 3 charbon → `Base.CopperIngot`. À l'Enclume, forger `KF_CopperPickaxe` (2 lingots + manche long, marteau de pierre, sans pince) puis des pinces (1 lingot).
4. Fondre du fer → `Base.IronIngot` ; à l'Enclume, fabriquer `KF_IronPickaxe` ; en minant, zinc et argent doivent apparaître.
5. À la Fonderie, produire de l'acier ; à l'Enclume, produire `3 Base.SteelBar` ; sur une forge vanilla, `Forge_Crude_Blade` puis `AssembleBlade` → arme vanilla en main.
6. Vérifier qu'aucune erreur n'apparaît sur toute la séquence :
   ```
   grep -n "KnoxForge\|KF_" /mnt/c/Users/YOUR_NAME/Zomboid/console.txt | grep -i "error\|exception"
   ```

## Changelog

**1.0.0 — 2026-09-03** : refonte complète du flow, branchée sur le forgeron vanilla B42.
- Retiré : UI Lua de forge (fourneau/forge/établi), métaux en fusion, kits de construction, l'Établi.
- Ajouté : stations natives (Forge, Fonderie, Enclume), outils à paliers, gemmes, alliages, hook de minage vanilla.

