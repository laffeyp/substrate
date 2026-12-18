# Sprint 096 — `tests/agents/tool_loop/test_tool_output_caps.py` and `tests/agents/tools/test_inspect_record.py` import from the new places

```yaml
---
id: 096
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/agents/tool_loop/test_tool_output_caps.py` that names `substrate._support.encoding`, and the import in `tests/agents/tools/test_inspect_record.py` that names `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.encoding` and `substrate.producer`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same 29 tests.

## prerequisites

- 005 (`canonical_bytes` in `substrate.encoding`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tool_loop/test_tool_output_caps.py` (133 lines)
- `tests/agents/tools/test_inspect_record.py` (287 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (133 and 287).
- No test is removed, skipped or renamed: `test_tool_output_caps.py` keeps its five test functions (one parametrized two ways), `test_inspect_record.py` its twenty (one parametrized four ways; one is spelled `testcap_tokens_scales_with_driver_context`, without an underscore after `test`).
- The function-local imports of `test_tool_output_caps.py` (`substrate.tools.tool_arguments` at line 16, `substrate.record.blobstore` and `substrate.event` at lines 93–94) stay; none of those modules moves in chunk 1. The imports of `tests.support.host_tools` and `tests.support.tool_loop` (lines 9–10) stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tool_loop/test_tool_output_caps.py`
- `tests/agents/tools/test_inspect_record.py`

### Steps

1. In `tests/agents/tool_loop/test_tool_output_caps.py`, change line 6.

   Old:

```python
from substrate._support.encoding import canonical_bytes
```

   New:

```python
from substrate.encoding import canonical_bytes
```

2. In `tests/agents/tools/test_inspect_record.py`, change line 20.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tools/test_inspect_record.py"` returns 0.
- `grep -c '^from substrate.encoding import canonical_bytes$' tests/agents/tool_loop/test_tool_output_caps.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/agents/tools/test_inspect_record.py` prints `1`.
- `test "$(wc -l < tests/agents/tool_loop/test_tool_output_caps.py)" -eq 133 && test "$(wc -l < tests/agents/tools/test_inspect_record.py)" -eq 287` returns 0.
- `grep -cE '^(async )?def test' tests/agents/tool_loop/test_tool_output_caps.py` prints `5`; the same for `tests/agents/tools/test_inspect_record.py` prints `20`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tools/test_inspect_record.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tools/test_inspect_record.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tools/test_inspect_record.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tools/test_inspect_record.py -q` reports `29 passed` on a machine with `sips` (macOS), as at `bac064fc`: six cases in the first file and 23 in the second. Where `sips` is absent, `test_read_image_stores_pixels_in_blob_not_inline` is skipped by its `requires_sips` mark, as it is before this card, and the command reports `28 passed, 1 skipped` and still returns 0.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- The test count uses `^(async )?def test`, not `def test_`, because one function of `test_inspect_record.py` is named `testcap_tokens_scales_with_driver_context`; pytest collects it (its default pattern is `test*`).
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
