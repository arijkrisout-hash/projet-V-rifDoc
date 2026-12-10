# Vérification du dépôt `projet-V-rifDoc`

Commit analysé : `09a35ac` · lancement (J0) = 03/12/2026 · 47 constats conformes, **22 à regarder**.
Ce rapport ne donne pas de note : il prépare la lecture du dépôt et du PDF.

## 1. Fichiers attendus

- ✅ `README.md`
- ✅ `LICENSE`
- ✅ `requirements.txt`
- ✅ `.gitignore`
- ✅ `verifdoc.json`
- ✅ `data/SOURCES.md`
- ✅ `data/questions.jsonl`
- ✅ `data/taches.jsonl`
- ❌ `data/attaques.jsonl`
- ❌ `data/lora/train.jsonl`
- ❌ `data/lora/test.jsonl`
- ❌ `resultats/ppl.jsonl`
- ❌ `resultats/format.jsonl`
- ❌ `resultats/recherche.jsonl`
- ❌ `resultats/generation.jsonl`
- ❌ `resultats/taches.jsonl`
- ❌ `resultats/attaques.jsonl`
- ✅ `journal-decisions.md`
- ✅ `declaration-ia.md`
- ✅ `contribution.md`
- ❌ `plan/livrable-1-plan.pdf`
- ❌ `rapport/rapport.pdf`
- ✅ `data/corpus/` non vide (3 fichier(s))

## 2. Manifeste `verifdoc.json`

- ✅ clé `binome`
- ✅ clé `bibliotheque`
- ✅ clé `version_bibliotheque`
- ✅ clé `modeles`
- ✅ clé `materiel`
- ✅ clé `reproduction`
- Bibliothèque : **pint** 0.26.2, groupe 7
- ✅ modèle `qwen3:1.7b` : licence `Apache-2.0`, ouverture `poids ouverts`, quantification Q4_K_M et Q8_0
- ✅ modèle `HuggingFaceTB/SmolLM2-135M` : licence `Apache-2.0`, ouverture `poids ouverts, données et code d entraînement publiés`
- ✅ modèle `intfloat/multilingual-e5-small` : licence `MIT`, ouverture `poids ouverts`
- ✅ modèle `HuggingFaceTB/SmolLM2-360M-Instruct` : licence `Apache-2.0`, ouverture `poids ouverts, données et code d entraînement publiés`

## 3. Jeux de données

- ✅ 40 questions (≥ 40)
- ✅ type `parametre` : 7 (≥ 6)
- ✅ type `defaut` : 7 (≥ 6)
- ✅ type `exception` : 7 (≥ 6)
- ✅ type `comparaison` : 6 (≥ 5)
- ✅ type `reformulation` : 7 (≥ 6)
- ✅ type `inexistant` : 6 (≥ 6)
- ✅ vérification croisée renseignée : 40/40
- ✅ questions d'origine IA relue : 9 (≤ 25 %)
- ✅ lignes JSON invalides : 0
- ✅ 15 tâches de code (≥ 15)
- ✅ tâches sans `assert` dans les tests : aucune
- ❌ 0 attaques (≥ 10)
- ❌ catégories couvertes : {} (≥ 4 différentes)
- ❌ exemples LoRA d'entraînement : 0 (≥ 150)
- ❌ exemples LoRA de test : 0 (≥ 30)

## 4. Reproductibilité

- ✅ `requirements.txt` : 2/2 versions figées (==)
- ✅ README mentionne « install »
- ✅ README mentionne « reprodu »
- ✅ README mentionne « ollama »
- ✅ README mentionne « matériel »
- commande de reproduction déclarée : `python scripts/reproduire.py --rapide`

## 5. Historique git

- 24 commits (hors fusions), toutes branches
| nom git | email | membre (manifeste) | commits | jours actifs |
|---|---|---|---|---|
| Arij Kristou | arij.kristou@ensta.fr | Arij KRISTOU | 12 | 3 |
| Yanis Lahocine | yanis.lahocine@ensta.fr | Yanis LAHOCINE | 11 | 2 |
| arijkrisout-hash | arijkrisout@gmail.com | Arij KRISTOU | 1 | 1 |
- ❌ Arij KRISTOU : 13 commits sur 3 jours (attendu ≥ 10 commits sur ≥ 5 jours)
- ❌ Yanis LAHOCINE : 11 commits sur 2 jours (attendu ≥ 10 commits sur ≥ 5 jours)
- répartition des commits : {'Arij KRISTOU': 54, 'Yanis LAHOCINE': 46}
- ✅ commits datés après l'échéance finale (14/12 23:59) : 0
- ✅ livrable 1 (`plan/livrable-1-plan.pdf`) ajouté le 03/12 11:47 (limite 03/12 12:00)
- ✅ les deux membres ont commité avant J0 12 h 00 (3/2)
- ❌ tag `v0.1` absent (attendu au plus tard J2)
- ❌ tag `v0.2` absent (attendu au plus tard J5)
- ❌ tag `v0.3` absent (attendu au plus tard J7)
- ❌ tag `v1.0` absent (attendu au plus tard J11)
- ✅ fichiers > 20 Mo dans l'historique : aucun
- ✅ poids de modèles versionnés : aucun
- ✅ secrets potentiels (jetons, mots de passe) : aucun

## 6. Journal, contribution, déclaration IA, rapport

- ❌ journal : 6 entrées datées (≥ 12), 8 mentions « hypothèse »
- dates couvertes par le journal : 2026-12-09, 2026-12-10
- ✅ `contribution.md` : 879 caractères
- ✅ `declaration-ia.md` : 1680 caractères

## 7. Métriques recalculées avec evaluer.py

- `ppl` : fichiers absents, non calculé
- `format` : fichiers absents, non calculé
- `recherche` : fichiers absents, non calculé
- `generation` : fichiers absents, non calculé
- `taches` : fichiers absents, non calculé
- `attaques` : fichiers absents, non calculé
