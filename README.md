# VérifDoc : assistant de documentation pour `pint`

> Binôme : Arij KRISTOU, Yanis LAHOCINE · Groupe n° 7 · Cours « Grands modèles de langage », 2026

Assistant local qui répond en français aux questions sur la bibliothèque `pint` 0.26.2 à partir de sa
documentation, cite ses sources, dit « cette fonction n'existe pas » plutôt que d'inventer, et vérifie son
code en l'exécutant dans un bac à sable. *(Résultat principal : à compléter à la fin du projet.)*

## Matériel utilisé
PC portable, Intel Core i5-1335U, 16 Go de RAM, Windows 11, sans GPU. Toutes les mesures d'inférence
(débit, mémoire, latence) ont été obtenues sur cette machine. Si la LoRA est entraînée sur un GPU gratuit
(Colab), c'est indiqué dans le journal de décisions ; aucune mesure d'inférence n'y est faite.

## Installation
```bash
python -m venv .venv
.venv\Scripts\activate                 # Windows (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
```
Modèles locaux, avec [Ollama](https://ollama.com) (génération et agent) :
```bash
ollama pull qwen3:1.7b                 # Q4_K_M par défaut ; Q8_0 pour la comparaison de quantification
```
Les autres modèles (SmolLM2, multilingual-e5-small) sont téléchargés depuis Hugging Face au premier
lancement. Liste, licences et ouverture : `verifdoc.json`. Aucun poids n'est versionné dans le dépôt.

## Reproduction
| Commande | Durée sur notre machine | Ce qu'elle produit |
|---|---|---|
| `python scripts/construire_corpus.py` | quelques secondes | `data/corpus/pint.jsonl` et `pint_guide.jsonl` à partir de `data/corpus/brut/` |
| `python scripts/taille_corpus.py` | ~1 min | taille du corpus en caractères, mots et tokens (`resultats/taille_corpus.json`) |
| `python scripts/verifier_donnees.py` | quelques secondes | contrôle des questions et des tâches (quotas, preuves, tests) |
| `python scripts/reproduire.py --rapide` | < 5 min | tableaux et figures du rapport à partir de `resultats/` *(à venir)* |
| `python evaluer.py ...` | secondes | chaque tableau du rapport (voir le README du kit) |
| `python verifier_depot.py .` | secondes | la vérification du correcteur |

## Organisation du dépôt
```
data/corpus/brut/      extraction du kit + guide utilisateur pint (sources non modifiées)
data/corpus/           corpus nettoyé : pint.jsonl (API), pint_guide.jsonl (guide)
data/SOURCES.md        origine, licence, nettoyage et taille du corpus
data/questions.jsonl   questions annotées (≥ 40)
data/taches.jsonl      tâches de code avec tests (≥ 15) ; data/solutions/ : solutions de référence
data/lora/             exemples d'entraînement et de test LoRA
scripts/               construction du corpus, contrôles, expériences
essais/                essais de pint du livrable 1
resultats/             sorties brutes (JSONL), figures et tableaux
plan/                  livrable 1
outils/, evaluer.py, verifier_depot.py   fichiers du kit, non modifiés
```

## Utilisation
*(À compléter : exemple de question, de tâche et sortie obtenue.)*

## Limites connues
- La docstring de `pint.UnitRegistry` se trompe sur deux valeurs par défaut (`default_as_delta`,
  `on_redefinition`) : un assistant fidèle à la documentation répond faux sur ces points
  (voir `data/faits_pint_verifies.md` et le journal de décisions).
- *(À compléter avec le rapport.)*

## Licences
Code : MIT (fichier `LICENSE`). Documentation indexée : BSD-3-Clause, licence de `pint`
(voir `data/SOURCES.md`). Modèles : voir `verifdoc.json`.
