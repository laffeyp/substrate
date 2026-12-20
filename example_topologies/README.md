# Example topologies

Each folder here is one topology that runs from the command line and leaves a run record. The
package installs them as `example_topologies`, with the extra `examples`. Run them from the
repository's root:

```
uv sync --extra examples
uv run python -m example_topologies.debate --root /tmp/debate
uv run substrate narrate /tmp/debate
uv run substrate replay /tmp/debate --level 2
```

A run prints the place of its record. Without `--root` that is a new folder under `runs/`. The exit
code is 0 for a run that finalised, 1 for one that failed and 2 for one that paused. An argument that
is refused also gives 2, with a message and no record. `python -m example_topologies.<name> --help` lists the
arguments of an example.

## With a model

Without `--model` an example runs on stand-ins that call no model. The run in its
`ci_configuration.py` gives the same events each time. With `--model` a model on this machine
answers. That needs [Ollama](https://ollama.com), at `http://localhost:11434` or at the address in
`OLLAMA_BASE_URL`, and one more extra:

```
uv sync --extra examples --extra openai-compat
ollama pull llama3.2:1b
uv run python -m example_topologies.debate --model llama3.2:1b --topic "Cities should ban cars." --rounds 2
```

## What each one shows

| Example | What it shows | Arguments of its own |
| --- | --- | --- |
| `adversarial_pair` | a writer revises a text after each flaw a finder names, for a set number of attempts | `--max-attempts` |
| `best_of_n_verified` | several drafts of one answer are verified, and a round that fails corrects the next | `--task`, `--candidates`, `--rounds` |
| `code_evolution` | a model mutates programs; a gate and a cost score them, and the cheapest breed the next generation | `--generations`, `--candidates`, `--elite-size`, `--patience`, `--timeout` |
| `code_review` | one reviewer for each role reads a file, and a judge decides when enough have | the file, `--roles`, `--slow-roles`, `--linger`, `--quorum` |
| `code_synthesis` | code is checked while it is written, in a run inside another run | `--task`, `--inner-root` |
| `coding_flow` | several models write a program, a gate tests each, and a round that fails is corrected | `--candidates`, `--rounds`, `--timeout` |
| `debate` | two speakers argue the opposite sides of one claim | `--topic`, `--rounds` |
| `ensemble` | several members answer at once, an adjudicator picks one, and the rest are cancelled | `--question`, `--quorum`, `--linger`, `--adjudicator-model` |
| `fanout_review` | one reviewer for each role reads a repository's changes, and a judge decides | `--repository`, `--ref`, `--roles`, `--slow-roles`, `--linger`, `--quorum` |
| `game_of_life` | each cell of a generation is computed by its own Producer | `--pattern`, `--size`, `--generations` |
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

The gate of `code_evolution` and `coding_flow` runs ruff, mypy and pytest on each program. They are in
the extra `dev`, so these two need `uv sync --extra dev`. Without them every program fails the gate.

`best_of_n/` is the engine of `best_of_n_verified` and `coding_flow`, and is not run by itself.
`conversation/` is the engine of `debate`, `intel_asymmetry`, `natural_conversation` and
`prisoners_dilemma`. It is not run by itself, but for the score of a record whose conversation ran
with its grader:

```
uv run python -m example_topologies.conversation.score example_topologies/natural_conversation/records/ci_mode.record
```

It exits with 64 for an unknown `--rule` and for a record it cannot score.

The `substrate` command runs an example too, with its own options, on the stand-ins.
`ci_configurations.py` lists the names:

```
uv run substrate run --topology-module example_topologies/ci_configurations.py:debate --tail --root /tmp/debate
```

These three ask a small model and let a stronger one judge or write:

```
uv run python -m example_topologies.ensemble --model llama3.2:1b --adjudicator-model qwen2.5:7b-instruct \
  --linger 8 --question "In one word, what is the most important quality in a leader?"
uv run python -m example_topologies.pipeline --model llama3.2:1b --root runs/rows
uv run python -m example_topologies.code_synthesis --model qwen2.5:7b-instruct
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

`ensemble`, `pipeline` and `code_synthesis` have a `report.py` as well: after the run they tell on
stderr what is in the record. `--model` of `code_evolution` and of `coding_flow` takes several names,
and their candidates take turns between them.

Four modules beside the folders are shared: `command_line.py` has the arguments every example takes
and the run itself, `prompts.py` reads the templates, `recorded_events.py` reads a record back, and `responders.py` finds the model that
`--model` names.

## The committed records

```
uv run substrate tail example_topologies/game_of_life/records/glider.record
uv run python scripts/gen_topology_records.py example_topologies.game_of_life
uv run python scripts/diff_regenerated_records.py example_topologies.game_of_life
```

The second command writes the records of an example again, and the third proves that a fresh run
still matches the committed ones. Without a name each takes every example. The run id, the instance
ids and the times differ on each run; the events do not.

`natural_conversation` has two records, `ci_mode.record` with its instruments and `bare.record`
without them: the same prompts and speakers, with and without what listens to them. `game_of_life`
has the blinker in `ci_mode.record` and the glider in `glider.record`. `code_synthesis` has the
record of its inner run in `ci_mode_inner.record`. `pair_coding` has `given_code.record`, where the
caller gave the code, and `tool_loop` has `scripted.record`, where a script made the tool calls.
