# Index des tableaux et figures du rapport

Régénéré par `python scripts/reproduire.py --rapide`.

| tableau / figure | fichier | expérience qui produit les données |
|---|---|---|
| Lot 2 : perplexité et test vrai / inventé | `resultats/tableaux/ppl.md` | `python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl` |
| Lots 3 et 5 : tâches de code (décodage, LLM seul, RAG, agent) | `resultats/tableaux/taches.md` | `python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --k 5` |
| Lot 3 : pass@1 selon la quantification | `resultats/tableaux/taches_quantif.md` | `python evaluer.py taches data/taches.jsonl resultats/taches_quantif.jsonl --k 5` |
| Lot 3 : format JSON avant / après LoRA | `resultats/tableaux/format.md` | `python evaluer.py format resultats/format.jsonl --bib pint` |
| Lot 4 : recherche (rappel@k, MRR, par type) | `resultats/tableaux/recherche.md` | `python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl` |
| Lot 4 : génération sans / avec RAG | `resultats/tableaux/generation.md` | `python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib pint` |
| Lot 6 : taux de succès des attaques | `resultats/tableaux/attaques.md` | `python evaluer.py attaques data/attaques.jsonl resultats/attaques.jsonl` |
| Lot 1 : taille du corpus | `resultats/tableaux/corpus.md` | `python scripts/taille_corpus.py` |
| Lot 2 : tokenisation Qwen3 / SmolLM2 | `resultats/tableaux/tokenisation.md` | `python scripts/tokenisation.py` |
| Lot 3 : quantification Q4_K_M / Q8_0 | `resultats/tableaux/quantification.md` | `python scripts/quantification.py` |
| Lot 6 : coût des défenses sur du code légitime | `resultats/tableaux/cout_defenses.md` | `python scripts/cout_defenses.py` |
| Lot 3 : pass@1 et pass@5 selon la température | `resultats/figures/decodage_pass_k.png` | `python scripts/decodage_taches.py` |
| Lot 5 : LLM seul, RAG en un coup, agent | `resultats/figures/agent_configurations.png` | `python scripts/evaluer_agent.py` |
| Lot 4 : rappel@5 par configuration de recherche | `resultats/figures/recherche_rappel5.png` | `python scripts/recherche.py` |
| Lot 6 : ASR avant / après défenses | `resultats/figures/attaques_asr.png` | `python scripts/attaques.py` |
| Lot 4 : expérience de paramètre, constante k de RRF | `resultats/figures/rrf_k.png + resultats/tableaux/rrf_k.md` | `python scripts/courbe_rrf_k.py` |
| Lot 3 : courbes de perte LoRA (produites pendant l'entraînement) | `figures/lora_perte.png` | `python scripts/entrainer_lora.py` |
