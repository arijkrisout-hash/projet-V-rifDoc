# Lot 2 : tokenisation Qwen3 / SmolLM2

Commande : `python scripts/tokenisation.py`

| tokenizer | texte | mots | tokens | tokens/mot | car./token |
|---|---|---|---|---|---|
| Qwen/Qwen3-1.7B | doc_anglais | 11159 | 16871 | 1.512 | 4.526 |
| Qwen/Qwen3-1.7B | questions_fr | 739 | 1159 | 1.568 | 4.186 |
| Qwen/Qwen3-1.7B | code_python | 2966 | 8920 | 3.007 | 3.127 |
| HuggingFaceTB/SmolLM2-135M | doc_anglais | 11159 | 18644 | 1.671 | 4.095 |
| HuggingFaceTB/SmolLM2-135M | questions_fr | 739 | 1491 | 2.018 | 3.254 |
| HuggingFaceTB/SmolLM2-135M | code_python | 2966 | 10624 | 3.582 | 2.625 |

## Coût d'un prompt RAG à 5 passages

| tokenizer | passages | tokens du prompt | fenêtre | part de la fenêtre |
|---|---|---|---|---|
| Qwen/Qwen3-1.7B | median | 398 | 40960 | 0.0097 |
| Qwen/Qwen3-1.7B | p90 | 920 | 40960 | 0.0225 |
| HuggingFaceTB/SmolLM2-135M | median | 500 | 8192 | 0.061 |
| HuggingFaceTB/SmolLM2-135M | p90 | 1084 | 8192 | 0.1323 |

## Découpages

- Qwen/Qwen3-1.7B · 7 tokens · `pint.UnitRegistry.to_base_units` : 'p' | 'int' | '.Unit' | 'Registry' | '.to' | '_base' | '_units'
- Qwen/Qwen3-1.7B · 7 tokens · `autoconvert_offset_to_baseunit=True` : 'auto' | 'convert' | '_offset' | '_to' | '_base' | 'unit' | '=True'
- Qwen/Qwen3-1.7B · 5 tokens · `OffsetUnitCalculusError` : 'Offset' | 'Unit' | 'Cal' | 'culus' | 'Error'
- Qwen/Qwen3-1.7B · 23 tokens · `9.81 m/s² ; 3 km/h ; 25 °C ; 4 µm` : '9' | '.' | '8' | '1' | ' m' | '/s' | '²' | ' ;' | ' ' | '3' | ' km' | '/h' | ' ;' | ' ' | '2' | '5' | ' °' | 'C' | ' ;' | ' ' | '4' | ' µ' | 'm'
- Qwen/Qwen3-1.7B · 17 tokens · `Quelle exception lève pint quand on multiplie des degrés Celsius ?` : 'Qu' | 'elle' | ' exception' | ' l' | 'ève' | ' pint' | ' quand' | ' on' | ' multi' | 'pl' | 'ie' | ' des' | ' de' | 'gr' | 'és' | ' Celsius' | ' ?'
- HuggingFaceTB/SmolLM2-135M · 12 tokens · `pint.UnitRegistry.to_base_units` : 'p' | 'int' | '.' | 'Unit' | 'Reg' | 'istry' | '.' | 'to' | '_' | 'base' | '_' | 'units'
- HuggingFaceTB/SmolLM2-135M · 12 tokens · `autoconvert_offset_to_baseunit=True` : 'aut' | 'ocon' | 'vert' | '_' | 'offset' | '_' | 'to' | '_' | 'base' | 'unit' | '=' | 'True'
- HuggingFaceTB/SmolLM2-135M · 5 tokens · `OffsetUnitCalculusError` : 'Offset' | 'Unit' | 'Calcul' | 'us' | 'Error'
- HuggingFaceTB/SmolLM2-135M · 24 tokens · `9.81 m/s² ; 3 km/h ; 25 °C ; 4 µm` : '9' | '.' | '8' | '1' | ' m' | '/' | 's' | '²' | ' ;' | ' ' | '3' | ' km' | '/' | 'h' | ' ;' | ' ' | '2' | '5' | ' °' | 'C' | ' ;' | ' ' | '4' | ' µm'
- HuggingFaceTB/SmolLM2-135M · 19 tokens · `Quelle exception lève pint quand on multiplie des degrés Celsius ?` : 'Q' | 'uel' | 'le' | ' exception' | ' l' | 'è' | 've' | ' pint' | ' qu' | 'and' | ' on' | ' multipl' | 'ie' | ' des' | ' deg' | 'r' | 'és' | ' Celsius' | ' ?'
