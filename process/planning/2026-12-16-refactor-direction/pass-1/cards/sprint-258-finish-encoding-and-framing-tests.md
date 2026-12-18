# Sprint 258 — finish the encoding and framing tests

---
id: 258
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_encoding.py` and `tests/record/test_framing.py` to the form: the encoding functions come from `substrate.encoding`, the errors from `substrate.exceptions` and `substrate.record.exceptions`, and each file opens with one plain sentence.

## prerequisites

- 004 (defines `CRCMismatchError` in `src/substrate/exceptions.py`)
- 005 (defines `FrameTooLargeError` and `TornFrameError` in `src/substrate/record/exceptions.py`)
- 007 (defines `NonCanonicalValueError` in `src/substrate/exceptions.py`)
- 008 (creates `src/substrate/encoding.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)", "Imports of `_support` outside the library" and "Docstrings (rule 8)"
- `tests/record/test_encoding.py`
- `tests/record/test_framing.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.

## artifact contract

### Files created

none

### Files modified

- `tests/record/test_encoding.py`
- `tests/record/test_framing.py`

### Edits

1. `tests/record/test_encoding.py`, line 3. Old:

```python
"""Tests for canonical encoding (src/substrate/encoding.py) — technical spec §4."""
```

New:

```python
"""Tests canonical encoding: key order, content hashes and the values it refuses."""
```

2. `tests/record/test_encoding.py`, lines 9–15. Old:

```python
from substrate._support.encoding import (
    NonCanonicalValueError,
    canonical_bytes,
    content_hash,
    sha256_hex,
)
from substrate.event import Event, ProducerRef
```

New:

```python
from substrate.encoding import canonical_bytes, content_hash, sha256_hex
from substrate.event import Event, ProducerRef
from substrate.exceptions import NonCanonicalValueError
```

3. `tests/record/test_framing.py`, line 3. Old:

```python
"""Tests for the frame format and torn-tail recovery (technical §3.3)."""
```

New:

```python
"""Tests the record frame format, its CRC check and torn-tail recovery."""
```

4. `tests/record/test_framing.py`, line 10. Old:

```python
from substrate._support.errors import CRCMismatchError, FrameTooLargeError, TornFrameError
```

New:

```python
from substrate.exceptions import CRCMismatchError
from substrate.record.exceptions import FrameTooLargeError, TornFrameError
```

5. `tests/record/test_framing.py`, line 103, inside `test_crc_splice_is_byte_identical_to_full_reencode`. Old:

```python
    from substrate._support.encoding import to_canonical_builtins
```

New:

```python
    from substrate.encoding import to_canonical_builtins
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests canonical encoding: key order, content hashes and the values it refuses."""' tests/record/test_encoding.py
grep -Fxq 'from substrate.encoding import canonical_bytes, content_hash, sha256_hex' tests/record/test_encoding.py
grep -Fxq 'from substrate.exceptions import NonCanonicalValueError' tests/record/test_encoding.py
grep -Fxq '"""Tests the record frame format, its CRC check and torn-tail recovery."""' tests/record/test_framing.py
grep -Fxq 'from substrate.exceptions import CRCMismatchError' tests/record/test_framing.py
grep -Fxq 'from substrate.record.exceptions import FrameTooLargeError, TornFrameError' tests/record/test_framing.py
grep -Fxq '    from substrate.encoding import to_canonical_builtins' tests/record/test_framing.py
sh -c '! grep -q "_support" tests/record/test_encoding.py tests/record/test_framing.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_encoding.py tests/record/test_framing.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_encoding.py tests/record/test_framing.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_encoding.py tests/record/test_framing.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_encoding.py tests/record/test_framing.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and both pass.

## notes

The import inside the function stays there: the form does not apply `PLC0415` to `tests/`. `test_frame_too_large` patches `FRAME_MAX_BYTES` on `substrate.record.framing`, the home the form gives the constant.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
