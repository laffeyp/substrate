# Sprint 367 — one-sentence descriptions for `record_writer.py` and `replay.py`

```yaml
---
id: 367
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4` as cards 339–366 leave it.

## scope

Replace the module docstrings of `src/substrate/record/record_writer.py` (technical spec §3, §5, §3.1, §3.2, design spec, BLACKBOARD) and `src/substrate/record/replay.py` (technical §12, D-5, BLACKBOARD, and the missing path `inspect.view_at`) with one plain sentence each. The property to check: each docstring is exactly the sentence below.

## prerequisites

- 344, 358

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/record_writer.py` (206 lines)
- `src/substrate/record/replay.py` (as card 358 leaves it, 235 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change. The `NotImplementedError` message in `replay()` that names "DRAFT 7 amendment A1.1" is code and stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_writer.py`
- `src/substrate/record/replay.py`

### Steps

1. In `src/substrate/record/record_writer.py`, replace lines 3–22.

   Old:

```python
"""The run record's writer: the segment files, the fsync policies, and the manifest
(technical spec §3, §5).

Directory layout (§3.1):

    <run-root>/
      manifest.json            advisory index; rebuildable from segments
      events-000001.jsonl      sealed segment — immutable forever
      events-000002.open.jsonl hot segment — append-only, exactly one
      blobs/sha256/...         content-addressed payloads
      sidecar/                 off-bus diagnostics / writer stats

Sealing happens on ROLL (a segment exceeding SEGMENT_MAX_BYTES), not on close: a
COMPLETE record is signalled by a terminal `substrate.RunFinalised` frame, and
recovery always runs on the single `.open` segment. (Reconciliation: design spec
§3.2 shows a finalised single-segment record whose hot segment is still `.open`;
technical §2 prose says "seal on finalise". We follow the design-spec invariant —
seal-on-roll only — because it keeps "completeness == terminal RunFinalised" and
"recovery operates on the .open segment" both true. Logged in BLACKBOARD.)
"""
```

   New:

```python
"""Writes a run record: its segment files, their fsync policies, and its manifest."""
```

2. In `src/substrate/record/replay.py`, replace lines 3–26.

   Old:

```python
"""The replay engine — honest tiers of reconstruction from a record (technical §12).

Levels (the honesty ladder — a record admits exactly the tiers its content supports):

- **Level 1 — state reconstruction.** Read frames in seq order, count kinds, expose the
  event stream. Any View's state at any seq is reconstructable (see inspect.view_at);
  this level establishes the stream + counts the higher levels build on.
- **Level 2 — decision reconstruction.** Level 1 plus verification of the recorded
  runtime decisions: every substrate.TriggerFired carried its resolved input AND an
  input_sha256, and Level 2 RE-COMPUTES the canonical hash of the recorded resolved
  input and checks it matches input_sha256 (D-5). No re-execution — the decisions were
  recorded when they happened; replay reads and verifies them.
- **Level 3(a) — native re-execution (precondition check only here).** Re-run the
  topology with real Producers. Preconditioned, verified from RunStarted: every Producer
  kind author-flagged deterministic AND replay_ceiling == "3a". The runtime checks and
  REFUSES rather than producing a divergence. This module performs the precondition check
  (the gate); actually re-running the topology is the Runtime's job, driven by the CLI.
- **Level 3(b) — substitution re-execution.** DEFERRED (see BLACKBOARD ## Deferred): it
  needs a t-replay decision (deterministic clock substitution) not yet specified. Not
  faked here — replay(level="3b") raises NotImplementedError with the reason.

Inputs accept a record root path (so the blob store and manifest are reachable) or an
iterable of envelope dicts (Level 1/2 only — no blob resolution, no manifest).
"""
```

   New:

```python
"""Replays a run record at levels 1, 2 and 3a, and refuses level 3b."""
```

### Content assertions

- `grep -qxF '"""Writes a run record: its segment files, their fsync policies, and its manifest."""' src/substrate/record/record_writer.py` returns 0.
- `grep -qxF '"""Replays a run record at levels 1, 2 and 3a, and refuses level 3b."""' src/substrate/record/replay.py` returns 0.
- `sh -c "! grep -qE 'BLACKBOARD|technical §|technical spec' src/substrate/record/record_writer.py src/substrate/record/replay.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_writer.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_writer.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/record_writer.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_writer.py tests/record/test_replay.py tests/examples/test_topology_replay.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both modules open with one plain sentence, and every command above returns 0.

## notes

- Inventory instances D10 (`record_writer.py`) and D11 (`replay.py`). Deck chunk 1, Settled 9. The replay sentence holds at pass-1 end: `replay(level="3b")` raises `NotImplementedError`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
