# Déclaration d'usage de l'IA

Une déclaration complète n'est jamais pénalisée. Une déclaration absente ou inexacte l'est.

| Outil (nom, version) | Pour quoi faire | Fichiers ou parties concernés | Ce que nous avons vérifié, corrigé ou rejeté |
|---|---|---|---|
<<<<<<< HEAD
| Claude (Anthropic, Claude Opus 5.5), 9/12 | Point sur l'état du projet, script de nettoyage du corpus, script de taille, script de contrôle des données, fiche de faits vérifiés | `scripts/construire_corpus.py`, `scripts/taille_corpus.py`, `scripts/verifier_donnees.py`, `data/SOURCES.md`, `data/faits_pint_verifies.md` | Relecture du code, exécution locale de tous les scripts, vérification de chaque fait sous `pint 0.26.2`. Deux erreurs détectées et corrigées (exemples 1 et 2). |
| Claude (Anthropic, Claude Opus 5.5), 10/12 – 11/12 | Modèle de rédaction des questions, commandes git et résolution de conflits, consignes PDF pour Yanis | `data/questions.jsonl` (format), `journal-decisions.md` (entrées restaurées après un conflit), consignes hors dépôt | Les questions et les tâches ont été écrites par nous (sauf les 9 `ia_relue`) ; chaque réponse a été exécutée sous `pint 0.26.2`. |
| Claude (Anthropic, Claude Opus 5.5), 12/12 – 13/12 | Écriture de scripts d'expérience et du code de l'assistant ; rédaction d'entrées du journal à partir de nos sorties ; analyse des échecs, modèle de menace  | `scripts/perplexite.py`, `scripts/quantification.py`, `scripts/recherche.py`, `scripts/courbe_rrf_k.py`, `scripts/evaluer_agent.py`, `scripts/attaques.py`, `scripts/cout_defenses.py`, `scripts/reproduire.py`, `scripts/generation.py`, `scripts/juger_generation.py`, `src/verifdoc/bac_a_sable.py`, `src/verifdoc/outils.py`, `src/verifdoc/agent.py`, `securite/modele_menace.md`, `rapport/analyse_echecs.md`, `journal-decisions.md` | Toutes les expériences ont été lancées par nous sur nos machines ; les chiffres ont été recontrôlés avec `evaluer.py` (0 désaccord au rejeu) ; l'exactitude des 80 réponses de génération a été jugée à la main par nous ; une interprétation erronée des résultats du lot 5 a été détectée et corrigée (exemple 4) ; les hypothèses viennent de notre plan. |
| Claude (Anthropic, Claude Opus 5.5), 13/12 – 14/12 | Rédaction du plan du rapport et mise en forme en LaTeX (texte de toutes les sections, tableaux, mise en forme, références), puis liste des corrections et coupes à faire | `rapport/` (sources LaTeX et `rapport.pdf`) | Rapport relu par nous deux, chaque chiffre vérifié dans `resultats/`, interprétations du décodage, de la LoRA et de la génération complétées par Yanis, passages corrigés et raccourcis par nous. |
=======
| Claude (Anthropic, Claude Opus 5.5), 9/12 | État du projet, script de nettoyage du corpus, script de taille, script de contrôle des données, fiche de faits vérifiés | `scripts/construire_corpus.py`, `scripts/taille_corpus.py`, `scripts/verifier_donnees.py`, `data/SOURCES.md`, `data/faits_pint_verifies.md` | Relecture complète du code, exécution locale de tous les scripts et vérification unitaire de chaque fait sous `pint 0.26.2`. |
>>>>>>> a26877b2ae1670ce6d755b5215f119e24c8188dc
| Gemini (Google), 10/12 – 13/12 | Aide à la reformulation de certains énoncés, structuration des entrées du journal de décisions et relecture rédactionnelle | `data/questions.jsonl` (9 questions `ia_relue`), `journal-decisions.md`, `rapport/` | Rejet des formulations contenant le nom de la méthode attendue (catégorie `reformulation`), vérification systématique de chaque réponse et assertion en exécution Python réelle. |

## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : **9 / 40 (22,5 %)** : `Q03`, `Q07`, `Q10`, `Q13`, `Q20`, `Q29`, `Q33`, `Q36`, `Q39` (en dessous du plafond de 25 %).
<<<<<<< HEAD
Les 31 autres questions et les 15 tâches ont été rédigées par le binôme à partir de la documentation officielle et de la fiche `data/faits_pint_verifies.md` (fiche produite avec l'aide de Claude, puis vérifiée fait par fait).

**Comment elles ont été relues :** chaque réponse attendue a été exécutée sous `pint 0.26.2` lors de la relecture croisée (Yanis a vérifié `Q01`–`Q20` et `T01`–`T08` ; Arij a vérifié `Q21`–`Q40` et `T09`–`T15`). Chaque tâche dispose d'une solution de référence (`data/solutions/`) validée avec ses tests par `scripts/verifier_donnees.py` (0 erreur).

## Aide rédaction du rapport
Les hypothèses viennent de notre plan (livrable 1). Les mesures ont été lancées par nous, et l'exactitude des réponses a été jugée par nous. Le plan du rapport et la mise en forme en LateX, l'analyse des échecs (`rapport/analyse_echecs.md`) a été rédigés avec Claude à partir de nos résultats et de notre journal. Nous les avons ensuite relus, vérifiés chiffre par chiffre, complétés (interprétations du décodage, de la LoRA et de la génération) et raccourcis. Gemini a servi à la relecture rédactionnelle de certaines parties.
=======
Les 31 autres questions et les 15 tâches ont été rédigées manuellement par le binôme à partir de la documentation officielle et de la fiche `data/faits_pint_verifies.md`.

**Comment elles ont été relues :** chaque réponse attendue a été exécutée dans un environnement Python 3.13 / `pint 0.26.2` neuf lors de la relecture croisée (Yanis a vérifié `Q01`–`Q20` et `T01`–`T08` ; Arij a vérifié `Q21`–`Q40` et `T09`–`T15`). Chaque tâche dispose d'une solution de référence isolée (`data/solutions/`) validée avec ses 3 assertions par `scripts/verifier_donnees.py` (`0 erreur`).

## Rédaction du rapport
Les hypothèses, analyses expérimentales, interprétations d'erreurs et recommandations techniques ont été conçues et rédigées par nous à partir des résultats mesurés dans `resultats/` et consignés dans `journal-decisions.md`. Une IA (Gemini) a uniquement été utilisée pour améliorer la clarté rédactionnelle, la mise en forme Markdown/LaTeX et la synthèse des tableaux de résultats des Lots 3 et 4, après relecture complète par les deux membres.
>>>>>>> a26877b2ae1670ce6d755b5215f119e24c8188dc

## Un exemple où l'IA s'est trompée
1. **Redéfinition d'une unité dans un registre partagé (exploration du 9/12) :** En explorant `pint`, l'assistant a redéfini `meter` dans le registre qu'il réutilisait ensuite. Toutes les mesures suivantes ont levé `RecursionError` (`to_compact`, `m_as`, `convert`…), ce qui aurait pu faire croire que ces méthodes étaient défaillantes. Erreur détectée par contradiction avec le guide utilisateur et corrigée en instanciant un `UnitRegistry()` neuf pour chaque test.
2. **Dédoublonnage du corpus sur le chemin interne au lieu du chemin public (9/12) :** La première version du nettoyage conservait `pint.UnitRegistry.Measurement` et supprimait `pint.Measurement` (le nom public importable). Erreur détectée en contrôlant la présence des symboles attendus par les questions du benchmark et corrigée en priorisant le chemin public le plus court.
<<<<<<< HEAD
3. **Confusion d'exception lors de la génération d'énoncés du Lot 1 (10/12) :** Lors de la vérification de `Q11` (appel d'une fonction décorée par `ureg.wraps(..., strict=True)` avec un nombre nu), l'assistant anticipait une `TypeError`. L'exécution réelle dans `pint 0.26.2` a montré que `pint` lève en réalité une `ValueError`, ce qui a été corrigé avant validation du benchmark.
4. **Mauvaise interprétation des résultats du lot 5 (12/12) :** Claude a d'abord affirmé que l'agent n'appelait presque jamais les outils et que le taux bloqué venait d'imports interdits. En relisant les trajectoires, nous avons constaté l'inverse : l'agent appelle les outils dans 53 essais sur 75 (`rechercher` 67 fois, `signature` 26 fois), et les refus du bac à sable viennent surtout d'erreurs de syntaxe. Corrigé dans une entrée dédiée du journal le 13/12 (« Correction de l'interprétation du lot 5 »).
=======
3. **Confusion d'exception lors de la génération d'énoncés du Lot 1 (10/12) :** Lors de la vérification de `Q11` (appel d'une fonction décorée par `ureg.wraps(..., strict=True)` avec un nombre nu), l'assistant anticipait une `TypeError`. L'exécution réelle dans `pint 0.26.2` a montré que `pint` lève en réalité une `ValueError`, ce qui a été corrigé avant validation du benchmark.
>>>>>>> a26877b2ae1670ce6d755b5215f119e24c8188dc
