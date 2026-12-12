"""Lot 4 : expérience de paramètre, constante k de la fusion RRF (courbe).

    python scripts/recherche.py --rrf-k 1 10 60 200 --sortie resultats/recherche_rrfk.jsonl
    python scripts/courbe_rrf_k.py

Lit resultats/recherche_rrfk.jsonl (configs rrf_<découpage>_rrfk<k>), calcule rappel@1, rappel@5 et MRR
par valeur de k avec la même règle de pertinence que evaluer.py, écrit le tableau dans
resultats/tableaux/rrf_k.md et la courbe dans resultats/figures/rrf_k.png.
BM25 et e5 seuls sont tracés en pointillés comme repères (configs bm25_* et dense_* du même fichier).
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from evaluer import est_pertinent  # noqa: E402  (même règle de pertinence que le correcteur)


def lire_jsonl(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", default="data/questions.jsonl")
    ap.add_argument("--resultats", default="resultats/recherche_rrfk.jsonl")
    ap.add_argument("--decoupage", default="symbole")
    ap.add_argument("--figure", default="resultats/figures/rrf_k.png")
    ap.add_argument("--tableau", default="resultats/tableaux/rrf_k.md")
    a = ap.parse_args()

    qs = {q["id"]: q for q in lire_jsonl(a.questions) if q.get("preuves")}
    rangs = defaultdict(list)
    for r in lire_jsonl(a.resultats):
        if r["qid"] not in qs or f"_{a.decoupage}" not in r["config"]:
            continue
        q = qs[r["qid"]]
        rang = next((i for i, p in enumerate(r["passages"], 1)
                     if any(est_pertinent(p, pr) for pr in q["preuves"])), None)
        rangs[r["config"]].append(rang)

    def mesures(v):
        n = len(v)
        return (sum(x == 1 for x in v) / n, sum(bool(x) and x <= 5 for x in v) / n,
                sum(1 / x for x in v if x) / n, n)

    points = []
    for conf, v in rangs.items():
        m = re.search(r"_rrfk(\d+)$", conf)
        if m:
            points.append((int(m.group(1)),) + mesures(v))
    points.sort()
    if not points:
        sys.exit("aucune config rrf_*_rrfk<k> : lancer recherche.py avec plusieurs valeurs de --rrf-k")
    reperes = {nom: mesures(v) for nom, v in rangs.items() if nom.startswith(("bm25_", "dense_"))}

    lignes = ["| k | n | rappel@1 | rappel@5 | MRR |", "|---|---|---|---|---|"]
    lignes += [f"| {k} | {n} | {r1:.3f} | {r5:.3f} | {mrr:.3f} |" for k, r1, r5, mrr, n in points]
    lignes += [f"| {nom} (repère) | {n} | {r1:.3f} | {r5:.3f} | {mrr:.3f} |" for nom, (r1, r5, mrr, n) in sorted(reperes.items())]
    texte = "\n".join(lignes)
    print(texte)
    os.makedirs(os.path.dirname(a.tableau), exist_ok=True)
    with open(a.tableau, "w", encoding="utf-8") as f:
        f.write(f"# Expérience de paramètre : constante k de RRF (découpage {a.decoupage})\n\n{texte}\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = [p[0] for p in points]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(ks, [p[2] for p in points], marker="o", label="RRF : rappel@5")
    ax.plot(ks, [p[3] for p in points], marker="s", label="RRF : MRR")
    for (nom, (r1, r5, mrr, n)), style in zip(sorted(reperes.items()), ["--", ":"]):
        ax.axhline(r5, linestyle=style, color="grey", linewidth=1)
        ax.annotate(f"{nom.split('_')[0]} seul : rappel@5", (ks[0], r5), textcoords="offset points",
                    xytext=(2, 3), fontsize=8, color="grey")
    ax.set_xscale("log")
    ax.set_xticks(ks)
    ax.set_xticklabels([str(k) for k in ks])
    ax.set_xlabel("constante k de RRF (échelle log)")
    ax.set_ylabel("score")
    ax.set_ylim(0, 1)
    ax.set_title(f"Fusion RRF BM25 + e5 selon k ({len(qs)} questions, découpage {a.decoupage})")
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    os.makedirs(os.path.dirname(a.figure), exist_ok=True)
    fig.savefig(a.figure, dpi=150)
    print(f"-> {a.tableau}, {a.figure}")


if __name__ == "__main__":
    main()
