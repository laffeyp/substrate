# Sprint 170 — the declared and dual-mode repair tests open with one plain sentence

```yaml
---
id: 170
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/solver/test_swebench_repair_declared_384.py` (which cites sprint 384, stage 5, cards 380, 359 and 363) and `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py` (which cites sprints 187 and 188 and a § mark) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their five tests.

## prerequisites

- none (deck order: after 169)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/solver/test_swebench_repair_declared_384.py` (76 lines)
- `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py` (92 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change. No file other than the two named below changes; `name_map_swebench_repair_384.json` is not touched.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/solver/test_swebench_repair_declared_384.py`
- `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`

### Steps

1. In `research/tests/swebench/solver/test_swebench_repair_declared_384.py`, replace lines 3–22.

   Old:

```python
"""Sprint 384 — swebench_repair converted to compose ``best_of_n_fragment``.

Stage 5, group 5 (the last conversion). ``swebench_repair_topology`` was the only bespoke builder in
group 5: a ``topo(b)`` running the pre-phase (LOCALIZE) and post-phase (SELECT + OUTCOME) around a
call to the ``best_of_n_correction`` builder. It is now a frozen ``Topology`` composing
``best_of_n_fragment`` (card 380) for the loop, with the pre/post phases declared from typed parts.

``swebench_repair`` has a committed ``ci_mode`` record, so the equivalence compares a fresh CI run
of the converted declaration against the OLD committed record under a committed old->new name map
(card 359's ``all_divergences``). The conversion moves only each Producer's ``fingerprint.qualname``
— every factory ``<lambda>`` becomes the body function the declaration composes from — so the map
carries exactly those seven qualname renames. The seven Producer kinds (``localizer`` / ``seeder`` /
``drafter`` / ``validator`` / ``judge`` / ``selector`` / ``outcome``), the seven Trigger ids
(``seed`` / ``draft`` / ``validate`` / ``judge`` / ``selector`` / ``outcome-ok`` / ``outcome-fail``)
and the four Views are pinned to the committed record's names, so nothing else moves. Card 363's
slot-ordering determinism (the gate in ``repair_validate_factory``, unchanged) is preserved: a fresh
CI run is reproducible.

The map is committed under ``research/tests/swebench/solver/name_map_swebench_repair_384.json``.
"""
```

   New:

```python
"""Tests the declared SWE-bench repair topology against its committed record and its reruns."""
```

   The file is then 57 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`, replace lines 3–16.

   Old:

```python
"""Sprint 187 (roadmap v2 S2 dual-mode): `swebench_repair_topology(responders=None)`
runs against DeterministicResponder defaults and produces a byte-stable record.

Pin the additive contract:
- Caller omitting `responders=` gets a deterministic run — the same pattern every other
  bundled topology uses per `docs/adding-a-topology.md` § "Make it dual-mode".
- Caller supplying `responders=[...]` behaves identically to the pre-Sprint-187 shape.
- The deterministic run emits a `RepairSummary` terminal, matching the topology's own
  invariant (always-emit summary at every Solved/Exhausted terminal).

The topology still requires `base_checkout / issue / repo_skeleton / known_files` — those
are inputs to the topology, not model-seam parameters. A fixture repo covers them at
test time; bundled-registration (Sprint 188 follow-on) covers them at demo time.
"""
```

   New:

```python
"""Tests that the SWE-bench repair topology runs with default or given responders."""
```

   The file is then 79 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/solver/test_swebench_repair_declared_384.py` prints `"""Tests the declared SWE-bench repair topology against its committed record and its reruns."""`.
- `sed -n 3p research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py` prints `"""Tests that the SWE-bench repair topology runs with default or given responders."""`.
- `test "$(wc -l < research/tests/swebench/solver/test_swebench_repair_declared_384.py)" -eq 57 && test "$(wc -l < research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py)" -eq 79` returns 0.
- `sh -c "! grep -qiE 'sprint|stage 5|card [0-9]|§' research/tests/swebench/solver/test_swebench_repair_declared_384.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py"` returns 0.
- `head -1 research/tests/swebench/solver/test_swebench_repair_declared_384.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_repair_declared_384.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_repair_declared_384.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_repair_declared_384.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `5 passed` (3 and 2), as at `76feb96b`. The declared test compares a fresh run with the committed record `research/swebench/solver/records/ci_mode.record`; no network or model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 33 and 34 of the list in `DECK-chunk-1.md` (deck Settled 9). The history of the conversion and the name map's purpose go; the map's path stays visible in the code (`_NAME_MAP`, line 35 before the card).
- The file name `test_swebench_repair_declared_384.py` carries a sprint number; renaming a file is outside this card's concept and is not done here.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
