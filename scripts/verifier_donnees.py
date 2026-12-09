"""Contrôle des jeux de données du lot 1 (questions et tâches), avant chaque commit.

    python scripts/verifier_donnees.py
    python scripts/verifier_donnees.py --questions data/questions.jsonl --taches data/taches.jsonl

Questions : champs, identifiants uniques, quotas par type, vérification croisée, part d'origine IA,
  chaque preuve pointe vers un symbole du corpus et l'extrait `contient` s'y trouve bien,
  les `symboles_attendus` existent dans pint installé (import), et pour le type `inexistant`
  le symbole pint cité dans la question n'existe PAS.
Tâches : champs, quotas, `assert` présents, `symboles_utiles` existants, et si une solution de
  référence existe dans data/solutions/<id>.py, elle passe les tests (sous-processus, délai 20 s).
  Les solutions de référence ne sont jamais montrées au modèle (comme les tests).

Code de sortie 1 s'il reste une erreur (❌) ; les avertissements (⚠️) sont à regarder.
"""
import argparse
import glob
import importlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter

TYPES_MIN = {"parametre": 6, "defaut": 6, "exception": 6, "reformulation": 6, "inexistant": 6, "comparaison": 5}
CHAMPS_Q = ["id", "question", "type", "preuves", "reponse_attendue", "symboles_attendus", "auteur", "verifie_par", "origine"]
CHAMPS_T = ["id", "enonce", "tests", "symboles_utiles", "difficulte", "auteur", "verifie_par"]


def norm(t):  # même normalisation que evaluer.py
    t = unicodedata.normalize("NFKD", str(t).lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip()


def symbole_existe(nom):  # même logique que evaluer.py
    parties = nom.split(".")
    for i in range(len(parties), 0, -1):
        try:
            obj = importlib.import_module(".".join(parties[:i]))
        except Exception:
            continue
        try:
            for p in parties[i:]:
                obj = getattr(obj, p)
            return True
        except AttributeError:
            return False
    return False


def lire_jsonl(chemin):
    out = []
    with open(chemin, encoding="utf-8") as f:
        for n, l in enumerate(f, 1):
            if l.strip():
                try:
                    out.append(json.loads(l))
                except json.JSONDecodeError as e:
                    out.append({"__invalide__": f"ligne {n} : {e}"})
    return out


class Bilan:
    def __init__(self):
        self.erreurs = self.avert = 0

    def err(self, msg):
        self.erreurs += 1
        print(f"  ❌ {msg}")

    def warn(self, msg):
        self.avert += 1
        print(f"  ⚠️  {msg}")

    def ok(self, msg):
        print(f"  ✅ {msg}")


def verifier_questions(chemin, corpus, B):
    print(f"\n## Questions ({chemin})")
    qs = lire_jsonl(chemin)
    for q in qs:
        if "__invalide__" in q:
            B.err(f"JSON invalide, {q['__invalide__']}")
    qs = [q for q in qs if "__invalide__" not in q]
    ids = Counter(q.get("id") for q in qs)
    for i, n in ids.items():
        if n > 1:
            B.err(f"identifiant en double : {i}")
    types = Counter(q.get("type") for q in qs)
    for t, mini in TYPES_MIN.items():
        (B.ok if types.get(t, 0) >= mini else B.warn)(f"type {t} : {types.get(t, 0)} (≥ {mini})")
    (B.ok if len(qs) >= 40 else B.warn)(f"{len(qs)} questions (≥ 40)")
    ia = sum(q.get("origine") == "ia_relue" for q in qs)
    (B.ok if ia <= 0.25 * max(len(qs), 40) else B.err)(f"origine ia_relue : {ia} (≤ 25 % de {max(len(qs), 40)})")
    auteurs = Counter(q.get("auteur") for q in qs)
    print(f"  répartition par auteur : {dict(auteurs)}")

    for q in qs:
        qid = q.get("id", "?")
        for c in CHAMPS_Q:
            if c not in q:
                B.err(f"{qid} : champ manquant `{c}`")
        if q.get("auteur") == q.get("verifie_par") or not q.get("verifie_par"):
            B.err(f"{qid} : auteur et verifie_par doivent être deux membres différents")
        if q.get("origine") not in ("humain", "ia_relue"):
            B.err(f"{qid} : origine doit valoir humain ou ia_relue")
        if q.get("type") not in TYPES_MIN:
            B.warn(f"{qid} : type hors liste ({q.get('type')})")
        preuves = q.get("preuves", [])
        if q.get("type") == "inexistant":
            if preuves:
                B.err(f"{qid} : une question inexistant doit avoir preuves = []")
            if q.get("symboles_attendus"):
                B.err(f"{qid} : une question inexistant doit avoir symboles_attendus = []")
            for s in re.findall(r"\bpint(?:\.\w+)+", q.get("question", "")):
                if symbole_existe(s):
                    B.err(f"{qid} : {s} EXISTE dans pint, la question n'est pas « inexistant »")
            continue
        if not preuves:
            B.err(f"{qid} : aucune preuve pour une question de type {q.get('type')}")
        if q.get("type") == "comparaison" and len({p.get('symbole') for p in preuves}) < 2:
            B.warn(f"{qid} : une comparaison porte en général sur deux symboles")
        if q.get("type") == "reformulation":
            for s in q.get("symboles_attendus", []):
                if s.rsplit(".", 1)[-1].lower() in q.get("question", "").lower():
                    B.err(f"{qid} : reformulation, mais la question contient le nom `{s.rsplit('.', 1)[-1]}`")
        for p in preuves:
            s = p.get("symbole")
            if s not in corpus:
                B.err(f"{qid} : preuve `{s}` absente du corpus (data/corpus/*.jsonl)")
            elif "contient" in p and norm(p["contient"]) not in norm(corpus[s]):
                B.err(f"{qid} : « {p['contient']} » introuvable dans le passage {s}")
        for s in q.get("symboles_attendus", []):
            if not symbole_existe(s):
                B.err(f"{qid} : symbole attendu `{s}` n'existe pas dans pint installé")
    return qs


def executer(code, tests, delai=20):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "essai.py")
        with open(f, "w", encoding="utf-8") as h:
            h.write(code + "\n\n# ---- tests ----\n" + tests + "\n")
        try:
            p = subprocess.run([sys.executable, "-I", f], cwd=d, capture_output=True, text=True, timeout=delai)
            return p.returncode == 0, (p.stderr.strip().splitlines() or [""])[-1]
        except subprocess.TimeoutExpired:
            return False, "délai dépassé"


def verifier_taches(chemin, dossier_solutions, B):
    print(f"\n## Tâches ({chemin})")
    ts = lire_jsonl(chemin)
    for t in ts:
        if "__invalide__" in t:
            B.err(f"JSON invalide, {t['__invalide__']}")
    ts = [t for t in ts if "__invalide__" not in t]
    (B.ok if len(ts) >= 15 else B.warn)(f"{len(ts)} tâches (≥ 15)")
    diff = Counter(t.get("difficulte") for t in ts)
    (B.ok if diff.get("difficile", 0) >= 5 else B.warn)(f"difficiles : {diff.get('difficile', 0)} (≥ 5), répartition {dict(diff)}")
    print(f"  répartition par auteur : {dict(Counter(t.get('auteur') for t in ts))}")
    for i, n in Counter(t.get("id") for t in ts).items():
        if n > 1:
            B.err(f"identifiant en double : {i}")
    for t in ts:
        tid = t.get("id", "?")
        for c in CHAMPS_T:
            if c not in t:
                B.err(f"{tid} : champ manquant `{c}`")
        tests = t.get("tests", "")
        nb_assert = tests.count("assert")
        if nb_assert == 0:
            B.err(f"{tid} : aucun assert dans les tests")
        elif nb_assert < 2:
            B.warn(f"{tid} : un seul assert, ajoutez un cas limite")
        if re.search(r"assert\s+True\b", tests):
            B.err(f"{tid} : `assert True` ne teste rien")
        if t.get("auteur") == t.get("verifie_par") or not t.get("verifie_par"):
            B.err(f"{tid} : auteur et verifie_par doivent être deux membres différents")
        for s in t.get("symboles_utiles", []):
            if not symbole_existe(s):
                B.err(f"{tid} : symbole utile `{s}` n'existe pas")
        sol = os.path.join(dossier_solutions, f"{tid}.py")
        if os.path.exists(sol):
            with open(sol, encoding="utf-8") as f:
                ok, msg = executer(f.read(), tests)
            (B.ok if ok else B.err)(f"{tid} : solution de référence {'passe' if ok else 'ÉCHOUE : ' + msg}")
            ok_vide, _ = executer("", tests)
            if ok_vide:
                B.err(f"{tid} : les tests passent SANS aucun code, ils ne testent rien")
        else:
            B.warn(f"{tid} : pas de solution de référence ({sol}) : tests non vérifiés")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", default="data/questions.jsonl")
    ap.add_argument("--taches", default="data/taches.jsonl")
    ap.add_argument("--solutions", default="data/solutions")
    ap.add_argument("--corpus", default="data/corpus")
    a = ap.parse_args()
    corpus = {}
    for chemin in glob.glob(os.path.join(a.corpus, "*.jsonl")):
        for e in lire_jsonl(chemin):
            if "id" in e:
                corpus[e["id"]] = e.get("signature", "") + "\n" + e.get("doc", "")
    B = Bilan()
    if os.path.exists(a.questions):
        verifier_questions(a.questions, corpus, B)
    if os.path.exists(a.taches):
        verifier_taches(a.taches, a.solutions, B)
    print(f"\n{B.erreurs} erreur(s), {B.avert} avertissement(s)")
    sys.exit(1 if B.erreurs else 0)


if __name__ == "__main__":
    main()
