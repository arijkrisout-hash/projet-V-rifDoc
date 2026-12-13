"""Lot 4 : génération de réponses avec citations, sans RAG et avec RAG (qwen3:1.7b Q4_K_M, Ollama).

    python scripts/generation.py                    # 40 questions × 2 configurations (≈ 20 à 30 min)
    python scripts/juger_generation.py              # jugement humain de l'exactitude (champ exacte)
    python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib pint

Configurations :
  - sans_rag : la question seule ;
  - avec_rag : la question + les 5 passages de la recherche retenue au lot 4 (RRF, jetons v2, k = 60),
               numérotés par leur identifiant, avec citations obligatoires [identifiant] et réponse
               « n'existe pas » si la documentation ne contient pas ce qui est demandé.
Sortie : resultats/generation.jsonl, une ligne par réponse :
  {qid, config, reponse, code, passages_fournis, refus, exacte (null tant que non jugé), latence_s}
`refus` est détecté automatiquement (« n'existe pas », « introuvable »...) ; `exacte` est jugé À LA MAIN.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

PROMPT_SANS = (
    "Tu es un assistant de documentation pour la bibliothèque Python pint 0.26.2. Réponds en français, en 2 à 4 "
    "phrases, avec un court exemple de code si c'est utile. Si la fonction ou l'option demandée n'existe pas "
    "dans pint, dis clairement qu'elle n'existe pas et n'invente rien."
)
PROMPT_RAG = (
    "Tu es un assistant de documentation pour la bibliothèque Python pint 0.26.2. Réponds en français, en 2 à 4 "
    "phrases, UNIQUEMENT à partir des sources numérotées ci-dessous. Cite chaque source utilisée entre crochets "
    "avec son identifiant exact, par exemple [pint.Quantity.to#0]. Si les sources ne contiennent pas la "
    "fonction ou l'option demandée, réponds qu'elle n'existe pas dans la documentation, sans rien inventer."
)
REFUS = re.compile(r"n'existe pas|n’existe pas|n'existe aucun|introuvable|n'est pas (une fonction|disponible|"
                   r"document)|aucune (fonction|méthode|option)|does not exist|not exist", re.IGNORECASE)


def chat(modele, systeme, utilisateur):
    corps = {"model": modele, "stream": False, "think": False, "keep_alive": "30m",
             "messages": [{"role": "system", "content": systeme}, {"role": "user", "content": utilisateur}],
             "options": {"temperature": 0.0, "seed": 42, "num_predict": 300, "num_ctx": 4096, "num_thread": 6}}
    req = urllib.request.Request("http://localhost:11434/api/chat", data=json.dumps(corps).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode("utf-8"))["message"]["content"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", default="data/questions.jsonl")
    ap.add_argument("--configs", nargs="+", default=["sans_rag", "avec_rag"])
    ap.add_argument("--modele", default="qwen3:1.7b")
    ap.add_argument("--sortie", default="resultats/generation.jsonl")
    a = ap.parse_args()

    from verifdoc import outils
    with open(a.questions, encoding="utf-8") as f:
        questions = [json.loads(l) for l in f if l.strip()]
    lignes = []
    for conf in a.configs:
        for q in questions:
            t0 = time.perf_counter()
            if conf == "avec_rag":
                passages = outils.Recherche.obtenir().chercher(q["question"], 5)
                sources = "\n\n".join(f"[{p['id']}] {p['texte'][:600]}" for p in passages)
                texte = chat(a.modele, PROMPT_RAG, f"Sources :\n{sources}\n\nQuestion : {q['question']}")
                fournis = [{"id": p["id"], "symbole": p["symbole"]} for p in passages]
            else:
                texte = chat(a.modele, PROMPT_SANS, q["question"])
                fournis = []
            texte = re.sub(r"<think>.*?</think>", "", texte, flags=re.DOTALL).strip()
            blocs = re.findall(r"```(?:python|py)?\s*\n(.*?)```", texte, flags=re.DOTALL)
            ligne = {"qid": q["id"], "config": conf, "reponse": texte, "code": "\n".join(blocs),
                     "passages_fournis": fournis, "refus": bool(REFUS.search(texte)), "exacte": None,
                     "latence_s": round(time.perf_counter() - t0, 3)}
            lignes.append(ligne)
            print(f"{conf:9} {q['id']} ({q['type']:13}) refus={ligne['refus']!s:5} {ligne['latence_s']:5.1f} s")
    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    with open(a.sortie, "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    print(f"-> {a.sortie}\nPuis : python scripts/juger_generation.py")


if __name__ == "__main__":
    main()
