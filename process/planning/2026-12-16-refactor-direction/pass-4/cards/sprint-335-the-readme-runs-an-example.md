---
id: 335
status: pending
phase: 4
pass_kind: docs
---

# Sprint 335 — the README runs an example with `python -m`

## scope

`README.md` says where the examples are and runs one with its own command. `docs/README.md` links to their guide and to the walkthroughs as they now are.

## prerequisites

- 120, 322 (the debate's command and the examples' guide)
- 260 (writes the walkthroughs page again)
- 334 (creates round 7 of the runbook)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `README.md`
- `docs/README.md`
- `examples/README.md`, as card 322 creates it
- `docs/walkthroughs/README.md`, as card 260 leaves it

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The parts, the toy topology, the licence and the position on machine learning do not change.

## artifact contract

### Files created

- none

### Files modified

- `README.md`
- `docs/README.md`

### Edits

Line numbers are those of the files at `2a33cd0b`.

**`README.md`**, lines 84–97. Old:

````markdown
The preserved example topologies and records are installed in `substrate.examples`, with their
source at `src/substrate/examples/`. They remain small examples; richer demonstrations are
subsequent work. From a checkout, this runs the existing deterministic debate and replays it:

```sh
uv run --locked python -m substrate run --topology-module src/substrate/examples/ci_configurations.py:debate --root /tmp/substrate-debate --strict
uv run --locked python -m substrate replay /tmp/substrate-debate --level 2
```

An installed consumer can resolve the same factory file with
`importlib.resources.files("substrate.examples").joinpath("ci_configurations.py")`; no UI checkout
is required. See the [example catalogue](src/substrate/examples/README.md),
[tutorial](docs/tutorial.md), and [topology/runtime model](docs/architecture/topology-and-runtime.md).
````

New:

````markdown
## Run an example

[`examples/`](examples/README.md) holds 18 topologies that run from the command line, among them a
debate, a pipeline that retries and pauses for a person, a search for better programs, the Game of
Life and a word count. They are in the repository and are not installed with the package. From a
checkout, this runs a debate and replays it:

```sh
uv sync --locked --extra examples
uv run --locked python -m examples.debate --root /tmp/substrate-debate
uv run --locked python -m substrate replay /tmp/substrate-debate --level 2
```

The two speakers are stand-ins that call no model. `--model llama3.2:1b` puts a model on this machine
in their place. See the [examples](examples/README.md), the [tutorial](docs/tutorial.md), and the
[topology and runtime model](docs/architecture/topology-and-runtime.md).
````

**`README.md`**, in the table under "Docs". Old:

```markdown
| [adding-a-topology.md](docs/adding-a-topology.md) | Package a topology and register it. |
| [walkthroughs/](docs/walkthroughs/README.md) | Worked topologies with real-model transcripts. |
```

New:

```markdown
| [adding-a-topology.md](docs/adding-a-topology.md) | Write a topology, test it and add it to the examples. |
| [examples/](examples/README.md) | The examples, their commands and their records. |
| [walkthroughs/](docs/walkthroughs/README.md) | The three reference topologies, run with a live model. |
```

**`README.md`**, under "Layout", three parts of one line. Old:

```markdown
`models/`, `tools/`, `topologies/` and `examples/` are named consumers/adapters around it.
```

New:

```markdown
`models/`, `tools/` and `topologies/` are adapters and ready-made topologies around it. `examples/` holds the examples, which are not installed.
```

Old:

```markdown
`RUNBOOK-2026-12-18-substrate-r6.md`
```

New:

```markdown
`RUNBOOK-2026-12-19-substrate-r7.md`
```

**`docs/README.md`**, the table under "Learn". Old:

```markdown
| [`adding-a-topology.md`](adding-a-topology.md) | Write your own topology against the public names in `substrate`, dual-mode (CI + walkthrough). |
```

New:

```markdown
| [`../examples/README.md`](../examples/README.md) | Run one of the examples, with stand-ins or with a live model. |
| [`walkthroughs/`](walkthroughs/README.md) | See what the three reference topologies show with a live model, and where in the record. |
| [`adding-a-topology.md`](adding-a-topology.md) | Write your own topology against the public names in `substrate`, for stand-ins and live models. |
```

**`docs/README.md`**, the last paragraph. Old:

```markdown
`application-catalogue.md` and `walkthroughs/` are development-record / planning material — read them for the reasoning, not to learn the system.
```

New:

```markdown
`application-catalogue.md` says what each example is for and which are worth building next. Read it for the reasoning, not to learn the system.
```

### Content assertions

- `sh -c '! grep -nE "ci_configurations|substrate[.]examples|src/substrate/examples|substrate-r6" README.md docs/README.md'`
- `sh -c 'for l in $(grep -oE "\]\([^)#]+\)" README.md | tr -d "]()" | grep -v "^http"); do test -e "$l" || { echo "$l"; exit 1; }; done'`
- `sh -c 'cd docs && for l in $(grep -oE "\]\([^)#]+\)" README.md | tr -d "]()" | grep -v "^http"); do test -e "$l" || { echo "$l"; exit 1; }; done'`
- `sh -c 'test "$(ls -d examples/*/__main__.py | wc -l)" -eq 18'`

### Command exit codes

- `sh -c 'd="$(mktemp -d)/debate" && uv run --locked --extra dev --python 3.12 python -m examples.debate --root "$d" && uv run --locked --extra dev --python 3.12 python -m substrate replay "$d" --level 2'` returns 0

## observation contract

None; documentation.

## rules

- 16: the commands of each example are in its guide, and the README gives one.

## done criteria

Every link of the two pages leads to a file, and the commands run.

## notes

The old text told an installed consumer to load `ci_configurations.py` from the package. No example is in the wheel now but the three modules substrate-ui imports until pass 5.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
