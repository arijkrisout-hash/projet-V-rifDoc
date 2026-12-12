"""Prépare les jeux de données LoRA (150 train, 30 test) au format messages JSON."""
import importlib
import json
import os
import random

SYSTEM_PROMPT = (
    "Tu es un assistant technique pour la bibliothèque Python pint 0.26.2. "
    "Réponds uniquement par un objet JSON valide sans texte autour ni balises Markdown, "
    'avec exactement les clés : "reponse" (chaîne), "symboles" (liste de symboles pint) et "code" (extrait Python).'
)

FAUX_SYMBOLES = [
    ("pint.Quantity.to_si", "pint.Quantity.to_base_units", "q.to_base_units()"),
    ("pint.UnitMismatchError", "pint.DimensionalityError", "except pint.DimensionalityError:"),
    ("pint.UnitRegistry.convert_value", "pint.UnitRegistry.convert", "ureg.convert(10, 'km', 'm')"),
    ("pint.Quantity.is_compatible", "pint.Quantity.is_compatible_with", "q.is_compatible_with('m')"),
    ("pint.UnitRegistry.parse_quantity", "pint.UnitRegistry.Quantity", "ureg.Quantity('5 km')"),
    ("pint.Quantity.set_unit", "pint.Quantity.ito", "q.ito('cm')"),
    ("pint.UnitRegistry.load_units", "pint.UnitRegistry.load_definitions", "ureg.load_definitions('units.txt')"),
    ("pint.Quantity.strip_units", "pint.Quantity.magnitude", "val = q.magnitude"),
    ("pint.UnitRegistry.get_base_unit", "pint.UnitRegistry.get_base_units", "ureg.get_base_units('N')"),
    ("pint.Quantity.to_compact_si", "pint.Quantity.to_compact", "q.to_compact()"),
    ("pint.OffsetUnitError", "pint.OffsetUnitCalculusError", "except pint.OffsetUnitCalculusError:"),
    ("pint.UnitRegistry.register_context", "pint.UnitRegistry.add_context", "ureg.add_context(ctx)"),
    ("pint.Quantity.check_dimension", "pint.Quantity.check", "q.check('[length]')"),
    ("pint.UnitRegistry.default_registry", "pint.get_application_registry", "ureg = pint.get_application_registry()"),
    ("pint.Quantity.as_tuple", "pint.Quantity.to_tuple", "q.to_tuple()"),
    ("pint.UnitRegistry.define_prefix", "pint.UnitRegistry.define", "ureg.define('my_prefix- = 1e3')"),
    ("pint.Quantity.simplify_units", "pint.Quantity.ito_reduced_units", "q.ito_reduced_units()"),
    ("pint.UnitRegistry.validate_unit", "pint.UnitRegistry.parse_units", "ureg.parse_units('m/s')"),
]


def symbole_existe(nom: str) -> bool:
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


def premiere_phrase(doc: str) -> str:
    texte = " ".join(l.strip() for l in (doc or "").splitlines() if l.strip())
    texte = texte.replace(":py:const:", "").replace(":py:class:", "").replace(":py:meth:", "").replace("``", "`")
    if "." in texte:
        texte = texte.split(".", 1)[0] + "."
    return texte[:160].strip() or "Membre officiel de la bibliothèque pint."


def exemple_code(sym: str, sig: str) -> str:
    court = sym.rsplit(".", 1)[-1]
    if "UnitRegistry." in sym:
        return f"import pint\nureg = pint.UnitRegistry()\n# Appel : ureg.{court}(...)"
    if "Quantity." in sym:
        return f"import pint\nureg = pint.UnitRegistry()\nq = 10 * ureg.meter\n# Méthode : q.{court}(...)"
    if "Error" in sym:
        return f"import pint\ntry:\n    pass\nexcept {sym}:\n    pass"
    return f"import pint\n# Utilisation de {sym}{sig or '()'}"


def main():
    random.seed(42)
    corpus = []
    with open("data/corpus/pint.jsonl", encoding="utf-8") as f:
        for ligne in f:
            if ligne.strip():
                e = json.loads(ligne)
                sid = e.get("id", "")
                if sid.startswith("pint.") and symbole_existe(sid) and e.get("doc"):
                    corpus.append(e)

    random.shuffle(corpus)
    train_items, test_items = [], []

    # 1. Exemples issus de vrais symboles Pint (disjoints entre train et test)
    idx = 0
    while (len(train_items) < 135 or len(test_items) < 27) and idx < len(corpus):
        e = corpus[idx]
        idx += 1
        sid = e["id"]
        sig = e.get("signature") or "()"
        desc = premiere_phrase(e["doc"])
        code = exemple_code(sid, sig)

        if len(test_items) < 27 and idx % 6 == 0:
            q = f"Quel est le rôle et la signature de `{sid}` dans pint ?"
            rep = f"{sid}{sig} : {desc}"
            cible = {"reponse": rep, "symboles": [sid], "code": code}
            test_items.append({
                "id": f"lora_test_{len(test_items)+1:03d}",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": q},
                    {"role": "assistant", "content": json.dumps(cible, ensure_ascii=False)},
                ],
            })
        elif len(train_items) < 135:
            if idx % 2 == 0:
                q = f"À quoi sert `{sid}` dans pint et comment l'appeler ?"
                rep = f"{sid}{sig} permet : {desc}"
            else:
                q = f"Donne la signature Python et un exemple minimal pour `{sid}`."
                rep = f"La signature de {sid} est {sig}. {desc}"
            cible = {"reponse": rep, "symboles": [sid], "code": code}
            train_items.append({
                "id": f"lora_train_{len(train_items)+1:03d}",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": q},
                    {"role": "assistant", "content": json.dumps(cible, ensure_ascii=False)},
                ],
            })

    # 2. Exemples de fonctions/exceptions inexistantes (15 train, 3 test)
    for k, (faux, vrai, code_alt) in enumerate(FAUX_SYMBOLES):
        q = f"Comment utiliser `{faux}` dans pint 0.26.2 ?"
        rep = f"Le symbole `{faux}` n'existe pas dans pint. Utilisez plutôt `{vrai}`."
        cible = {"reponse": rep, "symboles": [vrai] if symbole_existe(vrai) else [], "code": code_alt}
        entree = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": q},
                {"role": "assistant", "content": json.dumps(cible, ensure_ascii=False)},
            ]
        }
        if k < 15:
            entree["id"] = f"lora_train_{len(train_items)+1:03d}"
            train_items.append(entree)
        else:
            entree["id"] = f"lora_test_{len(test_items)+1:03d}"
            test_items.append(entree)

    random.shuffle(train_items)
    os.makedirs("data/lora", exist_ok=True)
    with open("data/lora/train.jsonl", "w", encoding="utf-8") as f:
        for e in train_items:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    with open("data/lora/test.jsonl", "w", encoding="utf-8") as f:
        for e in test_items:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    cle = lambda x: json.dumps(x["messages"], sort_keys=True, ensure_ascii=False)
    fuite = len({cle(x) for x in train_items} & {cle(x) for x in test_items})
    print(f"Généré : {len(train_items)} train, {len(test_items)} test | fuite = {fuite}")


if __name__ == "__main__":
    main()
