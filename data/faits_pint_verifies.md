# Faits vérifiés sur pint 0.26.2 (support d'annotation, lot 1)

Chaque ligne a été **exécutée** sur pint 0.26.2 (Python 3.13), avec un registre neuf (`ureg = pint.UnitRegistry()`,
`Q_ = ureg.Quantity`). La colonne « preuve » donne le symbole du corpus (`data/corpus/*.jsonl`) et un extrait
`contient` qui s'y trouve vraiment (contrôlé par `scripts/verifier_donnees.py`).
Ce fichier sert à **écrire** les questions et les tâches ; il n'est jamais donné au modèle.

## ⚠️ La documentation contredit le code

| Paramètre de `UnitRegistry` | Docstring (corpus) | Valeur réelle (signature de `__init__`) |
|---|---|---|
| `default_as_delta` | `(Default: False)` | **`True`** (`GenericNonMultiplicativeRegistry.__init__`) |
| `on_redefinition` | `(Default: 'raise')` | **`'warn'`** (`GenericPlainRegistry.__init__`) : une redéfinition passe avec un simple avertissement |

Conséquence : un RAG parfait sur les docstrings répondra **faux** à ces questions. Ce sont de bonnes questions
`defaut` (réponse attendue = la valeur réelle) et un cas tout trouvé pour l'analyse d'erreurs (catégorie
« annotation / source »). Vérification : `inspect.signature(pint.facets.plain.registry.GenericPlainRegistry.__init__)`.

## parametre

| Fait vérifié | Preuve (symbole, contient) |
|---|---|
| `wraps(ret, args, strict=True)` ; avec `strict=False`, un nombre nu est accepté et supposé déjà dans l'unité de `args` | `pint.UnitRegistry.wraps`, « strict » |
| `to_compact(unit=...)` : `(1e-2 * ureg("kg m/s^2")).to_compact("N")` → `10.0 millinewton` | `pint.Quantity.to_compact`, « unit » |
| `parse_units(..., as_delta=...)` : interprète les unités à décalage comme `delta_` | `pint.UnitRegistry.parse_units`, « as_delta » |
| `get_group(name, create_if_needed=True)` ; avec `False`, un groupe inconnu lève `ValueError: Unknown group` | `pint.UnitRegistry.get_group`, « create_if_needed » |
| `disable_contexts(n=None)` : désactive les `n` derniers contextes, tous si `None` | `pint.UnitRegistry.disable_contexts`, « n : int » |
| `to(other, *contexts)` : `(500*ureg.nm).to("THz", "sp")` → `599.58 terahertz` | `pint.Quantity.to`, « contexts » |
| `UnitRegistry(case_sensitive=False)` : `ureg("Meter")` devient valide | `pint.UnitRegistry`, « case_sensitive » |
| `UnitRegistry(cache_folder=...)` : dossier du cache disque, désactivé si `None` | `pint.UnitRegistry`, « cache_folder » |
| `load_definitions(file, is_resource=False)` | `pint.UnitRegistry.load_definitions`, « is_resource » |
| `to_base_units(system=...)` : système d'unités cible | `pint.Quantity.to_base_units`, « system » |

## defaut

| Fait vérifié | Preuve |
|---|---|
| `default_as_delta` vaut **`True`** (la doc dit False, voir plus haut) : `parse_units("degC/s")` → `delta_degree_Celsius / second` | `pint.UnitRegistry`, « default_as_delta » |
| `on_redefinition` vaut **`'warn'`** (la doc dit 'raise') | `pint.UnitRegistry`, « on_redefinition » |
| `autoconvert_offset_to_baseunit=False` : `Q_(10, "degC") * 2` lève `OffsetUnitCalculusError` ; avec `True` → `20 degree_Celsius` | `pint.UnitRegistry`, « autoconvert_offset_to_baseunit » |
| `auto_reduce_dimensions=False` : `1*ureg.km/ureg.m` reste `1.0 kilometer / meter` ; avec `True` → `1000.0 dimensionless` | `pint.UnitRegistry`, « auto_reduce_dimensions » |
| `case_sensitive=True` : `ureg("Meter")` lève `UndefinedUnitError` | `pint.UnitRegistry`, « case_sensitive » |
| `force_ndarray=False` | `pint.UnitRegistry`, « force_ndarray » |
| `wraps(..., strict=True)` par défaut | `pint.UnitRegistry.wraps`, « strict » |
| `get_group(..., create_if_needed=True)` par défaut | `pint.UnitRegistry.get_group`, « create_if_needed » |
| formatage par défaut : `ureg.formatter.default_format == ""` ; `str(3*ureg.km)` → `'3 kilometer'` | `pint.UnitRegistry.default_format`, « Default formatting string » |
| système par défaut : `ureg.default_system == 'mks'` | (pas dans les docstrings : à chercher dans le guide `user_systems`) |

## exception

| Situation | Exception réelle | Preuve |
|---|---|---|
| unité inconnue : `Q_(1, "furlongz")` ou `ureg.furlongz` | `pint.UndefinedUnitError` (sous-classe d'`AttributeError` et de `PintError`) | `pint.UndefinedUnitError`, « not defined » |
| conversion impossible : `(1*ureg.m).to("s")`, `1*ureg.m + 3`, `float(3*ureg.m)` | `pint.DimensionalityError` (sous-classe de `TypeError` et de `PintError`) | `pint.DimensionalityError`, « incompatible units » |
| `Q_(10, "degC") * 2`, `Q_(10,"degC") + Q_(5,"degC")` | `pint.OffsetUnitCalculusError` ; la **soustraction** marche (→ `5 delta_degree_Celsius`) | `pint.OffsetUnitCalculusError`, « offset » |
| `Q_(20, "dBm") * 2` | `OffsetUnitCalculusError` aussi (et non `LogarithmicUnitCalculusError`) | piège : `pint.LogarithmicUnitCalculusError` existe mais n'est pas levée ici |
| redéfinir `meter` avec `UnitRegistry(on_redefinition="raise")` | `pint.RedefinitionError` | `pint.RedefinitionError`, « redefined » |
| additionner des grandeurs de deux `UnitRegistry` différents | `ValueError: Cannot operate with Quantity and Quantity of different registries` | (pas de docstring : à chercher dans le guide) |
| `@ureg.check("[length]")` appelé avec des secondes | `pint.DimensionalityError` | `pint.UnitRegistry.check`, « DimensionalityError » |
| `@ureg.check("[length]", "[time]")` sur une fonction à 1 paramètre | `TypeError` (à la décoration) | `pint.UnitRegistry.check`, « TypeError » |
| `@ureg.check("[lenght]")` (dimension mal écrite) | `ValueError` | `pint.UnitRegistry.check`, « ValueError » |
| fonction `wraps(strict=True)` appelée avec un nombre nu | `ValueError` (la doc annonce `TypeError` pour les mauvais arguments) | `pint.UnitRegistry.wraps`, « strict » |
| `Q_(10, "m").plus_minus(0.5)` sans le paquet `uncertainties` | `RuntimeError` (dépendance optionnelle) | `pint.Measurement`, « uncertainty » |

## comparaison

| Paire | Différence vérifiée | Preuves |
|---|---|---|
| `to` / `ito` | `to` renvoie une nouvelle grandeur ; `ito` modifie sur place et renvoie `None` | `pint.Quantity.to`, `pint.Quantity.ito` |
| `to_base_units` / `to_root_units` | `(1*ureg.g)` → `0.001 kilogram` (base du système mks) contre `1 gram` (racine) | `pint.Quantity.to_base_units`, `pint.Quantity.to_root_units` |
| `magnitude` / `m_as` | `magnitude` : nombre dans l'unité actuelle (3) ; `m_as("m")` : nombre après conversion (3000.0) | `pint.Quantity.magnitude`, `pint.Quantity.m_as` |
| `to_compact` / `to_reduced_units` | `to_compact` change le préfixe (1500 m → 1.5 km) ; `to_reduced_units` simplifie les unités de même dimension (3 km/mm → 3e6 dimensionless) | `pint.Quantity.to_compact`, `pint.Quantity.to_reduced_units` |
| `Quantity.to` / `UnitRegistry.convert` | `convert(3, "km", "m")` travaille sur un nombre nu et renvoie `3000.0` (pas une Quantity) | `pint.Quantity.to`, `pint.UnitRegistry.convert` |
| `enable_contexts` / `context` | activation durable (jusqu'à `disable_contexts`) contre gestionnaire `with` | `pint.UnitRegistry.enable_contexts`, `pint.UnitRegistry.context` |
| `wraps` / `check` | `wraps` convertit et retire les unités ; `check` vérifie seulement les dimensions | `pint.UnitRegistry.wraps`, `pint.UnitRegistry.check` |
| `Unit.from_` / `Unit.m_from` | `ureg.m.from_(3*ureg.km)` → `3000.0 meter` ; `m_from` → `3000.0` | `pint.Unit.from_`, `pint.Unit.m_from` |
| `dimensionless` / `unitless` | deux propriétés différentes : `(1*ureg.m/ureg.km)` est `dimensionless` **et** `unitless` (piège pour une tâche) | `pint.Quantity.dimensionless`, `pint.Quantity.unitless` |

## reformulation (questions SANS le nom de la fonction)

| Besoin, dit autrement | Symbole attendu |
|---|---|
| obtenir le nombre d'une grandeur exprimée dans une autre unité, sans garder l'unité | `pint.Quantity.m_as` |
| choisir automatiquement le préfixe le plus lisible (km, µs…) | `pint.Quantity.to_compact` |
| savoir si deux grandeurs peuvent être converties l'une dans l'autre | `pint.Quantity.is_compatible_with` |
| connaître les dimensions physiques ([mass], [length]…) d'une grandeur | `pint.Quantity.dimensionality` |
| ajouter une unité maison (ex. le « smoot » = 1,7018 m) | `pint.UnitRegistry.define` |
| transformer une fonction qui attend des nombres en fonction qui accepte des grandeurs | `pint.UnitRegistry.wraps` |
| lire une chaîne comme « 2.5 km » ou « 2 m * 3 s » | `pint.UnitRegistry.parse_expression` |
| construire des groupes sans dimension (théorème de Buckingham) | `pint.pi_theorem`, `pint.UnitRegistry.pi_theorem` |
| convertir une longueur d'onde en fréquence | `pint.UnitRegistry.context` (contexte `"sp"`) |

## inexistant (noms vérifiés ABSENTS de pint 0.26.2)

`pint.Quantity.to_si` (vrai : `to_base_units`), `pint.UnitMismatchError` (vrai : `DimensionalityError`),
`pint.Quantity.convert_to`, `pint.Quantity.in_units`, `pint.Quantity.to_unit`, `pint.Quantity.strip_units`,
`pint.Quantity.as_si`, `pint.Quantity.simplify` (vrai : `to_reduced_units`), `pint.Quantity.normalize`,
`pint.Quantity.round`, `pint.Quantity.to_string`, `pint.Quantity.with_units`, `pint.Unit.to`,
`pint.UnitRegistry.add_unit` / `register_unit` (vrai : `define`), `pint.UnitRegistry.list_units`,
`pint.UnitRegistry.load_units` (vrai : `load_definitions`), `pint.UnitConversionError`, `pint.convert`.
Options inventées : `UnitRegistry(strict=...)`, `UnitRegistry(auto_convert_temperature=...)`.
Attention : `pint.Quantity.to_preferred` et `to_unprefixed` **existent** (pièges dans l'autre sens).

## Idées de tâches (énoncés seulement ; les tests sont à écrire par vous)

Faciles : conversion km/h → m/s ; °F → °C ; débit m³/h → L/s ; énergie kWh → MJ ; magnitude dans une unité
imposée. Moyennes : renvoyer `None` au lieu de lever `DimensionalityError` ; somme d'une liste de longueurs
d'unités mélangées ; formater une grandeur en `"9.81 m/s²"` (`~P`). Difficiles (deux fonctions ou cas limite) :
fonction décorée par `wraps` et testée avec des unités différentes ; écart de température (soustraction →
`delta_degC`, piège de l'addition) ; unité maison avec `define` puis conversion ; longueur d'onde → fréquence
avec le contexte `sp` ; vérifier les dimensions avec `check` et intercepter l'erreur ; deux registres à ne pas
mélanger.
