---
id: 260
status: pending
phase: 4
pass_kind: docs
---

# Sprint 260 — the walkthroughs run the examples

## scope

`docs/walkthroughs/README.md` is written again for the three reference topologies as they now are: the examples `ensemble`, `pipeline` and `code_synthesis`. It names their records, the commands that run them with stand-ins and with a live model, and what to look for in each record.

## prerequisites

- 224, 230, 237 (write the records the page names)
- 226, 232, 239 (create the commands the page gives)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/walkthroughs/README.md`
- `docs/walkthroughs/records/README.md`
- `examples/ensemble/command_line.py`, `examples/pipeline/command_line.py` and `examples/code_synthesis/command_line.py`, as cards 226, 232 and 239 create them

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The page keeps its path, which `README.md`, `docs/demo.md` and `docs/tutorial.md` link to.
- Every command on the page runs from the root of the repository.

## artifact contract

### Files created

- none

### Files modified

- `docs/walkthroughs/README.md`

### Edits

**`docs/walkthroughs/README.md`**, the whole file is replaced. New:

````markdown
# Walkthroughs of the reference topologies

The product spec names three reference topologies (section 8). Each is an example in `examples/`:

| Example | What it shows |
| --- | --- |
| `examples/ensemble/` | several members answer at once, an adjudicator picks one, the rest are cancelled |
| `examples/pipeline/` | a refused answer is retried and escalated, and the run pauses for a person |
| `examples/code_synthesis/` | code is checked while it is written, in a run inside another run |

Each runs in two ways. With stand-ins it calls no model, and its record is committed and tested.
With `--model` it asks a model on this machine, which is what the topology is for: a stand-in
cannot disagree, misread or be slow.

## Read a committed record

```
uv run substrate tail     examples/ensemble/records/ci_mode.record
uv run substrate narrate  examples/pipeline/records/ci_mode.record
uv run substrate replay   examples/pipeline/records/ci_mode.record --level 2
uv run substrate tail     examples/code_synthesis/records/ci_mode_inner.record
```

`uv run python scripts/gen_topology_records.py examples.ensemble` writes a record again, and
`scripts/diff_regenerated_records.py` proves that a fresh run still matches it. The run id, the
instance ids and the times differ on each run; the events do not.

## Run one with a live model

The examples need the extras `examples` and `openai-compat`, and [Ollama](https://ollama.com) at
`http://localhost:11434` or at the address in `OLLAMA_BASE_URL`:

```
uv sync --extra examples --extra openai-compat
ollama pull llama3.2:1b
ollama pull qwen2.5:7b-instruct
```

Each command prints the place of its record. Without `--root` it is a new folder under `runs/`. A
`ModelUsage` event goes before each answer and names the model that gave it.

### The ensemble

```
uv run python -m examples.ensemble --model llama3.2:1b --linger 8 --root runs/ensemble \
    --question "In one word, what is the most important quality in a leader?"
uv run substrate tail runs/ensemble
```

Five members are asked the same question at temperature 0.9. The question has no right answer, so a
small model gives different ones. `--linger 8` makes the last two members wait eight seconds.

In the record:

- three `Candidate` events, and then one firing of `adjudicate-ready-on-candidate`, whose input
  holds the three;
- one `Verdict`, with the member that was chosen and its answer;
- two `substrate.ProducerCancelled`, for the members that were still waiting.

### The pipeline

```
uv run python -m examples.pipeline --model llama3.2:1b --root runs/pipeline
uv run python -m examples.pipeline --model llama3.2:1b --root runs/pipeline --override 2
uv run substrate narrate runs/pipeline
```

Four rows are transformed. Row 1 fails once, row 2 fails always, and row 3 cannot be read. The first
command pauses and exits with 2. The second is a new process: it reads the paused run back from its
record, gives it the operator's decision and lets it finish.

In the record:

- `substrate.ProducerEmittedInvalidEvent` three times, with the reason `unknown_kind`: what the
  transformer emitted is an event it never declared, and it did not reach the Bus;
- a retry of row 1, whose input holds the reason of the refusal, and then its `Transformed` with
  `attempt` 2;
- one `RetryExhausted` for row 2, after two attempts;
- `substrate.InputBuildFailed` for row 3, which stopped no other row;
- `substrate.TerminationMatched` with `pause-await-input`, and after it `OperatorOverride`,
  `Recovered` and the end, with no gap in the positions.

### Code synthesis

```
uv run python -m examples.code_synthesis --model qwen2.5:7b-instruct --root runs/code
uv run substrate tail runs/code
uv run substrate tail runs/code_inner
```

A model writes two functions. Their text reaches the inner run in chunks of ten characters, so a
function is split between chunks. Each function is announced as soon as it is whole, and checked
while the rest is still being written.

In the records:

- the inner one, `runs/code_inner`, holds every `CodeChunk`, a `Declaration` and a
  `DeclarationChecked` for each function, the first of them before the last `CodeChunk`, and one
  `ArtifactReady` when all of them are valid;
- the outer one, `runs/code`, holds one `OuterArtifact` with their number, and none of the events
  of the writing.

The check is `ast.parse`: it says whether a function is valid Python. It runs no type checker and no
test.
````

### Content assertions

- `sh -c '! grep -nE "substrate.reference|r1|r2|r3|gen_walkthrough" docs/walkthroughs/README.md'`
- `sh -c 'for f in $(grep -oE "examples/[a-z_]+/records/[a-z_]+\.record" docs/walkthroughs/README.md | sort -u); do test -d "$f" || exit 1; done'`
- `sh -c 'for e in ensemble pipeline code_synthesis; do uv run --locked --extra dev --python 3.12 python -m "examples.$e" --help > /dev/null || exit 1; done'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 substrate tail examples/ensemble/records/ci_mode.record` returns 0
- `uv run --locked --extra dev --python 3.12 substrate replay examples/pipeline/records/ci_mode.record --level 2` returns 0

## observation contract

The three commands with a live model are those that the tests of cards 227, 233 and 240 run or stand for. None is run here.

## rules

- 11: the page says how to run an example and what its record holds; the tests hold the claims.

## done criteria

The page names only files and commands that exist.

## notes

The page is replaced whole. Its three commands for a live model name `substrate.reference.walkthrough`, which does not exist, and the others read or write records that card 262 removes. The three transcripts go too: they are the printed lines of the old walkthrough, whose place the commands of the examples take, and they name Producers and a Trigger that no longer exist (`member-slowA`, `to-transform`). A run of the command gives the reader a whole record in their place.

The old line about models that make mistakes is kept in the second paragraph.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
