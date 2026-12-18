# Sprint 163 — `common_ground.py` and `grader.py` say what they do

---
id: 163
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the docstrings of `src/substrate/examples/conversation/instruments/common_ground.py` and `grader.py`, which describe a model's judgment that the code throws away, with one true sentence each. The property to check: each docstring is one line and names no precursor or walkthrough mode.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/conversation/instruments/common_ground.py`
- `src/substrate/examples/conversation/instruments/grader.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the two docstrings change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/instruments/common_ground.py`, lines 3–13. Old:

```python
"""Common-ground instrument — accreting shared state as a side-effect of every turn.

Real interlocutors accrete common ground (Clark 1996) as a side-effect of each utterance;
stateless LLMs must hand-rebuild it every turn. This instrument supplies the missing state: a
side Producer fired on each Turn reads the transcript View and emits a typed CommonGround event;
a Route stages it into the next speaker's input. It is non-load-bearing — a failure emits
ProducerFailed and the conversation continues (substrate gives that for free).

In walkthrough mode the Producer calls an LLM with the extractor prompt; in CI it derives a
stable digest of the recent turns so the wiring runs deterministically.
"""
```

New:

```python
"""Emits the last three turns, cut to 40 characters each, as a conversation's common ground."""
```

- `src/substrate/examples/conversation/instruments/grader.py`, lines 3–14. Old:

```python
"""Grader instrument — score a speaker's prior confidence claims against the next turn.

The third instrument lifted from the precursor, and the one that closes the cheap-talk loop
with the scoring rules in `scoring.py`: a side Producer fired on each Turn reads the prior
turns and emits a typed Grade{claim, prior_confidence, observed_outcome} — did the prior
speaker's calibrated claim survive the turn that followed? A proper scoring rule (Brier /
log-loss / spherical) then converts the Grades to per-claim losses, so a speaker is PAID for
calibration, not for confident-sounding. Non-load-bearing (soft-fail).

In walkthrough mode the Producer is an LLM judging the claim; in CI it derives a stable
(confidence, outcome) from the transcript so the wiring runs deterministically.
"""
```

New:

```python
"""Emits a Grade computed from the last turn's bytes, and scores Grades under a scoring rule."""
```

### Content assertions

- `sh -c "! grep -qE 'walkthrough|precursor' src/substrate/examples/conversation/instruments/common_ground.py src/substrate/examples/conversation/instruments/grader.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/instruments/common_ground.py src/substrate/examples/conversation/instruments/grader.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/instruments/common_ground.py src/substrate/examples/conversation/instruments/grader.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/conversation/instruments/common_ground.py src/substrate/examples/conversation/instruments/grader.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/instruments/common_ground.py src/substrate/examples/conversation/instruments/grader.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "instruments/common_ground.py or instruments/grader.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_instruments_grader.py tests/examples/conversation/test_natural_conversation_ablation.py` returns 0

## done criteria

Each module opens with one sentence that its code bears out.

## notes

- `common_ground.py:36` and `grader.py:42` call the model and bind its reply to `_`. The facts come from `transcript[-3:]` with each text cut at 40 characters (line 39).
- The Grade's confidence and outcome come from the sum of the last turn's bytes (`grader.py:46-48`), in both modes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
