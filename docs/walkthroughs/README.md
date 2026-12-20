# Walkthroughs of the reference topologies

The product spec names three reference topologies (section 8). Each is an example in `example_topologies/`:

| Example | What it shows |
| --- | --- |
| `example_topologies/ensemble/` | several members answer at once, an adjudicator picks one, the rest are cancelled |
| `example_topologies/pipeline/` | a refused answer is retried and escalated, and the run pauses for a person |
| `example_topologies/code_synthesis/` | code is checked while it is written, in a run inside another run |

Each runs in two ways. With stand-ins it calls no model, and its record is committed and tested.
With `--model` it asks a model on this machine, which is what the topology is for: a stand-in
cannot disagree, misread or be slow.

## Read a committed record

```
uv run substrate tail     example_topologies/ensemble/records/ci_mode.record
uv run substrate narrate  example_topologies/pipeline/records/ci_mode.record
uv run substrate replay   example_topologies/pipeline/records/ci_mode.record --level 2
uv run substrate tail     example_topologies/code_synthesis/records/ci_mode_inner.record
```

`uv run python scripts/gen_topology_records.py example_topologies.ensemble` writes a record again, and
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
uv run python -m example_topologies.ensemble --model llama3.2:1b --linger 8 --root runs/ensemble \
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
uv run python -m example_topologies.pipeline --model llama3.2:1b --root runs/pipeline
uv run python -m example_topologies.pipeline --model llama3.2:1b --root runs/pipeline --override 2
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
uv run python -m example_topologies.code_synthesis --model qwen2.5:7b-instruct --root runs/code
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
