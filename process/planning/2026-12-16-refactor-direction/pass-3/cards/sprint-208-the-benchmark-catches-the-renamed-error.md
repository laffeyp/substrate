---
id: 208
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 208 — the SWE-bench run catches `ProviderRateLimitedError`

## scope

`research/swebench/confirmatory.py` names `ProviderRateLimitedError` where it gives a failed cell its reason. `research/tests/swebench/test_log_projection_oracle_producer_failed.py` classifies the text the error now writes.

## prerequisites

- 201 (adds the name)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/confirmatory.py`
- `research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `src/substrate/evaluation/assay_format.py`, `classify_reason_string`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A rate-limited cell still has the reason `rate_limited`.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/confirmatory.py`
- `research/tests/swebench/test_log_projection_oracle_producer_failed.py`

### Edits

**`research/swebench/confirmatory.py`**, line 32. Old:

```python
from substrate.models.exceptions import ProviderRateLimited
```

New:

```python
from substrate.models.exceptions import ProviderRateLimitedError
```

**`research/swebench/confirmatory.py`**, line 49. Old:

```python
    if isinstance(exc, ProviderRateLimited):
```

New:

```python
    if isinstance(exc, ProviderRateLimitedError):
```

**`research/tests/swebench/test_log_projection_oracle_producer_failed.py`**, line 116. Old:

```python
    assert classify_reason_string("ProviderRateLimited('exceeded rate limit')") in (
```

New:

```python
    assert classify_reason_string("ProviderRateLimitedError('exceeded rate limit')") in (
```

### Content assertions

- `sh -c '! git grep -nw "ProviderRateLimited" -- research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/confirmatory.py research/tests/swebench/test_log_projection_oracle_producer_failed.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/confirmatory.py research/tests/swebench/test_log_projection_oracle_producer_failed.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_confirmatory_runner_exception_scope.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: the benchmark uses the name the library raises.

## done criteria

No file under `research/` names the old error name.

## notes

Records written before this pass hold the old name in their text, and `classify_reason_string` reads the words "rate" and "limit", which both names hold.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
