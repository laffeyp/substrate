# Sprint 165 — `natural_conversation.py` and `fanout_review.py` open with a sentence

---
id: 165
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the docstrings of `src/substrate/examples/natural_conversation.py` and `fanout_review.py`, whose first lines are headings, with one plain sentence each. The property to check: each docstring is one line with a verb that says what the module does.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/natural_conversation.py`
- `src/substrate/examples/fanout_review.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the two docstrings change; the committed run records of `natural_conversation` and `natural_conversation_bare` do not.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/natural_conversation.py`, lines 3–13. Old:

```python
"""natural_conversation — the emergence ablation (the flagship composition demo).

Two THIN speakers (no character prescription) on one substantive question, over the conversation
engine (`conversation/engine.py`). The demo is the COMPARISON: with `instruments=True`, common
ground accretes and a repair detector fires as a side-effect of every turn — both Routed back into
the speakers — so adjustment-to-the-other compounds; with `instruments=False`, the same prompts
produce two parallel monologues. The DELTA is the demonstration of composition. The WITH record is
in `records/`; the WITHOUT arm's record is in `natural_conversation_bare/records/` (same code, the
`instruments=False` config — `ci_configurations.py` names both so the ablation is a runnable
contrast).
"""
```

New:

```python
"""Builds a two-speaker conversation, with or without its three instruments, to compare the two."""
```

- `src/substrate/examples/fanout_review.py`, line 3. Old:

```python
"""The code-review panel over a real git diff, with the diff put on the record."""
```

New:

```python
"""Builds the code-review panel over a repository's git diff and puts the diff on the record."""
```

### Content assertions

- `sh -c "! grep -q 'emergence ablation' src/substrate/examples/natural_conversation.py"`
- `grep -qxF '"""Builds the code-review panel over a repository'"'"'s git diff and puts the diff on the record."""' src/substrate/examples/fanout_review.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/natural_conversation.py src/substrate/examples/fanout_review.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/natural_conversation.py src/substrate/examples/fanout_review.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/natural_conversation.py src/substrate/examples/fanout_review.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/natural_conversation.py src/substrate/examples/fanout_review.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/natural_conversation.py or examples/fanout_review.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_natural_conversation_ablation.py tests/examples/conversation/test_conversation_declared.py tests/test_installed_public_examples.py` returns 0

## done criteria

Both modules open with one sentence saying what they build.

## notes

- The three instruments are common ground, repair and grader (`natural_conversation.py:59-85`).
- `tests/test_installed_public_examples.py:59` is the one test here that imports `fanout_review`; its behavior tests are in substrate-ui (`tests/orchestration/applications/test_fanout_review.py`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
