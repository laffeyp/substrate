---
id: 305
status: pending
phase: 1
pass_kind: docs
---

# Sprint 305 — finish the code-review topology tests

## scope

Finish `tests/agents/patterns/test_code_review.py` and `tests/agents/patterns/test_code_review_declared.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/patterns/test_code_review.py`
- `tests/agents/patterns/test_code_review_declared.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/patterns/test_code_review.py`
- `tests/agents/patterns/test_code_review_declared.py`

### Edits

**`tests/agents/patterns/test_code_review.py`**, lines 3–10. Old:

```
"""Code review topology — CI MODE structural tests (Sprint 130).

Deterministic stand-in reviewers (no network), asserting the wiring the topology exists to
exercise: role-distinct reviewers run concurrently, a Bus-view predicate fires the judge once
at quorum, the verdict is grounded in the critiques on the bus, and cancel-all-others cancels
the reviewers still running when the judge completes. CI mode proves the WIRING; the real
role-distinct critique quality is the walkthrough (run separately against local LLMs).
"""
```

New:

```
"""Tests the code_review topology in CI mode: its quorum, its verdict and its cancellation."""
```

**`tests/agents/patterns/test_code_review_declared.py`**, lines 3–14. Old:

```
"""Sprint 379 — code_review converted to a frozen ``Topology`` declaration.

Stage 5, group 4 of the substrate refactor. The topology has a committed ``ci_mode`` record, so the
equivalence compares a fresh CI run of the converted declaration against the OLD committed record
under a committed old->new derived-name map (card 359's ``all_divergences``): the only differences
the conversion introduces are ``fingerprint.qualname`` (the factory ``<lambda>`` becomes the body
function it returned), all carried by the map. The reviewer kinds (``reviewer-<role>``), the
``judge`` kind, the ``critiques`` View and the ``adjudicate`` Trigger id are unchanged, so the map
carries only the qualnames.

The map is committed under ``tests/golden/name_map_code_review_379.json``.
"""
```

New:

```
"""Tests that a CI run of the code_review declaration matches its record under a name map."""
```

### Content assertions

- `grep -qxF '"""Tests the code_review topology in CI mode: its quorum, its verdict and its cancellation."""' tests/agents/patterns/test_code_review.py`
- `grep -qxF '"""Tests that a CI run of the code_review declaration matches its record under a name map."""' tests/agents/patterns/test_code_review_declared.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. `_GOLDEN` in `test_code_review_declared.py` (line 26) climbs three folders to `tests/golden`; the file does not move in this card, so the line stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
