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

## 2026-12-10 — Lot 2 : Hypothèses avant la comparaison des tokenizers

<<<<<<< HEAD
## 2026-12-10 — Lot 3 : Hypothèses avant expériences (décodage et LoRA)

* **Périmètre (Lot 3 — partie Yanis) :**
  1. **Échantillonnage et décodage (`resultats/taches.jsonl`) :** Évaluation de `qwen3:1.7b` (via Ollama) sur les **15 tâches** de `data/taches.jsonl` à raison de **5 essais** par tâche et **4 températures** ($T \in \{0{,}0\,; 0{,}2\,; 0{,}5\,; 0{,}8\}$), soit 300 générations exécutées en bac à sable.
  2. **Spécialisation LoRA (`SmolLM2-360M-Instruct`) :** Entraînement d'un adaptateur LoRA (rang $r = 8$, séquences de 256 tokens) pour imposer la structure JSON du projet, évalué avant et après entraînement sur les **30 exemples de test**.

* **Hypothèses formulées avant mesure :**
  1. **Écart entre `pass@1` et `pass@5` selon la température :** À basse température ($T \in \{0{,}0\,; 0{,}2\}$), le décodage quasi déterministe maximisera `pass@1` en évitant les hallucinations de méthodes Pint, mais `pass@5` n'apportera qu'un gain marginal (< 5 points) faute de diversité entre les 5 tirages. À l'inverse, à température élevée ($T = 0{,}8$), la variété des propositions permettra de rattraper des erreurs de syntaxe ou d'import sur au moins un essai : **`pass@5` dépassera `pass@1` d'au moins 15 points**, malgré un léger recul de `pass@1`.
  2. **Fiabilité du format JSON après LoRA (`SmolLM2-360M-Instruct`) :** Avant entraînement, le modèle de base de 360M paramètres générera fréquemment du texte libre autour des accolades ou oubliera des champs obligatoires (> 30 % de sorties non parsables). Après fine-tuning LoRA, le taux de JSON syntaxiquement valide et conforme au schéma sur les 30 exemples de test progressera d'**au moins 35 points** (pour atteindre > 85 % de réussite), avec une courbe de perte décroissante dès la première époque.
=======
* **Contexte :** Comparaison des tokenizers de `Qwen/Qwen3-1.7B` et `HuggingFaceTB/SmolLM2-135M` sur trois types de textes (documentation Pint en anglais, questions en français, code Python) et estimation de l'empreinte d'un prompt RAG à 5 passages.
* **Hypothèses formulées avant mesure :**
  1. **Surcoût du français par rapport à l'anglais :** Les questions rédigées en français consommeront **entre 30 % et 40 % de tokens par mot de plus** que la documentation anglaise sur les deux modèles (en raison des accents et de la morphologie), avec un écart encore plus prononcé pour `SmolLM2-135M`, entraîné majoritairement sur de l'anglais.
  2. **Fragmentation du code Python, du `snake_case` et des unités :** Le code Python dépassera **3 tokens par mot** (environ le double de la prose anglaise), et `SmolLM2-135M` découpera fortement les longs identifiants en `snake_case` (comme `autoconvert_offset_to_baseunit`) ainsi que les symboles d'unités composées (`m/s²`, `°C`, `µm`), ce qui risque d'augmenter le coût de génération sur les tâches de code.
  3. **Budget contexte d'un prompt RAG à 5 passages :** En empilant 5 passages longs de documentation (au 90e centile), le prompt complet dépassera **1 500 tokens** (plus de 35 % d'une fenêtre Ollama standard de `4096` tokens), ce qui obligerait à filtrer ou tronquer les passages avant génération.
>>>>>>> 7e9714f7fdcf943223d4d638b6068ab3bbdb8975
