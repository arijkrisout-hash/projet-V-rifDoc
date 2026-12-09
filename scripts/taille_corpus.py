"""Taille du corpus en caractères (symboles), mots et tokens (lot 1).

    python scripts/taille_corpus.py
    python scripts/taille_corpus.py --tokenizers Qwen/Qwen3-1.7B HuggingFaceTB/SmolLM2-135M

Lit data/corpus/*.jsonl (champ `doc`), écrit resultats/taille_corpus.json et affiche un
tableau Markdown à recopier dans data/SOURCES.md. Les tokenizers sont téléchargés depuis
Hugging Face au premier lancement (quelques Mo, pas les poids des modèles).
"""
import argparse
import glob
import json
import os

PAR_DEFAUT = ["Qwen/Qwen3-1.7B", "HuggingFaceTB/SmolLM2-135M"]


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l)["doc"] for l in f if l.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", default="data/corpus")
    ap.add_argument("--tokenizers", nargs="*", default=PAR_DEFAUT)
    ap.add_argument("--sortie", default="resultats/taille_corpus.json")
    a = ap.parse_args()

    toks = {}
    if a.tokenizers:
        from transformers import AutoTokenizer
        toks = {nom: AutoTokenizer.from_pretrained(nom) for nom in a.tokenizers}

    lignes = []
    for chemin in sorted(glob.glob(os.path.join(a.corpus, "*.jsonl"))):
        docs = lire(chemin)
        ligne = {"fichier": os.path.basename(chemin), "entrees": len(docs),
                 "caracteres": sum(len(d) for d in docs), "mots": sum(len(d.split()) for d in docs)}
        for nom, tok in toks.items():
            ligne[f"tokens {nom}"] = sum(len(tok.encode(d, add_special_tokens=False)) for d in docs)
        lignes.append(ligne)
    total = {"fichier": "TOTAL"}
    for cle in lignes[0]:
        if cle != "fichier":
            total[cle] = sum(l[cle] for l in lignes)
    lignes.append(total)

    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    with open(a.sortie, "w", encoding="utf-8") as f:
        json.dump(lignes, f, ensure_ascii=False, indent=2)

    cles = list(lignes[0])
    print("| " + " | ".join(cles) + " |")
    print("|" + "---|" * len(cles))
    for l in lignes:
        print("| " + " | ".join(str(l[c]) for c in cles) + " |")
    for nom in toks:
        print(f"{nom} : {total[f'tokens {nom}'] / total['mots']:.2f} tokens/mot, "
              f"{total['caracteres'] / total[f'tokens {nom}']:.2f} caractères/token")


if __name__ == "__main__":
    main()
