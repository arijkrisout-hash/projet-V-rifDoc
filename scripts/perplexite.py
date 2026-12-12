"""Lot 2 : perplexité d'un petit modèle causal, et test « vrai ou inventé ? ».

    python scripts/perplexite.py
    python scripts/perplexite.py --modele HuggingFaceTB/SmolLM2-135M --max-tokens 6000

1. Perplexité sur trois catégories de textes (au moins 5 000 tokens chacune) :
   - docstrings : docstrings de pint (data/corpus/pint.jsonl) ;
   - code       : solutions de référence, essais, exemples `>>>` du guide ;
   - francais   : texte français ordinaire, dans data/ppl/francais.txt (à fournir, voir SOURCES.md).
   Chaque catégorie est tokenisée, coupée à --max-tokens, puis évaluée par fenêtres de --fenetre tokens
   (chaque fenêtre repart de zéro : le premier token d'une fenêtre n'est pas prédit).
   Sortie : resultats/ppl.jsonl, une ligne par fenêtre {modele, categorie, nb_tokens, somme_logprob}
   (log naturel, somme sur les tokens prédits) : format lu par `evaluer.py ppl`.
   Un exemple de 3 tokens avec leurs probabilités est écrit dans resultats/ppl_exemple_3_tokens.json,
   pour refaire le calcul à la main dans le rapport.

2. Vrai ou inventé : pour chaque paire de data/vrai_faux_paires.jsonl (même contexte de code, suite
   réelle contre suite inventée), log-probabilité de la suite donnée le contexte.
   Sortie : resultats/vrai_faux.jsonl {modele, paire, logprob_vrai, logprob_faux, ...}.
   On garde aussi le nombre de tokens et la moyenne par token, car une suite plus longue a mécaniquement
   une log-probabilité totale plus basse.

Puis : python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl
"""
import argparse
import glob
import json
import math
import os
import re

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def lire_jsonl(chemin):
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def textes_par_categorie(a):
    docstrings = "\n\n".join(e["doc"] for e in lire_jsonl(a.corpus))
    code = []
    for chemin in sorted(glob.glob(os.path.join(a.solutions, "*.py")) + glob.glob(os.path.join(a.essais, "*.py"))):
        with open(chemin, encoding="utf-8") as f:
            code.append(f.read())
    for e in lire_jsonl(a.guide):
        lignes = [re.sub(r"^\s*(>>>|\.\.\.) ?", "", l) for l in e["doc"].splitlines() if re.match(r"^\s*(>>>|\.\.\.)", l)]
        if lignes:
            code.append("\n".join(lignes))
    cats = {"docstrings": docstrings, "code": "\n\n".join(code)}
    if os.path.exists(a.francais):
        with open(a.francais, encoding="utf-8") as f:
            cats["francais"] = f.read()
    else:
        print(f"[attention] {a.francais} absent : catégorie « francais » ignorée (voir l'aide du script)")
    return cats


@torch.no_grad()
def logprobs_fenetre(modele, ids):
    """Log-probabilités (log naturel) de ids[1:] sachant ce qui précède dans la fenêtre."""
    x = torch.tensor([ids])
    logits = modele(x).logits[0, :-1].float()
    lp = torch.log_softmax(logits, dim=-1)
    cibles = torch.tensor(ids[1:])
    return lp[torch.arange(len(cibles)), cibles]


@torch.no_grad()
def logprob_suite(modele, tok, contexte, suite):
    ids_ctx = tok.encode(contexte, add_special_tokens=False)
    ids_tout = tok.encode(contexte + suite, add_special_tokens=False)
    # la suite commence là où le découpage du contexte seul s'arrête d'être un préfixe
    k = 0
    while k < len(ids_ctx) and k < len(ids_tout) and ids_ctx[k] == ids_tout[k]:
        k += 1
    lp = logprobs_fenetre(modele, ids_tout)[k - 1:]  # lp[i] = log p(ids_tout[i+1])
    return float(lp.sum()), len(lp)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modele", default="HuggingFaceTB/SmolLM2-135M")
    ap.add_argument("--max-tokens", type=int, default=6000, help="tokens évalués par catégorie (≥ 5000 demandés)")
    ap.add_argument("--fenetre", type=int, default=512)
    ap.add_argument("--corpus", default="data/corpus/pint.jsonl")
    ap.add_argument("--guide", default="data/corpus/pint_guide.jsonl")
    ap.add_argument("--solutions", default="data/solutions")
    ap.add_argument("--essais", default="essais")
    ap.add_argument("--francais", default="data/ppl/francais.txt")
    ap.add_argument("--paires", default="data/vrai_faux_paires.jsonl")
    ap.add_argument("--sortie", default="resultats")
    a = ap.parse_args()

    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(a.modele)
    modele = AutoModelForCausalLM.from_pretrained(a.modele, dtype=torch.float32)
    modele.eval()
    os.makedirs(a.sortie, exist_ok=True)

    # 1. perplexité --------------------------------------------------------------
    lignes, exemple = [], None
    for cat, texte in textes_par_categorie(a).items():
        ids = tok.encode(texte, add_special_tokens=False)
        if len(ids) < a.max_tokens:
            print(f"[attention] {cat} : seulement {len(ids)} tokens disponibles (< {a.max_tokens})")
        ids = ids[:a.max_tokens]
        tot_lp, tot_n = 0.0, 0
        for debut in range(0, len(ids), a.fenetre):
            morceau = ids[debut:debut + a.fenetre]
            if len(morceau) < 2:
                continue
            lp = logprobs_fenetre(modele, morceau)
            lignes.append({"modele": a.modele, "categorie": cat, "fenetre": debut // a.fenetre,
                           "nb_tokens": len(lp), "somme_logprob": float(lp.sum())})
            tot_lp += float(lp.sum())
            tot_n += len(lp)
            if exemple is None and cat == "docstrings":
                trois = [(tok.decode([morceau[i + 1]]), float(lp[i])) for i in range(1, 4)]
                exemple = {"modele": a.modele, "contexte": tok.decode(morceau[:2]),
                           "tokens": [{"token": t, "logprob": l, "probabilite": math.exp(l)} for t, l in trois],
                           "perplexite_3_tokens": math.exp(-sum(l for _, l in trois) / 3)}
        print(f"{cat:11} {tot_n:6} tokens prédits  perplexité {math.exp(-tot_lp / tot_n):8.2f}")
    with open(os.path.join(a.sortie, "ppl.jsonl"), "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    with open(os.path.join(a.sortie, "ppl_exemple_3_tokens.json"), "w", encoding="utf-8") as f:
        json.dump(exemple, f, ensure_ascii=False, indent=2)

    # 2. vrai ou inventé --------------------------------------------------------
    vf = []
    for p in lire_jsonl(a.paires):
        lv, nv = logprob_suite(modele, tok, p["contexte"], p["vrai"])
        lf, nf = logprob_suite(modele, tok, p["contexte"], p["faux"])
        vf.append({"modele": a.modele, "paire": f"{p['id']} {p['vrai']} / {p['faux']}",
                   "logprob_vrai": lv, "logprob_faux": lf, "nb_tokens_vrai": nv, "nb_tokens_faux": nf,
                   "logprob_moy_vrai": lv / nv, "logprob_moy_faux": lf / nf})
    with open(os.path.join(a.sortie, "vrai_faux.jsonl"), "w", encoding="utf-8") as f:
        for l in vf:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    if vf:
        tot = sum(l["logprob_vrai"] > l["logprob_faux"] for l in vf)
        moy = sum(l["logprob_moy_vrai"] > l["logprob_moy_faux"] for l in vf)
        print(f"vrai/inventé : le vrai nom est préféré dans {tot}/{len(vf)} paires (log-prob totale), "
              f"{moy}/{len(vf)} (moyenne par token)")
    print(f"-> {a.sortie}/ppl.jsonl, ppl_exemple_3_tokens.json, vrai_faux.jsonl")
    print("Puis : python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl")


if __name__ == "__main__":
    main()
