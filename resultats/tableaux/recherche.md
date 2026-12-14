# Lot 4 : recherche (rappel@k, MRR, par type)

Commande : `python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl`

## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre | 34 | 0.029 | 0.088 | 0.176 | 0.056 |
| bm25_fenetre_jetonsv2 | 34 | 0.029 | 0.088 | 0.235 | 0.061 |
| bm25_symbole | 34 | 0.088 | 0.206 | 0.382 | 0.143 |
| bm25_symbole_jetonsv2 | 34 | 0.147 | 0.324 | 0.412 | 0.211 |
| dense_fenetre | 34 | 0.118 | 0.265 | 0.353 | 0.180 |
| dense_fenetre_jetonsv2 | 34 | 0.118 | 0.265 | 0.353 | 0.180 |
| dense_symbole | 34 | 0.265 | 0.471 | 0.676 | 0.368 |
| dense_symbole_jetonsv2 | 34 | 0.265 | 0.471 | 0.676 | 0.368 |
| rrf_fenetre | 34 | 0.147 | 0.265 | 0.412 | 0.201 |
| rrf_fenetre_jetonsv2 | 34 | 0.176 | 0.265 | 0.382 | 0.229 |
| rrf_symbole | 34 | 0.294 | 0.529 | 0.588 | 0.382 |
| rrf_symbole_jetonsv2 | 34 | 0.353 | 0.529 | 0.618 | 0.429 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| bm25_fenetre | 0.000 | 0.000 | 0.000 | 0.286 | 0.143 |
| bm25_fenetre_jetonsv2 | 0.000 | 0.000 | 0.000 | 0.286 | 0.143 |
| bm25_symbole | 0.167 | 0.143 | 0.000 | 0.571 | 0.143 |
| bm25_symbole_jetonsv2 | 0.333 | 0.286 | 0.000 | 0.857 | 0.143 |
| dense_fenetre | 0.667 | 0.000 | 0.143 | 0.429 | 0.143 |
| dense_fenetre_jetonsv2 | 0.667 | 0.000 | 0.143 | 0.429 | 0.143 |
| dense_symbole | 0.500 | 0.429 | 0.429 | 0.857 | 0.143 |
| dense_symbole_jetonsv2 | 0.500 | 0.429 | 0.429 | 0.857 | 0.143 |
| rrf_fenetre | 0.333 | 0.143 | 0.286 | 0.429 | 0.143 |
| rrf_fenetre_jetonsv2 | 0.333 | 0.143 | 0.286 | 0.429 | 0.143 |
| rrf_symbole | 0.667 | 0.571 | 0.429 | 0.857 | 0.143 |
| rrf_symbole_jetonsv2 | 0.667 | 0.571 | 0.429 | 0.857 | 0.143 |
