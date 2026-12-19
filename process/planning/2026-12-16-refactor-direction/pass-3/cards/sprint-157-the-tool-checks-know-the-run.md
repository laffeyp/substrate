---
id: 157
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 157 — the tool checks hold the Bus and the run to their new form

## scope

`pyproject.toml` changes in two ways. `SLF001` and `FBT001` are on for the library and find nothing; the trees outside it keep them off until their passes. The import contracts name the modules this group made, and the contract on the declaring parts gains the Bus and the Topology.

## prerequisites

- 079 (changes `pyproject.toml`)
- 137, 146, 161 (remove the last reads of private fields)
- 150, 154 (create and finish the last modules named here)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files" and the gate of pass 3
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No contract loses a module, and no ignore is added for a file of the library.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

Line numbers are those of the file at `ebbfd3eb`.

**`pyproject.toml`**, line 145, in `extend-select`. Old:

```toml
  "RUF006", "ASYNC210", "ASYNC230", "ASYNC251", "PT011", "ANN401",
]
```

New:

```toml
  "RUF006", "ASYNC210", "ASYNC230", "ASYNC251", "PT011", "ANN401", "SLF001", "FBT001",
]
```

**`pyproject.toml`**, lines 157–180, in `per-file-ignores`. Old:

```toml
# in these three trees name findings that are still there. ANN401 is off outside the library: in these
# trees, in conftest.py and in the nine packages that are to leave it.
"tests/**" = [
  "S101", "S102", "S108", "S310", "S110", "BLE001",
  "INP001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011", "ANN401",
]
"src/substrate/cli/**" = ["ANN401"]
"src/substrate/conformance/**" = ["ANN401"]
"src/substrate/evaluation/**" = ["ANN401"]
"src/substrate/examples/**" = ["S101", "ANN401"]
"src/substrate/installation/**" = ["ANN401"]
"src/substrate/models/**" = ["ANN401"]
"src/substrate/testing_support/**" = ["S101", "ANN401"]
"src/substrate/tools/**" = ["ANN401"]
"src/substrate/topologies/**" = ["ANN401"]
"scripts/**" = [
  "S101", "S108", "S310", "S311", "INP001", "PLC0415", "N818", "ASYNC230", "ANN401",
]
"research/**" = [
  "S101", "INP001", "PLC0415", "N818", "N802", "N806", "PLW0603", "ASYNC230", "PT011", "ANN401",
]
"research/tests/**" = ["S108"]
"research/scripts/**" = ["S108", "S310", "S311"]
"conftest.py" = ["PLC0415", "ANN401"]
```

New:

```toml
# in these three trees name findings that are still there. ANN401, SLF001 and FBT001 are off outside the
# library: in these trees, in conftest.py and in those of the nine packages to leave it that have findings.
"tests/**" = [
  "S101", "S102", "S108", "S310", "S110", "BLE001",
  "INP001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011",
  "ANN401", "SLF001", "FBT001",
]
"src/substrate/cli/**" = ["ANN401", "SLF001", "FBT001"]
"src/substrate/conformance/**" = ["ANN401"]
"src/substrate/evaluation/**" = ["ANN401"]
"src/substrate/examples/**" = ["S101", "ANN401", "SLF001", "FBT001"]
"src/substrate/installation/**" = ["ANN401"]
"src/substrate/models/**" = ["ANN401", "SLF001", "FBT001"]
"src/substrate/testing_support/**" = ["S101", "ANN401", "SLF001"]
"src/substrate/tools/**" = ["ANN401"]
"src/substrate/topologies/**" = ["ANN401"]
"scripts/**" = [
  "S101", "S108", "S310", "S311", "INP001", "PLC0415", "N818", "ASYNC230",
  "ANN401", "SLF001", "FBT001",
]
"research/**" = [
  "S101", "INP001", "PLC0415", "N818", "N802", "N806", "PLW0603", "ASYNC230", "PT011",
  "ANN401", "SLF001", "FBT001",
]
"research/tests/**" = ["S108"]
"research/scripts/**" = ["S108", "S310", "S311"]
"conftest.py" = ["PLC0415", "ANN401", "SLF001", "FBT001"]
```

**`pyproject.toml`**, line 228, the fourth layer of the contract "building blocks: preserve the mapped dependency layers", the beginning of the line. Old:

```toml
  "substrate.producer.embedded | substrate.topology.join |
```

New:

```toml
  "substrate.producer.embedded | substrate.producer.topology_producer | substrate.topology.join |
```

**`pyproject.toml`**, line 229, the fifth layer, as card 079 leaves it, a part of the line. Old:

```toml
substrate.producer.producer : substrate.producer.exceptions : substrate.view.definition : substrate.view.view : substrate.termination.policy : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration :
```

New:

```toml
substrate.producer.producer : substrate.producer.exceptions : substrate.producer.input_producer : substrate.producer.start : substrate.producer.supervisor : substrate.trigger.firing : substrate.view.definition : substrate.view.view : substrate.termination.policy : substrate.termination.terminator : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration : substrate.topology.run_result : substrate.topology.run_start : substrate.topology.runtime : substrate.topology.topology :
```

**`pyproject.toml`**, in `source_modules` of the contract "core implementations remain closed to helpers and higher layers", as card 079 leaves it. Old:

```toml
  "substrate.producer.definition",
  "substrate.producer.producer",
```

New:

```toml
  "substrate.producer.definition",
  "substrate.producer.input_producer",
  "substrate.producer.producer",
  "substrate.producer.start",
  "substrate.producer.supervisor",
```

**`pyproject.toml`**, in the same list. Old:

```toml
  "substrate.termination.policy",
  "substrate.topology.builder",
  "substrate.topology.definition",
  "substrate.topology.registration",
  "substrate.trigger.definition",
```

New:

```toml
  "substrate.termination.policy",
  "substrate.termination.terminator",
  "substrate.topology.builder",
  "substrate.topology.definition",
  "substrate.topology.registration",
  "substrate.topology.run_result",
  "substrate.topology.run_start",
  "substrate.topology.runtime",
  "substrate.topology.topology",
  "substrate.trigger.definition",
  "substrate.trigger.firing",
```

**`pyproject.toml`**, in `forbidden_modules` of the same contract. Old:

```toml
  "substrate.producer.embedded",
  "substrate.topology.join",
  "substrate.termination.recipes",
```

New:

```toml
  "substrate.producer.embedded",
  "substrate.producer.topology_producer",
  "substrate.topology.join",
  "substrate.termination.recipes",
```

**`pyproject.toml`**, a part of the `source_modules` line of two contracts, "general computation imports no adapters, concrete topologies, examples or research" and "production code imports no test support", as card 079 leaves them. The old text stands once in each, and both change. Old:

```toml
"substrate.trigger.trigger", "substrate.route"
```

New:

```toml
"substrate.trigger.trigger", "substrate.trigger.firing", "substrate.route"
```

**`pyproject.toml`**, in `source_modules` of the contract card 079 adds, "the parts that only declare import no file, network or clock module". Old:

```toml
source_modules = [
  "substrate.event",
  "substrate.predicate",
  "substrate.producer.producer",
  "substrate.route",
  "substrate.termination",
  "substrate.trigger.context",
```

New:

```toml
source_modules = [
  "substrate.bus.bus",
  "substrate.bus.dispatch",
  "substrate.event",
  "substrate.predicate",
  "substrate.producer.producer",
  "substrate.route",
  "substrate.termination",
  "substrate.topology.topology",
  "substrate.trigger.context",
```

**`pyproject.toml`**, the end of the same contract. Old:

```toml
  "time",
  "urllib",
]
allow_indirect_imports = true
```

New:

```toml
  "time",
  "urllib",
]
# The Topology names Path as the type of a record's place and opens no file.
ignore_imports = ["substrate.topology.topology -> pathlib"]
allow_indirect_imports = true
```

### Content assertions

- `sh -c 'test "$(grep -c "\"SLF001\", \"FBT001\"" pyproject.toml)" -eq 8'`
- `sh -c 'test "$(grep -c "substrate.trigger.firing" pyproject.toml)" -eq 4'`
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --target-version py312 --select SLF001,FBT001,N818 src/substrate/bus src/substrate/event src/substrate/predicate src/substrate/producer src/substrate/record src/substrate/route src/substrate/runtime src/substrate/termination src/substrate/topology src/substrate/trigger src/substrate/view`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check .` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: each new module stands in the layer of the one it replaced.
- 14, 15: ruff holds the library to no positional flag and no reach into private members.
- 18: the contract keeps input and output out of the Bus and the Topology as they are declared.

## done criteria

`ruff check .` and `lint-imports` pass with the two codes on and the new modules named.

## notes

`ruff check .` runs on the whole tree here because the card changes what ruff selects everywhere.

Of the 72 findings of the two codes at `ebbfd3eb`, the 30 in the library go with the cards of this pass; the other 42 are in `cli/`, `examples/`, `models/` and `testing_support/`. The plan turns the codes on for the first two in pass 4 and for the rest in pass 5.

The contracts "general computation imports no adapters, concrete topologies, examples or research" and "production code imports no test support" name `trigger/` module by module and the other parts as whole packages, so of the new modules only `substrate.trigger.firing` needs a line there. `bus/open_bus.py`, `trigger/firing.py`, `topology/runtime.py` and `producer/supervisor.py` read a clock or a file and are not parts that only declare.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
