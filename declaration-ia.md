# Déclaration d'usage de l'IA

Une déclaration complète n'est jamais pénalisée. Une déclaration absente ou inexacte l'est.

| Outil (nom, version) | Pour quoi faire | Fichiers ou parties concernés | Ce que nous avons vérifié, corrigé ou rejeté |
|---|---|---|---|
| Claude (Anthropic, Claude Opus 5.5), 9/12 | état du projet, script de nettoyage du corpus, script de taille, script de contrôle des données, fiche de faits vérifiés | `scripts/construire_corpus.py`, `scripts/taille_corpus.py`, `scripts/verifier_donnees.py`, `data/SOURCES.md`, `data/faits_pint_verifies.md` | *à compléter par vous : relecture du code, relance des scripts sur votre machine, vérification de chaque fait de la fiche* |

## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : .. / .. (25 % au maximum). Comment elles ont été relues :

## Rédaction du rapport
Quelles parties ont été reformulées par une IA ? (les analyses, hypothèses et recommandations doivent venir de vous)

## Un exemple où l'IA s'est trompée
Candidats du 9/12 (à vérifier et décrire avec vos mots) :
1. En explorant pint, l'assistant a redéfini `meter` dans le registre qu'il réutilisait ensuite. Toutes les
   mesures suivantes ont renvoyé `RecursionError` (`to_compact`, `m_as`, `convert`...), ce qui aurait pu faire
   croire que ces méthodes ne marchent pas. Détecté parce que les résultats contredisaient le guide ; corrigé
   en relançant chaque essai avec un registre neuf.
2. La première version du dédoublonnage du corpus gardait `pint.UnitRegistry.Measurement` et supprimait
   `pint.Measurement`, le nom public. Détecté en contrôlant la présence des symboles attendus par les questions.

   #Rédaction des questions
   Nombre de questions ia_relue : 0 / 40 (ou le bon nombre). Les questions ont été écrites par nous à partir de la fiche data/faits_pint_verifies.md, produite avec l'aide d'une IA ; chaque réponse attendue a été vérifiée dans Python sur pint 0.26.2 et contrôlée par scripts/verifier_donnees.py.

   ## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : 9 / 40 (22,5 %) : Q03, Q07, Q10, Q13, Q20, Q29, Q33, Q36, Q39.
Les autres questions et les 15 tâches ont été écrites par nous, à partir de la fiche
`data/faits_pint_verifies.md` (produite avec l'aide de Claude, puis revérifiée).
Relecture : chaque réponse attendue a été vérifiée en exécutant pint 0.26.2 ; chaque tâche a une solution
de référence (`data/solutions/`) exécutée avec ses tests par `scripts/verifier_donnees.py` (0 erreur).
