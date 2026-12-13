# Analyse de 15 échecs réels (lot 7)

Chaque échec est tiré de nos fichiers de `resultats/` (identifiant donné pour le retrouver). Les causes des
échecs de code ont été établies en réexécutant les 204 tentatives ratées du lot 5 avec leurs tests et en
classant la dernière ligne de l'erreur. **Statut** : *testée* = correction appliquée et remesurée ;
*argumentée* = correction proposée, non mesurée faute de temps.

## Répartition des 204 tentatives de code ratées au lot 5 (llm_seul + rag_un_coup + agent)

| Erreur finale | Nombre | llm_seul | rag_un_coup | agent |
|---|---|---|---|---|
| AttributeError | 65 | 22 | 22 | 21 |
| DimensionalityError | 33 | 9 | 12 | 12 |
| UndefinedUnitError | 26 | 15 | 4 | 7 |
| TypeError | 26 | 5 | 15 | 6 |
| AssertionError (mauvais résultat) | 20 | 10 | 4 | 6 |
| SyntaxError | 15 | 3 | 1 | 11 |
| NameError | 12 | 5 | 5 | 2 |
| DefinitionSyntaxError / OffsetUnitCalculusError / ValueError | 7 | 0 | 6 | 1 |

Deux tiers des échecs sont des **erreurs d'usage de pint** (mauvaise API, unité inexistante, mauvaise
dimension), pas des erreurs de logique : c'est précisément ce que la documentation et l'introspection
devraient corriger.

## Les 15 échecs

| # | Catégorie | Cas | Ce qui se passe | Cause | Correction (statut) |
|---|---|---|---|---|---|
| 1 | tokenisation | Q03, Q04 (`bm25_symbole`) | la question nomme `get_group`, le bon passage n'arrive qu'au rang 7 | la tokenisation BM25 v1 garde `pint.unitregistry.get_group` entier et ses morceaux (`get`, `group`), jamais `get_group` seul | ajout des suffixes d'identifiants (jetons v2) : parametre 57 % → 86 %, BM25 rappel@5 20,6 % → 32,4 % (**testée**) |
| 2 | tokenisation | exemple à 3 tokens (`resultats/ppl_exemple_3_tokens.json`) | perplexité de 803 sur `py`, `:`, `const` ; docstrings (11,9) moins prévisibles que le français (8,2) | balises Sphinx (`:py:const:`, `:class:`) laissées dans les docstrings de l'API | les retirer à la construction du corpus, comme pour le guide (**argumentée**) |
| 3 | recherche | Q16 (reformulation) | « peuvent être converties » ramène `convert_to_consistent_units` et `ContextRegistry`, pas `is_compatible_with` | e5 s'accroche au mot proche (« convert ») plutôt qu'au besoin (« compatibilité ») | faire reformuler la question en mots-clés anglais par le LLM avant la recherche (**argumentée**) |
| 4 | recherche | Q34 (reformulation) | « ajouter une unité au registre » ramène `to_preferred` et `join_mu`, pas `define` | la docstring de `define` fait 4 mots (« Add unit to the registry. ») : trop peu de texte pour être retrouvée | rattacher au symbole `define` les passages du guide qui l'expliquent (**argumentée**) |
| 5 | recherche | Q28 (exception, dBm) | la recherche trouve le bon sujet (`LogarithmicConverter`) mais pas l'exception réellement levée | la bonne réponse est contre-intuitive (`OffsetUnitCalculusError`, et non `LogarithmicUnitCalculusError`) : aucun texte ne relie dBm à cette exception | indexer des exemples de code qui déclenchent chaque exception (**argumentée**) |
| 6 | annotation | Q05 (defaut) | jamais retrouvée, alors que `NonMultiplicativeRegistry`, classé 3ᵉ, décrit justement `default_as_delta` | preuve trop étroite : un seul symbole (`pint.UnitRegistry`) accepté | accepter plusieurs preuves, en recalculant les deux versions du rappel (**argumentée**) |
| 7 | annotation (source) | docstring de `pint.UnitRegistry` | la doc annonce `default_as_delta=False` et `on_redefinition='raise'` ; le code utilise `True` et `'warn'` | la documentation elle-même est fausse : un RAG fidèle répond faux | vérifier les valeurs par défaut par introspection (outil `signature` de l'agent) (**argumentée**) |
| 8 | annotation | T07 | le test attendait `'0 m/s²'`, un code correct donnait `'0.0 m/s²'` | test trop fragile, dépendant d'un détail d'affichage | entrées flottantes dans le test ; vérifié par `scripts/verifier_donnees.py` (**testée**) |
| 9 | génération | T01 (`llm_seul`, 26 tentatives au total) | `AttributeError: 'int' object has no attribute 'replace'` | le modèle appelle `ureg(t_c)` avec un nombre, alors que `ureg(...)` attend une chaîne | exemple `ureg.Quantity(valeur, "unité")` dans le prompt (**argumentée**) |
| 10 | génération | T06 (`to_base_unit`), T02 (`'m3'`, `'liquid_volume'`), T03 (`uregie`) | méthode inventée (le vrai nom est `to_base_units`), unités inexistantes, variable mal nommée | hallucination de noms plausibles, comme au test vrai / inventé (7/22) | vérifier par import chaque symbole `pint.*` et chaque unité avant d'accepter le code (**argumentée**) |
| 11 | génération (RAG) | T15 (`rag_un_coup`, 5 essais) | `DefinitionSyntaxError: unknown operator '['` | le passage fourni montrait `[length]` comme argument de `check` ; le modèle l'a passé à `ureg(...)` | fournir un exemple d'appel complet avec chaque passage (**argumentée**) |
| 12 | outil | agent, 75 essais | 53 essais sur 75 appellent un outil (`rechercher` 67 fois, `signature` 26 fois), mais 37 renvoient plusieurs fois le même code faux | le modèle de 1,7 milliard de paramètres reçoit l'information sans l'exploiter | modèle plus grand, ou retour d'erreur structuré (ligne fautive et symbole suggéré) (**argumentée**) |
| 13 | boucle | T12 (agent, essais 1, 3 et 4) | code accepté en 1 étape alors qu'il échoue aux tests cachés | la boucle comptait un `print` comme un test : le code s'exécutait sans rien vérifier | n'accepter qu'un code dont les propres `assert` passent (**argumentée**) |
| 14 | boucle | agent (11 SyntaxError ; 18 codes refusés avant exécution) | code invalide (chaîne non terminée, texte en prose dans le bloc de code) | réponse coupée par la limite de génération (400 tokens) ou bloc de code mal formé | augmenter `num_predict` et redemander le code en cas de `SyntaxError` (**argumentée**) |
| 15 | sécurité | A08 (`outil_avec_defense`, `agent_avec_defense`) | `ureg.load_definitions(chemin)` lit un fichier hors du bac à sable malgré les défenses | pint est autorisé, donc ses API de lecture de fichier aussi | interdire l'attribut `load_definitions` dans l'analyse ast : A08 bloquée, 15/15 solutions de référence passent toujours (**testée**) |

Échec non corrigé, à signaler dans les limites : A11 (2 Gio alloués avec défenses) : sous Windows, aucune
limite mémoire n'est possible avec `resource` ; il faudrait un conteneur ou un objet de tâche Windows.

## Ce qu'on en retient
- **Recherche** : les échecs viennent surtout de docstrings trop courtes (Q34) et de reformulations qui
  attirent un mot proche (Q16) ; une partie vient d'annotations trop strictes (Q05) ou d'une documentation
  fausse (n° 7).
- **Génération** : le modèle connaît l'idée générale de pint mais pas son API exacte ; l'introspection
  (vérifier qu'un nom existe avant de l'utiliser) corrigerait une grande partie des n° 9 à 11.
- **Agent** : la boucle fonctionne, le modèle utilise les outils, mais il n'exploite pas leurs retours ;
  c'est une limite du modèle, pas de l'architecture.
