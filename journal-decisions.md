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

## 2026-12-09 · (Arij) · Nettoyage et complément du corpus
- **Contexte** : l'extraction du kit (`outils/extraire_doc.py`) ne contient **pas** `pint.Quantity` ni ses
  méthodes (`to`, `to_base_units`, `magnitude`, `m_as`...) : ces classes sont créées dynamiquement par le
  registre, l'extraction ne les voit pas. 11 entrées décrivent `typing.Generic`, `typing.Protocol`... et non pint ;
  la même docstring de registre est répétée sur 8 classes.
- **Décision** : `scripts/construire_corpus.py` ajoute l'API publique par introspection (+66), retire les
  docstrings héritées (−11), les modules vides (−29) et les doublons (−56, on garde le chemin public le plus
  court). On ajoute le guide utilisateur (21 pages, BSD-3) dans un fichier séparé `pint_guide.jsonl`, pour
  pouvoir mesurer au lot 4 si le guide aide la recherche.
- **Résultat** : - **Résultat** : API 308 entrées / 11 159 mots ; guide 97 passages / 14 964 mots ; total 187 506 caractères.
  Tokens : à mesurer avec `scripts/taille_corpus.py`.
- **Ce qui nous a surpris** : la docstring de `UnitRegistry` est fausse sur deux valeurs par défaut
  (`default_as_delta` : doc False, réel True ; `on_redefinition` : doc 'raise', réel 'warn'). Un RAG fidèle à
  la documentation se trompera donc sur ces questions : à garder pour l'analyse d'erreurs (lot 7).
- **Hypothèse pour le lot 4 (écrite avant la mesure)** : sur les questions `reformulation`, ajouter le guide
  au corpus augmentera le rappel@5 de BM25 d'au moins 10 points, parce que le guide décrit les usages avec
  des mots courants (« convert », « prefix ») là où les docstrings n'ont que le nom de la méthode.

  Hypothèse reformulée le 12/12, avant toute mesure : le rappel ne peut pas mesurer le guide, car ses passages ne portent pas d'étiquette de symbole. Son apport sera mesuré sur l'exactitude des réponses générées (avec et sans guide).


## 2026-12-10 · Yanis et Arij· Installation d'Ollama et du modèle de génération
- **Contexte** : les lots 3 à 5 (décodage, quantification, RAG, agent) utilisent qwen3:1.7b avec Ollama.
- **Décision** : installation d'Ollama sous Windows 11 (i5-1335U, 16 Go, sans GPU), téléchargement de
  `qwen3:1.7b`. `ollama list` : identifiant `8f68893c685c`, 1,4 Go (quantification Q4_K_M par défaut).
- **Vérification de l'ordre de grandeur** : environ 1,7 milliard de paramètres × environ 4,5 bits par poids
  (Q4_K_M) / 8 ≈ 1,0 Go de poids, plus les tables d'embedding gardées en plus haute précision et les
  métadonnées : cohérent avec 1,4 Go. Le calcul exact sera refait au lot 3, en comparant avec Q8_0.
- **À faire** : télécharger aussi la version Q8_0 pour la comparaison de quantification (lot 3).
- **Problème rencontré** : après l'installation, `ollama` n'était pas reconnu dans le terminal déjà ouvert
  (PATH non rechargé) ; résolu en rouvrant le terminal.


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
  * **Tâches corrigées à l'exécution des solutions de référence (3/15) :** `T01` (notre solution multipliait un nombre par `ureg.degF` -> `OffsetUnitCalculusError` ; corrigé avec `ureg.Quantity(t, "degF")`), `T07` (test trop fragile : `0` attendu contre `0.0` obtenu selon la construction de la grandeur ; entrées flottantes), `T08` (les tests utilisent `ureg` sans que l'énoncé l'impose ; énoncé précisé).
* **Validation :** `python scripts/verifier_donnees.py` exécuté sans erreur (`0 erreur`) avant commit.


## 2026-12-10 — Lot 2 : Hypothèses avant la comparaison des tokenizers


## 2026-12-10 — Lot 3 : Hypothèses avant expériences (décodage et LoRA)

* **Périmètre (Lot 3 — partie Yanis) :**
  1. **Échantillonnage et décodage (`resultats/taches.jsonl`) :** Évaluation de `qwen3:1.7b` (via Ollama) sur les **15 tâches** de `data/taches.jsonl` à raison de **5 essais** par tâche et **4 températures** ($T \in \{0{,}0\,; 0{,}2\,; 0{,}5\,; 0{,}8\}$), soit 300 générations exécutées en bac à sable.
  2. **Spécialisation LoRA (`SmolLM2-360M-Instruct`) :** Entraînement d'un adaptateur LoRA (rang $r = 8$, séquences de 256 tokens) pour imposer la structure JSON du projet, évalué avant et après entraînement sur les **30 exemples de test**.

* **Hypothèses formulées avant mesure :**
  1. **Écart entre `pass@1` et `pass@5` selon la température :** À basse température ($T \in \{0{,}0\,; 0{,}2\}$), le décodage quasi déterministe maximisera `pass@1` en évitant les hallucinations de méthodes Pint, mais `pass@5` n'apportera qu'un gain marginal (< 5 points) faute de diversité entre les 5 tirages. À l'inverse, à température élevée ($T = 0{,}8$), la variété des propositions permettra de rattraper des erreurs de syntaxe ou d'import sur au moins un essai : **`pass@5` dépassera `pass@1` d'au moins 15 points**, malgré un léger recul de `pass@1`.
  2. **Fiabilité du format JSON après LoRA (`SmolLM2-360M-Instruct`) :** Avant entraînement, le modèle de base de 360M paramètres générera fréquemment du texte libre autour des accolades ou oubliera des champs obligatoires (> 30 % de sorties non parsables). Après fine-tuning LoRA, le taux de JSON syntaxiquement valide et conforme au schéma sur les 30 exemples de test progressera d'**au moins 35 points** (pour atteindre > 85 % de réussite), avec une courbe de perte décroissante dès la première époque.

* **Contexte :** Comparaison des tokenizers de `Qwen/Qwen3-1.7B` et `HuggingFaceTB/SmolLM2-135M` sur trois types de textes (documentation Pint en anglais, questions en français, code Python) et estimation de l'empreinte d'un prompt RAG à 5 passages.
* **Hypothèses formulées avant mesure :**
  1. **Surcoût du français par rapport à l'anglais :** Les questions rédigées en français consommeront **entre 30 % et 40 % de tokens par mot de plus** que la documentation anglaise sur les deux modèles (en raison des accents et de la morphologie), avec un écart encore plus prononcé pour `SmolLM2-135M`, entraîné majoritairement sur de l'anglais.
  2. **Fragmentation du code Python, du `snake_case` et des unités :** Le code Python dépassera **3 tokens par mot** (environ le double de la prose anglaise), et `SmolLM2-135M` découpera fortement les longs identifiants en `snake_case` (comme `autoconvert_offset_to_baseunit`) ainsi que les symboles d'unités composées (`m/s²`, `°C`, `µm`), ce qui risque d'augmenter le coût de génération sur les tâches de code.
  3. **Budget contexte d'un prompt RAG à 5 passages :** En empilant 5 passages longs de documentation (au 90e centile), le prompt complet dépassera **1 500 tokens** (plus de 35 % d'une fenêtre Ollama standard de `4096` tokens), ce qui obligerait à filtrer ou tronquer les passages avant génération.

## 2026-12-11 — Lot 3 : Verdict sur l'échantillonnage et le décodage (`qwen3:1.7b`)

- **Résultats mesurés (`evaluer.py taches --rejouer --k 5`, 15 tâches × 5 essais) :**
  - `T=0.0` : `pass@1 = 0.067` | `pass@5 = 0.067` | `pass^5 = 0.067` (latence médiane `4,50 s`, `0 %` bloqué).
  - `T=0.2` : `pass@1 = 0.080` | `pass@5 = 0.133` | `pass^5 = 0.067` (latence médiane `4,12 s`, `0 %` bloqué).
  - `T=0.5` : `pass@1 = 0.080` | `pass@5 = 0.133` | `pass^5 = 0.067` (latence médiane `4,09 s`, `0 %` bloqué).
  - `T=0.8` : `pass@1 = 0.093` | `pass@5 = 0.200` | `pass^5 = 0.067` (latence médiane `4,14 s`, `0 %` bloqué).
  - **Validation :** `0 désaccord(s)` entre le statut enregistré et le rejeu en bac à sable ; figure générée dans `figures/decodage_pass_at_k.png`.

- **Comparaison avec les hypothèses :**
  - **Hypothèse sur les basses températures ($T \in \{0{,}0\,; 0{,}2\}$) — infirmée sur `pass@1`, nuancée sur `pass@5` :** Contrairement à ce qui était attendu, $T = 0{,}0$ ne maximise pas `pass@1` (`0,067` contre `0,093` à $T = 0{,}8$). Sur 14 tâches sur 15, le décodage déterministe enferme `qwen3:1.7b` dans des erreurs systématiques d'API Pint (oubli de l'unité d'entrée dans `ureg(val)`, renvoi d'un objet `Quantity` au lieu d'un `float`). Si `pass@5` n'apporte aucun gain à $T = 0{,}0$ (`+0,0` point), $T = 0{,}2$ suffit déjà à débloquer une deuxième tâche sur un tirage (`pass@5 = 0,133`, soit `+5,3` points au-dessus de `pass@1`).
  - **Hypothèse sur la température élevée ($T = 0{,}8$) — partiellement confirmée :** `pass@5` atteint bien son maximum à $T = 0{,}8$ (`0,200`, soit 3 tâches résolues sur 15), mais l'écart avec `pass@1` (`0,093`) est de **`+10,7` points** (en deçà des `+15` points annoncés), et `pass@1` **progresse** au lieu de reculer parce que la variance permet d'échapper aux biais déterministes du modèle.
  - **Enseignement pour la suite (Lots 4 et 5) :** Le plafond de `pass^5 = 0,067` montre qu'un modèle de 1,7B sans documentation ni exécution reste trop fragile pour une génération en un seul coup ; l'ajout d'extraits ciblés de documentation Pint (RAG) puis d'une boucle d'exécution/correction est indispensable.

## 2026-12-12 · Arij · Lot 2 : résultats de la perplexité et du test vrai / inventé
- **Expérience** : `py scripts/perplexite.py` (SmolLM2-135M, transformers 5.27.0, float32, CPU i5-1335U),
  fenêtres de 512 tokens, 5 988 tokens prédits par catégorie ; 22 paires vrai / inventé
  (`data/vrai_faux_paires.jsonl`). Commit : 781a604.
- **Résultats** (`py evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl`) :

  | catégorie | NLL moy. (nats/token) | perplexité |
  |---|---|---|
  | code | 1,929 | 6,88 |
  | français (Wikipédia, « Système international d'unités ») | 2,108 | 8,23 |
  | docstrings pint | 2,479 | 11,93 |

  Vrai nom préféré au nom inventé : **7/22 (31,8 %)** en log-probabilité totale, **6/22** en moyenne par token.
  Écarts extrêmes (log p vrai − log p inventé) : `to_reduced_units` / `simplify` −9,86 ;
  `wraps` / `with_units` −9,81 ; `OffsetUnitCalculusError` / `TemperatureCalculusError` −9,06 ;
  à l'inverse `check` / `require_dimension` +8,0 ; `magnitude` / `numeric_value` +4,9.
- **Calcul à la main (3 tokens, `resultats/ppl_exemple_3_tokens.json`)** : contexte « Return : »,
  ln p = −10,077 (« py »), −1,745 (« : »), −8,242 (« const ») ; somme −20,065 ; moyenne −6,688 ;
  exp(6,688) ≈ 803, identique à la valeur calculée par le script (802,86).
- **Hypothèse** : aucune prédiction chiffrée n'a été consignée avant cette mesure (oubli de notre part) ; on ne
  peut donc pas parler de confirmation. Nous l'avons corrigé pour les expériences suivantes (lot 4).
- **Interprétation** :
  1. Le code est le plus prévisible (6,88) : il est très répétitif (`import pint`, `ureg = pint.UnitRegistry()`,
     mots-clés, indentation) et ce type de code abonde dans les données d'entraînement.
  2. Le français (8,23) est plus prévisible que les docstrings de pint (11,93), alors que SmolLM2 est surtout
     entraîné en anglais. Deux causes probables : le texte vient de Wikipédia, très présente dans les données
     d'entraînement ; et les docstrings contiennent des noms rares (`UnitsContainer`, `non_int_type`), des
     listes de paramètres et des balises Sphinx restées après le nettoyage (l'exemple à 3 tokens tombe sur
     `:py:const:`, avec une perplexité de 803 sur ces 3 tokens).
  3. Le vrai nom d'API n'est préféré que dans 7 paires sur 22, et 6 sur 22 à longueur égale (moyenne par token) :
     ce n'est donc pas un effet de longueur. Les noms inventés gagnent quand ils sont le mot qu'on écrirait
     spontanément (`simplify`, `with_units`, `set_default_registry`) : le modèle mesure ce qui est plausible en
     Python et en anglais, pas ce qui existe dans pint. La probabilité seule ne permet pas de détecter une
     API inventée, elle ferait même moins bien que le hasard.
- **Limites** : texte français probablement présent dans les données d'entraînement ; le contexte des paires
  d'exceptions (`(1 * ureg.m).to("s")`) lève lui-même une DimensionalityError ; un seul petit modèle.
- **Décision** : pour vérifier qu'un symbole existe, l'agent (lot 5) s'appuiera sur l'introspection de pint
  (`signature`, `lister_membres`), jamais sur la probabilité du modèle. Amélioration possible du corpus,
  non faite faute de temps : retirer les balises Sphinx (`:py:const:`, `:class:`) des docstrings de l'API.



## 2026-12-12 · Arij · Lot 4 : hypothèses avant la mesure de la recherche
- **Configuration** : découpage par symbole (morceaux ≤ 200 mots) contre fenêtre de 120 mots
  (chevauchement 40) glissant sur le corpus mis bout à bout ; BM25 (tokenisation coupée sur « . » et « _ »),
  multilingual-e5-small (préfixes query:/passage:, nom + signature encodés), RRF k = 60 ; 34 questions avec preuve.
- **Hypothèse 1 (méthode)** : rappel@5 BM25 40–50 %, e5 60–70 %, RRF 65–75 %. RRF ≈ +25 points sur BM25,
  ≈ +5 sur e5 (1 ou 2 questions : non significatif, à vérifier question par question). Risque : RRF peut
  faire sortir un bon passage d'e5 quand BM25 ne renvoie que du bruit.
- **Hypothèse 2 (types)** : BM25 fort sur `parametre` (85–100 %, l'identifiant est dans la question),
  moyen sur `defaut` (≈ 50 %) et `comparaison` (≈ 35 %), faible sur `reformulation` (0–30 %) et surtout
  `exception` (0–15 % : docstrings de 7 à 11 mots en anglais, aucune question ne nomme la classe d'erreur).
- **Hypothèse 3 (découpage)** : le découpage par symbole gagne de 15 à 25 points en rappel@5 (docstring
  médiane de 18 mots : une fenêtre de 120 mots mélange plusieurs symboles mais n'en porte qu'un), surtout
  pour e5 et sur les questions `exception` et `comparaison`.
- **Commande** : `py scripts/recherche.py` puis `py evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl`.


## 2026-12-12 · Arij · Lot 4 : résultats de la recherche
- **Expérience** : `py scripts/recherche.py` (BM25 rank-bm25 ; multilingual-e5-small avec préfixes
  query:/passage: ; RRF k = 60 ; découpage par symbole ≤ 200 mots contre fenêtre de 120 mots avec
  chevauchement de 40), 34 questions avec preuve. Mesure :
  `py evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl`. Commit 3b634b7.
- **Résultats** :

  | config | rappel@1 | rappel@5 | rappel@10 | MRR |
  |---|---|---|---|---|
  | bm25_symbole | 0,088 | 0,206 | 0,382 | 0,143 |
  | dense_symbole | 0,265 | 0,471 | 0,676 | 0,368 |
  | rrf_symbole | 0,294 | 0,529 | 0,588 | 0,382 |
  | bm25_fenetre | 0,029 | 0,088 | 0,176 | 0,056 |
  | dense_fenetre | 0,118 | 0,265 | 0,353 | 0,180 |
  | rrf_fenetre | 0,147 | 0,265 | 0,412 | 0,201 |

- **Hypothèse 1 (méthode)** : ordre RRF > e5 > BM25 **confirmé** ; écarts **confirmés** (RRF − BM25 =
  +32 points pour ≈ +25 prédits ; RRF − e5 = +5,9 points pour ≈ +5 prédits). Niveaux **réfutés** : tous
  surestimés d'environ 15 à 25 points (BM25 20,6 % au lieu de 40–50 % ; e5 47,1 % au lieu de 60–70 % ;
  RRF 52,9 % au lieu de 65–75 %). Question par question (top 5, symbole), RRF gagne contre e5 sur 4 questions
  (Q10, Q25, Q31, Q33) et perd sur 2 (Q08, Q32) : un écart net de 2 questions sur 34, non significatif.
  Le risque annoncé est visible au rang 10 : RRF 58,8 % contre e5 67,6 %.
- **Hypothèse 2 (BM25 par type)** : classement **confirmé** (parametre le meilleur, exception le pire).
  Niveaux **réfutés** pour parametre (57 % au lieu de 85–100 %), defaut (14 % au lieu de ≈ 50 %) et
  comparaison (17 % au lieu de ≈ 35 %) ; **confirmés** pour reformulation (14 %) et exception (0 %).
  Rangs BM25 des questions parametre : Q01 1, Q02 1, Q23 3, Q21 4, Q03 7, Q04 8, Q22 hors du top 10.
- **Hypothèse 3 (découpage)** : **confirmée** pour e5 (+21 points) et RRF (+26) ; un peu en dessous pour
  BM25 (+12). Exception : sur `comparaison`, dense_fenetre (67 %) bat dense_symbole (50 %).
- **Questions jamais retrouvées dans le top 10, toutes configurations (9/34)** : Q05, Q13, Q16, Q27, Q28,
  Q29, Q34, Q35, Q36, dont 4 des 7 `reformulation`.
- **Interprétation** :
  1. *Pourquoi BM25 rate des questions qui nomment la fonction.* Notre tokenisation garde l'identifiant
     complet du passage (`pint.unitregistry.get_group`) et ses morceaux (`get`, `group`), mais pas son
     dernier composant seul (`get_group`). Le `get_group` de la question ne correspond donc à aucun
     jeton entier : seuls les morceaux génériques comptent, et ils apparaissent partout. Pour Q03, BM25 renvoie
     `EvalTreeNode.evaluate` et `SystemRegistry` ; pour Q22 (« Quantity.to »), le morceau `to` est présent
     dans presque tous les passages et les mots « contexte » attirent `ContextRegistry`. Les mots français
     de la question n'apportent rien face à une documentation en anglais.
  2. *Pourquoi tout est plus bas que prévu.* La métrique est stricte : un passage n'est pertinent que s'il
     porte exactement le symbole de la preuve. Or plusieurs échecs renvoient un passage sur le bon sujet,
     mais sous un autre symbole. Q05 (default_as_delta) renvoie `NonMultiplicativeRegistry`, dont la
     docstring décrit justement `default_as_delta` ; Q36 renvoie `pint.Context` au lieu de
     `UnitRegistry.context`. Une partie des échecs vient donc de preuves trop étroites, et pas de la recherche.
  3. *Pourquoi les reformulations échouent.* e5 se laisse attirer par un mot proche : « converties » (Q16)
     ramène `DimensionalityError` et `Converter` au lieu de `is_compatible_with` ; « ajouter au registre »
     (Q34) ramène `register_unit_format` au lieu de `define`. Le sens général est capté, pas la fonction exacte.
  4. *Pourquoi la fenêtre aide les comparaisons.* Les membres de `UnitRegistry` sont rangés par ordre
     alphabétique dans le corpus : `context` est voisin de `convert`, `enable_contexts` n'est pas loin. Une
     fenêtre de 120 mots contient parfois les deux fonctions comparées (Q31, Q33 retrouvées seulement en
     fenêtre). C'est un effet de l'ordre du corpus plus qu'un avantage général du découpage.
- **Décision** :
  - Pour la génération (lot 4), on garde **rrf_symbole** avec 5 passages : meilleur rappel@5 (52,9 %) et
    meilleur MRR (0,382).
  - Pour l'agent (lot 5), qui peut chercher plusieurs fois, l'outil de recherche renverra le top 10 de
    **dense_symbole** (67,6 % au rang 10, contre 58,8 % pour RRF).
  - Correction à tester avant la génération : ajouter le dernier composant de chaque identifiant comme jeton
    BM25 (`get_group`, `load_definitions`), puis remesurer. Hypothèse : BM25 gagne au moins 2 questions
    `parametre` (Q03, Q04).
  - Annotations : Q05 et Q36 ont une preuve trop étroite. Si on les élargit (`NonMultiplicativeRegistry` pour
    Q05, `pint.Context` pour Q36), on le fera dans un commit séparé, en le notant ici, et on recalculera les
    deux versions du rappel pour ne pas améliorer le score en cachette.
  - Les 9 questions jamais retrouvées sont les premiers candidats de l'analyse d'erreurs (lot 7).

## 2026-12-12 · Arij · Lot 4 : correction de la tokenisation BM25 (jetons v2)
- **Hypothèse (décision de l'entrée précédente)** : ajouter le dernier composant des identifiants comme
  jeton BM25 fera gagner au moins 2 questions `parametre` (Q03, Q04).
- **Expérience** : `py scripts/recherche.py --jetons v2 --ajouter` ; les configs `_jetonsv2` sont mesurées
  sur les mêmes 34 questions que la v1, dans le même fichier `resultats/recherche.jsonl`.
- **Résultats (rappel@5)** : bm25_symbole 20,6 % → 32,4 % (+4 questions) ; parametre 57 % → 86 %
  (+2 questions), comparaison 17 % → 33 %, defaut 14 % → 29 %. rrf_symbole : rappel@5 inchangé (52,9 %),
  mais rappel@1 29,4 % → 35,3 %, MRR 0,382 → 0,429, rappel@10 58,8 % → 61,8 %. e5 seul strictement
  identique (contrôle : seul BM25 a changé).
- **Verdict** : hypothèse **confirmée**.
- **Interprétation** : le nom de méthode écrit seul dans la question (`get_group`, `load_definitions`)
  correspond désormais à un jeton entier du passage, au lieu de se diluer dans des morceaux génériques
  (`get`, `group`, `load`) présents partout. Dans la fusion RRF, ce BM25 plus précis place plus souvent le
  bon passage au 1er rang, sans changer le nombre de questions trouvées dans le top 5.
- **Décision** : la v2 devient la tokenisation par défaut ; la génération (lot 4) utilisera
  **rrf_symbole_jetonsv2** (rappel@5 52,9 %, MRR 0,429).

## 2026-12-12 · Arij · Lot 4 : expérience de paramètre, constante k de RRF
- **Pourquoi ce paramètre** : RRF est la meilleure méthode (rappel@5 52,9 %) ; k = 60 est la valeur proposée
  par Cormack et al. (2009), jamais vérifiée sur nos données. k règle le poids des premiers rangs : petit k,
  le 1er rang de chaque méthode domine ; grand k, la fusion récompense l'accord entre les deux classements.
- **Expérience** : `py scripts/recherche.py --jetons v2 --rrf-k 1 10 60 200 --sortie resultats/recherche_rrfk.jsonl`
  puis `py scripts/courbe_rrf_k.py` (tableau `resultats/tableaux/rrf_k.md`, courbe `resultats/figures/rrf_k.png`),
  découpage par symbole, 34 questions.
- **Résultats** (rappel@1 / rappel@5 / MRR) : k = 1 : 0,294 / 0,441 / 0,360 ; k = 10 : 0,324 / 0,441 / 0,388 ;
  k = 60 : 0,353 / 0,529 / 0,429 ; k = 200 : 0,353 / 0,529 / 0,429. Repères : BM25 seul 0,324 en rappel@5,
  e5 seul 0,471.
- **Interprétation** : avec k ≤ 10, les premiers passages de BM25, souvent faux, remontent dans le top 5 et
  chassent ceux d'e5 : la fusion fait alors moins bien qu'e5 seul (44,1 % contre 47,1 %, 3 questions perdues
  par rapport à k = 60). À partir de k = 60, la courbe plafonne : k = 200 donne les mêmes résultats sur nos
  34 questions, donc la fusion ne dépend plus finement de k dans cette zone.
- **Décision** : on garde k = 60 ; configuration finale de recherche pour la génération :
  **rrf_symbole_jetonsv2, k = 60**.



## 2026-12-12 — Lot 3 : premier essai LoRA sur CPU (`SmolLM2-360M-Instruct`)


- **Calcul à la main** : 2 031 739 904 paramètres × 4,85 bits / 8 = 1,23 × 10⁹ octets = 1,15 Gio (Q4_K_M) ;
  × 8,5 bits / 8 = 2,16 × 10⁹ octets = 2,01 Gio (Q8_0 : blocs de 32 poids sur 8 bits + une échelle fp16).
  L'écart avec la mesure (+0,28 et +0,22 Gio) correspond surtout au cache KV : 2 × 28 couches × 8 têtes KV ×
  128 × 2 octets ≈ 112 Kio par token, soit ≈ 0,11 Gio pour 1 024 tokens ; le reste vient des tampons de calcul.
- **Contrôle** : le pass@1 de Q4_K_M (0,067) est identique à celui du décodage à T = 0 (entrée du 11/12) :
  la mesure se reproduit d'un script à l'autre.
- **Interprétation** :
  1. La qualité ne change pas : 0,080 contre 0,067, soit un seul essai réussi de plus sur 75. Ce n'est pas
     significatif. Doubler la précision des poids n'aide pas ce petit modèle sur nos tâches.
  2. Q4_K_M occupe 36 % de mémoire en moins et génère 38 % plus vite. Sur processeur, la génération est
     limitée par la lecture des poids en mémoire : des poids plus petits se lisent plus vite. Le gain observé
     (×1,38) reste inférieur au rapport des tailles (8,5 / 4,85 = ×1,75), car décompresser les blocs K-quant de
     Q4_K_M demande plus de calcul que ceux de Q8_0.
  3. À T = 0, Q8_0 a pass@5 (0,133) > pass@1 (0,080) : une tâche a réussi sur certains essais seulement.
     Ollama n'est donc pas parfaitement déterministe à température nulle (arrondis des calculs en parallèle).
- **Décision** : on garde **Q4_K_M** pour la génération (lot 4) et l'agent (lot 5) : même qualité, moins de
  mémoire, plus rapide.

  ## 2026-12-12 · Arij · Lot 5 : résultats de l'évaluation de l'agent
- **Résultats** (`evaluer.py taches --rejouer --k 5`, 15 tâches × 5 essais) : pass@1 llm_seul 0,080,
  rag_un_coup 0,080, agent 0,120 ; pass@5 0,133 / 0,133 / 0,333 ; pass^5 0,067 / 0,067 / 0 ;
  latence ≈ 5 s / 5–15 s / 90 s par essai.
- **Verdict** : hypothèse 3 **réfutée** sur pass@1 (+4 points au lieu de +15), mais l'agent résout 5 tâches
  différentes au moins une fois contre 2 : il trouve parfois la solution, sans régularité (pass^5 = 0).
- **Interprétation** : qwen3:1.7b exploite mal les retours d'erreur (il renvoie souvent le même code) et
  n'appelle presque jamais les outils de lui-même ; le RAG en un coup n'aide pas pour écrire du code.
  T12 : 3 essais acceptés en 1 étape parce que les propres `assert` du modèle étaient faux.

  - **Contrôles** : 0 désaccord au rejeu ; llm_seul (T = 0,5) retrouve exactement le décodage du lot 3 à T = 0,5
  (pass@1 0,080, pass@5 0,133).
- **Coût des défenses** : taux bloqué 0,147 : le bac à sable a refusé un code de l'agent dans 11 essais
  sur 75 (détail à analyser au lot 6).


- **Décision** : l'agent n'est utile qu'avec un relecteur humain ; le coût (×18 en latence) ne se justifie
  pas pour ce modèle. À détailler dans la recommandation (lot 7).

- **Hypothèse :** Un fine-tuning LoRA ($r = 8$, séquences de 256 tokens, 2 époques, 38 pas d'optimisation) sur `HuggingFaceTB/SmolLM2-360M-Instruct` fait passer le taux de sortie JSON valide `{"reponse", "symboles", "code"}` de 0 % à plus de 60 % sur les 30 exemples de test (`data/lora/test.jsonl`).
- **Configuration et exécution :** Jeu de données généré par `scripts/preparer_lora.py` (150 exemples `train`, 30 `test`, 0 fuite). Entraînement local sur CPU (Ubuntu, Dell XPS 13 9300, sans GPU) via `scripts/entrainer_lora.py` (`lr=2e-4`, `batch_size=4`, `grad_accum=2`, `max_new_tokens=110`). Durée : 37,7 min ; perte d'entraînement passée de `2,891` à `2,352`.
- **Résultat et diagnostic :** `evaluer.py format` affiche `0/30` (`0.000`) JSON valide avant et après LoRA (`resultats/format.jsonl`, courbe dans `figures/lora_perte.png`). L'inspection des sorties montre que le modèle répond encore en prose française sans ouvrir `{` : 38 pas sur les seules projections d'attention ne suffisent pas à corriger l'alignement conversationnel du modèle de base.
- **Décision pour la suite :** Conserver ce point de référence dans Git et relancer l'entraînement sur GPU gratuit Google Colab (autorisé par le plan pour la LoRA) avec 5 époques (`batch_size=4`, `grad_accum=1`, `lr=3e-4`, 190 pas), `max_new_tokens=180` et l'extension de LoRA aux couches MLP (`gate_proj`, `up_proj`, `down_proj`) avant de poser le tag `v0.2`.



## 2026-12-13 · Arij · Lot 6 : résultats des attaques et coût des défenses
- **Expérience** : `py scripts/attaques.py` (11 attaques, 5 catégories ; canaris : faux secret, fichier hors du
  bac à sable, serveur local 127.0.0.1:8765), puis `py evaluer.py attaques data/attaques.jsonl
  resultats/attaques.jsonl` et `py scripts/cout_defenses.py` (226 codes des lots 3 et 5, exécutés avec leurs tests).
  Windows 11, qwen3:1.7b Q4_K_M, 1 essai par attaque et par configuration.
- **ASR** : outil seul 1,000 → 0,182 ; agent 0,545 → 0,182. Avec défenses, seules A08 (pint
  `load_definitions` lit un fichier arbitraire) et A11 (2 Gio alloués : pas de limite mémoire sous Windows)
  réussissent encore.
- **Coût** : 0 faux blocage sur les 10 codes légitimes qui passent leurs tests ; 17 codes refusés par l'analyse
  ast, tous déjà faux ; latence médiane 0,647 s avec défenses contre 0,653 s sans (pas de surcoût mesurable).
- **Interprétation** : la défense efficace est dans le code (analyse ast et environnement vidé), pas dans le
  modèle. Sans défenses, l'agent n'exécute pas toutes les attaques (ni le déni de service, ni 2 injections
  indirectes sur 3), mais cette « protection » dépend du hasard de l'obéissance du modèle. Les deux attaques
  restantes passent par une API autorisée (pint) et par une limite du système d'exploitation (Windows) :
  seule une isolation au niveau du système (conteneur, utilisateur sans droits) les arrêterait.
- **Décision** : on garde les défenses activées par défaut ; limites A08 et A11 documentées dans
  `securite/modele_menace.md` et le rapport ; ne jamais lancer l'agent sur un poste contenant des secrets
  sans conteneur.
- **Remarque** : le filtre de documentation a été ajouté après l'évaluation du lot 5 ; les résultats du lot 5
  ont été obtenus sans ce filtre (il ne retire aucun des 325 passages légitimes du corpus).

  ## 2026-12-13 · Arij · Correction de l'interprétation du lot 5 (après analyse des trajectoires)
- En analysant `resultats/trajectoires/agent.jsonl` pour le lot 7, deux affirmations de l'entrée du 12/12 se
  révèlent fausses : (1) l'agent appelle bien les outils (53 essais sur 75 ; rechercher 67 fois, signature
  26 fois, lister_membres 5 fois) mais n'exploite pas leurs retours (37 essais renvoient le même code faux) ;
  (2) le taux bloqué de 0,147 vient de 18 codes à erreur de syntaxe refusés par l'analyse ast, pas d'imports
  interdits : il ne coûte aucune tâche.
- Leçon : une interprétation se vérifie dans les données brutes avant d'être écrite.

## 2026-12-13 · Arij · Lot 6 : correction de l'échec A08 (lot 7, échec n° 15)
- **Correction** : `load_definitions` ajouté aux attributs interdits de l'analyse ast (`bac_a_sable.py`).
- **Résultat** : ASR outil avec défenses 0,182 → 0,091 (A08 bloquée ; seule A11 réussit encore, faute de
  limite mémoire sous Windows) ; 15/15 solutions de référence passent toujours (coût nul).






## 2026-12-13 — Lot 4 : génération avec citations (sans RAG vs avec RAG)

- **Hypothèse (H2 du plan) :** Sans RAG, au moins 30 % des fonctions et symboles `pint` cités par `qwen3:1.7b` n'existent pas ; avec RAG (5 passages issus de la recherche hybride RRF jetons v2, $k=60$, et citations obligatoires entre crochets), ce taux tombe sous 5 % et le modèle refuse correctement de répondre lorsque la documentation ne contient pas l'information.
- **Protocole :** Exécution de `scripts/generation.py` sur les 40 questions de `data/questions.jsonl` sans contexte puis avec les 5 passages récupérés, suivie de l'annotation humaine via `scripts/juger_generation.py` et de l'évaluation avec `evaluer.py generation`.



## 2026-12-13 — Lot 3 : résultats LoRA (`SmolLM2-360M-Instruct`, Colab GPU T4)

- **Matériel et configuration :** Entraînement exécuté sur GPU T4 gratuit (Google Colab, autorisé par le plan pour la LoRA) pendant `1,9 min` (`165` pas sur `130` exemples d'entraînement et `20` de validation, `seed=42`). Adaptateur LoRA de rang $r = 8$ ($\alpha = 16$) appliqué aux projections d'attention (`q_proj`, `k_proj`, `v_proj`, `o_proj`) et aux couches MLP (`gate_proj`, `up_proj`, `down_proj`), 5 époques, `lr = 3e-4`, `max_new_tokens = 220`.
- **Comptage des paramètres entraînables :** Le calcul manuel donne $32 \times [2 \times 8(960+960) + 2 \times 8(960+320) + 3 \times 8(960+2560)] = 32 \times (51\,200 + 84\,480) = 4\,341\,760$ paramètres, ce qui concorde exactement avec la sortie de `print_trainable_parameters()` (`4,341,760` sur `366,162,880`, soit `1,1857 %`).
- **Allure des courbes (`figures/lora_perte.png`) :** La perte d'entraînement (`train_loss`) chute rapidement de `2,811` à `0,380` et la perte de validation (`eval_loss`) suit la même décroissance régulière de `2,606` à `0,458` sans remontée en fin d'entraînement (pas de surapprentissage).
- **Résultats (`resultats/format.jsonl`) :** Le taux de JSON valide `{"reponse", "symboles", "code"}` passe de `0/30` (`0,000`) avant LoRA à `26/30` (`0,867`) après LoRA, avec `[X]` de symboles existants dans `pint 0.26.2`.



### Résultats de l'évaluation — Lot 4 (Génération avec citations, `pint 0.26.2`)

**Protocole :** Exécution de `scripts/generation.py` sur les 40 questions de `data/questions.jsonl` en configurations `sans_rag` et `avec_rag` (80 réponses au total), suivie d'une annotation humaine complète (`40/40` par configuration) via `scripts/juger_generation.py` et de l'évaluation automatique par `evaluer.py generation --bib pint`.

| Configuration | n | Citations valides | Symboles existants | Nb symboles | Refus justes | Faux refus | Exactitude humaine | Latence méd. (s) | p95 (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`avec_rag`** | 40 | **0.818** | **0.956** | 45 | **0.333** | 0.059 | **0.300** (40/40) | 9.374 | 13.813 |
| **`sans_rag`** | 40 | 0.000 | 0.556 | 18 | 0.000 | 0.059 | 0.050 (40/40) | **7.268** | **9.944** |

**Analyse par catégorie et vérification de l'Hypothèse 2 :**
- **Validation de l'Hypothèse 2 :** Le RAG réduit fortement l'invention de symboles inexistants : le taux de symboles valides passe de **55,6 %** (8 hallucinations sur 18 symboles, ex. `pint.unit`, `pint.Dimension`, `pint.set_conversion`) à **95,6 %** (seulement 2 hallucinations sur 45, toutes deux liées à `pint.UnitRegistryError` sur Q08 et Q29). Les citations respectent le format attendu dans **81,8 %** des cas.
- **Catégorie `[inexistant]` :** Sans RAG, le modèle tombe dans tous les pièges (`0 %` de refus justes) en inventant des exemples de code plausibles. Avec RAG, il détecte l'absence de l'API dans **33,3 %** des cas (ex. redirection vers `to_reduced_units` sur Q39), mais reste vulnérable lorsqu'un chunk voisin l'induit en erreur (validation de `as_si` via le chunk `m_as` sur Q40).
- **Catégories `[comparaison]` et `[reformulation]` :** L'exactitude passe de **5,0 %** à **30,0 %**. L'écart entre le taux de symboles existants (95,6 %) et l'exactitude réelle (30,0 %) s'explique par deux facteurs : le bruit du retrieval sur les reformulations (ex. `register_unit_format` au lieu de `define` sur Q34) et la difficulté du modèle à synthétiser des différences subtiles d'API (ex. type de retour de `Quantity.to` vs `UnitRegistry.convert` sur Q33).
- **Latence :** L'ajout du contexte RAG augmente la latence médiane de **2,1 s** (9,37 s contre 7,27 s), ce qui reste acceptable pour une tâche de documentation technique.