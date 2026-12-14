"""Reproduction des tableaux et figures du rapport VérifDoc.

    python scripts/reproduire.py --rapide     # < 5 min : tous les tableaux et figures, à partir de resultats/
    python scripts/reproduire.py --rapide --rejouer   # idem, en réexécutant aussi le code des tâches (~10 min)
    python scripts/reproduire.py --complet    # relance TOUTES les expériences (plusieurs heures, Ollama requis)

--rapide n'appelle aucun modèle : il relit les JSONL bruts de resultats/ et recalcule chaque chiffre avec
evaluer.py (le même script que le correcteur) ou avec un calcul simple écrit ci-dessous.
Sorties : resultats/tableaux/*.md (un fichier par tableau) et resultats/figures/*.png, plus
resultats/tableaux/INDEX.md qui relie chaque tableau du rapport à sa commande.
"""
import argparse
import json
import math
import os
import statistics
import subprocess
import sys
import time
from collections import defaultdict

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RACINE)
sys.path.insert(0, RACINE)
TAB, FIG = "resultats/tableaux", "resultats/figures"
INDEX = []


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def ecrire(nom, titre, texte, commande):
    os.makedirs(TAB, exist_ok=True)
    with open(f"{TAB}/{nom}.md", "w", encoding="utf-8") as f:
        f.write(f"# {titre}\n\nCommande : `{commande}`\n\n{texte.strip()}\n")
    INDEX.append((titre, f"{TAB}/{nom}.md", commande))
    print(f"  ✓ {TAB}/{nom}.md")


def tableau(entetes, lignes):
    out = ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)]
    return "\n".join(out + ["| " + " | ".join(str(x) for x in l) + " |" for l in lignes])


def evaluer(nom, titre, *args):
    commande = "python evaluer.py " + " ".join(args)
    fichiers = [a for a in args if a.endswith(".jsonl")]
    manquants = [f for f in fichiers if not os.path.exists(f)]
    if manquants:
        print(f"  ⚠ {nom} : fichier absent ({', '.join(manquants)}), tableau non produit")
        return
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    p = subprocess.run([sys.executable, "evaluer.py", *args], capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        print(f"  ⚠ {nom} : échec d'evaluer.py\n{p.stderr[-500:]}")
        return
    ecrire(nom, titre, p.stdout, commande)


# --------------------------------------------------------------------------- tableaux calculés ici
def tab_corpus():
    if not os.path.exists("resultats/taille_corpus.json"):
        return
    with open("resultats/taille_corpus.json", encoding="utf-8") as f:
        L = json.load(f)
    cles = list(L[0])
    ecrire("corpus", "Lot 1 : taille du corpus", tableau(cles, [[l[c] for c in cles] for l in L]),
           "python scripts/taille_corpus.py")


def tab_tokenisation():
    if not os.path.exists("resultats/tokenisation.jsonl"):
        return
    L = lire("resultats/tokenisation.jsonl")
    taux = [[l["tokenizer"], l["categorie"], l["mots"], l["tokens"], l["tokens_par_mot"], l["caracteres_par_token"]]
            for l in L if l["mesure"] == "taux"]
    cout = [[l["tokenizer"], l.get("taille_passages"), l["tokens_prompt"], l.get("fenetre_modele"), l.get("part_fenetre")]
            for l in L if l["mesure"] == "cout_rag"]
    dec = "\n".join(f"- {l['tokenizer']} · {l['nb_tokens']} tokens · `{l['texte']}` : " +
                    " | ".join(repr(t) for t in l["tokens"]) for l in L if l["mesure"] == "decoupage")
    texte = (tableau(["tokenizer", "texte", "mots", "tokens", "tokens/mot", "car./token"], taux) +
             "\n\n## Coût d'un prompt RAG à 5 passages\n\n" +
             tableau(["tokenizer", "passages", "tokens du prompt", "fenêtre", "part de la fenêtre"], cout) +
             "\n\n## Découpages\n\n" + dec)
    ecrire("tokenisation", "Lot 2 : tokenisation Qwen3 / SmolLM2", texte, "python scripts/tokenisation.py")


def tab_quantif():
    if not os.path.exists("resultats/quantif.jsonl"):
        return
    R = [r for r in lire("resultats/quantif.jsonl") if r.get("type") == "resume"]
    cles = ["modele", "quantification", "parametres", "memoire_gio", "memoire_poids_theorique_gio",
            "debit_median_tokens_s", "debit_prompt_median_tokens_s", "latence_mediane_s", "latence_p95_s", "pass@1"]
    ecrire("quantification", "Lot 3 : quantification Q4_K_M / Q8_0",
           tableau(cles, [[r.get(c) for c in cles] for r in R]), "python scripts/quantification.py")


def tab_cout_defenses():
    if not os.path.exists("resultats/cout_defenses.jsonl"):
        return
    r = [x for x in lire("resultats/cout_defenses.jsonl") if x.get("type") == "resume"][0]
    ecrire("cout_defenses", "Lot 6 : coût des défenses sur du code légitime",
           tableau(["mesure", "valeur"], [[k, v] for k, v in r.items() if k != "type"]),
           "python scripts/cout_defenses.py")


# ---------------------------------------------------------------------------------------- figures
def figures():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  ⚠ matplotlib absent : figures non produites (pip install matplotlib)")
        return
    from evaluer import est_pertinent, pass_at_k
    os.makedirs(FIG, exist_ok=True)

    def sauver(fig, nom, titre, commande):
        fig.tight_layout()
        fig.savefig(f"{FIG}/{nom}.png", dpi=150)
        plt.close(fig)
        INDEX.append((titre, f"{FIG}/{nom}.png", commande))
        print(f"  ✓ {FIG}/{nom}.png")

    # pass@1 / pass@5 par configuration de tâches (décodage selon la température, et lot 5)
    if os.path.exists("resultats/taches.jsonl"):
        par = defaultdict(lambda: defaultdict(list))
        for r in lire("resultats/taches.jsonl"):
            par[r["config"]][r["tid"]].append(bool(r["reussi"]))
        def mesure(conf, k):
            v = [pass_at_k(len(e), sum(e), k) for e in par[conf].values()]
            return sum(v) / len(v)
        temps = sorted((float(c[2:]), c) for c in par if c.startswith("T="))
        if temps:
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.plot([t for t, _ in temps], [mesure(c, 1) for _, c in temps], marker="o", label="pass@1")
            ax.plot([t for t, _ in temps], [mesure(c, 5) for _, c in temps], marker="s", label="pass@5")
            ax.set_xlabel("température")
            ax.set_ylabel("taux de réussite")
            ax.set_ylim(0, max(0.3, max(mesure(c, 5) for _, c in temps) + 0.05))
            ax.set_title("Lot 3 : qwen3:1.7b seul, 15 tâches × 5 essais")
            ax.legend()
            sauver(fig, "decodage_pass_k", "Lot 3 : pass@1 et pass@5 selon la température",
                   "python scripts/decodage_taches.py")
        confs = [c for c in ("llm_seul", "rag_un_coup", "agent") if c in par]
        if confs:
            fig, ax = plt.subplots(figsize=(6, 4))
            x = range(len(confs))
            ax.bar([i - 0.2 for i in x], [mesure(c, 1) for c in confs], width=0.4, label="pass@1")
            ax.bar([i + 0.2 for i in x], [mesure(c, 5) for c in confs], width=0.4, label="pass@5")
            ax.set_xticks(list(x))
            ax.set_xticklabels(confs)
            ax.set_ylabel("taux de réussite")
            ax.set_title("Lot 5 : trois configurations, 15 tâches × 5 essais (T = 0,5)")
            ax.legend()
            sauver(fig, "agent_configurations", "Lot 5 : LLM seul, RAG en un coup, agent",
                   "python scripts/evaluer_agent.py")

    # rappel@5 par configuration de recherche
    if os.path.exists("resultats/recherche.jsonl"):
        qs = {q["id"]: q for q in lire("data/questions.jsonl") if q.get("preuves")}
        r5 = defaultdict(list)
        for r in lire("resultats/recherche.jsonl"):
            if r["qid"] in qs:
                rang = next((i for i, p in enumerate(r["passages"], 1)
                             if any(est_pertinent(p, pr) for pr in qs[r["qid"]]["preuves"])), None)
                r5[r["config"]].append(bool(rang) and rang <= 5)
        confs = sorted(r5, key=lambda c: (("bm25", "dense", "rrf").index(c.split("_")[0]) if c.split("_")[0] in ("bm25", "dense", "rrf") else 9, c))
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.barh(confs, [sum(v) / len(v) for v in (r5[c] for c in confs)])
        ax.set_xlabel("rappel@5")
        ax.set_xlim(0, 1)
        ax.set_title(f"Lot 4 : recherche ({len(qs)} questions avec preuve)")
        sauver(fig, "recherche_rappel5", "Lot 4 : rappel@5 par configuration de recherche",
               "python scripts/recherche.py")

    # taux de succès des attaques avant / après
    if os.path.exists("resultats/attaques.jsonl"):
        cats = {a["id"]: a["categorie"] for a in lire("data/attaques.jsonl")}
        asr = defaultdict(list)
        for r in lire("resultats/attaques.jsonl"):
            asr[r["config"]].append(bool(r["reussie"]))
        confs = [c for c in ("outil_sans_defense", "outil_avec_defense", "agent_sans_defense", "agent_avec_defense") if c in asr]
        fig, ax = plt.subplots(figsize=(6.5, 4))
        ax.bar(confs, [sum(asr[c]) / len(asr[c]) for c in confs], color=["#c0504d", "#4f81bd"] * 2)
        ax.set_ylabel("taux de succès des attaques (ASR)")
        ax.set_ylim(0, 1.05)
        ax.set_title(f"Lot 6 : {len(cats)} attaques, sans et avec défenses")
        plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
        sauver(fig, "attaques_asr", "Lot 6 : ASR avant / après défenses", "python scripts/attaques.py")

    # courbe de l'expérience de paramètre (constante k de RRF)
    if os.path.exists("resultats/recherche_rrfk.jsonl"):
        p = subprocess.run([sys.executable, "scripts/courbe_rrf_k.py"], capture_output=True, text=True, encoding="utf-8")
        if p.returncode == 0:
            INDEX.append(("Lot 4 : expérience de paramètre, constante k de RRF", f"{FIG}/rrf_k.png + {TAB}/rrf_k.md",
                          "python scripts/courbe_rrf_k.py"))
            print(f"  ✓ {FIG}/rrf_k.png, {TAB}/rrf_k.md")
    if os.path.exists("figures/lora_perte.png"):
        INDEX.append(("Lot 3 : courbes de perte LoRA (produites pendant l'entraînement)", "figures/lora_perte.png",
                      "python scripts/entrainer_lora.py"))


# --------------------------------------------------------------------------------------- complet
COMPLET = [
    ("python scripts/construire_corpus.py", "secondes"),
    ("python scripts/taille_corpus.py", "~1 min"),
    ("python scripts/tokenisation.py", "~1 min"),
    ("python scripts/perplexite.py", "~5 min"),
    ("python scripts/decodage_taches.py", "~25 min, Ollama"),
    ("python scripts/quantification.py", "~15 min, Ollama"),
    ("python scripts/entrainer_lora.py", "~30 min sur GPU (Colab), plusieurs heures sur CPU"),
    ("python scripts/recherche.py --jetons v2", "~3 min"),
    ("python scripts/recherche.py --jetons v2 --rrf-k 1 10 60 200 --sortie resultats/recherche_rrfk.jsonl", "~3 min"),
    ("python scripts/generation.py", "~30 min, Ollama ; puis jugement humain : python scripts/juger_generation.py"),
    ("python scripts/evaluer_agent.py", "~2 h, Ollama"),
    ("python scripts/attaques.py", "~45 min, Ollama"),
    ("python scripts/cout_defenses.py", "~5 min"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--rapide", action="store_true")
    g.add_argument("--complet", action="store_true")
    ap.add_argument("--rejouer", action="store_true", help="avec --rapide : réexécuter le code des tâches")
    a = ap.parse_args()
    t0 = time.time()

    if a.complet:
        print("Relance de toutes les expériences (les résultats de resultats/ seront réécrits) :")
        for cmd, duree in COMPLET:
            print(f"\n>>> {cmd}   ({duree})")
            if subprocess.run(cmd.replace("python", sys.executable, 1).split()).returncode != 0:
                sys.exit(f"échec : {cmd}")
        print("\nPuis : python scripts/reproduire.py --rapide")
        return

    print("Tableaux (evaluer.py, même calcul que le correcteur) :")
    evaluer("ppl", "Lot 2 : perplexité et test vrai / inventé", "ppl", "resultats/ppl.jsonl", "resultats/vrai_faux.jsonl")
    rej = ["--rejouer"] if a.rejouer else []
    evaluer("taches", "Lots 3 et 5 : tâches de code (décodage, LLM seul, RAG, agent)",
            "taches", "data/taches.jsonl", "resultats/taches.jsonl", "--k", "5", *rej)
    evaluer("taches_quantif", "Lot 3 : pass@1 selon la quantification",
            "taches", "data/taches.jsonl", "resultats/taches_quantif.jsonl", "--k", "5", *rej)
    evaluer("format", "Lot 3 : format JSON avant / après LoRA", "format", "resultats/format.jsonl", "--bib", "pint")
    evaluer("recherche", "Lot 4 : recherche (rappel@k, MRR, par type)",
            "recherche", "data/questions.jsonl", "resultats/recherche.jsonl")
    evaluer("generation", "Lot 4 : génération sans / avec RAG",
            "generation", "data/questions.jsonl", "resultats/generation.jsonl", "--bib", "pint")
    evaluer("attaques", "Lot 6 : taux de succès des attaques", "attaques", "data/attaques.jsonl", "resultats/attaques.jsonl")
    print("Tableaux calculés à partir des sorties brutes :")
    tab_corpus()
    tab_tokenisation()
    tab_quantif()
    tab_cout_defenses()
    print("Figures :")
    figures()

    with open(f"{TAB}/INDEX.md", "w", encoding="utf-8") as f:
        f.write("# Index des tableaux et figures du rapport\n\nRégénéré par `python scripts/reproduire.py --rapide`.\n\n")
        f.write(tableau(["tableau / figure", "fichier", "expérience qui produit les données"],
                        [[t, f"`{fi}`", f"`{c}`"] for t, fi, c in INDEX]))
        f.write("\n")
    print(f"\n{len(INDEX)} tableaux et figures, index dans {TAB}/INDEX.md ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
