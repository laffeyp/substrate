---
id: 105
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 105 — resolve_blob_payload returns object

## scope

`resolve_blob_payload` in `record/record_reader.py` is declared to return `object`, and `docs/api.md` says so. `ANN401` finds nothing in the file.

## prerequisites

- 016, 020 (of `events`; decode the result with msgspec)
- 054 (of `readers`; leaves the function as quoted)

Built after `readers` is merged.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §7
- `src/substrate/record/record_reader.py`
- `docs/api.md`, lines 421–427

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function's body does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_reader.py`
- `docs/api.md`

### Edits

**`src/substrate/record/record_reader.py`**, as card 054 leaves it. Old:

```python
def resolve_blob_payload(payload: object, root: Path | str) -> Any:
```

New:

```python
def resolve_blob_payload(payload: object, root: Path | str) -> object:
```

**`docs/api.md`**, in the entry `resolve_blob_payload`, line 424 of the file at `0e1cd2a3`. Old:

```python
resolve_blob_payload(payload, root) -> Any
```

New:

```python
resolve_blob_payload(payload, root) -> object
```

### Content assertions

- `grep -Fq "def resolve_blob_payload(payload: object, root: Path | str) -> object:" src/substrate/record/record_reader.py`
- `grep -Fq "resolve_blob_payload(payload, root) -> object" docs/api.md`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_reader.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_reader.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py tests/runtime/test_append_at_rest.py tests/test_public_api.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: a payload may be any value at all, so the result is `object` and each caller narrows it.

## done criteria

`ANN401` finds nothing in `record/`.

## notes

Form §7, case 4, by name. The four callers in the library accept an `object`: `live.py:72` compares it with what it gave and puts it in a frame dict, `record_reader.py:146` puts it in a frame dict, `read_model.py` passes it to `_typed(…, payload: object)`, and `external_event.py` to `msgspec.convert`. In substrate-ui, `record_status.py:68` tests it with `isinstance(payload, dict)` before it reads a key, and `session_record.py:85` puts it in a frame dict.

`Any` stays imported in the module for frames as written, `dict[str, Any]`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
