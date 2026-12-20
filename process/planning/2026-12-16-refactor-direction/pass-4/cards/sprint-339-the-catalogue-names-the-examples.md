---
id: 339
status: pending
phase: 4
pass_kind: docs
---

# Sprint 339 — the application catalogue names the examples as they are

## scope

`docs/application-catalogue.md` gives the examples' place, their command and what each one instruments, the two new ones among them. Its reasoning and its list of candidates stay.

## prerequisites

- 321 (every example exists)
- 140 (the two records of the natural conversation)
- 322 (the examples' guide, which the page links to)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/application-catalogue.md`
- `examples/README.md`, as card 322 creates it
- `examples/natural_conversation/topology.py`, `examples/word_count/topology.py` and `examples/k_means/topology.py`, as cards 139, 289 and 296 create them

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- "The axes a topology varies", the candidates and "What the catalogue deliberately excludes" do not change.

## artifact contract

### Files created

- none

### Files modified

- `docs/application-catalogue.md`

### Edits

Line numbers are those of the file at `2a33cd0b`.

**`docs/application-catalogue.md`**, lines 1–10, to the end of the paragraph. Old:

```markdown
# Application catalogue (Phase 2, sprint-100)

Public example topologies live in `src/substrate/examples/`, beside the reusable
`src/substrate/topologies/` compositions. Substrate UI's mature daily-driver program lives
in its own `topologies/session/` and consumes the public library. This refactor organizes
existing examples; it does not redesign them into complete applications.

This catalogue retains the Phase 2 design rationale and candidate list. The current executable
CI inventory is `CI_CONFIGURATIONS` in `src/substrate/examples/ci_configurations.py`, not the
historical `BUNDLED` registry. It contains ten deterministic example configurations.
```

New:

```markdown
# Application catalogue

What each example is for, and which are worth building next. The examples are in the repository's
`examples/`, and [their guide](../examples/README.md) gives the commands and the records. The
ready-made topologies that a program can import are in `src/substrate/topologies/`. Substrate UI's
own program, the session, is in that repository's `topologies/session/` and uses the public library.
```

**`docs/application-catalogue.md`**, lines 27–30, the paragraph on the ablation. Old:

```markdown
The natural-conversation ablation makes the distinction runnable:
`substrate tail src/substrate/examples/natural_conversation/records/ci_mode.record` (instruments on) versus
`src/substrate/examples/natural_conversation_bare/records/ci_mode.record` (off). Same prompts, different dynamics. The delta is
the substrate.
```

New:

```markdown
The natural conversation makes the distinction runnable. `python -m examples.natural_conversation`
runs with its instruments, and with `--bare` without them. The committed records of the two are
`examples/natural_conversation/records/ci_mode.record` and `bare.record`. Same prompts, different
dynamics. The delta is the substrate.
```

**`docs/application-catalogue.md`**, from line 39, the heading "Built (Phase 2)", to the end of the second table. Old:

```markdown
## Built (Phase 2) — runnable via `substrate run --topology-module src/substrate/examples/ci_configurations.py:<name>`

| Topology | Structural driver (what it instruments) | Primitives exercised |
|---|---|---|
| `code_review` | quorum fan-in → adjudication → cancel-others | Producer, View, Predicate, Trigger(Once), Termination(any_of/cancel) |
| `pair_coding` | route-context-into-the-next-instantiation | Producer, View, Trigger, **Route** |
| `recursive_decomposition` | one recursive Trigger spawns at any depth; depth budget bounds it | Trigger(PerEvent, recursive), depth-budget predicate |
| `debate` | positional asymmetry (opposite stipulated sides) | the conversation substrate (round-robin Turn cascade) |
| `prisoners_dilemma` | payoff asymmetry, sequential reveal | conversation substrate, 1 round |
| `intel_asymmetry` | information asymmetry (private intel → forced cross-questioning) | conversation substrate |
| `natural_conversation` (+`_bare`) | the emergence ablation: common-ground + repair + scoring instruments toggled | conversation + 3 instruments (Producer+View+Route), the cheap-talk scoring loop |
| `adversarial_pair` | writer vs vulnerability-finder, attempt-count-bounded refinement loop (GAN/red-team) | View-of-buffer + predicate-bounded loop |

## Additional public examples and product delegation

`fanout_review.py`, `best_of_n_verified.py` and `research_sweep.py` live in the public
`src/substrate/examples/` package. Their manifests and templates are public resources there.
They are not entries in the ten-factory CI inventory. The `delegate` tool belongs to
Substrate UI's session program. The table describes composition, not a claim that this
organizational refactor has completed or revalidated every proposed live-model workflow.

| Application | Structural driver | Composition |
|---|---|---|
| `fanout_review` | quorum review panel over a real git diff | composes `code_review` |
| `best_of_n_verified` | generate N → verify each → select the survivor | composes `best_of_n_correction` |
| `research_sweep` | map readers over a document set → critique gaps → synthesize | authored from primitives |
| `delegate` (tool) | an agent hands a subtask to a child agent, folds the answer back | tool_loop tool + child run |
```

New:

```markdown
## Built

Each is run with `python -m examples.<name>`.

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
| `tool_loop` | a model acts through tools and reads what came of it | the ready-made `tool_loop_topology` |
| `fanout_review` | a quorum review panel over a repository's changes | the ready-made `code_review_topology` |
| `best_of_n_verified` | generate N → verify each → select the survivor, with correction | the ready-made `best_of_n_topology` |
| `research_sweep` | map readers over documents → name the gaps → synthesize | `Join`, `on_failure` |
| `game_of_life` | a generation exists when every cell of it has been computed | one Producer for each cell |
| `word_count` | map, shuffle and reduce over many documents | a fan-out, a gate on a count, a second fan-out |
| `k_means` | two Producers start each other until nothing moves | a loop that ends by quiescence |

The last three call no model. They show that nothing in the runtime is about language models.

`code_review`, `coding_flow`, `best_of_n` and `tool_loop` are ready-made topologies of the library.
Substrate UI's session adds one more composition: its `delegate` tool hands a subtask to a child
run and folds the answer back.
```

**`docs/application-catalogue.md`**, the paragraph after that table. Old:

```markdown
Four instruments compose across the conversation topologies: **scoring** (proper
rules — Brier, log-loss, spherical — close the cheap-talk loop), **common-ground**
(Clark's shared state accretes per turn), **repair** (Schegloff's other-initiated
repair fires and discriminates), and **grader** (scores prior confidence claims
into a payoff).
```

New:

```markdown
Three instruments listen to the natural conversation: the **common ground** (Clark's shared state
accretes per turn), **repair** (Schegloff's other-initiated repair) and the **grader**, which grades
each turn. `python -m examples.conversation.score` then scores the grades of a record by a proper
rule: Brier, log loss or spherical.
```

### Content assertions

- `sh -c '! grep -nE "src/substrate/examples|ci_configurations|BUNDLED|_bare|best_of_n_correction|Phase 2, sprint" docs/application-catalogue.md'`
- `sh -c 'for m in examples/*/__main__.py; do n="$(basename "$(dirname "$m")")"; grep -q "^| \`$n\` |" docs/application-catalogue.md || exit 1; done'`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate import Join, Once, cancel_all_others, input_producer, on_failure, pause_await_input, topology_producer"`

### Command exit codes

- `git diff --check -- docs/application-catalogue.md` returns 0

## observation contract

None; documentation.

## rules

- 16: the guide of the examples says how to run them; this page says what they are for.

## done criteria

Every example has a row, and the page names nothing that is gone.

## notes

`ensemble` takes the row of `code_review`, whose driver is the same; `code_review` is a topology of the library and not an example. The page still names `PHASE2_PLAN` and the notes of the precursor as the source of its candidates, which they are.

The line of the old page that scoring, common ground, repair and the grader are four instruments counted a command as one. `examples/natural_conversation/topology.py` has three in `INSTRUMENTS`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
