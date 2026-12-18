# Sprint 266 — finish the topology-manifest and frame-version tests

---
id: 266
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_topology_manifest.py` and `tests/record/test_unsupported_frame_version.py` to the form: each `_support` import moves to the home the form gives the name, and each file opens with one plain sentence.

## prerequisites

- 004 (defines `SubstrateError` in `src/substrate/exceptions.py`)
- 005 (defines `RecordIncompleteError` and `UnsupportedFrameVersion` in `src/substrate/record/exceptions.py`)
- 012 (creates `src/substrate/event/kinds.py`)
- 020 (defines `INITIAL_TRIGGER_ID` in `src/substrate/runtime/lifecycle_events.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)", "Placement of the rest of `_support/` (rule 7)", "Imports of `_support` outside the library" and "Docstrings (rule 8)"
- `tests/record/test_topology_manifest.py`
- `tests/record/test_unsupported_frame_version.py`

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

- `tests/record/test_topology_manifest.py`
- `tests/record/test_unsupported_frame_version.py`

### Edits

1. `tests/record/test_topology_manifest.py`, lines 3–11. Old:

```python
"""Sprint 461 (stage 10, B1): one `TopologyManifest` Struct for writer and reader, with the
`initial_producers` field (vocabulary v0.7, `P-MANIFEST-INITIAL-PRODUCERS`).

The checks: the Struct `Runtime` writes is the one `Record.topology()` decodes (round-trips every
committed record exactly); `initial_producers` equals `Topology.initial`'s kinds and the kinds of
the record's own `__initial__` firings; `topology_graph`'s `is_initial` equals what the old
inference from those firings gave; the vocabulary is v0.7 with the ratified proposal while the
emitted stamp stays 0.4; a record written before v0.7 decodes with the field empty.
"""
```

New:

```python
"""Tests the `TopologyManifest` a run writes and its `initial_producers` field."""
```

2. `tests/record/test_topology_manifest.py`, lines 22–24. Old:

```python
from substrate._support.limits import INITIAL_TRIGGER_ID
from substrate._support.kinds import RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION
from substrate._support.errors import RecordIncompleteError
```

New:

```python
from substrate.event.kinds import RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION
from substrate.record.exceptions import RecordIncompleteError
```

3. `tests/record/test_topology_manifest.py`, line 25. Old:

```python
from substrate.runtime.lifecycle_events import TopologyManifest
```

New:

```python
from substrate.runtime.lifecycle_events import INITIAL_TRIGGER_ID, TopologyManifest
```

4. `tests/record/test_unsupported_frame_version.py`, lines 3–8. Old:

```python
"""Sprint 460 (stage 10, A4): a frame newer than the reader raises `UnsupportedFrameVersion`.

Product spec F-SCHEMA-3: code reading a record fails with a typed error naming the unsupported
(kind, version). The synthetic frames below are built by hand; no committed record is newer than
the reader (all are `@1`), and `test_record_read_model_457` decodes each of those unchanged.
"""
```

New:

```python
"""Tests that a lifecycle frame newer than the reader raises `UnsupportedFrameVersion`."""
```

5. `tests/record/test_unsupported_frame_version.py`, lines 16–18. Old:

```python
from substrate._support.errors import UnsupportedFrameVersion
from substrate._support.kinds import LIFECYCLE_SCHEMA_VERSION, RUN_STARTED
from substrate._support.errors import SubstrateError
```

New:

```python
from substrate.event.kinds import LIFECYCLE_SCHEMA_VERSION, RUN_STARTED
from substrate.exceptions import SubstrateError
from substrate.record.exceptions import UnsupportedFrameVersion
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests the `TopologyManifest` a run writes and its `initial_producers` field."""' tests/record/test_topology_manifest.py
grep -Fxq 'from substrate.event.kinds import RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION' tests/record/test_topology_manifest.py
grep -Fxq 'from substrate.record.exceptions import RecordIncompleteError' tests/record/test_topology_manifest.py
grep -Fxq 'from substrate.runtime.lifecycle_events import INITIAL_TRIGGER_ID, TopologyManifest' tests/record/test_topology_manifest.py
grep -Fxq '"""Tests that a lifecycle frame newer than the reader raises `UnsupportedFrameVersion`."""' tests/record/test_unsupported_frame_version.py
grep -Fxq 'from substrate.event.kinds import LIFECYCLE_SCHEMA_VERSION, RUN_STARTED' tests/record/test_unsupported_frame_version.py
grep -Fxq 'from substrate.exceptions import SubstrateError' tests/record/test_unsupported_frame_version.py
grep -Fxq 'from substrate.record.exceptions import UnsupportedFrameVersion' tests/record/test_unsupported_frame_version.py
sh -c '! grep -q "substrate\._support" tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py
```

## done criteria

Neither file imports `substrate._support`, each opens with its sentence, and both pass.

## notes

A test name in `test_unsupported_frame_version.py` contains `a_supported_version`, so the last assertion searches for `substrate._support`, not `_support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
