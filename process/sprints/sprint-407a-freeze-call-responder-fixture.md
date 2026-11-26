# Sprint 407a — freeze the call_responder seam into a test fixture (stage 6 finish, 1/3)

```yaml
---
id: 407a
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). tests/support/frozen_model_calls.py created — _has_system_channel, joined_prompt, call_responder, call_responder_metered copied character-for-character from adapters/models.py (:959-1031); AST source-segment compare at grade: all four IDENTICAL to live. Imports only asyncio + `from substrate.adapters import DeterministicResponder, ModelUsage, Responder` — none of the four from live; call_responder_metered calls the fixture's own call_responder (self-contained). The six pre*.py snapshots re-pointed to import the call_responder family from the fixture (import source only; topology code byte-unchanged). Deviation resolved on the grounds (correct): pre382_coding_flow and pre383_code_evolution bind call_responder_metered, not call_responder — builder re-pointed whichever family function each snapshot actually uses, since 407c drops BOTH re-exports and leaving call_responder_metered on live adapters would break those two at 407c. Graded via the venv: 40 passed (declared-equivalence all_divergences==[] for reference_373/pair_coding_376/adversarial_375/coding_flow_382/code_evolution_383/typed_topology_365 + golden master 18 byte-identical, no realmodel), mypy --strict clean on the fixture, lint-imports 2 kept/0 broken; adapters/models.py and the live functions untouched (git diff empty). The frozen seam is byte-identical to live, so the old topologies produce the same events — equivalence empty proves the copy is verbatim. 407b next: migrate the live test bindings (oracle tests -> frozen reference; helper tests -> respond_to).
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [404, 406]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

First of the three cards that remove the `call_responder` seam (see the 2026-11-26 agent-resolved BLACKBOARD entry). This one severs the six historical snapshots' dependency on the LIVE `call_responder`, so 407c can delete it.

Create `tests/support/frozen_model_calls.py` — a self-contained frozen copy of the old model-call seam, carrying exactly today's behavior so the byte-identity proofs keep a fixed reference after the live functions go. Copy verbatim from `adapters/models.py` (current):
- `_has_system_channel` (`:959`), `joined_prompt` (`:964`), `call_responder` (`:970`), `call_responder_metered` (`:1004`).
- The module imports `asyncio`, and from `substrate.adapters` (or `substrate.reference._models`): `DeterministicResponder`, `ModelUsage`, `Responder`. Nothing in the copy may import the live `call_responder`/`call_responder_metered`/`_has_system_channel` — the point is a frozen standalone copy. A header docstring states what it is: "Frozen copy of the pre-stage-6 model-call seam (`call_responder` family), preserved as the byte-identity reference after the live functions were removed in card 407c. Do not edit to track live code; it is the 'before.' Mirrors the pre*.py snapshot convention."

Re-point the six `pre*.py` snapshots from `from substrate.reference._models import ... call_responder` to import `call_responder` from the frozen fixture instead:
- `tests/support/pre373_r1_ensemble.py:37`, `pre373_r2_pipeline.py`, `pre375_adversarial_pair.py`, `pre376_pair_coding.py`, `pre382_coding_flow.py`, `pre383_code_evolution.py`.
Change only the import source (`from substrate.reference._models import Responder, call_responder` → keep `Responder` from its current source, import `call_responder` from `tests.support.frozen_model_calls`). Touch nothing else in the snapshots — they stay byte-for-byte the pre-conversion topology code; only where `call_responder` resolves from changes.

Do NOT touch `adapters/models.py`, the live `call_responder`, the test modules that bind `call_responder_metered` (card 407b), or the re-exports (card 407c). No new signal tag. The declared-equivalence tests that drive these snapshots (`test_reference_declared_373`, `test_pair_coding_declared_376`, `test_adversarial_pair_declared_375`, `test_coding_flow_declared_382`, `test_code_evolution_declared_383`, `test_typed_topology_365`) must still pass with equivalence empty — the frozen `call_responder` is byte-identical to the live one (it is a verbatim copy), so the old topologies produce the same events.

## prerequisites

- 404, 406

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — the four functions to copy (`:959`, `:964`, `:970`, `:1004`), verbatim
- the six `tests/support/pre*.py` snapshots — the import line to re-point
- `tests/test_reference_declared_373.py`, `tests/test_pair_coding_declared_376.py`, `tests/test_adversarial_pair_declared_375.py`, `tests/test_coding_flow_declared_382.py`, `tests/test_code_evolution_declared_383.py`, `tests/test_typed_topology_365.py` — the drivers
- `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- `tests/support/frozen_model_calls.py` defines `call_responder`, `call_responder_metered`, `_has_system_channel`, `joined_prompt`, byte-for-byte the live versions, importing none of them.
- The six snapshots import `call_responder` from `tests.support.frozen_model_calls`, not `substrate.reference._models`.
- `adapters/models.py` and the live functions are unchanged.

## artifact contract

### Files created or modified
- `tests/support/frozen_model_calls.py` (new); the six `tests/support/pre*.py` files (import line only).
### Content assertions
- `tests/support/frozen_model_calls.py` contains `def call_responder`, `def call_responder_metered`, `def _has_system_channel`, `def joined_prompt`.
- `grep -rn 'from substrate' tests/support/frozen_model_calls.py` shows no import of `call_responder`/`call_responder_metered`/`_has_system_channel`.
- `grep -rn 'reference._models import' tests/support/pre373_r1_ensemble.py` no longer pulls `call_responder` from there; `grep -rn 'frozen_model_calls' tests/support/` shows six snapshots importing it.
- `git diff src/substrate/adapters/models.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_reference_declared_373.py tests/test_pair_coding_declared_376.py tests/test_adversarial_pair_declared_375.py tests/test_coding_flow_declared_382.py tests/test_code_evolution_declared_383.py tests/test_typed_topology_365.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel) — equivalence stays empty.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -m "not realmodel"` returns 0.
- `.venv/bin/mypy --strict tests/support/frozen_model_calls.py` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The six declared-equivalence tests pass with equivalence empty: the frozen `call_responder` reproduces the old topologies' events exactly (it is a verbatim copy).
- The golden master is byte-identical (this card touches no live code).
- Rubber Duck Pass: the snapshots resolve `call_responder` from a frozen fixture instead of the live module; the fixture's code equals the live code; no behavior moved.

## done criteria

`tests/support/frozen_model_calls.py` holds the frozen seam; the six snapshots import `call_responder` from it; the declared-equivalence tests and golden master pass; mypy + lint-imports clean; `adapters/models.py` untouched.

## self-review checklist
- [ ] Frozen fixture defines the four functions, imports none of the live ones.
- [ ] Six snapshots re-pointed (import source only; topology code untouched).
- [ ] Declared-equivalence tests empty; golden master byte-identical; mypy + lint-imports clean; `adapters/models.py` unchanged; no new tag.
```
