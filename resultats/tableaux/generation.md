# Lot 4 : génération sans / avec RAG

Commande : `python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib pint`

## Génération (bibliothèque : pint)

| config | n | citations valides | symboles existants | nb symboles | refus justes | faux refus | exactitude (humaine) | latence méd. (s) | p95 (s) |
|---|---|---|---|---|---|---|---|---|---|
| avec_rag | 40 | 0.818 | 0.956 | 45 | 0.333 | 0.059 | 0.300 (40 jugées) | 9.374 | 13.813 |
| sans_rag | 40 | 0.000 | 0.556 | 18 | 0.000 | 0.059 | 0.050 (40 jugées) | 7.268 | 9.944 |

## Symboles inventés (API qui n'existe pas)

| config | qid | symbole |
|---|---|---|
| avec_rag | Q08 | pint.UnitRegistryError |
| avec_rag | Q29 | pint.UnitRegistryError |
| sans_rag | Q08 | pint.exceptions.UnitNotFoundError |
| sans_rag | Q11 | pint.unit |
| sans_rag | Q18 | pint.Unit.m |
| sans_rag | Q27 | pint.unit |
| sans_rag | Q29 | pint.exceptions.UnitDefinitionError |
| sans_rag | Q30 | pint.Dimension |
| sans_rag | Q30 | pint.DimensionError |
| sans_rag | Q36 | pint.set_conversion |
