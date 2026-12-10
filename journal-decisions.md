# Journal de décisions

Une entrée par décision ou expérience, écrite AU MOMENT où elle est prise (le correcteur compare les dates du
journal à celles des commits). Au moins 12 entrées. Une hypothèse réfutée et bien analysée vaut autant
qu'une hypothèse confirmée.

## 2026-12-09 · A + B · Nouveau calendrier après le retard des lots 1 à 3
- **Contexte** : au 9 décembre, le dépôt ne contient que le lot 0 (commits du 3/12). Les tags `v0.1` (sam. 5)
  et `v0.2` (mar. 8) n'ont pas été poussés : −0,5 point chacun d'après la grille.
- **Décision** : le lot 1 passe en premier aujourd'hui, car les lots 2 à 6 en dépendent (questions, tâches,
  corpus). Nouveau calendrier : mer. 9 = lot 1 ; jeu. 10 = lot 2 + RAG de base, tag `v0.3` ; ven. 11 à
  dim. 13 = lots 3, 5, 6 ; lun. 14 = rapport, tag `v1.0`. Chacun committe tous les jours pour atteindre
  10 commits sur 5 jours.
- **Écart avec le plan (livrable 1)** : les fichiers s'appellent `data/taches.jsonl` (et non `data/taches/`)
  et `data/lora/train.jsonl` + `data/lora/test.jsonl`, noms contrôlés par `verifier_depot.py`.
- **À compléter** : qui fait quoi, aujourd'hui.

## 2026-12-09 · Arij · Nettoyage et complément du corpus
- **Contexte** : l'extraction du kit (`outils/extraire_doc.py`) ne contient **pas** `pint.Quantity` ni ses
  méthodes (`to`, `to_base_units`, `magnitude`, `m_as`...) : ces classes sont créées dynamiquement par le
  registre, l'extraction ne les voit pas. 11 entrées décrivent `typing.Generic`, `typing.Protocol`... et non pint ;
  la même docstring de registre est répétée sur 8 classes.
- **Décision** : `scripts/construire_corpus.py` ajoute l'API publique par introspection (+66), retire les
  docstrings héritées (−11), les modules vides (−29) et les doublons (−56, on garde le chemin public le plus
  court). On ajoute le guide utilisateur (21 pages, BSD-3) dans un fichier séparé `pint_guide.jsonl`, pour
  pouvoir mesurer au lot 4 si le guide aide la recherche.
- **Résultat** : API 308 entrées / 11 159 mots ; guide 97 passages / 14 964 mots ; total 187 506 caractères.
  Tokens : à mesurer avec `scripts/taille_corpus.py`.
- **Ce qui nous a surpris** : la docstring de `UnitRegistry` est fausse sur deux valeurs par défaut
  (`default_as_delta` : doc False, réel True ; `on_redefinition` : doc 'raise', réel 'warn'). Un RAG fidèle à
  la documentation se trompera donc sur ces questions : à garder pour l'analyse d'erreurs (lot 7).
- **Hypothèse pour le lot 4 (écrite avant la mesure)** : sur les questions `reformulation`, ajouter le guide
  au corpus augmentera le rappel@5 de BM25 d'au moins 10 points, parce que le guide décrit les usages avec
  des mots courants (« convert », « prefix ») là où les docstrings n'ont que le nom de la méthode.


## 2026-12-10 — Lot 1 : Construction et répartition du benchmark (questions et tâches)

* **Décision :** Répartition équilibrée à 50/50 entre les deux membres du binôme sur `pint 0.26.2` :
  * **Arij (`A`) :**
    * **Questions `Q01`–`Q20` (20) :** 4 `parametre` (`maximumPrefix`, `as_delta`, `create_if_needed`, `is_resource`), 3 `defaut` (`default_as_delta`, `auto_reduce_dimensions`, `case_sensitive`), 4 `exception` (`UndefinedUnitError`, `DimensionalityError`, `OffsetUnitCalculusError`, `ValueError` sur `wraps`), 3 `comparaison` (`to_base_units`/`to_root_units`, `magnitude`/`m_as`, `wraps`/`check`), 3 `reformulation` (`to_compact`, `is_compatible_with`, `dimensionality`) et 3 `inexistant` (`convert_to`, `UnitRegistry.strict`, `strip_units`).
    * **Tâches `T01`–`T08` (8) :** 4 `facile` (`fahrenheit_vers_celsius`, `debit_m3h_vers_ls`, `kwh_vers_mj`, `valeur_dans_unite`), 1 `moyen` (`conversion_ou_none`) et 3 `difficile` (`somme_longueurs_en_m`, `formater_acceleration` au format `'~P'`, `doubler_distance` décorée par `ureg.wraps` avec `strict=False`).
  * **Yanis (`B`) :**
    * **Questions `Q21`–`Q40` (20) :** 3 `parametre` (`disable_contexts`, `Quantity.to` avec contextes, `to_base_units(system=...)`), 4 `defaut` (`on_redefinition`, `autoconvert_offset_to_baseunit`, `force_ndarray`, `wraps(..., strict=True)`), 3 `exception` (`OffsetUnitCalculusError` sur `dBm`, `RedefinitionError`, `DimensionalityError` sur `check`), 3 `comparaison` (`enable_contexts`/`context`, `Quantity.to`/`Unit.m_from`, `Quantity.to`/`UnitRegistry.convert`), 4 `reformulation` (`define`, `parse_expression`, `context('sp')`, `wraps`) et 3 `inexistant` (`add_unit`, `normalize`, `as_si`).
    * **Tâches `T09`–`T15` (7) :** 4 `moyen` (`degre_par_seconde_est_delta`, `expression_km_sur_m`, `comparer_to_ito`, `energie_en_joules`) et 3 `difficile` (`smoot_vers_m` avec `define`, `longueur_onde_vers_thz` avec contexte `'sp'`, `est_longueur` avec décorateur `ureg.check('[length]')`).
* **Bilan quantitatif :** 40 questions validées (`7 parametre`, `7 defaut`, `7 exception`, `6 comparaison`, `7 reformulation`, `6 inexistant`) et 15 tâches validées (`4 facile`, `5 moyen`, `6 difficile`), chacune dotée de 3 assertions et d'une solution de référence isolée dans `data/solutions/`.
* **Hypothèse :** En intégrant explicitement les cas où le code de `pint 0.26.2` contredit ses docstrings (`default_as_delta=True` en `Q05`/`T09`, `on_redefinition='warn'` en `Q24`) ainsi que 6 symboles inventés plausibles (`Q18`–`Q20`, `Q38`–`Q40`), un modèle sans accès au code réel ou limité à la documentation textuelle échouera sur ces questions, ce qui permettra de mesurer l'apport concret des outils d'introspection de l'agent.

## 2026-12-10 — Lot 1 : Relecture croisée et corrections d'annotations

* **Protocole :** Relecture croisée intégrale (`Yanis` a vérifié `Q01`–`Q20` et `T01`–`T08` ; `Arij` a vérifié `Q21`–`Q40` et `T09`–`T15`) avec exécution systématique dans un environnement Python 3.13 / `pint 0.26.2` neuf avant de renseigner le champ `verifie_par`.
* **Corrections effectuées et justifications :**
  * **Requalification et réécriture pour le quota d'origine IA :** reformulation manuelle des énoncés pour ramener la part `ia_relue` à **9/40 (22,5 %)** (`Q03, Q07, Q10, Q13, Q20` et `Q29, Q33, Q36, Q39`) contre **31/40 (77,5 %)** en `humain`, en veillant à ce qu'aucune question `reformulation` ne contienne le nom de la méthode attendue.
  * **Vérification des exceptions pièges et des assertions de tâches :** confirmation en exécution réelle de `ValueError` (au lieu de `TypeError`) sur `wraps(..., strict=True)` avec un nombre nu (`Q11`), de `OffsetUnitCalculusError` (au lieu de `LogarithmicUnitCalculusError`) sur `Q_(20, 'dBm') * 2` (`Q28`), de l'absence effective des 6 symboles `inexistant` dans `pint 0.26.2`, ainsi que des tolérances numériques (`1e-9`, `1e-6`, `1e-3`) sur les 15 tâches (`T01`–`T15`).
* **Validation :** `python scripts/verifier_donnees.py` exécuté sans erreur (`0 erreur`) avant commit.

## 2026-12-10 — Lot 2 : Hypothèse avant comparaison des tokenizers

* **Hypothèse :** Les questions rédigées en français consommeront au moins 25 à 35 % de tokens par mot de plus que la documentation technique de Pint en anglais, et le tokenizer de `SmolLM2-135M` découpera davantage les identifiants Python en `snake_case` et les unités composées que celui de `Qwen3-1.7B`.




## 2026-12-10 — Lot 2 : Résultats de la comparaison des tokenizers et coût RAG

* **Verdict sur l'hypothèse :** Hypothèse **partiellement confirmée** :
  * *Langue (FR vs EN) :* Sur `SmolLM2-135M`, les questions en français coûtent **+20,8 %** de tokens/mot de plus que la documentation anglaise (2,018 vs 1,671). Sur `Qwen3-1.7B`, l'écart tombe à **+3,7 %** (1,568 vs 1,512), montrant une meilleure couverture multilingue de Qwen3.
  * *Code Python :* Le code consomme environ deux fois plus de tokens par mot que la prose anglaise sur les deux modèles (`3,007` tokens/mot pour Qwen3 ; `3,582` pour SmolLM2).
* **Analyse des 3 types de découpages (pour le rapport) :**
  1. **Noms de fonctions et chemins pointés (`pint.UnitRegistry.to_base_units`, `OffsetUnitCalculusError`) :** Le nom `pint` est toujours coupé en `'p' | 'int'`. `Qwen3` fusionne le point `.` avec le segment suivant (`'.Unit'`, `'.to'`, **7 tokens** au total), alors que `SmolLM2` isole chaque point `'.'` et coupe `Registry` en `'Reg' | 'istry'` (**12 tokens**). Les noms en CamelCase (`OffsetUnitCalculusError`) sont découpés proprement aux frontières lexicales sur les deux modèles (5 tokens).
  2. **Identifiants `snake_case` (`autoconvert_offset_to_baseunit=True`) :** `Qwen3` rattache chaque underscore `_` au mot suivant (`'_offset'`, `'_to'`, `'_base'`) et regroupe `'=True'` en un seul token (**7 tokens**). `SmolLM2` isole chaque `'_'` et `'='` et fragmente `autoconvert` en `'aut' | 'ocon' | 'vert'` (**12 tokens**, soit +71 % de surcoût).
  3. **Unités et grandeurs numériques (`9.81 m/s² ; 3 km/h ; 25 °C ; 4 µm`) :** Coût quasi identique (**23 tokens** pour Qwen3 vs **24** pour SmolLM2). Les nombres sont découpés chiffre par chiffre (`'9' | '.' | '8' | '1'`), ce qui favorise la précision arithmétique. Les unités simples précédées d'un espace (`' m'`, `' km'`) restent entières, avec de légères différences sur les barres et préfixes (`'/s'` fusionné chez Qwen3 vs `'/' | 's'` chez SmolLM2 ; `' µm'` fusionné chez SmolLM2 vs `' µ' | 'm'` chez Qwen3).
* **Dimensionnement du prompt RAG (5 passages) :** Au 90e centile (`p90`), un contexte de 5 passages occupe **920 tokens** sur `Qwen3-1.7B` (**22,5 %** d'une fenêtre `num_ctx=4096` sous Ollama) et **1 084 tokens** sur `SmolLM2-135M` (**26,5 %**), ce qui laisse plus de 70 % de la fenêtre disponible pour les consignes et la réponse générée.


## 2026-12-10 — Lot 3 : Hypothèses avant expériences (décodage et LoRA)

* **Périmètre (Lot 3 — partie Yanis) :**
  1. **Échantillonnage et décodage (`resultats/taches.jsonl`) :** Évaluation de `qwen3:1.7b` (via Ollama) sur les **15 tâches** de `data/taches.jsonl` à raison de **5 essais** par tâche et **4 températures** ($T \in \{0{,}0\,; 0{,}2\,; 0{,}5\,; 0{,}8\}$), soit 300 générations exécutées en bac à sable.
  2. **Spécialisation LoRA (`SmolLM2-360M-Instruct`) :** Entraînement d'un adaptateur LoRA (rang $r = 8$, séquences de 256 tokens) pour imposer la structure JSON du projet, évalué avant et après entraînement sur les **30 exemples de test**.

* **Hypothèses formulées avant mesure :**
  1. **Écart entre `pass@1` et `pass@5` selon la température :** À basse température ($T \in \{0{,}0\,; 0{,}2\}$), le décodage quasi déterministe maximisera `pass@1` en évitant les hallucinations de méthodes Pint, mais `pass@5` n'apportera qu'un gain marginal (< 5 points) faute de diversité entre les 5 tirages. À l'inverse, à température élevée ($T = 0{,}8$), la variété des propositions permettra de rattraper des erreurs de syntaxe ou d'import sur au moins un essai : **`pass@5` dépassera `pass@1` d'au moins 15 points**, malgré un léger recul de `pass@1`.
  2. **Fiabilité du format JSON après LoRA (`SmolLM2-360M-Instruct`) :** Avant entraînement, le modèle de base de 360M paramètres générera fréquemment du texte libre autour des accolades ou oubliera des champs obligatoires (> 30 % de sorties non parsables). Après fine-tuning LoRA, le taux de JSON syntaxiquement valide et conforme au schéma sur les 30 exemples de test progressera d'**au moins 35 points** (pour atteindre > 85 % de réussite), avec une courbe de perte décroissante dès la première époque.
