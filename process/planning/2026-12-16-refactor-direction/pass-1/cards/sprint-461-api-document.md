# Sprint 461 — `docs/api.md` describes the final tree

---
id: 461
status: pending
phase: 1
pass_kind: docs
---

## scope

Correct four passages of `docs/api.md`. Pass 1 made three false: the sentence on `_support`, the home of `ViewName`, and the base of two errors. The fourth, on `BlobStore`, was false before. The checkable property: the document names no `_support`, and each changed sentence is true of the package.

## prerequisites

- 028 (`ViewName`), 036 and 037 (the two errors), 460 (`_support/` is gone)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`

## signal contract

### Emits

- none — documentation

### Consumes

- the context files

### Invariants

- no heading changes: `tests/test_public_api.py` compares the headings with `substrate.__all__`

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

**1.** Lines 12–13, old:

```text
show their supported imports. `_support` and other private implementation modules are not
consumer APIs. See [source-path migration](architecture/public-api-migration.md).
```

New:

```text
show their supported imports. A name with a leading underscore is not a consumer API. See
[source-path migration](architecture/public-api-migration.md).
```

**2.** Line 688, old:

```text
Defined in `substrate._support.names`.
```

New:

```text
Defined in `substrate.view.definition`.
```

**3.** Line 700, old:

```text
Every error substrate raises on its own account derives from `SubstrateError`, except `InnerRootRequired` (a `ValueError`) and `RecordNotAtRestError` (a `RuntimeError`).
```

New:

```text
Every error on this page derives from `SubstrateError`. `InnerRootRequired` is also a `ValueError`, and `RecordNotAtRestError` is also a `RuntimeError`.
```

**4.** Line 668, old:

```text
The content-addressed store of payloads too large to sit in a frame, under `<root>/blobs/sha256/`.
```

New:

```text
The content-addressed store of a record's blobs: payloads whose canonical encoding is over `BLOB_THRESHOLD_BYTES`, and images the tools read, under `<root>/blobs/sha256/`.
```

### Content assertions

Each returns 0.

- `sh -c '! grep -n "too large to sit in a frame" docs/api.md'`
- `sh -c '! grep -n "_support" docs/api.md'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate; from substrate.view.definition import ViewName; assert substrate.ViewName is ViewName; assert issubclass(substrate.InnerRootRequired, substrate.SubstrateError) and issubclass(substrate.InnerRootRequired, ValueError); assert issubclass(substrate.RecordNotAtRestError, substrate.SubstrateError) and issubclass(substrate.RecordNotAtRestError, RuntimeError)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The four passages say what the package does, and the headings still match `__all__`.

## notes

Every other "Defined in" line of the document names a module path that pass 1 keeps: `substrate.event` and `substrate.route` are packages now and still give `BlobRef`, `Subscription` and `Slot`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
