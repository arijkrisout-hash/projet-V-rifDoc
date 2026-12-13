# Lot 2 : perplexité et test vrai / inventé

Commande : `python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl`

## Perplexité par modèle et catégorie de texte (log naturel)

| modèle | catégorie | tokens | NLL moy. (nats/token) | perplexité |
|---|---|---|---|---|
| HuggingFaceTB/SmolLM2-135M | code | 5988 | 1.929 | 6.884 |
| HuggingFaceTB/SmolLM2-135M | docstrings | 5988 | 2.479 | 11.932 |
| HuggingFaceTB/SmolLM2-135M | francais | 5988 | 2.108 | 8.232 |

## Le modèle préfère-t-il le vrai nom d'API au nom inventé ?

| modèle | paires | taux vrai > inventé |
|---|---|---|
| HuggingFaceTB/SmolLM2-135M | 22 | 0.318 |
