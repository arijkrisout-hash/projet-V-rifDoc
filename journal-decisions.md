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