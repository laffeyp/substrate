---
id: 414
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 414 — the generated names come from their homes

*Committed in substrate-ui.*

## scope

`scripts/gen_kinds.py` imports each name it writes from the module that defines it, and no longer from `substrate_boundary`. The four files it generates do not change.

## prerequisites

- 392 (leaves the script this card changes)
- 407, 408 (the app imports the packages of the models and the tools)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/gen_kinds.py`, as card 392 leaves it
- `substrate_boundary.py`, the function `session_topology` and the two kinds it names
- `topologies/session/topology_configuration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four files the script writes are the same, byte for byte.

## artifact contract

### Files created

- none

### Files modified

- `scripts/gen_kinds.py`

### Edits

In its docstring. Old:

```
  - every `substrate.*` lifecycle kind in `substrate.api.LIFECYCLE_KINDS`,
```

New:

```
  - every `substrate.*` lifecycle kind in `substrate.LIFECYCLE_KINDS`,
```

In `session_kinds`. Old:

```python
    from substrate_boundary import api
    from substrate_boundary import DeterministicResponder
    from substrate_boundary import session_topology
    from substrate_boundary import LEGACY_SESSION_KINDS, TURN_END_KINDS

    from substrate_boundary import RunSpec
    from substrate_boundary import TOPOLOGY_RUN_STARTED

    run_spec = RunSpec(worktree=Path("/nonexistent"), base="", first_message="x")
```

New:

```python
    from substrate import LIFECYCLE_KINDS
    from substrate_language_models.deterministic_responder import DeterministicResponder
    from topologies.session.build_and_review_runs.run_specification import RunSpec
    from topologies.session.events import (
        LEGACY_SESSION_KINDS,
        TURN_END_KINDS,
        FileWritten,
        TopologyRunStarted,
    )
    from topologies.session.topology_configuration import SessionConfig
    from topologies.session.topology_definition import session_topology

    run_spec = RunSpec(worktree=Path("/nonexistent"), base="", first_message="x")
```

Old:

```python
            topo = session_topology(
                driver=DeterministicResponder(0),
                driver_name="deterministic",
                driver_context_tokens=32768,
                seed="",
                tools={},
                session_id="s_generator",
                workspace_path="/nonexistent",
                bundle="session",
                language=True,
                run=run,
            )
```

New:

```python
            topo = session_topology(
                config=SessionConfig(
                    driver=DeterministicResponder(0),
                    driver_name="deterministic",
                    driver_context_tokens=32768,
                    seed="",
                    tools={},
                    session_id="s_generator",
                    workspace_path="/nonexistent",
                    bundle="session",
                    language=True,
                    run=run,
                )
            )
```

Old:

```python
    kinds.add(TOPOLOGY_RUN_STARTED)
    from substrate_boundary import FILE_WRITTEN

    kinds.add(FILE_WRITTEN)
    kinds.update(api.LIFECYCLE_KINDS)
```

New:

```python
    kinds.add(TopologyRunStarted.__name__)
    kinds.add(FileWritten.__name__)
    kinds.update(LIFECYCLE_KINDS)
```

In `render_statuses`. Old:

```python
    from substrate_boundary import SessionStatus
    from substrate_boundary import TaskStatus
```

New:

```python
    from substrate_tools.background_tasks import TaskStatus
    from topologies.session.session_management.session_catalog.manifest import SessionStatus
```

In `render_controls`. Old:

```python
    from substrate_boundary import LEVEL_BUNDLES
    from substrate_boundary import (
        HANDOFF_DEFAULT,
```

New:

```python
    from topologies.session.prompt_assembly.guidance_bundles.guidance_level import LEVEL_BUNDLES
    from topologies.session.session_vocabulary.controls import (
        HANDOFF_DEFAULT,
```

In `render_language_measures`. Old:

```python
    from substrate_boundary import language_catalog, language_drift, language_settings
    from substrate_boundary import LANGUAGE_INTENTS
```

New:

```python
    from topologies.session.language_analysis import settings as language_settings
    from topologies.session.language_analysis.text_measurement import catalog as language_catalog
    from topologies.session.language_analysis.text_measurement import drift as language_drift
    from topologies.session.session_vocabulary.controls import LANGUAGE_INTENTS
```

### Content assertions

Before these assertions and checks, run `uv run --project . ruff format scripts/gen_kinds.py`.

- `sh -c '! grep -nE "substrate_boundary|substrate\.api" scripts/gen_kinds.py'`
- `git diff --exit-code -- web/vocabulary`

### Command exit codes

- `uv run --project . ruff check scripts/gen_kinds.py` returns 0
- `uv run --project . ruff format --check scripts/gen_kinds.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/gen_kinds.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python -m pytest tests/test_envelope_kinds_generated_096.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the script depends on the modules whose names it writes.
- 12: `session_topology` is the app's own, called as every other caller calls it.

## done criteria

The script does not name the boundary, and `--check` passes.

## notes

E5 correction, 2026-12-20: the first import replacement now quotes the complete existing `run_spec` assignment in both old and new blocks. The former partial last line was not a complete line in the source. The assignment itself and generated output remain unchanged.

The imports stay inside the functions. The group `app-scripts` brings the script to the rules, and `session-forms` takes the two kinds out when a Producer declares them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
