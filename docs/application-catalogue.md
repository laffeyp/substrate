# Application catalogue

What each example is for, and which are worth building next. The examples are in the repository's
`example_topologies/`, and [their guide](../example_topologies/README.md) gives the commands and the
records. The package installs them, so a program can import them too. Substrate UI's own program, the
session, is in that repository's `topologies/session/` and uses the public library.

## The organizing axis: instrument emergence, don't fake it

Two ways to make a dynamic show up in the output. Only one of them lives in the
substrate.

Instrumenting the dynamic means setting up structural conditions — asymmetric
information, payoffs, tighter coupling, a side instrument feeding the next step —
so the behaviour arises as the best response to that setup. Pull the structure and
the behaviour changes. The dynamic lives in the topology, not the prompt.

Faking the dynamic means constraining the input space until only the wanted shape
comes out: bake "short turns, acknowledge the other speaker" into the system
prompt, or post-hoc stitch two monologues together. The shape arrives because the
prompt wrote it. Pull the prompt and it disappears.

The natural conversation makes the distinction runnable. `python -m example_topologies.natural_conversation`
runs with its instruments, and with `--bare` without them. The committed records of the two are
`example_topologies/natural_conversation/records/ci_mode.record` and `bare.record`. Same prompts, different
dynamics. The delta is the substrate.

## The axes a topology varies (the design space)

Every application is a point in this space (the precursor's "axes that vary"):

role symmetry · goal alignment · participant count (N) · memory across rounds · information
asymmetry · round cadence · output type per role.

## Built

Each is run with `python -m example_topologies.<name>`.

| Example | Structural driver (what it instruments) | Parts it exercises |
|---|---|---|
| `ensemble` | quorum fan-in → adjudication → cancel-others | `Join`, `Once`, `cancel_all_others` |
| `pipeline` | a refusal is retried with its reason, escalated, and handed to a person | Route and Slot, `input_producer`, `pause_await_input` |
| `code_synthesis` | code is checked while it is written, in a run of its own | a View with its own fold, `topology_producer` |
| `pair_coding` | route-context-into-the-next-instantiation | Route and Slot |
| `recursive_decomposition` | one recursive Trigger spawns at any depth; a budget bounds it | a Predicate and its inverse |
| `debate` | positional asymmetry (opposite stipulated sides) | the conversation engine |
| `prisoners_dilemma` | payoff asymmetry, sequential reveal | the conversation engine, one round |
| `intel_asymmetry` | information asymmetry (private intelligence → forced cross-questioning) | the conversation engine |
| `natural_conversation` | the emergence ablation: common ground, repair and scoring, on or off | the engine with three Topologies that it includes |
| `adversarial_pair` | a writer against a finder of flaws, for a set number of attempts | a Route, and a View of the latest artifact |
| `code_evolution` | selection: the cheapest programs that pass the gate breed the next generation | `Join` by generation |
| `tool_loop` | a model acts through tools and reads what came of it | `ToolRunner`, a step budget |
| `code_review` | a reviewer for each role, a judge at a quorum, and the rest cancelled | `Join`, `Once`, `cancel_all_others` |
| `coding_flow` | several models write a program, and a gate's words correct the next round | the engine `best_of_n/`, `on_failure` |
| `fanout_review` | a quorum review panel over a repository's changes | the engine `code_review/` |
| `best_of_n_verified` | generate N → verify each → select the survivor, with correction | the engine `best_of_n/` |
| `research_sweep` | map readers over documents → name the gaps → synthesize | `Join`, `on_failure` |
| `game_of_life` | a generation exists when every cell of it has been computed | one Producer for each cell |
| `word_count` | map, shuffle and reduce over many documents | a fan-out, a gate on a count, a second fan-out |
| `k_means` | two Producers start each other until nothing moves | a loop that ends by quiescence |

The last three call no model. They show that nothing in the runtime is about language models.

`best_of_n/` and `conversation/` are engines: other example topologies configure them, and they are not
run by themselves. Substrate UI's session adds one more composition: its `delegate` tool hands a subtask to a child
run and folds the answer back.

Three instruments listen to the natural conversation: the **common ground** (Clark's shared state
accretes per turn), **repair** (Schegloff's other-initiated repair) and the **grader**, which grades
each turn. `python -m example_topologies.conversation.score` then scores the grades of a record by a proper
rule: Brier, log loss or spherical.

## Candidates worth building next (ranked by coverage × emergence, deferred)

| Candidate | Driver | New primitive stress | Cost | Note |
|---|---|---|---|---|
| `research_workflow` | M retrievers → synthesizer → fact-checker route → citation-extractor; optional pause-await-input | composition of ~all primitives | week | **partly shipped** as `research_sweep` (map→critique→synthesize); the fact-checker route + citation-extractor legs remain |
| `population_simulation` | N agents + world-state Producer; the bus IS the simulation log | N-way concurrency, batched local model | day | watch VRAM (50× 1B); validate batching before flagship default |
| `socratic` | questioner with no thesis — only sharper questions | output-type asymmetry (questions, not claims) | afternoon | conversation config + prompt |
| `adversarial_collaboration` | opposite-prior collaborators jointly author one endorsed doc | convergence-by-mutual-endorsement | day | drop the editor/author split |
| `murder_board` / `jury` | N differentiated critics / deliberation-then-verdict | role-differentiated fan-in, deliberation phase | day | peer-review / committee shapes; the fan-in-then-verdict half now exists in `fanout_review` (differentiated-critic panel + judge) |
| `red_blue_team` | two internally-cooperative coalitions | coalitional structure | day | scales the ensemble pattern |
| `self_refine` (N=1 baseline) | one Producer generates + critiques in alternation | measurement floor | afternoon | the control: if a two-Producer pair-loop doesn't beat it, the second isn't earning its cost; `best_of_n_verified` is the N>1 verified-selection sibling to measure against it |

The candidate map came from the precursor's `notes/recursive_questioning.md` (~25
dialogue patterns), `notes/orchestrating_conversation.md` (the gaps each instrument
closes), and the PHASE2_PLAN Wave-13 originals. Build order favours structural
drivers first. `population_simulation` needs a batching-feasibility receipt before
it can default to flagship.

## What the catalogue deliberately excludes

The faking moves. Named here so the decision survives.

Post-hoc synthesis of two monologues into chat shape. Pragmatic-marker injection as
the primary mechanism (allowed as an ablation baseline — "here is how it looks when
we just tell it to behave"). TTS-coupled timing illusions. Each produces a shape
without instrumenting a dynamic. The substrate is for the other kind.
