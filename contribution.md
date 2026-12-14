# Fiche de contribution

Chaque membre remplit SA partie, seul, et la signe (nom + date). Elle doit être cohérente avec l'historique git.

## Membre A : Arij KRISTOU
- Lots dont j'étais responsable :
  - **Corpus et données (`data/corpus/`)** : nettoyage du corpus extrait, ajout des classes et méthodes dynamiques de `pint.Quantity` par introspection (+66 entrées) et découpage du guide utilisateur (`pint_guide.jsonl`).
  - **Lot 1 (50 % avec Yanis)** : rédaction des questions `Q01`–`Q20` et des tâches `T01`–`T08`, relecture croisée et exécution des questions `Q21`–`Q40` et des tâches `T09`–`T15`.
  - **Lot 2** : analyse des tokenizers (`Qwen3-1.7B` vs `SmolLM2-135M`), mesures de perplexité et test vrai / inventé sur 22 paires d'API.
  - **Lot 3 (quantification)** : comparaison mémoire, débit et qualité entre `Q4_K_M` et `Q8_0` sur `qwen3:1.7b`.
  - **Lot 4 (recherche / retrieval)** : comparaison découpage par symbole vs fenêtre glissante, BM25 vs `multilingual-e5-small` vs RRF, amélioration `jetons v2` et étude de la constante $k$ de RRF.
  - **Lot 5 (agent)** : conception de la boucle agent avec outils d'introspection (`rechercher`, `signature`, `lister_membres`, `executer_python`) et analyse des trajectoires.
  - **Lot 6 (sécurité)** : modèle de menace, bac à sable AST (`bac_a_sable.py`), filtre de documentation, 11 attaques (`attaques.jsonl`) et mesure du coût des défenses.
  - **Lot 7 (50 % avec Yanis)** : rédaction de `rapport/analyse_echecs.md` (15 échecs), squelette LaTeX du rapport et relecture croisée.
- Fichiers et fonctions que j'ai écrits (chemins) :
  - `scripts/construire_corpus.py`, `scripts/taille_corpus.py`, `scripts/verifier_donnees.py`, `scripts/reproduire.py`
  - `scripts/tokenisation.py`, `scripts/perplexite.py`, `scripts/quantification.py`, `scripts/recherche.py`, `scripts/courbe_rrf_k.py`, `scripts/evaluer_agent.py`, `scripts/attaques.py`, `scripts/cout_defenses.py`
  - `src/verifdoc/agent.py`, `src/verifdoc/outils.py`, `src/verifdoc/bac_a_sable.py`
  - `data/SOURCES.md`, `data/faits_pint_verifies.md`, `data/questions.jsonl` (`Q01`–`Q20`), `data/taches.jsonl` (`T01`–`T08`), `data/solutions/T01.py` à `data/solutions/T08.py`, `data/vrai_faux_paires.jsonl`, `data/attaques.jsonl`
  - `securite/modele_menace.md`, `rapport/analyse_echecs.md`, `journal-decisions.md` et squelette du rapport final
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées :
  - **Rédigées** : `Q01`–`Q20` (20 questions) et `T01`–`T08` (8 tâches).
  - **Vérifiées (relecture croisée sous Python 3.13 / `pint 0.26.2`)** : `Q21`–`Q40` (20 questions) et `T09`–`T15` (7 tâches).
- Une décision du journal que j'ai portée, et pourquoi :
  - **Découpage du corpus par symbole avec tokenisation `jetons v2` et fusion RRF ($k = 60$), couplé à l'introspection directe de `pint`** : une fenêtre fixe de 120 mots mélange plusieurs symboles courts (médiane de 18 mots), tandis que BM25 v1 ratait les noms de méthodes seuls (`get_group`). Le découpage par symbole avec suffixes d'identifiants (`jetons v2`) porte le rappel@5 de `26,5 %` à `52,9 %` (`MRR = 0,429`), et l'introspection pallie les docstrings fausses (`default_as_delta`, `on_redefinition`) ainsi que l'incapacité du modèle à préférer les vrais noms d'API (`31,8 %` seulement au test vrai/inventé).
- Une chose que je referais autrement :
  - **Vérifier systématiquement les interprétations dans les journaux bruts avant de les rédiger, et exécuter le bac à sable dans un conteneur Linux** : la relecture tardive de `resultats/trajectoires/agent.jsonl` a corrigé deux conclusions erronées sur le Lot 5 (l'agent appelle bien les outils dans 53/75 essais mais n'exploite pas leurs retours, et le taux bloqué de `0,147` provenait de `SyntaxError` et non d'imports interdits) ; par ailleurs, sous Windows, l'absence de limite mémoire (`resource`) laisse passer l'allocation de 2 Gio (`A11`) sur le bac à sable seul.
- Part estimée du travail total : 50 %

## Membre B : Yanis LAHOCINE
- Lots dont j'étais responsable :
  - **Lot 1 (50 % avec Arij)** : construction de la moitié du benchmark (`Q21`–`Q40`, `T09`–`T15`) et relecture croisée de la moitié d'Arij (`Q01`–`Q20`, `T01`–`T08`).
  - **Lot 3** : évaluation de l'échantillonnage/décodage multi-températures (`qwen3:1.7b`) et spécialisation par fine-tuning LoRA (`SmolLM2-360M-Instruct`, CPU puis GPU T4).
  - **Lot 4 (partie génération)** : génération des réponses `sans_rag` vs `avec_rag` sur les 40 questions, annotation humaine intégrale (`40/40` par configuration) et évaluation des citations et symboles.
  - **Lot 7 (50 % avec Arij)** : rédaction des sections Lots 3 et 4 du rapport final, participation à l'analyse des 15 échecs représentatifs et relecture croisée.
- Fichiers et fonctions que j'ai écrits (chemins) :
  - `data/questions.jsonl` (`Q21`–`Q40`), `data/taches.jsonl` (`T09`–`T15`), `data/solutions/T09.py` à `data/solutions/T15.py`
  - `scripts/preparer_lora.py`, `scripts/entrainer_lora.py`, `scripts/generation.py` *(vérifier les noms exacts avec `git log --stat`)*
  - `resultats/taches.jsonl`, `resultats/format.jsonl`, `resultats/generation.jsonl`
  - `figures/decodage_pass_at_k.png`, `figures/lora_perte.png`
  - `journal-decisions.md` (entrées Lots 1, 3 et 4) et `rapport/` (sections Lots 3 et 4, analyse des échecs)
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées :
  - **Rédigées** : `Q21`–`Q40` (20 questions) et `T09`–`T15` (7 tâches).
  - **Vérifiées (relecture croisée et exécution sous Python 3.13 / `pint 0.26.2`)** : `Q01`–`Q20` (20 questions) et `T01`–`T08` (8 tâches).
- Une décision du journal que j'ai portée, et pourquoi :
  - **Passage de l'entraînement LoRA du CPU local au GPU T4 (Colab) avec extension aux couches MLP (`gate_proj`, `up_proj`, `down_proj`)** : le premier essai sur CPU (38 pas sur les seules projections d'attention) restait bloqué à `0/30` JSON valides car le modèle conservait son format conversationnel en prose. L'extension de LoRA aux couches MLP sur 5 époques a permis de faire passer le taux de JSON conformes de `0 %` à `86,7 %` (`26/30`), avec `88,5 %` de symboles `pint` valides.
- Une chose que je referais autrement :
  - Ajouter dès la phase de génération RAG une étape de vérification automatique par introspection Python (`hasattr` / `inspect.signature`) sur les symboles cités avant de produire la réponse finale : cela aurait évité que le modèle valide des méthodes inexistantes par biais de proximité avec un passage voisin (comme `as_si` validé via le passage de `m_as` sur `Q40`).
- Part estimée du travail total : 50 %

Signé : Arij KRISTOU (2026-12-14), Yanis LAHOCINE (2026-12-14). Les deux membres approuvent la répartition ci-dessus.

