---
id: 179
status: pending
phase: 1
pass_kind: docs
---

# Sprint 179 — finish testing_support assertions and responders

## scope

Finish `src/substrate/testing_support/assertions.py` and `src/substrate/testing_support/responders.py`: each opens with one plain sentence that says what the module holds. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/testing_support/assertions.py`
- `src/substrate/testing_support/responders.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code line changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/assertions.py`
- `src/substrate/testing_support/responders.py`

### Edits

**`src/substrate/testing_support/assertions.py`**, lines 3–15. Old:

```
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

```
"""Assertions over a run record's events, and the pinning of a run's frames to a fixture."""
```

**`src/substrate/testing_support/responders.py`**, lines 3–24. Old:

```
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

```
"""The respond_to methods that session-topology test doubles borrow to answer a ModelRequest."""
```

### Content assertions

- `grep -qxF "\"\"\"Assertions over a run record's events, and the pinning of a run's frames to a fixture.\"\"\"" src/substrate/testing_support/assertions.py`
- `grep -qxF '"""The respond_to methods that session-topology test doubles borrow to answer a ModelRequest."""' src/substrate/testing_support/responders.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/assertions.py src/substrate/testing_support/responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/assertions.py src/substrate/testing_support/responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/testing_support/assertions.py src/substrate/testing_support/responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/assertions.py src/substrate/testing_support/responders.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "testing_support/assertions.py or testing_support/responders.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_failure_frames.py tests/kernel/test_resume.py tests/kernel/test_routes.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

In this repository only `tests/examples/test_real_model_demos.py` imports `testing_support.responders`, and it needs a live model; `mypy` and the linters check that module here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
