# Examples

Runnable demonstration topologies, built on the public `substrate` names (the surface a third-party
author has). They live beside the package, not in it: the installed wheel holds no example and no
example record. Each runs with no network and no config — deterministic stand-in Producers — and
produces a replayable run record.

## Layout

Each example is one module (`debate.py`, `game_of_life.py`, ...) with its committed CI-mode record
beside it, in `<name>/records/ci_mode.record/`. `ci_configurations.py` holds the zero-argument
factory of each example whose record is committed, the one source its tests, its record and
`substrate run` share. Shared code sits in `conversation/`: `engine.py` (the N-speaker turn engine
the four conversation examples configure), `instruments/` (the side-Producers the
natural-conversation ablation composes) and `score.py` (the calibration payoff). The reference
topologies of the product spec (R-1, R-2, R-3) and their walkthrough runner are in
`spec_references/`. `natural_conversation_bare/` holds only a record: the WITHOUT arm of the
ablation, the same `natural_conversation` code run with `instruments=False`. Tests are in `tests/`.
The `code_review` record lives with its pattern, `src/substrate/agents/patterns/code_review/`.

## Run one

From the repository root (`substrate/`), so that `examples` imports:

    python3 -m substrate run --topology-module examples/ci_configurations.py:debate --root /tmp/debate
    python3 -m substrate narrate /tmp/debate
    python3 -m substrate replay /tmp/debate --level 2
    python3 -m substrate tail examples/debate/records/ci_mode.record     # a committed record, no run
    python3 -m examples.conversation.score /tmp/nc                       # scoring-on records only

`examples/ci_configurations.py:<name>` builds the CI configuration named `<name>` when the command
reads it; the names are the keys of `CI_CONFIGURATIONS`. An example's own function takes
arguments, for instance `examples/debate.py` defines `debate_topology(...)`, and is run by a
module of its own that holds a `Topology` value.

The `natural_conversation` vs `natural_conversation_bare` pair is the emergence ablation: run
both and compare — same prompts, but the instrumented arm accretes common ground, fires a
repair detector, and grades each turn; the bare arm is parallel monologues.

## Regenerate the records

    uv run python scripts/gen_topology_records.py        # rewrite every committed CI record
    uv run python scripts/diff_regenerated_records.py    # each regenerated record matches its committed form

## What each demonstrates

| Example | Shows |
|---|---|
| `code_review` (a pattern) | N role-distinct reviewers → a quorum predicate fires a judge (Once) → cancel-all-others on adjudication |
| `pair_coding` | driver streams chunks; a navigator's suggestion is Routed into the driver's next instantiation |
| `recursive_decomposition` | one recursive Trigger spawns solvers at any depth, bounded by a depth-budget guard |
| `tool_loop` | the model -> tool -> model agent loop: a ToolCall fires a tool Producer, its ToolResult re-fires the model with the result appended; failed tools surface as typed observations, bounded by a step budget that ends on a FinalAnswer |
| `game_of_life` | a tick-based simulation: a world Producer fans the shared grid out as one CellTick per cell; a cell Producer per cell applies Conway's Life rule concurrently; a step Trigger assembles the next generation once all cells report, bounded by a generation budget — every grid on the record |
| `debate` / `prisoners_dilemma` / `intel_asymmetry` | the conversation engine under positional / payoff / information asymmetry |
| `natural_conversation` (+ `natural_conversation_bare`) | the emergence ablation — common-ground + repair instruments toggled; the delta is the demo. The `_bare` variant is the WITHOUT arm. |
| `adversarial_pair` | a writer vs a vulnerability-finder in an attempt-count-bounded refinement loop (GAN / red-team shape) |
| `game_of_life_glider` | `game_of_life` seeded with an asymmetric moving glider (the fixture that catches a mirror-render bug the symmetric blinker cannot) |
| `code_evolution` | an evolutionary (FunSearch-style) search for code: a model mutates, a gate and a cost score each genome, a breeder fires through `Join` at each generation's nth fitness. A run-and-observe example, not a committed record. |
| `spec_references/` | the product spec's R-1 ensemble, R-2 pipeline and R-3 code synthesis, with a walkthrough runner for real local models |

The `coding_flow` pattern (`agents/patterns/coding_flow/`) is the run-and-observe exception: it
validates each candidate by running a REAL gate (`ruff check && mypy --strict && pytest`) in a
subprocess, so its run is not byte-reproducible and ships no record.

## Walkthrough mode (real local LLMs)

The conversation examples and the Wave-11 topologies accept `walkthrough=True`, which swaps a real
local LLM (Ollama, `OllamaResponder`) for the deterministic stand-in:

    python3 -c "import asyncio; from substrate import Runtime; \
      from examples.debate import debate_topology; \
      asyncio.run(Runtime('/tmp/debate').run(debate_topology(walkthrough=True)))"
