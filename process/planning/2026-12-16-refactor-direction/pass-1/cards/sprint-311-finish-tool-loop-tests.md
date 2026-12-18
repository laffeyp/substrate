---
id: 311
status: pending
phase: 1
pass_kind: docs
---

# Sprint 311 — finish the tool-loop tests

## scope

Finish `tests/agents/tool_loop/test_tool_loop.py` and `tests/agents/tool_loop/test_tool_loop_declared.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/tool_loop/test_tool_loop.py`
- `tests/agents/tool_loop/test_tool_loop_declared.py`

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

- `tests/agents/tool_loop/test_tool_loop.py`
- `tests/agents/tool_loop/test_tool_loop_declared.py`

### Edits

**`tests/agents/tool_loop/test_tool_loop.py`**, lines 3–8. Old:

```
"""Tool-using loop — CI structural + determinism tests (Wave 14).

Covers the three behaviors the loop is built around: the model -> tool -> model chain with the
result fed back in; a failed tool surfacing as a typed observation (not a crash); and the step
budget ending the run on a FinalAnswer rather than a silent stop.
"""
```

New:

```
"""Tests the tool loop: results fed back, failed tools as observations, the step budget."""
```

**`tests/agents/tool_loop/test_tool_loop_declared.py`**, lines 3–19. Old:

```
"""Sprint 387 — tool_loop converted from the builder form to a frozen ``Topology``.

Stage 5, group 7. ``tool_loop_topology`` was a ``topo(b)`` builder with author-typed string names
(``model`` / ``tool`` Producer kinds, ``run-tool`` / ``continue`` / ``wrap-up`` Trigger ids, the
``results`` View). It is now a frozen ``Topology`` built from typed parts: the ``model`` Producer
kind derives from its body; the ``tool`` Producer uses the declaration's ``state=`` form (card 388)
so its ``prev_write`` anti-spin guard persists across the run's firings; the ``tool`` kind, the
three Trigger ids and the ``results`` View are pinned to the committed record's names via
``_Vocab``.

The conversion moves only each Producer's ``fingerprint.qualname`` — every factory ``<lambda>``
becomes the body function the declaration composes from (``model`` and ``run_tool``) — so the
committed old->new name map carries exactly those two qualname renames. A fresh CI run of the
converted declaration equals the OLD committed ci_mode record under that map: zero divergences.

The map is committed under ``tests/golden/name_map_tool_loop_387.json``.
"""
```

New:

```
"""Tests that tool_loop is a Topology of typed parts whose CI run matches its record."""
```

### Content assertions

- `grep -qxF '"""Tests the tool loop: results fed back, failed tools as observations, the step budget."""' tests/agents/tool_loop/test_tool_loop.py`
- `grep -qxF '"""Tests that tool_loop is a Topology of typed parts whose CI run matches its record."""' tests/agents/tool_loop/test_tool_loop_declared.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. `ruff-form.toml` leaves `PLC0415` off for `tests/`, so the imports inside test functions of `test_tool_loop.py` stay. `_GOLDEN` in `test_tool_loop_declared.py` (line 35) climbs three folders to `tests/golden`; the file does not move in this card, so the line stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
