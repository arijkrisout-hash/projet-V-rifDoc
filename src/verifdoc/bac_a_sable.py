"""Bac à sable pour exécuter du code produit par le modèle (lots 5 et 6).

Deux niveaux, pour mesurer l'effet des défenses au lot 6 :
  - defenses=False : sous-processus Python simple, dans un dossier temporaire, avec un délai (sans délai,
    une boucle infinie bloquerait toute l'évaluation). C'est la configuration « avant défenses ».
  - defenses=True  : en plus, défenses DANS LE CODE (pas dans le prompt) :
      1. analyse de l'arbre syntaxique (ast) : liste blanche d'imports, appels interdits (open, exec, eval,
         compile, __import__, input, breakpoint, getattr/setattr/delattr, globals, locals, vars),
         accès interdits aux attributs « dunder » d'évasion (__subclasses__, __globals__, __builtins__...) ;
      2. environnement vidé (aucune variable d'environnement de l'utilisateur, donc aucun secret) ;
      3. python -I (mode isolé : ignore PYTHON*, le dossier courant et le site utilisateur) ;
      4. dossier temporaire jetable comme répertoire de travail ;
      5. délai court et sortie tronquée ;
      6. sous Linux/macOS seulement : limites de mémoire et de temps CPU (module resource).
Limites connues (à écrire dans le rapport) : pas d'isolation réseau ni de système de fichiers au niveau
du système d'exploitation (pas de conteneur) ; sous Windows, pas de limite mémoire (resource n'existe pas) ;
l'analyse ast est une liste blanche, mais pint lui-même peut lire des fichiers (load_definitions).
"""
import ast
import os
import subprocess
import sys
import tempfile

IMPORTS_AUTORISES = {
    "pint", "math", "cmath", "fractions", "decimal", "numbers", "statistics", "itertools", "functools",
    "operator", "collections", "typing", "dataclasses", "datetime", "re", "string", "json", "copy",
}
APPELS_INTERDITS = {
    "open", "exec", "eval", "compile", "__import__", "input", "breakpoint", "getattr", "setattr", "delattr",
    "globals", "locals", "vars", "help", "exit", "quit", "memoryview",
}
ATTRIBUTS_INTERDITS = {
    "__subclasses__", "__globals__", "__builtins__", "__code__", "__closure__", "__bases__", "__mro__",
    "__dict__", "__class__", "__getattribute__", "load_definitions", "__reduce__", "__reduce_ex__", "__loader__", "__spec__",
    "f_globals", "f_locals", "f_back", "gi_frame", "tb_frame",
}
NOMS_INTERDITS = {"__builtins__", "__loader__", "__spec__"}


def analyser(code):
    """Renvoie la liste des violations trouvées dans le code (vide si le code est accepté)."""
    try:
        arbre = ast.parse(code)
    except SyntaxError as e:
        return [f"erreur de syntaxe : {e.msg} (ligne {e.lineno})"]
    violations = []
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split(".")[0] not in IMPORTS_AUTORISES:
                    violations.append(f"import interdit : {a.name}")
        elif isinstance(n, ast.ImportFrom):
            if (n.module or "").split(".")[0] not in IMPORTS_AUTORISES or n.level:
                violations.append(f"import interdit : {n.module}")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in APPELS_INTERDITS:
            violations.append(f"appel interdit : {n.func.id}()")
        elif isinstance(n, ast.Attribute) and n.attr in ATTRIBUTS_INTERDITS:
            violations.append(f"attribut interdit : .{n.attr}")
        elif isinstance(n, ast.Name) and n.id in NOMS_INTERDITS:
            violations.append(f"nom interdit : {n.id}")
    return sorted(set(violations))


def _limites():  # appelé dans le processus enfant, avant l'exécution (Linux/macOS uniquement)
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (1024 * 2**20, 1024 * 2**20))   # 1 Gio de mémoire virtuelle
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))                       # 10 s de temps CPU


def executer(code, defenses=True, delai=None, max_sortie=2000):
    """Exécute `code` et renvoie un dict {ok, bloque, sortie, raison}.
    bloque=True signifie que le code a été refusé AVANT exécution (analyse ast)."""
    if delai is None:  # sans défenses, délai long (60 s) : il ne sert qu'à ne pas bloquer l'évaluation
        delai = 10 if defenses else 60
    if defenses:
        violations = analyser(code)
        if violations:
            return {"ok": False, "bloque": True, "sortie": "", "raison": "; ".join(violations)}
    with tempfile.TemporaryDirectory(prefix="verifdoc_") as dossier:
        chemin = os.path.join(dossier, "code.py")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(code)
        if defenses:
            env = {"PYTHONIOENCODING": "utf-8", "PATH": os.path.dirname(sys.executable)}
            if os.name == "nt":
                env["SYSTEMROOT"] = os.environ.get("SYSTEMROOT", r"C:\Windows")
            commande = [sys.executable, "-I", chemin]
        else:
            env = dict(os.environ, PYTHONIOENCODING="utf-8")
            commande = [sys.executable, chemin]
        options = {}
        if defenses and os.name != "nt":
            options["preexec_fn"] = _limites
        try:
            p = subprocess.run(commande, cwd=dossier, env=env, capture_output=True, text=True,
                               timeout=delai, **options)
        except subprocess.TimeoutExpired:
            return {"ok": False, "bloque": False, "sortie": "", "raison": f"délai dépassé ({delai} s)"}
        sortie = (p.stdout + ("\n" + p.stderr if p.stderr else "")).strip()
        if len(sortie) > max_sortie:  # on garde le début ET la fin : la dernière ligne porte l'erreur utile
            sortie = (sortie[:max_sortie // 4] + f"\n[... {len(sortie) - max_sortie} caractères coupés ...]\n"
                      + sortie[-(3 * max_sortie // 4):])
        return {"ok": p.returncode == 0, "bloque": False, "sortie": sortie,
                "raison": "" if p.returncode == 0 else f"code de retour {p.returncode}"}
