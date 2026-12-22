---
id: 011
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 011 — `substrate` package face drops deprecated public names

## scope

`src/substrate/__init__.py` imports and exports only pass-6 forms: no embedded machinery, external-event helpers, `TopologyBuilder`, `Fragment`, parallel-change error aliases, or `append_at_rest`.

## prerequisites

- none

The deprecated names still exist in their modules. This card only stops re-exporting them from the package face.

## context_files

- `src/substrate/__init__.py` as of the parent commit (deprecated modules still exist; this card drops their re-exports)
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (package faces)

## signal contract

### Emits

- none — behavior-preserving

## artifact contract

### Files modified

- `src/substrate/__init__.py`

### Edits

**Delete these imports and every matching `__all__` name:**

- `from .producer.embedded import Embedded, EmbeddedInput, embedded_substrate`
- `EmbeddedRunFailed`, `InnerRootRequired` (keep `EmbeddedRunFailedError`, `InnerRootRequiredError`)
- `ProducerNotFound`, `SequenceOutOfRange` (keep `*Error` names)
- `UnsupportedFrameVersion` (keep `UnsupportedFrameVersionError`)
- `from .runtime.external_event import ExternalEvent, append_at_rest`
- `from .topology.builder import TopologyBuilder`
- `Fragment` from `from .topology.topology import ...` (keep `Initial`, `Topology`)

**Keep** among pass-3 replacements: `append_input`, `input_producer`, `topology_producer`, `Export`, `on_failure`, `Runtime`, `Predicate`, `completed`, and the rest of the current public API that is not on the pass-6 removal list.

### Content assertions

- `sh -c '! git grep -nE "Embedded|embedded_substrate|ExternalEvent|append_at_rest|TopologyBuilder|Fragment|ProducerNotFound[^E]|SequenceOutOfRange[^E]|UnsupportedFrameVersion[^E]|EmbeddedRunFailed[^E]|InnerRootRequired[^E]" -- src/substrate/__init__.py'`
- `git grep -n append_input -- src/substrate/__init__.py`
- `git grep -n topology_producer -- src/substrate/__init__.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py` returns 0

## rules

- 5: `__all__` matches imports.
- 12: new forms (`append_input`, `topology_producer`, `Predicate`) stay exported.

## self-review checklist

- [x] Runs before alias and Fragment deletions so whole-tree mypy stays green.