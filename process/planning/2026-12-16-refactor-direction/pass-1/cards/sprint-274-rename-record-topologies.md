# Sprint 274 — `tests/record/support.py` becomes `tests/record/record_topologies.py`

---
id: 274
status: pending
phase: 1
pass_kind: architecture
---

## scope

Rename `tests/record/support.py` to `tests/record/record_topologies.py` and change the import in its seven importers. The module holds the small topologies the record tests run and the place of their committed records, and `support.py` is a name rule 7 bans. The checkable property: no tracked code names `tests.record.support`, and the six test files pass.

## prerequisites

- 256 (finishes `tests/record/support.py`)
- 259 (finishes `test_graph.py` and `test_narrate.py`)
- 260 (finishes `test_record_comparator.py`)
- 264 (finishes `test_record_read_model.py` and `test_record_sources_agree.py`)
- 266 (finishes `test_topology_manifest.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Tests (rule 10)"
- `tests/record/support.py`
- the seven importers under "Files modified"

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No line of the renamed module changes.
- In each importer only the module path in one import changes.
- No committed record is regenerated.

## artifact contract

### Files created

- `tests/record/record_topologies.py` (from `tests/record/support.py`)

### Files modified

- `tests/record/support.py` (renamed)
- `scripts/gen_fixture_records.py`
- `tests/record/test_graph.py`
- `tests/record/test_narrate.py`
- `tests/record/test_record_comparator.py`
- `tests/record/test_record_read_model.py`
- `tests/record/test_record_sources_agree.py`
- `tests/record/test_topology_manifest.py`

### Edits

Line numbers are those the prerequisite cards leave. Each old line occurs once in its file.

1. Rename:

```sh
git mv tests/record/support.py tests/record/record_topologies.py
```

2. `scripts/gen_fixture_records.py`, line 17. Old:

```python
from tests.record.support import RECORDS_DIRECTORY, TOPOLOGIES, committed_record  # noqa: E402
```

New:

```python
from tests.record.record_topologies import RECORDS_DIRECTORY, TOPOLOGIES, committed_record  # noqa: E402
```

3. `tests/record/test_graph.py`, line 11, and `tests/record/test_narrate.py`, line 7. Old, in each:

```python
from tests.record.support import committed_record
```

New, in each:

```python
from tests.record.record_topologies import committed_record
```

4. `tests/record/test_record_comparator.py`, line 14; `tests/record/test_record_read_model.py`, line 33; `tests/record/test_record_sources_agree.py`, line 17; `tests/record/test_topology_manifest.py`, line 19. Old, in each:

```python
from tests.record.support import TOPOLOGIES, committed_record
```

New, in each:

```python
from tests.record.record_topologies import TOPOLOGIES, committed_record
```

### Content assertions

Each line exits 0.

```sh
test ! -e tests/record/support.py
grep -Fxq '"""The small topologies the record tests run, and where their committed records sit."""' tests/record/record_topologies.py
sh -c 'test "$(git grep -lF "from tests.record.record_topologies import" -- "*.py" | wc -l | tr -d " ")" = 7'
sh -c '! git grep -nE "tests[./]record[./]support" -- "*.py" "*.sh" "*.toml" "*.yml"'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check scripts/gen_fixture_records.py tests/record/record_topologies.py tests/record/test_graph.py tests/record/test_narrate.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py tests/record/test_topology_manifest.py
uv run --locked --extra dev --python 3.12 ruff format --check scripts/gen_fixture_records.py tests/record/record_topologies.py tests/record/test_graph.py tests/record/test_narrate.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py tests/record/test_topology_manifest.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts/gen_fixture_records.py tests/record/record_topologies.py tests/record/test_graph.py tests/record/test_narrate.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py tests/record/test_topology_manifest.py
uv run --locked --extra dev --python 3.12 python -c "import scripts.gen_fixture_records"
uv run --locked --extra dev --python 3.12 pytest tests/record/test_graph.py tests/record/test_narrate.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py tests/record/test_topology_manifest.py
```

## done criteria

The module has its new name, its seven importers use it, and the six test files pass.

## notes

`RECORDS_DIRECTORY` is found from the module's own folder, which does not change. Importing `scripts/gen_fixture_records.py` writes nothing; it writes only under `__main__`. Its import keeps `noqa: E402` because it follows a `sys.path` insert. This card runs before the closing cards: 447 moves `test_graph.py` and `test_narrate.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] One concept; a rename and its importers may exceed two files.
