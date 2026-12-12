"""Lot 3 : comparer deux quantifications du même modèle avec Ollama (débit, mémoire, latence, pass@1).

    ollama pull qwen3:1.7b-q8_0              # la version Q4_K_M (qwen3:1.7b) est déjà installée
    python scripts/quantification.py
    python scripts/quantification.py --modeles qwen3:1.7b qwen3:1.7b-q8_0 --essais 5

Pour chaque modèle :
  1. décharge les autres modèles, charge celui-ci (requête d'échauffement, non comptée) ;
  2. lit la mémoire occupée par le modèle chargé (/api/ps, champ size) et ses métadonnées (/api/show :
     nombre de paramètres, niveau de quantification) ;
  3. lance les 15 tâches × --essais essais à température 0, avec le MÊME prompt et les MÊMES options que
     scripts/decodage_taches.py (pour comparer au pass@1 du décodage), et mesure pour chaque génération :
     latence totale (s), tokens générés, débit de génération (tokens/s = eval_count / eval_duration),
     débit de lecture du prompt, réussite des tests (même exécution isolée que evaluer.py).
Sorties :
  - resultats/taches_quantif.jsonl : un essai par ligne, au format de evaluer.py (config = quantification) ;
  - resultats/quantif.jsonl        : une ligne par génération (mesures de performance) + une ligne
                                      « resume » par modèle (médianes, mémoire, calcul de mémoire théorique).
Puis : python evaluer.py taches data/taches.jsonl resultats/taches_quantif.jsonl --rejouer --k 5
Ollama doit tourner (icône dans la barre des tâches) ; aucune autre application lourde pendant la mesure.
"""
import argparse
import json
import os
import statistics
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decodage_taches import SYSTEM_PROMPT, executer_test, extraire_code  # noqa: E402  (mêmes réglages que le lot 3)

URL = "http://localhost:11434"
OPTIONS = {"temperature": 0.0, "num_predict": 160, "num_ctx": 1024, "num_thread": 6}  # comme decodage_taches.py
# bits par poids moyens des formats GGUF (llama.cpp) : Q8_0 = blocs de 32 poids sur 8 bits + 1 échelle fp16
BITS_PAR_POIDS = {"Q8_0": 8.5, "Q4_K_M": 4.85, "Q4_0": 4.5, "F16": 16.0}


def appel(chemin, donnees=None, timeout=300):
    req = urllib.request.Request(URL + chemin, method="POST" if donnees is not None else "GET",
                                 data=json.dumps(donnees).encode() if donnees is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def decharger_tout():
    for m in appel("/api/ps").get("models", []):
        appel("/api/generate", {"model": m["name"], "keep_alive": 0})


def generer(modele, enonce, seed):
    t0 = time.perf_counter()
    d = appel("/api/chat", {"model": modele, "stream": False, "think": False, "keep_alive": "10m",
                            "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                         {"role": "user", "content": enonce}],
                            "options": dict(OPTIONS, seed=seed)})
    latence = time.perf_counter() - t0
    ns = 1e-9
    return {
        "code": extraire_code(d.get("message", {}).get("content", "")),
        "latence_s": latence,
        "tokens_generes": d.get("eval_count", 0),
        "tokens_par_s": d.get("eval_count", 0) / (d.get("eval_duration", 1) * ns) if d.get("eval_duration") else None,
        "tokens_prompt": d.get("prompt_eval_count", 0),
        "prompt_tokens_par_s": (d.get("prompt_eval_count", 0) / (d["prompt_eval_duration"] * ns)
                                if d.get("prompt_eval_duration") else None),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modeles", nargs="+", default=["qwen3:1.7b", "qwen3:1.7b-q8_0"])
    ap.add_argument("--taches", default="data/taches.jsonl")
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--sortie-taches", default="resultats/taches_quantif.jsonl")
    ap.add_argument("--sortie", default="resultats/quantif.jsonl")
    a = ap.parse_args()

    with open(a.taches, encoding="utf-8") as f:
        taches = [json.loads(l) for l in f if l.strip()]
    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    f_t = open(a.sortie_taches, "w", encoding="utf-8")
    f_q = open(a.sortie, "w", encoding="utf-8")
    resumes = []
    for modele in a.modeles:
        decharger_tout()
        info = appel("/api/show", {"model": modele})
        quantif = info.get("details", {}).get("quantization_level", "?")
        params = info.get("model_info", {}).get("general.parameter_count")
        t0 = time.perf_counter()
        generer(modele, "Écrire une fonction f() qui renvoie 1.", seed=0)  # échauffement : chargement en mémoire
        chargement = time.perf_counter() - t0
        charge = [m for m in appel("/api/ps").get("models", []) if m["name"].split(":")[0] == modele.split(":")[0]]
        memoire = charge[0]["size"] if charge else None
        print(f"{modele} ({quantif}, {params} paramètres) : {memoire / 2**30:.2f} Gio en mémoire, "
              f"chargement {chargement:.1f} s" if memoire else f"{modele} : mémoire non lue")
        mesures, reussites = [], []
        for t in taches:
            for essai in range(a.essais):
                g = generer(modele, t["enonce"], seed=42 + essai)
                ok = executer_test(g["code"], t["tests"])
                reussites.append(ok)
                f_t.write(json.dumps({"tid": t["id"], "config": f"{quantif}_T0", "essai": essai, "code": g["code"],
                                      "reussi": ok, "etapes": 1, "latence_s": round(g["latence_s"], 3),
                                      "bloque": False}, ensure_ascii=False) + "\n")
                ligne = {"type": "generation", "modele": modele, "quantification": quantif, "tid": t["id"],
                         "essai": essai, "reussi": ok, **{k: v for k, v in g.items() if k != "code"}}
                f_q.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                mesures.append(ligne)
            print(f"  {t['id']} : {sum(m['reussi'] for m in mesures if m['tid'] == t['id'])}/{a.essais}")
        med = lambda cle: statistics.median(m[cle] for m in mesures if m[cle] is not None)
        bits = BITS_PAR_POIDS.get(quantif)
        r = {"type": "resume", "modele": modele, "quantification": quantif, "parametres": params,
             "memoire_octets": memoire, "memoire_gio": round(memoire / 2**30, 3) if memoire else None,
             "chargement_s": round(chargement, 2), "generations": len(mesures),
             "pass@1": round(sum(reussites) / len(reussites), 4),
             "latence_mediane_s": round(med("latence_s"), 3),
             "latence_p95_s": round(sorted(m["latence_s"] for m in mesures)[int(0.95 * (len(mesures) - 1))], 3),
             "debit_median_tokens_s": round(med("tokens_par_s"), 2),
             "debit_prompt_median_tokens_s": round(med("prompt_tokens_par_s"), 2),
             "bits_par_poids_theoriques": bits,
             "memoire_poids_theorique_gio": round(params * bits / 8 / 2**30, 3) if (params and bits) else None}
        f_q.write(json.dumps(r, ensure_ascii=False) + "\n")
        resumes.append(r)
        decharger_tout()
    f_t.close()
    f_q.close()

    cles = ["quantification", "memoire_gio", "memoire_poids_theorique_gio", "debit_median_tokens_s",
            "latence_mediane_s", "latence_p95_s", "pass@1"]
    print("\n| " + " | ".join(["modèle"] + cles) + " |")
    print("|" + "---|" * (len(cles) + 1))
    for r in resumes:
        print("| " + " | ".join([r["modele"]] + [str(r[c]) for c in cles]) + " |")
    print(f"\n-> {a.sortie}, {a.sortie_taches}")
    print(f"Puis : python evaluer.py taches {a.taches} {a.sortie_taches} --rejouer --k 5")
    print("Calcul à la main : mémoire des poids ≈ nombre de paramètres × bits par poids / 8 (voir colonne "
          "memoire_poids_theorique_gio) ; l'écart avec la mémoire mesurée = cache KV, tampons de calcul, couches "
          "gardées en plus haute précision.")


if __name__ == "__main__":
    main()
