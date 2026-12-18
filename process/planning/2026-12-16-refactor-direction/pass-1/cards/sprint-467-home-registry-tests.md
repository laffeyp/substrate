# Sprint 467 — the home registry names the test folders

---
id: 467
status: pending
phase: 1
pass_kind: docs
---

## scope

In `process/WORKING_AGREEMENT.md`, "Canonical home registry", the rows for the tests take the folders cards 441–457 made, and the rows for the language measures say which repository holds them. The checkable property: the file names no path under `tests/agents/`, `tests/kernel/`, `tests/library/` or `tests/command_line/`, and none under `substrate/language/`.

## prerequisites

- 441–457 (the test folders), 466 (changes the same file first)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/WORKING_AGREEMENT.md`, "Canonical home registry"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tests (rule 10)"

## signal contract

### Emits

- none — documentation

### Consumes

- the context files

### Invariants

- only home cells change
- sprint numbers and history in the notes stay

## artifact contract

### Files created

- none

### Files modified

- `process/WORKING_AGREEMENT.md`

### Edits

The text below occurs once each. Line numbers are the file before card 465; cards 465 and 466 change no line number.

Line 110, old:

```text
| `tests/agents/models/`, `tests/agents/tool_loop/`, `tests/agents/tools/`, `tests/agents/patterns/` (mirroring `src/substrate/agents/`); `tests/support/tool_loop.py`
```

New:

```text
| `tests/models/` (with `command_line/` and `ollama/`), `tests/tools/`, `tests/topologies/` (`tool_loop/`, `best_of_n/`, `code_review/`, `coding_flow/`), mirroring the packages; `tests/support/tool_loop.py`
```

Line 110, old:

```text
`tests/support/tool_bytes.py` (`GOLDEN_SCHEMAS`)
```

New:

```text
`tests/support/tool_schemas.py` (`GOLDEN_SCHEMAS`)
```

Line 112, old:

```text
| `tests/record/support.py` (`TOPOLOGIES`
```

New:

```text
| `tests/record/record_topologies.py` (`TOPOLOGIES`
```

Line 111, old:

```text
| `tests/kernel/` (`robustness_topologies.py`, `typed_topology_negatives.py`, `test_error_hierarchy.py`), `tests/library/`, `tests/record/`, `tests/conformance/`, `tests/command_line/` (with `test_python_home.py`,
```

New:

```text
| `tests/producer/`, `tests/event/`, `tests/route/`, `tests/topology/` (with `typed_topology_negatives.py`), `tests/record/` (with `projections/`), `tests/runtime/` (with `robustness_topologies.py`), the shared modules' `tests/test_exceptions.py` and `tests/test_encoding.py`, `tests/conformance/`, `tests/cli/` (with `test_python_home.py`,
```

Line 113, old:

```text
| `tests/language/test_catalog.py`, `tests/language/test_profile_instrument.py`, `tests/language/test_language_measures_304.py`
```

New:

```text
| substrate-ui's `tests/language/test_catalog.py`, `tests/language/test_profile_instrument.py`, `tests/language/test_language_measures_304.py`
```

Line 177, old:

```text
| `examples/tests/` (
```

New:

```text
| `tests/examples/` (
```

Lines 136–140, the home cell of each row. Old, in order:

```text
| `substrate/language/catalog/__init__.py` |
| `substrate/language/catalog/measure.py` |
| `substrate/language/catalog/form.py` |
| `substrate/language/catalog/lexicon.py` |
| `substrate/language/catalog/relation.py` |
```

New, in order:

```text
| substrate-ui's `topologies/session/language_analysis/text_measurement/catalog/__init__.py` |
| substrate-ui's `topologies/session/language_analysis/text_measurement/catalog/measure.py` |
| substrate-ui's `topologies/session/language_analysis/text_measurement/catalog/form.py` |
| substrate-ui's `topologies/session/language_analysis/text_measurement/catalog/lexicon.py` |
| substrate-ui's `topologies/session/language_analysis/text_measurement/catalog/relation.py` |
```

### Content assertions

Each returns 0.

- `sh -c '! grep -nE "tests/(agents|kernel|library|command_line)/|tests/record/support\.py|tool_bytes|substrate/language/|examples/tests/" process/WORKING_AGREEMENT.md'`
- `sh -c 'test -f tests/support/tool_schemas.py && test -f tests/record/record_topologies.py || exit 1; for d in producer event route topology record/projections runtime conformance cli models/command_line models/ollama tools topologies/tool_loop topologies/best_of_n topologies/code_review topologies/coding_flow examples support; do test -d tests/$d || exit 1; done'`

### Command exit codes

- `git diff --check` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

Each tests row names the folder where those tests sit.

## notes

The language measures left substrate before pass 1; the tracked files are in substrate-ui at the paths above, and nothing under `src/substrate/language/` is tracked here.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
