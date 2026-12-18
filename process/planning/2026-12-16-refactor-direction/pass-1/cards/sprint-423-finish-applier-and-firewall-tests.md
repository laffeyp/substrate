---
id: 423
status: pending
phase: 1
pass_kind: docs
---

# Sprint 423 — finish the applier and firewall tests

## scope

Finish `research/tests/swebench/solver/test_swebench_applier.py` and `research/tests/swebench/solver/test_swebench_firewall_parser.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/solver/test_swebench_applier.py`
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`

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

- `research/tests/swebench/solver/test_swebench_applier.py`
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`

### Edits

**`research/tests/swebench/solver/test_swebench_applier.py`**, lines 3–9. Old:

```
"""Observation contract for the SEARCH/REPLACE applier (sprint 135, gate #2).

The applier is DETERMINISTic given (candidate text, repo state), so its observation contract is an
ordinary unit test (design §4b / KIT_DIARY 11). Real git repos in tmp; asserts on the structured
result
+ the produced model_patch + the on-disk bytes. Every tier and every reject path is exercised.
"""
```

New:

```
"""Tests the SEARCH/REPLACE applier on real git repositories, its match tiers and reject paths."""
```

**`research/tests/swebench/solver/test_swebench_firewall_parser.py`**, lines 3–12. Old:

```
"""Sprint 142 — firewall_check parses test ids and MUST fail closed on unparseable ones.

The unittest/django test-id branch (matching `test_func (module.sub.Class)`) previously returned
True on parse failure with the reasoning "condition 1 still guards" — but condition 1 checks
patch/test_patch FILE intersection, not held-out test-id resolution, so an unparseable FAIL_TO_PASS
id silently admitted an instance whose held-out tests could not be verified to be added by
test_patch. That is fail-open on a security check. Sprint 142 flips the default: an unparseable id
is treated as "not in test_patch" (a leak), so firewall_check surfaces it and the caller excludes
the instance.
"""
```

New:

```
"""Tests that firewall_check resolves held-out test ids and fails closed on ids it cannot."""
```

### Content assertions

- `grep -qxF '"""Tests the SEARCH/REPLACE applier on real git repositories, its match tiers and reject paths."""' research/tests/swebench/solver/test_swebench_applier.py`
- `grep -qxF '"""Tests that firewall_check resolves held-out test ids and fails closed on ids it cannot."""' research/tests/swebench/solver/test_swebench_firewall_parser.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
