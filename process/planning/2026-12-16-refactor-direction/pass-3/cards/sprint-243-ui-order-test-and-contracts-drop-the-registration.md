---
id: 243
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 243 — substrate-ui names the Registration nowhere

## scope

In `../substrate-ui`, `tests/orchestration/session/test_session_topology_order.py` reads the order of a session's parts from its Topology. `.importlinter` no longer names `substrate.topology.registration`, and forbids the two modules that the Topology and the Runtime moved to, as it forbade the old ones.

## prerequisites

- 009, 011 (give `recorded_kind`)
- 066 (gives a Trigger its `kinds`)
- 131, 134 (create `topology/topology.py` and `topology/runtime.py`)
- 237 to 242 (move the other readers, in that worktree)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, after card 242. `git status --short` prints nothing there before it begins. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/src/substrate/topology/topology.py`
- `.importlinter`, the contracts `public-names-only` and `session-below-daemon`
- `tests/orchestration/session/test_session_topology_order.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four expected shapes in the test do not change.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/tests/orchestration/session/test_session_topology_order.py`
- `../substrate-ui/.importlinter`

### Edits

**`../substrate-ui/tests/orchestration/session/test_session_topology_order.py`**, lines 11–13. Old:

```python
from substrate import Topology
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.testing_support.calculator import CALCULATOR
```

New:

```python
from substrate import Topology
from substrate.event import recorded_kind
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.testing_support.calculator import CALCULATOR
```

**`../substrate-ui/tests/orchestration/session/test_session_topology_order.py`**, lines 317–325 before the edit above. Old:

```python
def _shape(topology: Topology) -> dict[str, Any]:
    registration = topology.to_registration()
    return {
        "producers": list(registration.producer_kinds),
        "triggers": [(t.id, t.starts, sorted(t.subscription.kinds)) for t in registration.triggers],
        "views": list(registration.views),
        "initials": [(i.kind, i.input) for i in registration.initials],
        "external": sorted(registration.external_kinds),
    }
```

New:

```python
def _shape(topology: Topology) -> dict[str, Any]:
    return {
        "producers": [producer.kind for producer in topology.producers],
        "triggers": [
            (trigger.id, trigger.start.kind, sorted(trigger.kinds)) for trigger in topology.triggers
        ],
        "views": [view.wire_name for view in topology.views],
        "initials": [(initial.producer.kind, initial.input) for initial in topology.initial],
        "external": sorted(recorded_kind(event_type) for event_type in topology.external),
    }
```

**`../substrate-ui/.importlinter`**, lines 57–61, in the contract `public-names-only`. Old:

```
	substrate.runtime
	substrate.topology.definition
	substrate.topology.registration
	substrate.utils
allow_indirect_imports = True
```

New:

```
	substrate.runtime
	substrate.topology.definition
	substrate.topology.runtime
	substrate.topology.topology
	substrate.utils
allow_indirect_imports = True
```

**`../substrate-ui/.importlinter`**, lines 77–81 before the edit above, in the contract `session-below-daemon`. Old:

```
	substrate.testing_support
	substrate.topology.definition
	substrate.topology.registration
	substrate.utils
	substrate_boundary
```

New:

```
	substrate.testing_support
	substrate.topology.definition
	substrate.topology.runtime
	substrate.topology.topology
	substrate.utils
	substrate_boundary
```

### Content assertions

- `sh -c '! git grep -nP "to_registration|topology\.registration|import .*\bRegistration\b" -- "*.py" .importlinter ":(exclude)_deprecated" ":(exclude)process"'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_session_topology_order.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_session_topology_order.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_session_topology_order.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/session/test_session_topology_order.py .importlinter
git commit -m "pass 3, card 243: the order test reads the Topology, and the contracts name its modules"
```

## observation contract

None; the card changes no behavior.

## rules

- 9: the contract still says "public names only" of the modules that now hold what it keeps out.
- 21: the test reads the Topology that the session gives its caller.

## done criteria

substrate-ui names neither `to_registration` nor the Registration's module, so card 244 can remove them.

## notes

`git grep -nE "substrate\.topology\.(runtime|topology)" -- "*.py"` finds no import in substrate-ui, so the two new lines forbid nothing that is there.

`.importlinter` is indented with tabs.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
