# Sprint 310 — the record assertions and the responders open with one plain sentence

```yaml
---
id: 310
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Replace the module docstring of `src/substrate/testing_support/assertions.py` (13 lines, citing "F-API-4 / technical §15") and of `src/substrate/testing_support/responders.py` (22 lines, citing "stage 6" and the history of a "frozen model-call seam") with one plain sentence each, saying what the file does. The property to check: each module docstring is one line equal to the sentence below, and the tests that import the two files pass.

## prerequisites

- none
- Deck order: after 309.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/testing_support/assertions.py` (102 lines)
- `src/substrate/testing_support/responders.py` (72 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of each file, the licence header, are not changed. Neither file has a NOTE comment.
- Nothing after the docstring changes in either file: the blank line and `from __future__ import annotations` follow it unchanged.
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/assertions.py`
- `src/substrate/testing_support/responders.py`

### Steps

1. In `src/substrate/testing_support/assertions.py`, replace lines 3–15.

   Old:

```python
"""Record-assertion test helpers (F-API-4 / technical §15).

`assert_event` / `assert_no_event` / `assert_sequence` operate uniformly over a
recorded run record (a root path) or any iterable of envelope dicts — so a
confirmed-good run record is directly usable as a regression fixture, and the same
assertions work on a live attached record.

`frame` encodes one envelope as a record frame, for a test that writes a record by hand.

`normalize` and `pin_frames` pin a run's whole frame stream against a committed JSON
fixture: `normalize` scrubs per-run noise from the frames, `pin_frames` compares them with
the fixture frame for frame.
"""
```

   New:

```python
"""Assertions over a run record's events, and the pinning of a run's frames to a fixture."""
```

   The file goes from 102 to 90 lines.

2. In `src/substrate/testing_support/responders.py`, replace lines 3–24.

   Old:

```python
"""respond_to for the PLAIN session-topology test doubles — those the frozen model-call seam
served through its `to_thread(self.respond, joined_prompt(system, prompt))` fallback with a
word-count `ModelUsage` (no `arespond`, no `system_channel`, not a `DeterministicResponder`).
This is a self-contained copy of that one fallback branch: it reads the double's reply through a
private `_reply` so the fold's `respond_to`→`respond(request)` rename cannot collide with the
double's own method, and it reuses `joined_prompt` from `model_call` so the `(text, usage)` it
returns is byte-identical to what `call_responder_metered` produced before stage 6.

respond_to for the ASYNC session-topology test doubles — those the frozen model-call seam served
through its `await arespond(...)` branches with a word-count `ModelUsage`. Two self-contained
copies of those two branches, so the fold's `respond_to`→`respond` rename has no frozen-oracle
coupling left to trip on:

- `arespond_respond_to` mirrors the plain-arespond branch (a double with `async def
  arespond(self, prompt)` and no `system_channel`): the frozen `call_responder` awaited
  `arespond(joined_prompt(system, prompt))`, and the metered rule counted the joined form.
- `channel_respond_to` mirrors the system-channel branch (a double with `system_channel = True`
  and `async def arespond(self, prompt, *, system="")`): the frozen `call_responder` awaited
  `arespond(prompt, system=system)` when system text was present, else
  `arespond(joined_prompt(...))`, while the metered rule still counted the joined form regardless
  of which route the text took.
"""
```

   New:

```python
"""The respond_to methods that session-topology test doubles borrow to answer a ModelRequest."""
```

   The file goes from 72 to 51 lines.

### Content assertions

- `sed -n 3p src/substrate/testing_support/assertions.py` prints `"""Assertions over a run record's events, and the pinning of a run's frames to a fixture."""`.
- `sed -n 3p src/substrate/testing_support/responders.py` prints `"""The respond_to methods that session-topology test doubles borrow to answer a ModelRequest."""`.
- `test "$(wc -l < src/substrate/testing_support/assertions.py | tr -d ' ')" = 90` returns 0.
- `test "$(wc -l < src/substrate/testing_support/responders.py | tr -d ' ')" = 51` returns 0.
- `sh -c "! grep -nE '§|F-API|stage [0-9]|frozen' src/substrate/testing_support/assertions.py src/substrate/testing_support/responders.py"` returns 0.
- `sed -n 5p src/substrate/testing_support/assertions.py` and `sed -n 5p src/substrate/testing_support/responders.py` each print `from __future__ import annotations`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/assertions.py src/substrate/testing_support/responders.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/assertions.py src/substrate/testing_support/responders.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/assertions.py src/substrate/testing_support/responders.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_runtime.py tests/kernel/test_routes.py tests/kernel/test_failure_frames.py tests/kernel/test_resume.py tests/command_line/test_failure_surfacing.py tests/examples/test_real_model_demos.py -q`

## observation contract

- The pytest command reports `36 passed` (25 for the five modules that import `assertions`, 11 for `tests/examples/test_real_model_demos.py`, the one substrate test that imports `responders`), as at `fbddbee4`. Found with `git grep -n 'testing_support.assertions\|testing_support.responders' -- tests`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the licence header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Deck `DECK-chunk-2-testing-support.md`, instances D1 and D2. The sentences say what the files do when pass 1 ends (chunk-1 deck, Settled 9); the history of the model-call seam goes.
- Other second-half chunks may retarget the import lines of these files (`assertions.py:25-27` import `record`; `responders.py:30` imports `models.model_call`). This card quotes only the docstring, so the order between those cards and this one does not matter; the line counts above hold either way only if those cards keep the number of import lines, so a builder that finds a different count checks it against those cards before failing the card.
- `W505` holds docstrings to 100 columns; the new lines are 92 and 96 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
