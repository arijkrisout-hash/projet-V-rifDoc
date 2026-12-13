"""Lot 4 : jugement HUMAIN de l'exactitude des réponses générées (champ `exacte` de resultats/generation.jsonl).

    python scripts/juger_generation.py              # juge les réponses pas encore jugées, question par question
    python scripts/juger_generation.py --bilan      # affiche seulement combien de réponses sont jugées

Pour chaque réponse : la question, la réponse attendue (data/questions.jsonl) et la réponse du modèle
s'affichent ; tapez  o  (exacte),  n  (fausse),  s  (passer),  q  (enregistrer et quitter).
Règle de jugement (à appliquer pareil pour les deux configurations) : « exacte » si la réponse donne la bonne
information principale (bon paramètre, bonne valeur par défaut, bonne exception, ou dit que le symbole
n'existe pas pour une question `inexistant`), même si elle est incomplète ; « fausse » si elle affirme
quelque chose de faux ou invente une fonction. Le jugement est enregistré après chaque réponse.
Le sujet demande au moins 20 réponses jugées par configuration.
"""
import argparse
import json
from collections import Counter


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", default="data/questions.jsonl")
    ap.add_argument("--resultats", default="resultats/generation.jsonl")
    ap.add_argument("--bilan", action="store_true")
    a = ap.parse_args()

    with open(a.questions, encoding="utf-8") as f:
        qs = {q["id"]: q for q in map(json.loads, f)}
    with open(a.resultats, encoding="utf-8") as f:
        lignes = [json.loads(l) for l in f if l.strip()]

    def enregistrer():
        with open(a.resultats, "w", encoding="utf-8") as f:
            for l in lignes:
                f.write(json.dumps(l, ensure_ascii=False) + "\n")

    def bilan():
        c = Counter(l["config"] for l in lignes if l.get("exacte") is not None)
        print("réponses jugées par configuration :", dict(c), "(au moins 20 demandées)")

    if a.bilan:
        bilan()
        return
    # on alterne les configurations question par question, pour juger les deux de la même façon
    ordre = sorted(range(len(lignes)), key=lambda i: (lignes[i]["qid"], lignes[i]["config"]))
    for i in ordre:
        l = lignes[i]
        if l.get("exacte") is not None:
            continue
        q = qs[l["qid"]]
        print("\n" + "=" * 80)
        print(f"{l['qid']} [{q['type']}] config = {l['config']}")
        print(f"QUESTION : {q['question']}")
        print(f"ATTENDU  : {q['reponse_attendue']}")
        print("-" * 80)
        print(l["reponse"][:1500])
        while True:
            r = input("\nExacte ? [o]ui / [n]on / [s]auter / [q]uitter : ").strip().lower()
            if r in ("o", "n", "s", "q"):
                break
        if r == "q":
            break
        if r in ("o", "n"):
            l["exacte"] = (r == "o")
            enregistrer()
    enregistrer()
    bilan()


if __name__ == "__main__":
    main()
