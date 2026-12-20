---
id: 185
status: pending
phase: 5
pass_kind: docs
---

# Sprint 185 — the guides say where the example topologies are

## scope

The guides that called `best_of_n`, `code_review`, `coding_flow` and `tool_loop` ready-made topologies of the library in `src/substrate/topologies/` say that they are example topologies, in `example_topologies/`, and count the twenty that run.

## prerequisites

- 161, 164, 166, 171, 172, 178 (change the paths and names in these files by command)
- 169, 173 (the two new commands)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/README.md`, as card 173 leaves it
- `README.md`, `docs/application-catalogue.md`, `docs/api.md`, `docs/tutorial.md`, `docs/adding-a-topology.md`, `docs/tool-loop/tool-loop-futures.md`, `docs/architecture/public-api-migration.md`, `docs/architecture/topology-and-runtime.md`, `docs/research/topology-research-directions.md`, `docs/design/substrate-as-a-tool.md`

## signal contract

### Emits

- none; documents only

### Consumes

- the files under `context_files`

### Invariants

- No command and no path changes that the earlier cards set.
- What the guides say of the language models, the tools and the command line stays for `closing`.

## artifact contract

### Files created

- none

### Files modified

- `example_topologies/README.md` and the ten documents of the list above

### Edits

Each old text is quoted as the earlier cards leave it, and stands once. Where a quoted text ends inside a line, the rest of that line stays.

**`README.md`**. Old: `holds 18 topologies that run from the command line` — new: `holds 20 topologies that run from the command line`.

**`docs/tutorial.md`**. Old: `- Eighteen examples that run from the command line:` — new: `- Twenty example topologies that run from the command line:`.

**`docs/application-catalogue.md`**. Old:

```
`example_topologies/`, and [their guide](../example_topologies/README.md) gives the commands and the records. The
ready-made topologies that a program can import are in `src/substrate/topologies/`. Substrate UI's
own program, the session, is in that repository's `topologies/session/` and uses the public library.
```

New:

```
`example_topologies/`, and [their guide](../example_topologies/README.md) gives the commands and the
records. The package installs them, so a program can import them too. Substrate UI's own program, the
session, is in that repository's `topologies/session/` and uses the public library.
```

In the table, three cells. Old: `the ready-made `ToolLoop``, `the ready-made `CodeReview`` and `the ready-made `BestOfN`` — new: `` `ToolRunner`, a step budget ``, `` the engine `code_review/` `` and `` the engine `best_of_n/` ``. After the row of `tool_loop`, two rows are added:

```
| `code_review` | a reviewer for each role, a judge at a quorum, and the rest cancelled | `Join`, `Once`, `cancel_all_others` |
| `coding_flow` | several models write a program, and a gate's words correct the next round | the engine `best_of_n/`, `on_failure` |
```

Old:

```
`code_review`, `coding_flow`, `best_of_n` and `tool_loop` are ready-made topologies of the library.
Substrate UI's session adds one more composition:
```

New:

```
`best_of_n/` and `conversation/` are engines: other example topologies configure them, and they are not
run by themselves. Substrate UI's session adds one more composition:
```

**`docs/api.md`**. Old:

```
This page lists the package-root API. Model adapters, tools and reusable topology APIs have
named packages under `substrate_language_models`, `substrate_tools` and `substrate.topologies`; the
```

New:

```
This page lists the package-root API. Model adapters, tools and the example topologies have
packages of their own, `substrate_language_models`, `substrate_tools` and `example_topologies`; the
```

**`docs/architecture/public-api-migration.md`**. Old:

```
Model adapters live under `substrate_language_models`, tools under `substrate_tools`, and reusable
topologies under `substrate.topologies`. The
```

New:

```
Model adapters live in `substrate_language_models`, tools in `substrate_tools`, and the example
topologies in `example_topologies`. The
```

**`docs/architecture/topology-and-runtime.md`**. Old:

```
`models/` and `tools/` provide adapters. `topologies/` contains reusable compositions such as
tool-loop and code-review machinery. `cli/` exposes run/replay/inspection commands.
```

New:

```
`models/` and `tools/` provide adapters. `cli/` exposes run/replay/inspection commands.
```

**`docs/research/topology-research-directions.md`**. Old:

```
`best_of_n`, `code_review`, `coding_flow` and `tool_loop` are ready-made topologies of the library, in `src/substrate/topologies/`. The others are examples, in `example_topologies/`.
```

New:

```
All of them are in `example_topologies/`. `best_of_n` is an engine that `best_of_n_verified` and `coding_flow` configure.
```

**`docs/tool-loop/tool-loop-futures.md`**. Old: `Substrate topology. The example `example_topologies/tool_loop/` runs it with a calculator:` — new: `Substrate topology. Its command runs it with a calculator:`.

**`docs/adding-a-topology.md`**. Old: `is the fuller worked example: per-role reviewers` — new: `is the fuller worked example, a named class: per-role reviewers`.

**`docs/design/substrate-as-a-tool.md`** was set right by the commands; it is read and not changed.

**`example_topologies/README.md`**. Old:

```
`conversation/` is the engine of `debate`, `intel_asymmetry`, `natural_conversation` and
`prisoners_dilemma`. It is not run by itself, but for the score of a record whose conversation ran
with its grader:
```

New:

```
`best_of_n/` is the engine of `best_of_n_verified` and `coding_flow`, and is not run by itself.
`conversation/` is the engine of `debate`, `intel_asymmetry`, `natural_conversation` and
`prisoners_dilemma`. It is not run by itself, but for the score of a record whose conversation ran
with its grader:
```

### Content assertions

- `sh -c '! git grep -nE "src/substrate/topologies|substrate\.topologies" -- README.md example_topologies "docs/*.md" ":(exclude)docs/specs" ":(exclude)docs/proof" ":(exclude)docs/cradle-x-substrate" ":(exclude)docs/design/string-literal-discipline.md"'`
- `sh -c '! grep -n "ready-made" docs/application-catalogue.md'`
- `sh -c 'test "$(ls example_topologies/*/__main__.py | wc -l)" -eq 20'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py tests/test_public_api.py` returns 0

## observation contract

None; the card changes documents.

## rules

- 12: the guide of the folder describes each one, and the other documents point to it.

## done criteria

No guide sends a reader to `src/substrate/topologies/`.

## notes

Left for `closing`, which owns the documents: the line "Layout" of `README.md`, the runbook's line 33, and what describes `models/`, `tools/` and `cli/`. Two dated design notes and the two papers under `docs/cradle-x-substrate/` name the old folder and are history.

`docs/research/topology-research-directions.md:5` and `:486` speak of the topologies "as of 2026-08" and stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One statement, corrected wherever it is made, one concept.
