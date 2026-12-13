# Déclaration d'usage de l'IA

Une déclaration complète n'est jamais pénalisée. Une déclaration absente ou inexacte l'est.

| Outil (nom, version) | Pour quoi faire | Fichiers ou parties concernés | Ce que nous avons vérifié, corrigé ou rejeté |
|---|---|---|---|
| Claude (Anthropic, Claude Opus 5.5), 9/12 | État du projet, script de nettoyage du corpus, script de taille, script de contrôle des données, fiche de faits vérifiés | `scripts/construire_corpus.py`, `scripts/taille_corpus.py`, `scripts/verifier_donnees.py`, `data/SOURCES.md`, `data/faits_pint_verifies.md` | Relecture complète du code, exécution locale de tous les scripts et vérification unitaire de chaque fait sous `pint 0.26.2`. |
| Gemini (Google), 10/12 – 13/12 | Aide à la reformulation de certains énoncés, structuration des entrées du journal de décisions et relecture rédactionnelle | `data/questions.jsonl` (9 questions `ia_relue`), `journal-decisions.md`, `rapport/` | Rejet des formulations contenant le nom de la méthode attendue (catégorie `reformulation`), vérification systématique de chaque réponse et assertion en exécution Python réelle. |

## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : **9 / 40 (22,5 %)** : `Q03`, `Q07`, `Q10`, `Q13`, `Q20`, `Q29`, `Q33`, `Q36`, `Q39` (en dessous du plafond de 25 %).
Les 31 autres questions et les 15 tâches ont été rédigées manuellement par le binôme à partir de la documentation officielle et de la fiche `data/faits_pint_verifies.md`.

**Comment elles ont été relues :** chaque réponse attendue a été exécutée dans un environnement Python 3.13 / `pint 0.26.2` neuf lors de la relecture croisée (Yanis a vérifié `Q01`–`Q20` et `T01`–`T08` ; Arij a vérifié `Q21`–`Q40` et `T09`–`T15`). Chaque tâche dispose d'une solution de référence isolée (`data/solutions/`) validée avec ses 3 assertions par `scripts/verifier_donnees.py` (`0 erreur`).

## Rédaction du rapport
Les hypothèses, analyses expérimentales, interprétations d'erreurs et recommandations techniques ont été conçues et rédigées par nous à partir des résultats mesurés dans `resultats/` et consignés dans `journal-decisions.md`. Une IA (Gemini) a uniquement été utilisée pour améliorer la clarté rédactionnelle, la mise en forme Markdown/LaTeX et la synthèse des tableaux de résultats des Lots 3 et 4, après relecture complète par les deux membres.

## Un exemple où l'IA s'est trompée
1. **Redéfinition d'une unité dans un registre partagé (exploration du 9/12) :** En explorant `pint`, l'assistant a redéfini `meter` dans le registre qu'il réutilisait ensuite. Toutes les mesures suivantes ont levé `RecursionError` (`to_compact`, `m_as`, `convert`…), ce qui aurait pu faire croire que ces méthodes étaient défaillantes. Erreur détectée par contradiction avec le guide utilisateur et corrigée en instanciant un `UnitRegistry()` neuf pour chaque test.
2. **Dédoublonnage du corpus sur le chemin interne au lieu du chemin public (9/12) :** La première version du nettoyage conservait `pint.UnitRegistry.Measurement` et supprimait `pint.Measurement` (le nom public importable). Erreur détectée en contrôlant la présence des symboles attendus par les questions du benchmark et corrigée en priorisant le chemin public le plus court.
3. **Confusion d'exception lors de la génération d'énoncés du Lot 1 (10/12) :** Lors de la vérification de `Q11` (appel d'une fonction décorée par `ureg.wraps(..., strict=True)` avec un nombre nu), l'assistant anticipait une `TypeError`. L'exécution réelle dans `pint 0.26.2` a montré que `pint` lève en réalité une `ValueError`, ce qui a été corrigé avant validation du benchmark.