---
id: 015
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 015 — the public API names the renamed errors and deprecates the old names

## scope

`substrate/__init__.py` exports `ProducerNotFoundError`, `SequenceOutOfRangeError` and `UnsupportedFrameVersionError` beside the three old names, and imports `BLOB_THRESHOLD_BYTES` from the record. `docs/api.md` describes the three new names and marks each old one a deprecated alias.

## prerequisites

- 001, 002 (add the three names)
- 006 (puts `BLOB_THRESHOLD_BYTES` in `record/record_writer.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/__init__.py`
- `docs/api.md`
- `tests/test_public_api.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.__all__` loses no name.
- `tests/test_public_api.py` holds: the headings of `docs/api.md` and `substrate.__all__` name the same API.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`
- `docs/api.md`

### Edits

**`src/substrate/__init__.py`**, line 12. Old:

```python
from .runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from .record.record_writer import BLOB_THRESHOLD_BYTES
```

**`src/substrate/__init__.py`**, lines 20–25. Old:

```python
    ProducerNotFound,
    RecordGapError,
    RegistrationError,
    SequenceOutOfRange,
    SubstrateError,
    UnsupportedPlatformError,
```

New:

```python
    ProducerNotFound,
    ProducerNotFoundError,
    RecordGapError,
    RegistrationError,
    SequenceOutOfRange,
    SequenceOutOfRangeError,
    SubstrateError,
    UnsupportedPlatformError,
```

**`src/substrate/__init__.py`**, lines 32–34 before the edits above. Old:

```python
    TornFrameError,
    UnsupportedFrameVersion,
)
```

New:

```python
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedFrameVersionError,
)
```

**`src/substrate/__init__.py`**, lines 228–240 before the edits above, the end of the file. Old:

```python
    "ProducerNotFound",
    "RecordGapError",
    "RecordIncompleteError",
    "RecordNotAtRestError",
    "ReentrantAppendError",
    "RegistrationError",
    "ReplayError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedPlatformError",
]
```

New:

```python
    "ProducerNotFound",
    "ProducerNotFoundError",
    "RecordGapError",
    "RecordIncompleteError",
    "RecordNotAtRestError",
    "ReentrantAppendError",
    "RegistrationError",
    "ReplayError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "SequenceOutOfRangeError",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedFrameVersionError",
    "UnsupportedPlatformError",
]
```

**`docs/api.md`**, line 491, the end of the line. Old:

```
Raises `ProducerNotFound` when the instance has no firing on the record.
```

New:

```
Raises `ProducerNotFoundError` when the instance has no firing on the record.
```

**`docs/api.md`**, line 499, the end of the line. Old:

```
A missing link raises `ProducerNotFound`.
```

New:

```
A missing link raises `ProducerNotFoundError`.
```

**`docs/api.md`**, line 507, the end of the line. Old:

```
Raises `SequenceOutOfRange` for a `seq` outside the record.
```

New:

```
Raises `SequenceOutOfRangeError` for a `seq` outside the record.
```

**`docs/api.md`**, line 515, the end of the line. Old:

```
Raises `SequenceOutOfRange` when `a > b`.
```

New:

```
Raises `SequenceOutOfRangeError` when `a > b`.
```

**`docs/api.md`**, lines 738–740. Old:

```
### `ProducerNotFound`

A provenance query named a Producer instance that is not in the record.
```

New:

```
### `ProducerNotFound`

A deprecated alias of `ProducerNotFoundError`.

### `ProducerNotFoundError`

A provenance query named a Producer instance that is not in the record.
```

**`docs/api.md`**, lines 766–772 before the edit above. Old:

```
### `SequenceOutOfRange`

A `view_at` or `decisions_between` query named a sequence number outside the record.

### `TornFrameError`

A frame line is unparseable or missing its crc: the cut point of recovery.
```

New:

```
### `SequenceOutOfRange`

A deprecated alias of `SequenceOutOfRangeError`.

### `SequenceOutOfRangeError`

A `view_at` or `decisions_between` query named a sequence number outside the record.

### `TornFrameError`

A frame line is unparseable, is missing its crc or has no canonical encoding: the cut point of recovery.
```

**`docs/api.md`**, lines 774–776 before the edits above. Old:

```
### `UnsupportedFrameVersion`

A frame's schema version is newer than this reader supports. Names the kind, the version the frame carries and the version supported. The reader refuses and does not reinterpret.
```

New:

```
### `UnsupportedFrameVersion`

A deprecated alias of `UnsupportedFrameVersionError`.

### `UnsupportedFrameVersionError`

A frame's schema version is newer than this reader supports. Names the kind, the version the frame carries and the version supported. The reader refuses and does not reinterpret.
```

### Content assertions

- `grep -q "^A deprecated alias of .ProducerNotFoundError.\.$" docs/api.md`
- `grep -q "^A deprecated alias of .SequenceOutOfRangeError.\.$" docs/api.md`
- `grep -q "^A deprecated alias of .UnsupportedFrameVersionError.\.$" docs/api.md`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate; raise SystemExit(not {'ProducerNotFoundError', 'SequenceOutOfRangeError', 'UnsupportedFrameVersionError'} <= set(substrate.__all__))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/test_exceptions.py tests/record/test_unsupported_frame_version.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the package states its public names.
- 6: the library's errors are re-exported from the package, under names that end in `Error`.

## done criteria

The three new names are public and documented, and the page marks the three old ones deprecated.

## notes

The two files change in one card because `tests/test_public_api.py` compares them. The line on `TornFrameError` follows card 004. "A deprecated alias of" is the wording CPython's documentation uses for a class kept under its old name, such as `socket.timeout`. Later groups add names to both files and quote them as this card leaves them.

Importing the constant from the record at line 12 closes no cycle: line 5 has loaded `record/` by then, through `producer/embedded.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
