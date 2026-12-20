---
id: 333
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 333 — the record script leaves the old examples

## scope

`scripts/gen_topology_records.py` no longer reads `substrate.examples.ci_configurations`. Its sources are the examples of `examples/`, `code_review` and `swebench_repair`.

## prerequisites

- 014 (leaves the script as it is quoted here)
- 015 (creates the script's test)
- 325 (every new example has its record)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/gen_topology_records.py`, as card 014 leaves it
- `tests/scripts/test_gen_topology_records.py`, as card 015 creates it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No committed record of `code_review`, `swebench_repair` or a new example changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/gen_topology_records.py`

### Edits

**`scripts/gen_topology_records.py`**, in the docstring. Old:

```python
NAME is a topology: `examples.debate` is the one in the folder `examples/debate/`, and `debate`,
without the prefix, the one in `substrate.examples`. The others are `code_review` and
`swebench_repair`. With no NAME all are run. Each run starts from the topology's CI configuration,
and the new records take the place of those in its `records/` folder. The wall-clock `t`, the run
id and the instance ids differ on each run; the event sequence is stable.
```

New:

```python
NAME is a topology: `examples.debate` is the one in the folder `examples/debate/`. The others are
`code_review` and `swebench_repair`. With no NAME all are run. Each run starts from the topology's
CI configuration, and the new records take the place of those in its `records/` folder. The
wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is stable.
```

**`scripts/gen_topology_records.py`**, `record_sources`. Old:

```python
def record_sources() -> dict[str, RecordSource]:
    from substrate.examples.ci_configurations import CI_CONFIGURATIONS, record_path
    from research.swebench.solver.ci_configuration import swebench_repair_ci
    from substrate.topologies.code_review.ci_configuration import RECORD, ci_configuration

    sources = {
        name: _topology_source(factory, record_path(name))
        for name, factory in CI_CONFIGURATIONS.items()
    }
    sources["code_review"] = _topology_source(ci_configuration, RECORD)
    sources["swebench_repair"] = _topology_source(swebench_repair_ci, SWEBENCH_REPAIR_RECORD)
    return dict(sorted(sources.items())) | example_sources(REPO / "examples")
```

New:

```python
def record_sources() -> dict[str, RecordSource]:
    from research.swebench.solver.ci_configuration import swebench_repair_ci
    from substrate.topologies.code_review.ci_configuration import RECORD, ci_configuration

    return {
        "code_review": _topology_source(ci_configuration, RECORD),
        "swebench_repair": _topology_source(swebench_repair_ci, SWEBENCH_REPAIR_RECORD),
    } | example_sources(REPO / "examples")
```

### Content assertions

- `sh -c '! grep -n "substrate.examples\|CI_CONFIGURATIONS" scripts/gen_topology_records.py'`
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py | grep -q "^20 of 20 topologies match"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/gen_topology_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/gen_topology_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_gen_topology_records.py` returns 0

## observation contract

### Expected output

- `scripts/diff_regenerated_records.py` compares 20 topologies, the 18 examples and the two others, and all match.

## rules

- 11: the script knows of an example only its `RECORDS` and `RUNS`.

## done criteria

No script names the old package.

## notes

`scripts/diff_regenerated_records.py` takes its sources from this script and does not change. It is run whole here because the card changes what a run without names compares.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
