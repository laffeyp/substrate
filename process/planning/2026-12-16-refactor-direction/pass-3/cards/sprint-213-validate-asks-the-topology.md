---
id: 213
status: pending
phase: 3
pass_kind: functional
---

# Sprint 213 — `substrate validate` asks the Topology

## scope

`cli/validate.py` checks a topology with `validate()` and `bodies_for_run()` and counts its parts, and reads no `Registration`. Its own search for an event kind that no Producer declares goes, because the Topology's constructor refuses one. `tests/cli/test_command_line.py` covers the refusal and the note on a missing TerminationPolicy.

## prerequisites

- 132, 153 (give the Topology `validate`, `bodies_for_run` and `has_wall_clock_cooldown`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/specs/product_spec/draft8.md`, F-CLI-3
- `src/substrate/cli/validate.py`
- `src/substrate/cli/utils.py`, `_load_attr`
- `src/substrate/topology/topology.py`
- `tests/cli/test_command_line.py`

## signal contract

### Emits

- none — the command runs nothing

### Consumes

- the files under `context_files`

### Invariants

- A topology that can run gives the line of counts, `[OK] Topology validates.` and exit 0; one that cannot gives `[FAIL]` and exit 64.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/validate.py`
- `tests/cli/test_command_line.py`

### Edits

**`src/substrate/cli/validate.py`**, lines 9–70, the rest of the file. Old:

```python
import click

from substrate.event.kinds import is_reserved

from . import main
from .utils import (
    EXIT_CONFIG,
    _err,
    _load_attr,
)


@main.command()
@click.option(
    "--topology-module", "topology_module", required=True, help="path/to/module.py:attribute"
)
def validate(topology_module: str) -> None:
    """Static topology lint (F-CLI-3): registration, plus undeclared event-kind references, a
    missing TerminationPolicy, wall-clock cooldown flags, and a counts summary. Runs nothing.
    Exit 0 (clean) / 64 (registration error or a lint failure)."""
    try:
        topology = _load_attr(topology_module)
        reg = topology.to_registration()
    except click.ClickException as exc:
        _err.print(f"[FAIL] {exc.message}")
        sys.exit(EXIT_CONFIG)
    except Exception as exc:  # noqa: BLE001 — the CLI's top level: any failure becomes an [FAIL] line and an exit code
        _err.print(f"[FAIL] {type(exc).__name__}: {exc}")
        sys.exit(EXIT_CONFIG)

    declared = {kind for pk in reg.producer_kinds.values() for kind in pk.schemas}
    declared |= reg.external_kinds
    failures: list[str] = []
    for t in reg.triggers:
        for kind in sorted(t.subscription.kinds):
            if not is_reserved(kind) and kind not in declared:
                failures.append(
                    f"trigger {t.id!r} subscribes to kind {kind!r}, which no Producer declares"
                )
    for r in reg.routes:
        for kind in sorted(r.subscription.kinds):
            if not is_reserved(kind) and kind not in declared:
                failures.append(
                    f"route {r.id!r} subscribes to kind {kind!r}, which no Producer declares"
                )

    click.echo(
        f"{len(reg.producer_kinds)} Producer kinds, {len(reg.triggers)} Triggers, "
        f"{len(reg.routes)} Routes, {len(reg.views)} Views, "
        f"{1 if reg.termination is not None else 0} TerminationPolicy."
    )
    if reg.has_wall_clock_cooldown:
        click.echo('1+ WallClock cooldown registered -> replay ceiling = "3b".')
    if reg.termination is None:
        click.echo("note: no TerminationPolicy registered -> the run defaults to quiescence.")

    if failures:
        _err.print(f"[FAIL] {len(failures)} issue(s):")
        for f in failures:
            _err.print(f"  - {f}")
        sys.exit(EXIT_CONFIG)
    click.echo("[OK] Topology validates.")
```

New:

```python
import click

from substrate.topology.topology import Topology

from . import main
from .utils import (
    EXIT_CONFIG,
    _err,
    _load_attr,
)


@main.command()
@click.option(
    "--topology-module", "topology_module", required=True, help="path/to/module.py:attribute"
)
def validate(topology_module: str) -> None:
    """Static topology lint (F-CLI-3): undeclared event-kind references and parts no run can drive,
    a missing TerminationPolicy, wall-clock cooldown flags, and a counts summary. Runs nothing.
    Exit 0 (clean) / 64 (the topology is refused)."""
    try:
        topology: Topology = _load_attr(topology_module)
        topology.validate()
        topology.bodies_for_run()
    except click.ClickException as exc:
        _err.print(f"[FAIL] {exc.message}")
        sys.exit(EXIT_CONFIG)
    except Exception as exc:  # noqa: BLE001 — the CLI's top level: any failure becomes an [FAIL] line and an exit code
        _err.print(f"[FAIL] {type(exc).__name__}: {exc}")
        sys.exit(EXIT_CONFIG)

    click.echo(
        f"{len(topology.producers)} Producer kinds, {len(topology.triggers)} Triggers, "
        f"{len(topology.routes)} Routes, {len(topology.views)} Views, "
        f"{0 if topology.termination is None else 1} TerminationPolicy."
    )
    if topology.has_wall_clock_cooldown:
        click.echo('1+ WallClock cooldown registered -> replay ceiling = "3b".')
    if topology.termination is None:
        click.echo("note: no TerminationPolicy registered -> the run defaults to quiescence.")
    click.echo("[OK] Topology validates.")
```

**`tests/cli/test_command_line.py`**, lines 367–384. Old:

```python
good = _common(Note)
external_trigger = _common(FailEvent, external=(FailEvent,))  # no Producer emits FailEvent; the topology declares it external


class _DeadReference:
    # a Registrable whose Trigger subscribes to a kind no Producer declares and no `external` names
    def to_registration(self):
        from dataclasses import replace
        from substrate.event import Subscription

        reg = good.to_registration()
        live = reg.triggers[0]
        reg.triggers = [replace(live, subscription=Subscription(kinds=frozenset({"Ghost"})))]
        return reg


dead = _DeadReference()
"""
```

New:

```python
good = _common(Note)
external_trigger = _common(FailEvent, external=(FailEvent,))  # no Producer emits FailEvent; the topology declares it external
without_policy = Topology(producers=(_w,), initial=(Initial(_w, input=None),))
"""
_UNDECLARED_KIND_MODULE = f"{_VALIDATE_MODULE}undeclared = _common(FailEvent)\n"
```

**`tests/cli/test_command_line.py`**, lines 403–408 before the edit above. Old:

```python
def test_cli_validate_flags_undeclared_kind(tmp_path):
    mod = tmp_path / "vt.py"
    mod.write_text(_VALIDATE_MODULE)
    res = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:dead"])
    assert res.exit_code == EXIT_CONFIG, res.output
    assert "'Ghost'" in res.output and "no Producer declares" in res.output
```

New:

```python
def test_cli_validate_flags_undeclared_kind(tmp_path):
    mod = tmp_path / "vt.py"
    mod.write_text(_UNDECLARED_KIND_MODULE)
    res = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:undeclared"])
    assert res.exit_code == EXIT_CONFIG, res.output
    assert "[FAIL]" in res.output and "no producer emits FailEvent" in res.output


def test_cli_validate_notes_a_missing_termination_policy(tmp_path):
    mod = tmp_path / "vt.py"
    mod.write_text(_VALIDATE_MODULE)
    result = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:without_policy"])
    assert result.exit_code == EXIT_OK, result.output
    assert "0 TerminationPolicy." in result.stdout
    assert "the run defaults to quiescence" in result.stdout
```

### Content assertions

- `sh -c '! grep -nE "to_registration|Registrable|Subscription" src/substrate/cli/validate.py tests/cli/test_command_line.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/validate.py tests/cli/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/validate.py tests/cli/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- For a topology whose Trigger is on an event no part emits: `[FAIL] failed to import <path>: ValueError: trigger w-on-fail-event: no producer emits FailEvent` and exit 64.
- For a topology without a TerminationPolicy: `0 TerminationPolicy.` and `note: no TerminationPolicy registered -> the run defaults to quiescence.`

## rules

- 11: what a legal topology is belongs to the Topology; the search the command made for itself is deleted.
- 12: `Topology.__post_init__` already asks, for each Trigger and Route, whether some part emits its events.
- 17: the new test writes `result`, not `res`, which substrate-ui's check of names counts as an abbreviation.
- 21: the tests give the command a module and read what it prints.

## done criteria

`substrate validate` names no `Registration` and reports every fault it reported before.

## notes

**The search could not find anything.** A `Topology` with an initial Producer is refused by its constructor when a Trigger or Route is on an event no Producer emits and `external` does not name, so the module that declares it does not load, and the command says so. The test reached the search only through an object that was no Topology. It keeps its name and its exit code and now gives the command a Topology (C12).

**A missing policy is now noted.** F-CLI-3 asks the command to say when there is no TerminationPolicy, and the command has the line for it. The `Registration` always held a policy, because lowering put `quiescence()` in its place, so the line was never printed and the count was always 1. The Topology keeps what was declared.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
