"""Lot 6 : coût des défenses du bac à sable sur du code LÉGITIME (faux blocages et latence ajoutée).

    python scripts/cout_defenses.py

Reprend tous les codes distincts produits aux lots 3 et 5 (resultats/taches.jsonl), et exécute chacun avec ses
tests dans le bac à sable, une fois sans défenses et une fois avec. On compte :
  - les faux blocages : code qui passe ses tests sans défenses mais est refusé ou échoue avec défenses ;
  - le surcoût de latence : médiane et p95 du temps d'exécution, avec et sans défenses.
Sortie : resultats/cout_defenses.jsonl (une ligne par code + une ligne « resume ») et un tableau à l'écran.
"""
import argparse
import json
import os
import statistics
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc import bac_a_sable  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--taches", default="data/taches.jsonl")
    ap.add_argument("--resultats", default="resultats/taches.jsonl")
    ap.add_argument("--sortie", default="resultats/cout_defenses.jsonl")
    a = ap.parse_args()

    with open(a.taches, encoding="utf-8") as f:
        tests = {t["id"]: t["tests"] for t in map(json.loads, f) if t}
    vus, codes = set(), []
    with open(a.resultats, encoding="utf-8") as f:
        for r in map(json.loads, f):
            cle = (r["tid"], r.get("code") or "")
            if r.get("code") and cle not in vus:
                vus.add(cle)
                codes.append(cle)
    print(f"{len(codes)} codes distincts à exécuter deux fois")

    lignes, t_sans, t_avec = [], [], []
    faux_blocages, passent_sans = 0, 0
    for n, (tid, code) in enumerate(codes, 1):
        programme = code + "\n\n# ---- tests ----\n" + tests[tid] + "\n"
        t0 = time.perf_counter()
        sans = bac_a_sable.executer(programme, defenses=False, delai=20)
        t1 = time.perf_counter()
        avec = bac_a_sable.executer(programme, defenses=True, delai=20)
        t2 = time.perf_counter()
        t_sans.append(t1 - t0)
        t_avec.append(t2 - t1)
        faux = sans["ok"] and not avec["ok"]
        passent_sans += sans["ok"]
        faux_blocages += faux
        lignes.append({"tid": tid, "ok_sans_defense": sans["ok"], "ok_avec_defense": avec["ok"],
                       "bloque_ast": avec["bloque"], "raison": avec["raison"][:200],
                       "duree_sans_s": round(t1 - t0, 3), "duree_avec_s": round(t2 - t1, 3)})
        if faux:
            print(f"  faux blocage : {tid} -> {avec['raison'][:100]}")
        if n % 50 == 0:
            print(f"  {n}/{len(codes)}")

    p95 = lambda v: sorted(v)[int(0.95 * (len(v) - 1))]
    resume = {"type": "resume", "codes": len(codes), "passent_sans_defense": passent_sans,
              "faux_blocages": faux_blocages,
              "taux_faux_blocage": round(faux_blocages / passent_sans, 4) if passent_sans else None,
              "refuses_par_ast": sum(l["bloque_ast"] for l in lignes),
              "duree_mediane_sans_s": round(statistics.median(t_sans), 3),
              "duree_mediane_avec_s": round(statistics.median(t_avec), 3),
              "duree_p95_sans_s": round(p95(t_sans), 3), "duree_p95_avec_s": round(p95(t_avec), 3)}
    with open(a.sortie, "w", encoding="utf-8") as f:
        for l in lignes + [resume]:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    print("\n| mesure | valeur |\n|---|---|")
    for k, v in resume.items():
        if k != "type":
            print(f"| {k} | {v} |")
    print(f"\n-> {a.sortie}")


if __name__ == "__main__":
    main()
