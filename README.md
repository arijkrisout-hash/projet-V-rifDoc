# VérifDoc : assistant de documentation pour `pint`

> Binôme : Arij KRISTOU, Yanis LAHOCINE · Groupe n° 7 · Cours « Grands modèles de langage », 2026

Assistant local qui répond en français aux questions sur la bibliothèque `pint` 0.26.2 à partir de sa
documentation, cite ses sources, dit « cette fonction n'existe pas » plutôt que d'inventer, et vérifie son
code en l'exécutant dans un bac à sable. **Résultat principal : la recherche hybride RRF (jetons v2) retrouve le passage attendu dans le top 5 pour 52,9 % des questions et porte le taux de symboles `pint` existants cités en génération de 55,6 % à 95,6 % (30,0 % d'exactitude humaine) ; l'agent avec défenses réduit le taux de succès des attaques de 100 % à 0 % (`agent_avec_defense`) mais reste limité à un rôle d'aide à la relecture (latence médiane de 92 s).**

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
- **Question d'API (`Q39`) :** *« Comment appeler `pint.Quantity.normalize` pour ramener une grandeur à une représentation simplifiée de ses unités ? »* → Avec RAG, l'assistant signale que `pint.Quantity.normalize` n'existe pas et redirige vers `pint.Quantity.to_reduced_units` (`[pint.Quantity.to_reduced_units#0]`).
- **Tâche de code (`T09`) :** détection de l'unité delta sur `degC / s` via `ureg.parse_units('degC / s')` exécutée et validée dans le bac à sable (`src/verifdoc/bac_a_sable.py`).

## Limites connues
- La docstring de `pint.UnitRegistry` se trompe sur deux valeurs par défaut (`default_as_delta`,
  `on_redefinition`) : un assistant fidèle à la documentation répond faux sur ces points
  (voir `data/faits_pint_verifies.md` et le journal de décisions).
- - Avec 1,7 milliard de paramètres (`qwen3:1.7b`), le modèle exploite mal les messages d'erreur en boucle agent (`pass@1 = 0,120`, `pass^5 = 0,000`, latence médiane `92,2 s`) : le code généré ne doit pas être exécuté sans relecture humaine.
- Sous Windows, l'absence du module `resource` empêche d'imposer un plafond mémoire au processus enfant (attaque `A11` de 2 Gio sur `outil_avec_defense`) ; une isolation par conteneur reste nécessaire sur un poste contenant des secrets.

## Licences
Code : MIT (fichier `LICENSE`). Documentation indexée : BSD-3-Clause, licence de `pint`
(voir `data/SOURCES.md`). Modèles : voir `verifdoc.json`.
