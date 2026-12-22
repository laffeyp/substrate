# Deck: docs-specs-product, cards 161–190

The group is the 2 files `CHUNKS.md` lists under "docs-specs-product", all in substrate. The cards are written against substrate `28293b02` and substrate-ui `f188eacc`. Cards 166–190 stay unused.

## Concerns (plan pass 6, FORM-substrate.md "Specs", T0)

Amend `docs/specs/product_spec/draft8.md` requirements **F-API-1**, **F-COMP-1**–**F-COMP-3**, **F-PRED-1**, and **F-PROD-1** (`Body` / remove `ContextBody`), and `docs/specs/design_spec/draft2.md` **§6.5**, so they match the code after pass 6 removes deprecated forms. Grounds: `PLAN-2026-12-16-refactor-direction-r4.md` pass 6; `pass-6/T0.md`; `docs/api.md`; `src/substrate/predicate/predicate.py`, `producer/producer.py`, `producer/topology_producer.py`, `producer/input_producer.py`, `topology/topology.py`, `topology/at_rest.py`, `topology/runtime.py`.

No earlier deck leaves these two files changed.

## Inventory (A2, substrate `28293b02`)

| Command | Output |
| --- | --- |
| `git grep -nP 'Fragment\|run\(topology\)\|ContextBody\|host-language callable\|embedded substrate instance\|external injection' -- docs/specs/product_spec/draft8.md docs/specs/design_spec/draft2.md` | product: 353, 390, 570, 606–607, 864; design: 190, 695–696, 1112 |
| `git grep -n 'F-API-1\|F-COMP-1\|F-PRED-1\|F-PROD-1' -- docs/specs/product_spec/draft8.md` | normative bullets at 351, 390, 570–579, 606–612; changelog cross-refs at 13–19, 911–916 (history — not carded) |
| `git grep -n '### 6.5' -- docs/specs/design_spec/draft2.md` | 1085 |

### Instances → cards

| Path | Lines | What is there | Card |
| --- | --- | --- | --- |
| `docs/specs/product_spec/draft8.md` | 390–404 | F-PRED-1: callable `(event, views)` | 161 |
| `docs/specs/product_spec/draft8.md` | 351–358 | F-PROD-1: `ContextBody` | 162 |
| `docs/specs/product_spec/draft8.md` | 570–582 | F-COMP-1..3: embedded substrate | 163 |
| `docs/specs/product_spec/draft8.md` | 606–612 | F-API-1: `Fragment`, `run(topology)` | 164 |
| `docs/specs/design_spec/draft2.md` | 1085–1127 | §6.5: file injection, external injection | 165 |

Out of scope per brief: changelog/header lines, conformance §7 item 7, R-3, D-9 wording, design §3–§4 builder narrative, `history/` drafts.

### Cross-package

None. Cards cite `docs/api.md` and source modules for facts only; they change no file outside the group.

### Gaps filled (B5)

None. Plan and `docs/api.md` fix the target text.

## Card table

| # | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 161 | product-f-pred-1-matches-predicate-class | docstring | `docs/specs/product_spec/draft8.md` | none |
| 162 | product-f-prod-1-body-without-contextbody | docstring | `docs/specs/product_spec/draft8.md` | none |
| 163 | product-f-comp-matches-topology-producer | docstring | `docs/specs/product_spec/draft8.md` | none |
| 164 | product-f-api-1-without-fragment | docstring | `docs/specs/product_spec/draft8.md` | none |
| 165 | design-6-5-input-producer-resume | docstring | `docs/specs/design_spec/draft2.md` | none |

Build order: 161–165 in any order (disjoint sections).

## Coverage

Every instance in the inventory table has exactly one card. Changelog-only mentions of the same requirement IDs are left as historical narrative.