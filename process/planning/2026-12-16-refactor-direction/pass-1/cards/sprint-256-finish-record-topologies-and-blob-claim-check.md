# Sprint 256 — finish the record tests' topologies and the blob test

---
id: 256
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/support.py` and `tests/record/test_blob_claim_check.py` to the form: `ViewName` comes from `substrate.view.definition` and `BLOB_THRESHOLD_BYTES` from `substrate.runtime.payload_resolution`, and each file opens with one plain sentence.

## prerequisites

- The core cards (001–060) that define `ViewName` in `src/substrate/view/definition.py` and `BLOB_THRESHOLD_BYTES` in `src/substrate/runtime/payload_resolution.py`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Imports of `_support` outside the library" and "Docstrings (rule 8)"
- `tests/record/support.py`
- `tests/record/test_blob_claim_check.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.
- No topology in `support.py` changes, so the committed records under `tests/fixtures/records/` still match.

## artifact contract

### Files created

none

### Files modified

- `tests/record/support.py`
- `tests/record/test_blob_claim_check.py`

### Edits

1. `tests/record/support.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
import asyncio
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""The small topologies the record tests run, and where their committed records sit."""

import asyncio
```

2. `tests/record/support.py`, lines 11–12. Old:

```python
from substrate._support.names import ViewName
from substrate.producer.definition import Producer
```

New:

```python
from substrate.producer.definition import Producer
```

3. `tests/record/support.py`, line 17. Old:

```python
from substrate.view.definition import View
```

New:

```python
from substrate.view.definition import View, ViewName
```

4. `tests/record/test_blob_claim_check.py`, lines 3–10. Old:

```python
"""Sprint 095: an oversized payload is a Claim Check on the record (technical §3.7), and every
reader that consumes payload contents redeems it the same way.

The record keeps the `{"$blob", "bytes"}` stub (byte-identical replay depends on it). A View sees
the full payload live AND after resume, when the View is rebuilt from the record (Fowler, Event
Sourcing: state rebuilt from the log must equal the live state). Before this sprint the resume fold
handed the View the stub, so a Trigger reading a field of it raised and was quarantined.
"""
```

New:

```python
"""Tests that an oversized payload is stored as a blob stub that every payload reader resolves."""
```

5. `tests/record/test_blob_claim_check.py`, line 20. Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

6. `tests/record/test_blob_claim_check.py`, lines 24–25. Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

New:

```python
from substrate.view.definition import View, ViewName
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""The small topologies the record tests run, and where their committed records sit."""' tests/record/support.py
grep -Fxq 'from substrate.view.definition import View, ViewName' tests/record/support.py
grep -Fxq '"""Tests that an oversized payload is stored as a blob stub that every payload reader resolves."""' tests/record/test_blob_claim_check.py
grep -Fxq 'from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES' tests/record/test_blob_claim_check.py
grep -Fxq 'from substrate.view.definition import View, ViewName' tests/record/test_blob_claim_check.py
sh -c '! grep -q "_support" tests/record/support.py tests/record/test_blob_claim_check.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/support.py tests/record/test_blob_claim_check.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/support.py tests/record/test_blob_claim_check.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/support.py tests/record/test_blob_claim_check.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_graph.py tests/record/test_narrate.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py tests/record/test_topology_manifest.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and the blob test and the six test files that import `support.py` pass.

## notes

`scripts/gen_fixture_records.py` also imports `tests/record/support.py`; the names it imports do not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
