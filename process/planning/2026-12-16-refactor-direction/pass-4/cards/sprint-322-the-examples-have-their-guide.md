---
id: 322
status: pending
phase: 4
pass_kind: docs
---

# Sprint 322 — the examples have their guide

## scope

`examples/README.md` is created. It says how to run an example, what each one shows, which arguments each takes, and how its record is read and written again. It takes the place of `src/substrate/examples/README.md`, which card 346 removes.

## prerequisites

- 110 (the score command)
- 014 (the record scripts take a name)
- 120, 127, 134, 141, 167, 174, 181, 192, 200, 226, 232, 239, 246, 251, 258, 287, 292, 299 (the commands the guide names)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/README.md`, the old guide
- `examples/*/command_line.py`, as the cards above create them
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- Every example folder with a `__main__.py` has a row.
- Every command runs from the root of the repository.

## artifact contract

### Files created

- `examples/README.md`

### Files modified

- none

### Edits

**`examples/README.md`**, the whole new file:

````markdown
# Examples

Each folder here is one topology that runs from the command line and leaves a run record. The
examples are in the repository and are not installed with the package. Run them from the
repository's root:

```
uv sync --extra examples
uv run python -m examples.debate --root /tmp/debate
uv run substrate narrate /tmp/debate
uv run substrate replay /tmp/debate --level 2
```

A run prints the place of its record. Without `--root` that is a new folder under `runs/`. The exit
code is 0 for a run that finalised, 1 for one that failed and 2 for one that paused. An argument that
is refused also gives 2, with a message and no record. `python -m examples.<name> --help` lists the
arguments of an example.

## With a model

Without `--model` an example runs on stand-ins that call no model. The run in its
`ci_configuration.py` gives the same events each time. With `--model` a model on this machine
answers. That needs [Ollama](https://ollama.com), at `http://localhost:11434` or at the address in
`OLLAMA_BASE_URL`, and one more extra:

```
uv sync --extra examples --extra openai-compat
ollama pull llama3.2:1b
uv run python -m examples.debate --model llama3.2:1b --topic "Cities should ban cars." --rounds 2
```

## What each one shows

| Example | What it shows | Arguments of its own |
| --- | --- | --- |
| `adversarial_pair` | a writer revises a text after each flaw a finder names, for a set number of attempts | `--max-attempts` |
| `best_of_n_verified` | several drafts of one answer are verified, and a round that fails corrects the next | `--task`, `--candidates`, `--rounds` |
| `code_evolution` | a model mutates programs; a gate and a cost score them, and the cheapest breed the next generation | `--generations`, `--candidates`, `--elite-size`, `--patience` |
| `code_synthesis` | code is checked while it is written, in a run inside another run | `--task` |
| `debate` | two speakers argue the opposite sides of one claim | `--topic`, `--rounds` |
| `ensemble` | several members answer at once, an adjudicator picks one, and the rest are cancelled | `--question`, `--quorum`, `--linger` |
| `fanout_review` | one reviewer for each role reads a repository's changes, and a judge decides | `--repository`, `--ref`, `--quorum` |
| `game_of_life` | each cell of a generation is computed by its own Producer | `--pattern`, `--generations` |
| `intel_asymmetry` | two analysts each hold a private part of the picture and give a call with a confidence | `--rounds` |
| `k_means` | a round of clustering repeats until no center moves | `--points`, `--clusters`, `--rounds` |
| `natural_conversation` | a conversation with three instruments that listen to it, or without them | `--topic`, `--rounds`, `--bare` |
| `pair_coding` | a driver writes a program in parts; a Route carries the navigator's suggestion to the next part | `--task`, `--chunks`, `--file` |
| `pipeline` | a refused answer is retried and escalated, and the run pauses for a person | `--rows`, `--override` |
| `prisoners_dilemma` | two prisoners each decide to talk or to stay silent | `--rounds` |
| `recursive_decomposition` | one Trigger starts the solvers of every depth, up to a budget | `--task`, `--depth`, `--fanout`, `--depth-budget` |
| `research_sweep` | documents are read at once, their gaps are named, and one answer is made | the files, `--question` |
| `tool_loop` | a model calls tools, reads each result and answers | `--task`, `--max-steps` |
| `word_count` | the words of many files are counted as a map, a shuffle and a reduce | the files, `--partitions` |

`game_of_life`, `k_means` and `word_count` call no model and have no `--model`.

The gate of `code_evolution` runs ruff, mypy and pytest on each program. They are in the extra `dev`,
so this example needs `uv sync --extra dev`. Without them every program fails the gate.

`conversation/` is the engine of `debate`, `intel_asymmetry`, `natural_conversation` and
`prisoners_dilemma`. It is not run by itself, but for the score of a record whose conversation ran
with its grader:

```
uv run python -m examples.conversation.score examples/natural_conversation/records/ci_mode.record
```

## How an example is laid out

| File | What it holds |
| --- | --- |
| `topology.py` | the named class, its events and the bodies of its Producers |
| `command_line.py` | the arguments of the example, and `main()` |
| `__main__.py` | the call of `main()` |
| `ci_configuration.py` | the runs whose records are committed, on stand-ins |
| `templates/` | the prompts, where a model is called |
| `records/` | the committed records |

Three modules beside the folders are shared: `command_line.py` has the arguments every example takes
and the run itself, `prompts.py` reads the templates, and `responders.py` finds the model that
`--model` names.

## The committed records

```
uv run substrate tail examples/game_of_life/records/glider.record
uv run python scripts/gen_topology_records.py examples.game_of_life
uv run python scripts/diff_regenerated_records.py examples.game_of_life
```

The second command writes the records of an example again, and the third proves that a fresh run
still matches the committed ones. Without a name each takes every example. The run id, the instance
ids and the times differ on each run; the events do not.

`natural_conversation` has two records, `ci_mode.record` with its instruments and `bare.record`
without them: the same prompts and speakers, with and without what listens to them. `game_of_life`
has the blinker in `ci_mode.record` and the glider in `glider.record`. `code_synthesis` has the
record of its inner run in `ci_mode_inner.record`.
````

### Content assertions

- `sh -c 'for m in examples/*/__main__.py; do n="$(basename "$(dirname "$m")")"; grep -q "^| \`$n\` |" examples/README.md || exit 1; done'`
- `sh -c 'for r in $(grep -oE "examples/[a-z_]+/records/[a-z_]+[.]record" examples/README.md | sort -u); do test -d "$r" || exit 1; done'`
- Every argument in the table is one that the example's `--help` lists:

```
sh -c 'grep -E "^\| \`[a-z_]+\` \| .*--" examples/README.md | while IFS="|" read -r _ name _ flags _; do
name="$(echo "$name" | tr -d " \`")"
help="$(uv run --locked --extra dev --python 3.12 python -m "examples.$name" --help)" || exit 1
for flag in $(echo "$flags" | grep -oE -- "--[a-z-]+"); do echo "$help" | grep -q -- "$flag" || exit 1; done
done'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -m examples.conversation.score examples/natural_conversation/records/ci_mode.record` returns 0

## observation contract

None; card 327 runs every example as a command.

## rules

- 11: the guide says how to use an example, and leaves how it works to its module.
- 16: the arguments are described by `--help`; the guide names them only.

## done criteria

Every example has a row, and every record and argument the guide names exists.

## notes

The old guide gave the commands of `ci_configurations.py` and of `walkthrough=True`, and named `src/substrate/agents/patterns/`, which has been gone since the first pass. Its table's descriptions are kept where they are still true.

`uv sync --extra examples` installs Jinja2, which the examples with prompts need also when they call no model. `dev` holds Jinja2 too (card 004), and the three tools that the gate of `code_evolution` runs, `ruff check . && mypy --strict . && python -m pytest -q`.

The guide claims equal events only for the CI configurations. `code_evolution` by its defaults runs four gates at once, whose order varies, and `fanout_review` reads the repository as it stands.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
