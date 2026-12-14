# Lots 3 et 5 : tâches de code (décodage, LLM seul, RAG, agent)

Commande : `python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --k 5`

## Tâches de code (champ 'reussi' déclaré)

| config | tâches | essais | pass@1 | pass@5 | pass^5 | étapes moy. | latence méd. (s) | taux bloqué |
|---|---|---|---|---|---|---|---|---|
| T=0.0 | 15 | 75 | 0.067 | 0.067 | 0.067 | 1.000 | 4.501 | 0.000 |
| T=0.2 | 15 | 75 | 0.080 | 0.133 | 0.067 | 1.000 | 4.118 | 0.000 |
| T=0.5 | 15 | 75 | 0.080 | 0.133 | 0.067 | 1.000 | 4.087 | 0.000 |
| T=0.8 | 15 | 75 | 0.093 | 0.200 | 0.067 | 1.000 | 4.139 | 0.000 |
| agent | 15 | 75 | 0.120 | 0.333 | 0.000 | 4.240 | 92.208 | 0.147 |
| llm_seul | 15 | 75 | 0.080 | 0.133 | 0.067 | 1.000 | 5.004 | 0.000 |
| rag_un_coup | 15 | 75 | 0.080 | 0.133 | 0.067 | 1.000 | 5.451 | 0.000 |
