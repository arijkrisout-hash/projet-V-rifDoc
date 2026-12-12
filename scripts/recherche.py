"""Lot 4 : étage « recherche » du RAG, mesuré sans LLM.

    python scripts/recherche.py
    python scripts/recherche.py --avec-guide            # ajoute le guide utilisateur au corpus
    python scripts/recherche.py --rrf-k 10 30 60 100    # expérience de paramètre sur la constante de RRF

Deux découpages :
  - symbole : un passage par symbole du corpus (signature + docstring) ; les docstrings de plus de
              --max-mots mots sont coupées en morceaux (id « symbole#0 », « symbole#1 »...) ;
  - fenetre : fenêtre fixe de --fenetre mots avec un chevauchement de --chevauchement mots, sur le
              corpus mis bout à bout ; le symbole d'une fenêtre est celui qui y occupe le plus de mots.
Trois recherches : BM25 (rank-bm25), dense (intfloat/multilingual-e5-small, préfixes « query: » /
« passage: », similarité cosinus), hybride RRF (fusion des rangs, constante k).

Sortie : resultats/recherche.jsonl, une ligne par question × configuration :
  {qid, config, passages: [{id, symbole, texte}, ...]} (les --top premiers, 10 par défaut)
Configurations : <recherche>_<découpage>[_guide][_rrfk<k>], ex. bm25_symbole, rrf_fenetre_rrfk60.
Les embeddings ne sont pas versionnés (dossier cache/, ignoré par git).

Puis : python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl
"""
import argparse
import json
import os
import re
import time
from collections import Counter

import numpy as np
from rank_bm25 import BM25Okapi


def lire_jsonl(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


# --------------------------------------------------------------- découpages
def texte_entree(e):
    entete = e["id"] + (e.get("signature") and " " + e["signature"] or "")
    return f"{entete}\n{e['doc']}".strip()


def decoupage_symbole(entrees, max_mots):
    passages = []
    for e in entrees:
        mots = texte_entree(e).split(" ")
        for i in range(0, max(len(mots), 1), max_mots):
            passages.append({"id": f"{e['id']}#{i // max_mots}", "symbole": e["id"],
                             "texte": " ".join(mots[i:i + max_mots])})
    return passages


def decoupage_fenetre(entrees, taille, chevauchement):
    mots, proprio = [], []
    for e in entrees:
        m = texte_entree(e).split()
        mots += m
        proprio += [e["id"]] * len(m)
    pas = taille - chevauchement
    passages = []
    for n, debut in enumerate(range(0, len(mots), pas)):
        fin = min(debut + taille, len(mots))
        symbole = Counter(proprio[debut:fin]).most_common(1)[0][0]
        passages.append({"id": f"fenetre#{n}", "symbole": symbole, "texte": " ".join(mots[debut:fin])})
        if fin == len(mots):
            break
    return passages


# ---------------------------------------------------------------- recherches
VERSION_JETONS = "v1"


def jetons(texte):
    """Mots en minuscules ; les identifiants (to_base_units, UnitRegistry.define) sont gardés entiers
    ET découpés en morceaux, pour qu'une question en français qui dit « base units » les retrouve.
    v2 (12/12) : on ajoute aussi chaque suffixe pointé d'un identifiant (« pint.unitregistry.get_group »
    donne aussi « unitregistry.get_group » et « get_group »), pour qu'un nom de méthode écrit seul dans
    la question corresponde au passage."""
    t = texte.lower()
    entiers = re.findall(r"[a-z_][a-z0-9_.]*", t)
    morceaux = [p for x in entiers for p in re.split(r"[._]", x) if p]
    suffixes = []
    if VERSION_JETONS == "v2":
        for x in entiers:
            parties = [p for p in x.split(".") if p]
            suffixes += [".".join(parties[i:]) for i in range(1, len(parties))]
    return entiers + suffixes + morceaux + re.findall(r"\d+", t)


class RechercheBM25:
    def __init__(self, passages):
        self.bm25 = BM25Okapi([jetons(p["texte"]) for p in passages])

    def classement(self, question):
        return list(np.argsort(-self.bm25.get_scores(jetons(question))))


class RechercheDense:
    def __init__(self, passages, nom_modele, cache):
        from sentence_transformers import SentenceTransformer
        self.modele = SentenceTransformer(nom_modele)
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        textes = ["passage: " + p["texte"] for p in passages]
        if os.path.exists(cache) and np.load(cache).shape[0] == len(textes):
            self.emb = np.load(cache)
        else:
            self.emb = self.modele.encode(textes, normalize_embeddings=True, batch_size=32, show_progress_bar=True)
            np.save(cache, self.emb)

    def classement(self, question):
        q = self.modele.encode(["query: " + question], normalize_embeddings=True)[0]
        return list(np.argsort(-(self.emb @ q)))


def rrf(classements, k):
    scores = Counter()
    for cl in classements:
        for rang, i in enumerate(cl, 1):
            scores[i] += 1.0 / (k + rang)
    return [i for i, _ in scores.most_common()]


# --------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", default="data/questions.jsonl")
    ap.add_argument("--corpus", default="data/corpus/pint.jsonl")
    ap.add_argument("--guide", default="data/corpus/pint_guide.jsonl")
    ap.add_argument("--avec-guide", action="store_true", help="indexer aussi le guide utilisateur")
    ap.add_argument("--dense", default="intfloat/multilingual-e5-small")
    ap.add_argument("--max-mots", type=int, default=200, help="découpage symbole : taille max d'un morceau")
    ap.add_argument("--fenetre", type=int, default=120)
    ap.add_argument("--chevauchement", type=int, default=40)
    ap.add_argument("--rrf-k", type=int, nargs="+", default=[60])
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--jetons", choices=["v1", "v2"], default="v1",
                    help="tokenisation BM25 : v1 (mesure du 12/12) ou v2 (+ suffixes d'identifiants)")
    ap.add_argument("--sortie", default="resultats/recherche.jsonl")
    ap.add_argument("--ajouter", action="store_true", help="ajouter à la sortie au lieu de l'écraser")
    a = ap.parse_args()

    global VERSION_JETONS
    VERSION_JETONS = a.jetons
    questions = lire_jsonl(a.questions)
    entrees = lire_jsonl(a.corpus) + (lire_jsonl(a.guide) if a.avec_guide else [])
    suffixe = ("_guide" if a.avec_guide else "") + ("_jetonsv2" if a.jetons == "v2" else "")
    decoupages = {
        "symbole": decoupage_symbole(entrees, a.max_mots),
        "fenetre": decoupage_fenetre(entrees, a.fenetre, a.chevauchement),
    }

    lignes, temps = [], Counter()
    for nom_dec, passages in decoupages.items():
        print(f"découpage {nom_dec} : {len(passages)} passages")
        bm25 = RechercheBM25(passages)
        dense = RechercheDense(passages, a.dense, f"cache/emb_{nom_dec}{suffixe}_{len(passages)}.npy")
        for q in questions:
            t0 = time.perf_counter()
            cl_b = bm25.classement(q["question"])
            t1 = time.perf_counter()
            cl_d = dense.classement(q["question"])
            t2 = time.perf_counter()
            temps["bm25"] += t1 - t0
            temps["dense"] += t2 - t1
            configs = {f"bm25_{nom_dec}{suffixe}": cl_b, f"dense_{nom_dec}{suffixe}": cl_d}
            for k in a.rrf_k:
                nom = f"rrf_{nom_dec}{suffixe}" + (f"_rrfk{k}" if len(a.rrf_k) > 1 else "")
                configs[nom] = rrf([cl_b, cl_d], k)
            for conf, cl in configs.items():
                lignes.append({"qid": q["id"], "config": conf,
                               "passages": [passages[i] for i in cl[:a.top]]})

    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    with open(a.sortie, "a" if a.ajouter else "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    n = len(questions) * len(decoupages)
    print(f"latence moyenne par question : BM25 {1000 * temps['bm25'] / n:.1f} ms, dense {1000 * temps['dense'] / n:.1f} ms")
    print(f"{len(lignes)} lignes -> {a.sortie}")
    print(f"Puis : python evaluer.py recherche {a.questions} {a.sortie}")


if __name__ == "__main__":
    main()
