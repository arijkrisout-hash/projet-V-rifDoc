"""Banc d'essai Lot 3 : pass@1 et pass@5 sur 4 températures avec Ollama (qwen3:1.7b).

Exécute 15 tâches × 5 essais × 4 températures = 300 générations,
enregistre resultats/taches.jsonl au format attendu par evaluer.py,
et trace la figure comparative dans figures/decodage_pass_at_k.png.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections import defaultdict

OLLAMA_URL = "http://localhost:11434/api/chat"
MODELE = "qwen3:1.7b"
TEMPERATURES = [0.0, 0.2, 0.5, 0.8]
NB_ESSAIS = 5
DELAI_TEST = 20

SYSTEM_PROMPT = (
    "/no_think Tu es un assistant expert en Python et en métrologie avec la bibliothèque pint (version 0.26.2). "
    "Réponds UNIQUEMENT avec du code Python valide, sans aucune explication ni balise Markdown. "
    "Commence toujours ton code par `import pint` et `ureg = pint.UnitRegistry()` au niveau du module, "
    "puis implémente exactement la fonction demandée avec la signature indiquée."
)


def lire_jsonl(chemin):
    lignes = []
    if not os.path.exists(chemin):
        return lignes
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.strip()
            if ligne:
                lignes.append(json.loads(ligne))
    return lignes


def extraire_code(texte):
    # Supprime un éventuel bloc de réflexion <think>...</think>
    texte = re.sub(r"<think>.*?</think>", "", texte, flags=re.DOTALL).strip()
    blocs = re.findall(r"```(?:python)?\s*\n(.*?)```", texte, flags=re.DOTALL | re.IGNORECASE)
    if blocs:
        return blocs[0].strip()
    return texte.strip()


def interroger_ollama(prompt, temperature, seed, utiliser_think_false=True):
    payload = {
        "model": MODELE,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {
            "temperature": temperature,
            "seed": seed,
            "num_predict": 160,
            "num_ctx": 1024,
            "num_thread": 6,
        },
    }
    if utiliser_think_false:
        payload["think"] = False

    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 400 and utiliser_think_false:
            return interroger_ollama(prompt, temperature, seed, utiliser_think_false=False)
        raise
    latence = time.perf_counter() - t0
    contenu = data.get("message", {}).get("content", "")
    return extraire_code(contenu), latence


def executer_test(code, tests, delai=DELAI_TEST):
    """Même exécution isolée que evaluer.py."""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "essai.py")
        with open(f, "w", encoding="utf-8") as h:
            h.write(code + "\n\n# ---- tests ----\n" + tests + "\n")
        env = {
            "PATH": os.environ.get("PATH", ""),
            "PYTHONIOENCODING": "utf-8",
            "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        }
        try:
            p = subprocess.run(
                [sys.executable, "-I", f],
                cwd=d,
                capture_output=True,
                timeout=delai,
                env=env,
                text=True,
            )
            return p.returncode == 0
        except subprocess.TimeoutExpired:
            return False


def pass_at_k(n, c, k):
    if n < k:
        return float("nan")
    return 1.0 - math.comb(n - c, k) / math.comb(n, k)


def tracer_figure(chemin_res, chemin_fig):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("⚠️ matplotlib absent : installez-le avec `python -m pip install matplotlib` pour générer la figure.")
        return

    res = lire_jsonl(chemin_res)
    par = defaultdict(lambda: defaultdict(list))
    for r in res:
        par[r["config"]][r["tid"]].append(bool(r["reussi"]))

    configs = sorted(par.keys())
    temps = [float(c.split("=")[1]) for c in configs]
    p1_vals, p5_vals = [], []
    for c in configs:
        p1_t, p5_t = [], []
        for tid, essais in par[c].items():
            n, ok = len(essais), sum(essais)
            p1_t.append(ok / n)
            p5_t.append(pass_at_k(n, ok, 5))
        p1_vals.append(100.0 * sum(p1_t) / len(p1_t))
        p5_vals.append(100.0 * sum(p5_t) / len(p5_t))

    os.makedirs(os.path.dirname(chemin_fig), exist_ok=True)
    plt.figure(figsize=(7.5, 4.5))
    plt.plot(temps, p1_vals, marker="o", linewidth=2, label="pass@1 (%)")
    plt.plot(temps, p5_vals, marker="s", linewidth=2, linestyle="--", label="pass@5 (%)")
    for x, y1, y5 in zip(temps, p1_vals, p5_vals):
        plt.annotate(f"{y1:.1f}%", (x, y1), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=9)
        plt.annotate(f"{y5:.1f}%", (x, y5), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
    plt.title(f"Effet de la température sur pass@1 et pass@5 ({MODELE}, 15 tâches)")
    plt.xlabel("Température de décodage (T)")
    plt.ylabel("Taux de réussite (%)")
    plt.xticks(temps)
    plt.ylim(0, 105)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(chemin_fig, dpi=150)
    print(f"-> Figure enregistrée dans {chemin_fig}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--taches", default="data/taches.jsonl")
    ap.add_argument("--sortie", default="resultats/taches.jsonl")
    ap.add_argument("--figure", default="figures/decodage_pass_at_k.png")
    ap.add_argument("--reprendre", action="store_true", help="Ignore les essais déjà présents dans --sortie")
    args = ap.parse_args()

    taches = lire_jsonl(args.taches)
    os.makedirs(os.path.dirname(args.sortie), exist_ok=True)

    deja_faits = set()
    if args.reprendre and os.path.exists(args.sortie):
        for r in lire_jsonl(args.sortie):
            deja_faits.add((r["config"], r["tid"], r["essai"]))
    elif os.path.exists(args.sortie):
        os.remove(args.sortie)

    total = len(TEMPERATURES) * len(taches) * NB_ESSAIS
    fait = len(deja_faits)
    print(f"Démarrage : {len(taches)} tâches × {NB_ESSAIS} essais × {len(TEMPERATURES)} températures = {total} runs")

    with open(args.sortie, "a", encoding="utf-8") as out:
        for temp in TEMPERATURES:
            config = f"T={temp:.1f}"
            reussis_temp = 0
            for t in taches:
                tid = t["id"]
                for essai in range(NB_ESSAIS):
                    if (config, tid, essai) in deja_faits:
                        continue
                    seed = 42 + essai
                    code, latence = interroger_ollama(t["enonce"], temp, seed)
                    ok = executer_test(code, t["tests"])
                    reussis_temp += int(ok)
                    fait += 1
                    enreg = {
                        "tid": tid,
                        "config": config,
                        "essai": essai,
                        "code": code,
                        "reussi": ok,
                        "etapes": 1,
                        "latence_s": round(latence, 3),
                        "bloque": False,
                    }
                    out.write(json.dumps(enreg, ensure_ascii=False) + "\n")
                    out.flush()
                    etat = "OK" if ok else "ECHEC"
                    print(f"[{fait:3d}/{total}] {config} | {tid} essai {essai} -> {etat} ({latence:.2f}s)")
            print(f"=== Fin {config} : {reussis_temp}/{len(taches) * NB_ESSAIS} essais réussis ===\n")

    tracer_figure(args.sortie, args.figure)


if __name__ == "__main__":
    main()