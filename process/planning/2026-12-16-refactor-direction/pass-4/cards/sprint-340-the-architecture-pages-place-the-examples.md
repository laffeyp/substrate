---
id: 340
status: pending
phase: 4
pass_kind: docs
---

# Sprint 340 — the two architecture pages place the examples outside the package

## scope

`docs/architecture/topology-and-runtime.md` and `docs/architecture/public-api-migration.md` say that the examples are in the top-level `examples/` and are not installed, and what stays in `substrate.examples`.

## prerequisites

- 321, 322 (every example and the guide)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/architecture/topology-and-runtime.md`
- `docs/architecture/public-api-migration.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The description of the parts, the append cycle and the program `Increment` do not change.

## artifact contract

### Files created

- none

### Files modified

- `docs/architecture/topology-and-runtime.md`
- `docs/architecture/public-api-migration.md`

### Edits

Line numbers are those of the files at `2a33cd0b`.

**`docs/architecture/topology-and-runtime.md`**, under "What surrounds the core", its two paragraphs. Old:

```markdown
`models/` and `tools/` provide adapters. `topologies/` contains reusable compositions such as
tool-loop and code-review machinery. `examples/` contains the small example factories and their
packaged manifests, templates and records. `cli/` exposes run/replay/inspection commands.
`research/` remains research work outside the installed core. Tests and documentation are
separate consumers of these APIs.

The examples retain their existing behavior in this organization. Developing richer
conversation, game-of-life, game-theoretic or mathematical demonstrations is subsequent work.
The independently installed library already includes the preserved examples and resources;
it has no dependency on Substrate UI or its language-analysis feature.
```

New:

```markdown
`models/` and `tools/` provide adapters. `topologies/` contains reusable compositions such as
tool-loop and code-review machinery. `cli/` exposes run/replay/inspection commands. `research/`
remains research work outside the installed core. Tests and documentation are separate consumers of
these APIs.

[`examples/`](../../examples/README.md), at the top of the repository, holds topologies that run
from the command line, each a named class in a folder of its own. They import the library, the
library imports none of them, and the package does not install them. Three of them call no model: the
Game of Life, a word count and k-means.

`src/substrate/examples/` is what is left of their old place. It holds the three modules, the
manifests and the templates that Substrate UI still imports, and goes when that app has its own. The
library has no dependency on Substrate UI or its language-analysis feature.
```

**`docs/architecture/public-api-migration.md`**, in the table. Old:

```markdown
| Checkout-only `examples/` | Installed `src/substrate/examples/` |
```

New:

```markdown
| The examples in `src/substrate/examples/` | The top-level `examples/`, run from a checkout and not installed |
| `substrate.examples.best_of_n_verified`, `fanout_review` and `research_sweep`, with their manifests and templates | The same place, for Substrate UI alone, until it has its own |
```

**`docs/architecture/public-api-migration.md`**, in the same table. Old:

```markdown
| Producer definition, embedding and failure helpers | `producer/` |
```

New:

```markdown
| Producer definition and embedding | `producer/` |
| `producer/failure.py` | `producer/error_to_event.py`, and `on_failure` from `substrate` |
```

### Content assertions

- `sh -c '! grep -nE "packaged manifests|Checkout-only|already includes the preserved" docs/architecture/*.md'`
- `sh -c 'cd docs/architecture && test -f ../../examples/README.md'`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate import on_failure; from substrate.producer.error_to_event import on_failure"`

### Command exit codes

- `git diff --check -- docs/architecture` returns 0

## observation contract

None; documentation.

## rules

- 9: the page states the direction of the imports that `pyproject.toml` holds the code to.

## done criteria

Both pages give the examples the place they have.

## notes

Card 001 moved `on_failure`, and the table is where a reader looks for an old path.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
