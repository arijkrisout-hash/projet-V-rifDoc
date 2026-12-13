# Lot 3 : quantification Q4_K_M / Q8_0

Commande : `python scripts/quantification.py`

| modele | quantification | parametres | memoire_gio | memoire_poids_theorique_gio | debit_median_tokens_s | debit_prompt_median_tokens_s | latence_mediane_s | latence_p95_s | pass@1 |
|---|---|---|---|---|---|---|---|---|---|
| qwen3:1.7b | Q4_K_M | 2031739904 | 1.426 | 1.147 | 20.12 | 1986.92 | 5.004 | 8.148 | 0.0667 |
| qwen3:1.7b-q8_0 | Q8_0 | 2031739904 | 2.228 | 2.01 | 14.57 | 1468.1 | 6.615 | 12.433 | 0.08 |
