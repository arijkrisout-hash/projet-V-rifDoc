# Sources du corpus

Bibliothèque : **pint 0.26.2** (`pip install pint==0.26.2`).
Licence : **BSD-3-Clause** (PyPI, et fichier `LICENSE` du dépôt hgrecco/pint au tag 0.26.2, copié dans
`data/corpus/brut/guide/LICENSE-pint.txt`). Elle autorise la redistribution « of the software as well as
documentation, with or without modification », à condition de garder la notice de copyright : c'est le cas
avec ce fichier.

## Fichiers

| Fichier | Contenu | Origine | Licence |
|---|---|---|---|
| `corpus/brut/pint.jsonl` | docstrings et signatures des symboles publics, non modifiés | `outils/extraire_doc.py pint` (kit du cours), sur pint 0.26.2 | BSD-3-Clause |
| `corpus/brut/guide/*.rst` | 21 pages du guide utilisateur (`docs/getting`, `docs/user`, `docs/advanced`, sans les pages `index`) | https://github.com/hgrecco/pint/tree/0.26.2/docs | BSD-3-Clause |
| `corpus/pint.jsonl` | **corpus API nettoyé**, utilisé pour le RAG | `scripts/construire_corpus.py` | BSD-3-Clause |
| `corpus/pint_guide.jsonl` | **guide utilisateur découpé par section** (≤ 350 mots par passage) | `scripts/construire_corpus.py` | BSD-3-Clause |

Pages du guide écartées : `docs/api/*` (doublon des docstrings), `docs/dev/*` (contribution au projet),
`changes.rst`, `ecosystem.rst`, `try-in-browser.rst`, et les notebooks `.ipynb` (sorties de cellules
difficiles à nettoyer).

## Nettoyage (`python scripts/construire_corpus.py`)

| Étape | Entrées concernées | Raison |
|---|---|---|
| Ajout de `pint.Quantity`, `pint.Unit`, `pint.UnitRegistry` et de leurs membres publics | +66 | L'extraction du kit ne voit pas ces classes, que le registre construit dynamiquement : `pint.Quantity.to`, `to_base_units`, `magnitude`, `m_as`… étaient absents, alors que ce sont les fonctions les plus utilisées. |
| Suppression des docstrings héritées de Python | −11 | Texte de `typing.Generic`, `typing.Protocol`, `Warning`, `float`… (ex. `pint.LazyRegistry` décrit les génériques Python 3.12) : bruit pour la recherche. |
| Nettoyage des docstrings de modules | −29 | Titre souligné et lignes `:copyright:`/`:license:` retirés ; les modules qui n'avaient que ça sont supprimés. |
| Suppression des doublons | −56 | Même nom de membre et même docstring (ex. `pint.facets.GenericPlainRegistry.define` = `pint.UnitRegistry.define`, docstring de registre répétée sur 8 classes). On garde le chemin public. |
| Signatures | toutes | adresses mémoire `at 0x7f…` retirées (changent à chaque exécution). |
| Guide : blocs `.. raw:: html`, commentaires `..`, cibles de liens | — | illisibles ou sans contenu ; les exemples `doctest` et les `note`/`warning` sont gardés. |

Remarque : e fichier brut est celui fourni par le kit (`donnees/corpus/pint.jsonl`, 338 entrées, 12 544 mots, extrait le 2 décembre 2026). Bilan du nettoyage : 338 + 66 ajoutées − 96 supprimées = 308 entrées.
`donnees/BIBLIOTHEQUES.md` du kit. L'écart vient de la version de Python utilisée pour l'extraction (des
membres hérités de `typing` diffèrent). Il disparaît en majorité au nettoyage. *(À vérifier : remplacer
`corpus/brut/pint.jsonl` par le fichier du kit et relancer le script ; noter ici les nouveaux chiffres.)*

## Taille (`python scripts/taille_corpus.py`)

| Fichier | Entrées | Caractères | Mots | Tokens Qwen3 | Tokens SmolLM2 |
|---|---|---|---|---|---|
| `pint.jsonl` (API) | 308 | 76 354 | 11 159 | 16 871 | 18 644 |
| `pint_guide.jsonl` (guide) | 97 | 111 152 | 14 964 | 29 836 | 32 505 |
| **Total** | **405** | **187 506** | **26 123** | **46 707** | **51 149** |


Les colonnes de tokens sont remplies par `python scripts/taille_corpus.py` (télécharge les deux tokenizers
depuis Hugging Face ; résultat brut dans `resultats/taille_corpus.json`).
