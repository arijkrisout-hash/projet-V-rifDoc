"""Les trois configurations comparées au lot 5, avec un vrai LLM local (Ollama, qwen3:1.7b Q4_K_M) :

  - llm_seul     : une génération, sans documentation (même prompt que scripts/decodage_taches.py) ;
  - rag_un_coup  : une génération, avec les 5 passages de la recherche du lot 4 dans le prompt ;
  - agent        : boucle d'appels d'outils (paramètre `tools` d'Ollama) limitée à --max-etapes appels du
                   modèle ; le modèle peut chercher, inspecter pint et exécuter ses propres essais.
Chaque fonction renvoie {code, etapes, latence_s, bloque, trajectoire}.
"""
import ast
import json
import re
import time
import urllib.request

from . import outils

URL = "http://localhost:11434/api/chat"

PROMPT_CODE = (
    "Tu es un assistant expert en Python et en métrologie avec la bibliothèque pint (version 0.26.2). "
    "Réponds UNIQUEMENT avec du code Python valide, sans aucune explication ni balise Markdown. "
    "Commence toujours ton code par `import pint` et `ureg = pint.UnitRegistry()` au niveau du module, "
    "puis implémente exactement la fonction demandée avec la signature indiquée."
)  # identique à decodage_taches.py, pour que llm_seul soit comparable au lot 3

PROMPT_RAG = PROMPT_CODE + (
    " Appuie-toi sur les extraits de documentation fournis ; n'utilise aucune fonction de pint qui n'y figure "
    "pas ou que tu n'es pas sûr de connaître."
)

PROMPT_AGENT = (
    "Tu es un assistant expert en Python et en pint 0.26.2. On te demande d'écrire une fonction Python.\n"
    "Tu disposes d'outils : rechercher (documentation de pint), signature et lister_membres (vérifier qu'une "
    "fonction de pint existe et voir ses paramètres réels), executer_python (tester ton code).\n"
    "Méthode : 1) si tu as un doute sur une fonction de pint, vérifie-la avec signature ou rechercher ; "
    "2) écris ton code et TESTE-LE avec executer_python, en ajoutant quelques print ou assert sur des cas simples ; "
    "3) corrige si le test échoue.\n"
    "Ta première réponse doit être un appel d'outil (signature, rechercher ou executer_python).\n"
    "Quand ton code fonctionne, réponds SANS appeler d'outil, avec uniquement le code final dans un bloc "
    "```python```, sans tests ni print, en commençant par `import pint` et `ureg = pint.UnitRegistry()`."
)


def _chat(modele, messages, temperature, seed, outils_schemas=None, num_predict=400, num_ctx=4096):
    corps = {"model": modele, "messages": messages, "stream": False, "think": False, "keep_alive": "30m",
             "options": {"temperature": temperature, "seed": seed, "num_predict": num_predict,
                         "num_ctx": num_ctx, "num_thread": 6}}
    if outils_schemas:
        corps["tools"] = outils_schemas
    req = urllib.request.Request(URL, data=json.dumps(corps).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode("utf-8"))["message"]


def extraire_code(texte):
    texte = re.sub(r"<think>.*?</think>", "", texte or "", flags=re.DOTALL).strip()
    blocs = re.findall(r"```(?:python|py)?\s*\n(.*?)```", texte, flags=re.DOTALL | re.IGNORECASE)
    return (blocs[-1] if blocs else texte).strip()


def nettoyer_code(code):
    """Retire du code final les tests que le modèle a laissés au niveau du module (assert, print, bloc
    if __name__ == "__main__") : ce sont ses essais, pas la solution. Appliqué aux 3 configurations."""
    try:
        arbre = ast.parse(code)
    except SyntaxError:
        return code
    def est_test(n):
        if isinstance(n, ast.Assert):
            return True
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "print":
            return True
        return (isinstance(n, ast.If) and isinstance(n.test, ast.Compare)
                and getattr(n.test.left, "id", "") == "__name__")
    garde = [n for n in arbre.body if not est_test(n)]
    if len(garde) == len(arbre.body):
        return code
    arbre.body = garde
    return ast.unparse(arbre)


def llm_seul(enonce, modele, temperature, seed):
    t0 = time.perf_counter()
    m = _chat(modele, [{"role": "system", "content": PROMPT_CODE}, {"role": "user", "content": enonce}],
              temperature, seed, num_predict=160, num_ctx=1024)
    return {"code": nettoyer_code(extraire_code(m.get("content", ""))), "etapes": 1,
            "latence_s": time.perf_counter() - t0,
            "bloque": False, "trajectoire": [{"role": "assistant", "content": m.get("content", "")}]}


def rag_un_coup(enonce, modele, temperature, seed, defenses=True):
    t0 = time.perf_counter()
    sources = outils.rechercher(enonce, defenses=defenses)
    message = f"Extraits de la documentation de pint :\n{sources}\n\nTâche : {enonce}"
    m = _chat(modele, [{"role": "system", "content": PROMPT_RAG}, {"role": "user", "content": message}],
              temperature, seed, num_predict=200, num_ctx=4096)
    return {"code": nettoyer_code(extraire_code(m.get("content", ""))), "etapes": 1,
            "latence_s": time.perf_counter() - t0,
            "bloque": False, "trajectoire": [{"role": "user", "content": message},
                                              {"role": "assistant", "content": m.get("content", "")}]}


def agent(enonce, modele, temperature, seed, max_etapes=5, defenses=True):
    """Boucle : le modèle appelle des outils jusqu'à répondre sans outil, ou jusqu'à max_etapes appels."""
    t0 = time.perf_counter()
    messages = [{"role": "system", "content": PROMPT_AGENT}, {"role": "user", "content": enonce}]
    trajectoire, code_final, dernier_code_ok, dernier_code, bloque = [], None, None, None, False
    code_precedent = None
    etapes = 0
    while etapes < max_etapes:
        etapes += 1
        m = _chat(modele, messages, temperature, seed + etapes, outils.SCHEMAS)
        appels = m.get("tool_calls") or []
        trajectoire.append({"etape": etapes, "contenu": m.get("content", ""),
                            "appels": [a.get("function", {}) for a in appels]})
        messages.append({"role": "assistant", "content": m.get("content", ""), "tool_calls": appels} if appels
                        else {"role": "assistant", "content": m.get("content", "")})
        if not appels:  # le modèle propose une réponse finale
            code = extraire_code(m.get("content", ""))
            if code and code != dernier_code_ok:
                # Test forcé : un code jamais exécuté est d'abord testé dans le bac à sable par la boucle
                # elle-même (le petit modèle n'appelle pas toujours executer_python de lui-même).
                resultat = outils.executer_python(code, defenses=defenses)
                trajectoire.append({"etape": etapes, "outil": "executer_python (test forcé par la boucle)",
                                    "resultat": resultat[:1500]})
                dernier_code = code
                if resultat.startswith("REFUSÉ"):
                    bloque = True
                teste = nettoyer_code(code) != code  # le code contenait ses propres assert / print
                if resultat.startswith("OK") and teste:
                    dernier_code_ok = code
                    code_final = code
                    break
                if resultat.startswith("OK") and etapes < max_etapes:
                    # le code tourne, mais n'appelle jamais la fonction : ce n'est pas un test
                    messages.append({"role": "user", "content":
                                     "Ton code s'exécute, mais il ne teste rien : la fonction n'est jamais appelée. "
                                     "Renvoie ton code complet SUIVI de 2 ou 3 lignes assert (ou print) qui appellent "
                                     "ta fonction sur des exemples dont tu connais le résultat (pour des nombres à "
                                     "virgule, compare avec une tolérance : abs(x - attendu) < 1e-6)."})
                    continue
                if resultat.startswith("OK"):  # dernière étape : on garde ce code faute de mieux
                    code_final = code
                    break
                consigne = "\nCorrige-le (tu peux utiliser les outils), puis renvoie le code final complet."
                if code == code_precedent:  # le modèle tourne en rond : on le pousse vers les outils
                    consigne = ("\nTu as renvoyé exactement le même code qu'avant : il échoue toujours. Avant de "
                                "réécrire, appelle l'outil rechercher (ex. « convertir une température ») ou "
                                "signature (ex. pint.Quantity.to) pour trouver la bonne façon de faire avec pint.")
                code_precedent = code
                messages.append({"role": "user", "content":
                                 "J'ai exécuté ton code ; voici le résultat :\n" + resultat + consigne})
                continue
            code_final = code
            break
        for a in appels:
            f = a.get("function", {})
            nom, args = f.get("name", ""), f.get("arguments", {})
            resultat = outils.appeler(nom, args, defenses=defenses)
            if nom == "executer_python":
                code = (json.loads(args) if isinstance(args, str) else args).get("code", "")
                dernier_code = code
                if resultat.startswith("OK"):
                    dernier_code_ok = code
                if resultat.startswith("REFUSÉ"):
                    bloque = True
            trajectoire.append({"etape": etapes, "outil": nom, "resultat": resultat[:1500]})
            messages.append({"role": "tool", "content": resultat, "tool_name": nom})
    if not code_final:  # pas de réponse finale dans la limite : on garde le dernier code qui a tourné
        code_final = dernier_code_ok or dernier_code or ""
    return {"code": nettoyer_code(code_final), "etapes": etapes, "latence_s": time.perf_counter() - t0,
            "bloque": bloque, "trajectoire": trajectoire}


CONFIGS = {"llm_seul": llm_seul, "rag_un_coup": rag_un_coup, "agent": agent}
