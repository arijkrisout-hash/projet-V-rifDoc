"""Lot 2 : comparer deux tokenizers ouverts sur nos trois types de textes.

    python scripts/tokenisation.py
    python scripts/tokenisation.py --tokenizers Qwen/Qwen3-1.7B HuggingFaceTB/SmolLM2-135M

Types de textes :
  - doc_anglais  : docstrings du corpus API (data/corpus/pint.jsonl)
  - questions_fr : nos questions (data/questions.jsonl, champ `question`)
  - code_python  : solutions de référence (data/solutions/*.py), essais (essais/*.py) et
                   exemples `>>>` du guide utilisateur (data/corpus/pint_guide.jsonl)

Sortie : resultats/tokenisation.jsonl, une ligne par mesure, avec un champ `mesure` :
  - "taux"      : tokens par mot et caractères par token, par tokenizer et par type de texte ;
  - "decoupage" : découpage token par token de quelques chaînes (noms de fonctions, snake_case,
                  unités, français) — à commenter dans le rapport ;
  - "cout_rag"  : coût en tokens d'un prompt RAG à 5 passages, comparé à la fenêtre de contexte.
Affiche aussi les tableaux en Markdown.
"""
import argparse
import glob
import json
import os
import re
import statistics

PAR_DEFAUT = ["Qwen/Qwen3-1.7B", "HuggingFaceTB/SmolLM2-135M"]

# Chaînes à découper : choisies pour montrer ce qui coûte cher ou se coupe mal.
DECOUPAGES = [
    "pint.UnitRegistry.to_base_units",            # nom pointé + snake_case
    "autoconvert_offset_to_baseunit=True",        # long snake_case collé
    "OffsetUnitCalculusError",                    # CamelCase d'exception
    "9.81 m/s² ; 3 km/h ; 25 °C ; 4 µm",          # unités, exposant, symboles non ASCII
    "Quelle exception lève pint quand on multiplie des degrés Celsius ?",  # français accentué
]

# Gabarit du prompt RAG (le même servira au lot 4 ; à garder cohérent).
GABARIT_RAG = (
    "Tu es un assistant de documentation pour la bibliothèque Python pint. Réponds en français, "
    "uniquement à partir des sources numérotées ci-dessous, en citant chaque source utilisée entre "
    "crochets, par exemple [pint.Quantity.to#0]. Si les sources ne contiennent pas la réponse, réponds "
    "que la fonction ou l'option n'existe pas dans la documentation.\n\nSources :\n{sources}\n\n"
    "Question : {question}\nRéponse :"
)


def lire_jsonl(chemin):
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def textes_code(dossier_solutions, dossier_essais, guide):
    textes = []
    for chemin in sorted(glob.glob(os.path.join(dossier_solutions, "*.py")) + glob.glob(os.path.join(dossier_essais, "*.py"))):
        with open(chemin, encoding="utf-8") as f:
            textes.append(f.read())
    for e in guide:  # lignes d'exemples interactifs du guide, sans les invites >>> / ...
        lignes = [re.sub(r"^\s*(>>>|\.\.\.) ?", "", l) for l in e["doc"].splitlines()
                  if re.match(r"^\s*(>>>|\.\.\.)", l)]
        if lignes:
            textes.append("\n".join(lignes))
    return textes


def compter(tok, textes):
    n_tok = sum(len(tok.encode(t, add_special_tokens=False)) for t in textes)
    n_mots = sum(len(t.split()) for t in textes)
    n_car = sum(len(t) for t in textes)
    return n_tok, n_mots, n_car


def morceaux(tok, texte):
    """Liste des morceaux de texte correspondant à chaque token (lisible, accents compris)."""
    ids = tok.encode(texte, add_special_tokens=False)
    return [tok.decode([i]) for i in ids]


def passage_rag(e):
    return f"[{e['id']}#0] {e.get('signature', '')}\n{e['doc']}".strip()


def fenetre(nom):
    try:
        from transformers import AutoConfig
        cfg = AutoConfig.from_pretrained(nom)
        return getattr(cfg, "max_position_embeddings", None)
    except Exception:
        return None


def tableau(entetes, lignes):
    out = ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)]
    out += ["| " + " | ".join(str(x) for x in l) + " |" for l in lignes]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tokenizers", nargs="+", default=PAR_DEFAUT)
    ap.add_argument("--corpus", default="data/corpus/pint.jsonl")
    ap.add_argument("--guide", default="data/corpus/pint_guide.jsonl")
    ap.add_argument("--questions", default="data/questions.jsonl")
    ap.add_argument("--solutions", default="data/solutions")
    ap.add_argument("--essais", default="essais")
    ap.add_argument("--sortie", default="resultats/tokenisation.jsonl")
    ap.add_argument("--k", type=int, default=5, help="nombre de passages dans le prompt RAG")
    a = ap.parse_args()

    from transformers import AutoTokenizer

    corpus = lire_jsonl(a.corpus)
    guide = lire_jsonl(a.guide)
    questions = [q["question"] for q in lire_jsonl(a.questions)]
    categories = {
        "doc_anglais": [e["doc"] for e in corpus],
        "questions_fr": questions,
        "code_python": textes_code(a.solutions, a.essais, guide),
    }
    for c, t in categories.items():
        if not t:
            print(f"[attention] aucun texte pour {c} : catégorie ignorée")

    sorties, lignes_taux, lignes_rag = [], [], []
    for nom in a.tokenizers:
        tok = AutoTokenizer.from_pretrained(nom)
        for cat, textes in categories.items():
            if not textes:
                continue
            n_tok, n_mots, n_car = compter(tok, textes)
            r = {"mesure": "taux", "tokenizer": nom, "categorie": cat, "textes": len(textes), "mots": n_mots,
                 "caracteres": n_car, "tokens": n_tok, "tokens_par_mot": round(n_tok / n_mots, 3),
                 "caracteres_par_token": round(n_car / n_tok, 3)}
            sorties.append(r)
            lignes_taux.append([nom, cat, len(textes), n_mots, n_tok, r["tokens_par_mot"], r["caracteres_par_token"]])
        for s in DECOUPAGES:
            m = morceaux(tok, s)
            sorties.append({"mesure": "decoupage", "tokenizer": nom, "texte": s, "nb_tokens": len(m), "tokens": m})

        # Coût d'un prompt RAG : k passages de taille médiane et k passages de taille p90 du corpus API.
        tailles = sorted((len(tok.encode(passage_rag(e), add_special_tokens=False)), e["id"]) for e in corpus)
        q_type = questions[0] if questions else "Comment convertir 90 km/h en m/s avec pint ?"
        fen = fenetre(nom)
        for etiquette, rang in (("median", 0.5), ("p90", 0.9)):
            centre = int(rang * (len(tailles) - 1))
            choix = [corpus_id for _, corpus_id in tailles[max(0, centre - a.k // 2):][:a.k]]
            par_id = {e["id"]: e for e in corpus}
            sources = "\n\n".join(passage_rag(par_id[i]) for i in choix)
            prompt = GABARIT_RAG.format(sources=sources, question=q_type)
            n = len(tok.encode(prompt, add_special_tokens=False))
            r = {"mesure": "cout_rag", "tokenizer": nom, "passages": a.k, "taille_passages": etiquette,
                 "tokens_prompt": n, "fenetre_modele": fen,
                 "part_fenetre": round(n / fen, 4) if fen else None,
                 "part_fenetre_ollama_4096": round(n / 4096, 4)}
            sorties.append(r)
            lignes_rag.append([nom, etiquette, n, fen, r["part_fenetre"], r["part_fenetre_ollama_4096"]])
        lignes_rag.append([nom, "max (passage le plus long)", tailles[-1][0], fen, "", ""])

    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    with open(a.sortie, "w", encoding="utf-8") as f:
        for r in sorties:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("## Tokens par mot et caractères par token\n")
    print(tableau(["tokenizer", "type de texte", "textes", "mots", "tokens", "tokens/mot", "car./token"], lignes_taux))
    print("\n## Découpages (à commenter dans le rapport)\n")
    for r in sorties:
        if r["mesure"] == "decoupage":
            print(f"- {r['tokenizer']} · {r['nb_tokens']} tokens · {r['texte']!r}\n  " +
                  " | ".join(repr(m) for m in r["tokens"]))
    print(f"\n## Coût d'un prompt RAG à {a.k} passages\n")
    print(tableau(["tokenizer", "taille des passages", "tokens du prompt", "fenêtre du modèle",
                   "part de la fenêtre", "part d'un contexte Ollama de 4096"], lignes_rag))
    print(f"\n-> {a.sortie}")
    print("Remarque : la fenêtre réellement utilisée par Ollama est son paramètre num_ctx "
          "(voir `ollama show qwen3:1.7b`), souvent bien plus petite que celle du modèle.")


if __name__ == "__main__":
    main()
