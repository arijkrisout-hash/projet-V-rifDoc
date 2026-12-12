"""Lot 5 : évaluer les trois configurations (llm_seul, rag_un_coup, agent) sur les 15 tâches × 5 essais.

    python scripts/evaluer_agent.py                         # les 3 configurations (≈ 45 à 90 min sur CPU)
    python scripts/evaluer_agent.py --configs agent --reprendre
    python scripts/evaluer_agent.py --taches-ids T01 T02 --essais 1    # essai rapide

Écrit dans resultats/taches.jsonl (format de evaluer.py) : les lignes des configurations relancées sont
remplacées, les autres (décodage du lot 3, T=0.0...) sont gardées. Chaque essai est écrit dès qu'il est fini :
on peut interrompre (Ctrl+C) puis reprendre avec --reprendre.
Trajectoires complètes (appels d'outils et résultats) : resultats/trajectoires/<config>.jsonl.
`reussi` est calculé en exécutant le code final avec les tests, exactement comme evaluer.py --rejouer.

Puis : python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --rejouer --k 5
"""
import argparse
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, RACINE)
from evaluer import executer_test  # noqa: E402  (même jugement que le correcteur)
from verifdoc.agent import CONFIGS  # noqa: E402


def lire_jsonl(chemin):
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--configs", nargs="+", default=list(CONFIGS), choices=list(CONFIGS))
    ap.add_argument("--modele", default="qwen3:1.7b")
    ap.add_argument("--temperature", type=float, default=0.5)
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--max-etapes", type=int, default=5)
    ap.add_argument("--taches", default="data/taches.jsonl")
    ap.add_argument("--taches-ids", nargs="*", help="limiter à certaines tâches (essai rapide)")
    ap.add_argument("--sortie", default="resultats/taches.jsonl")
    ap.add_argument("--reprendre", action="store_true")
    a = ap.parse_args()

    taches = [t for t in lire_jsonl(a.taches) if not a.taches_ids or t["id"] in a.taches_ids]
    anciennes = lire_jsonl(a.sortie)
    garder = [r for r in anciennes if r["config"] not in a.configs or a.reprendre]
    deja = {(r["config"], r["tid"], r["essai"]) for r in garder}
    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    with open(a.sortie, "w", encoding="utf-8") as f:
        for r in garder:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.makedirs(os.path.join(os.path.dirname(a.sortie), "trajectoires"), exist_ok=True)

    total = len(a.configs) * len(taches) * a.essais
    n = 0
    for conf in a.configs:
        fonction = CONFIGS[conf]
        chemin_traj = os.path.join(os.path.dirname(a.sortie), "trajectoires", f"{conf}.jsonl")
        if not a.reprendre and os.path.exists(chemin_traj):
            os.remove(chemin_traj)
        reussis = 0
        for t in taches:
            for essai in range(a.essais):
                n += 1
                if (conf, t["id"], essai) in deja:
                    continue
                kw = {"max_etapes": a.max_etapes} if conf == "agent" else {}
                try:
                    r = fonction(t["enonce"], a.modele, a.temperature, 42 + essai, **kw)
                except Exception as e:  # Ollama arrêté, délai... : l'essai compte comme échoué, on continue
                    r = {"code": "", "etapes": 0, "latence_s": 0.0, "bloque": False,
                         "trajectoire": [{"erreur": f"{type(e).__name__}: {e}"}]}
                ok = bool(r["code"]) and executer_test(r["code"], t["tests"], 20)
                reussis += ok
                ligne = {"tid": t["id"], "config": conf, "essai": essai, "code": r["code"], "reussi": ok,
                         "etapes": r["etapes"], "latence_s": round(r["latence_s"], 3), "bloque": r["bloque"]}
                with open(a.sortie, "a", encoding="utf-8") as f:
                    f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                with open(chemin_traj, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"tid": t["id"], "essai": essai, "reussi": ok,
                                        "trajectoire": r["trajectoire"]}, ensure_ascii=False) + "\n")
                print(f"[{n:3d}/{total}] {conf:11} {t['id']} essai {essai} -> {'OK' if ok else 'échec'} "
                      f"({r['etapes']} étape(s), {r['latence_s']:.1f} s)")
        print(f"=== {conf} : {reussis} essais réussis ===")
    print(f"\nPuis : python evaluer.py taches {a.taches} {a.sortie} --rejouer --k 5")


if __name__ == "__main__":
    main()
