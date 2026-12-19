---
id: 342
status: pending
phase: 4
pass_kind: docs
---

# Sprint 342 — the page on topologies as tools uses the forms that exist

## scope

`docs/design/substrate-as-a-tool.md` is written again. It keeps its argument, that a Producer can run a Topology and could write one, and shows it with `topology_producer` and `examples/code_synthesis/`. It says which parts are built and which are not.

## prerequisites

- 236, 237 (code synthesis and its two records)
- 177 (recursive decomposition)
- 197 (the tool loop's example)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/design/substrate-as-a-tool.md`
- `src/substrate/producer/topology_producer.py`
- `src/substrate/topology/topology.py`
- `examples/code_synthesis/topology.py`, as card 236 creates it

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The page stays a research document; nothing it calls unbuilt is claimed to be built.

## artifact contract

### Files created

- none

### Files modified

- `docs/design/substrate-as-a-tool.md`

### Edits

**`docs/design/substrate-as-a-tool.md`**, the whole file is replaced. New:

````markdown
# Substrate as a tool: Producers that run topologies, and could write them

The tool-using loop (`docs/tool-loop/tool-loop-futures.md`) treats a tool as a leaf, a function the
model calls. This document is about the advanced case: a tool whose execution **is another run**,
and beyond that, a Producer that **writes a new topology** and runs it. The substrate stops being
only the thing that runs agents and becomes a thing agents *use*.

This is a research document. It separates what ships today, what is one composition away, and what
is an open design question.

---

## Four meanings of "create topologies at runtime"

1. **Dynamic shape**: a run whose set of *running Producers* grows as it unfolds. **Ships.** One
   recursive Trigger is enough: `examples/recursive_decomposition/` starts solvers that start
   solvers, at any depth, from one Trigger and a budget. The *structure* is fixed; the *instances*
   depend on the data and have no set number.

2. **A run as a tool**: a Producer whose work is running a whole *inner* topology. **Ships** as
   `topology_producer`. Below.

3. **Writing a topology from data**: a Producer that emits a description of a topology and has it
   built and run. **Not built.** The run inside a Producer ships; the step from a description to a
   `Topology` does not. Below.

4. **Changing a live topology**: adding a Producer, a Trigger or a Route to a *running* run. **Does
   not ship, by design.** A Topology is fixed when it is constructed. Below.

---

## What ships: a Topology inside a Producer

`topology_producer(topology, exports, record_root=...)` returns a Producer whose body runs
`topology`, with a record of its own, and yields the events that `exports` names. An inner event that
no `Export` names does not cross. The input of the Producer, which the outer record holds, says
where the inner record is. Congestion outside slows the Producer's yields, never the inner run.

`examples/code_synthesis/` is the worked example. Code is written, announced and checked in an inner
run, and one kind of event leaves it: an `Export` turns the inner `ArtifactReady` into an
`OuterArtifact`. No `CodeChunk`, no `Declaration` and no `substrate.*` event crosses. Its two
committed records, `ci_mode.record` and `ci_mode_inner.record` in
`examples/code_synthesis/records/`, show the two linked, independent runs.

**Applied to the tool loop.** A tool of a tool loop can be a whole topology. The export turns the
last event of the inner run into what the loop reads:

```python
answer = Export(Verdict, ToolResult, verdict_as_tool_result)

ensemble_tool = topology_producer(
    Ensemble(question, members=members, adjudicator=adjudicator, prompts=prompts),
    (answer,),
    record_root=inner_record,
)
```

What follows from it is a tool loop whose tools are an ensemble, a debate and a pipeline, each run
inside a Producer, each giving its verdict back as the `ToolResult` the outer model reads. The model
orchestrates *runs*, not only functions. **Status: a sketch.** The run inside a Producer ships, and
so does the tool loop (`examples/tool_loop/`). `tool_loop_topology` runs each of its tools in its
own Producer body, so a tool that is a Topology needs a Trigger of its own beside it.

---

## Not built: a topology from data

`topology_producer` runs an inner topology that was written in code. The stronger move is a
description that is data, so that a Producer, or a model, can emit a topology and have it run:

```json
{
  "producers":   [{"kind": "reviewer", "emits": ["Critique"], "initial": true}],
  "views":       [{"name": "critiques", "kind": "count", "of": "Critique"}],
  "triggers":    [{"on": "Critique", "when": {"view": "critiques", "at_least": 2},
                   "start": "judge"}],
  "termination": {"any_of": ["all_completed", "quiescence"]}
}
```

A translator would make a frozen msgspec Struct for each kind of event and a `Producer` for each
kind of Producer, and hand the parts to `Topology(...)`. The constructor then refuses a malformed
arrangement, as it does one written in code. With the run inside a Producer that gives a
**self-authoring run**:

```
model Producer  --emits-->  TopologySpec (a typed event, the design)
        |
   a Trigger starts a builder Producer with it
        |
   builder Producer:  build the Topology, run it with a record of its own
        |
   the inner verdict comes back as the model's next observation
```

The model writes the next topology; the runtime builds and runs it; the result comes back on the
log. The hard part is the vocabulary of the description: which rules a Predicate may hold, and which
bodies a Producer may have. A narrow vocabulary is also the safety story, below.

---

## The boundary: a live topology is fixed

Nothing can add a Producer, a Trigger or a Route to a *running* run. A `Topology` is frozen, and its
constructor checks the whole arrangement: every Trigger starts a Producer among its own, and listens
to something a Producer or the run itself emits. This buys three things the substrate's value rests
on:

- **Static validity.** A run cannot name a kind that does not exist; the arrangement is checked
  whole, before a single event.
- **Determinism.** The append cycle, View then Route then Trigger, evaluates against a fixed set of
  parts. A structure that changed in the middle of a cycle would make "what fired and why"
  ambiguous.
- **Replay.** A record holds the manifest of its topology once, in `RunStarted`, and every decision
  after it is read against that manifest. A graph that rewrites itself has no fixed one.

So "modify a topology" means **write an amended topology and run it**, as a new run or as an inner
run, and not change the live one. For most uses that is the right answer: each run stays valid and
replayable, and the amendment is the next run with other parts.

---

## The open research direction: an amendment that is an event

If a live structural change is wanted, a run that adds a Trigger to itself while it runs, the
substrate's own first principle leaves one honest way to build it: **make the amendment a recorded
decision.** Everything else that changes a run is an event on the Bus, such as a Producer starting, a
condition firing or a run ending. A structural change must be one too.

The shape:

- A lifecycle event of its own, carrying the added Producer, Trigger or Route as data, appended like
  any decision.
- The append cycle reads the *current* topology: the one the run started with, and every amendment
  applied in the order of the log. The structure stops being fixed at the start and becomes
  append-only, like everything else.
- Replay rebuilds the topology step by step. The structure at a given position follows from the log,
  so determinism and replay are **preserved**: the change is itself on the record being replayed.
- The check moves from once, at construction, to each amendment, against the structure as it stands
  when the amendment lands.

The costs are real. Checking piece by piece is subtler than checking once. The rule that a topology
is fixed is a strong simplifier, and it would go. A topology that amends itself into amending itself
needs a budget, as recursive spawning does. Whether the capability earns that is the open question.
If it is built, the design is forced: an amendment is a recorded, replayable decision, or it is
nothing.

---

## Cross-cutting concerns

**Termination and halting.** A Producer that writes and runs topologies can fail to stop. The
existing answer generalizes: `examples/recursive_decomposition/` bounds its spawning with a budget
whose crossing is an event, `DepthBudgetExceeded`. A topology that writes topologies needs the same,
so that the bound can be audited and is never silent.

**Safety.** A Producer that runs arbitrary topologies is close to arbitrary code execution. The
description above is *constrained data*, not Python: it can express the parts of a topology and
cannot run a shell. That is a capability boundary. The model writes *structure*, and the only code
that runs is the bodies the translator knows. Producers with side effects inside such a run still
pass the check at the Bus, and should be confined for each inner run.

**Provenance.** Nested runs compose. The event with the description is the cause of the Producer that
ran it; that Producer's recorded input names the inner record; and `first_divergence` compares any
two records. A run of three levels is a tree of linked records, each of which replays alone.

**Determinism.** An inner run over live models is declared `deterministic=False`. It still leaves a
complete, replayable record at its own place, though not one that a second run would match. The
*outer* run, which description was emitted, which Producer ran it and what came back, is on the outer
log and replays whatever the inner one is.

---

## Prior art, and what is different here

The agent field has a name for letting a model's action space be code: **code-as-action** (CodeAct
and its kin), where the agent writes Python and an interpreter runs it. It is capable and dangerous:
arbitrary execution, no replay, no typed boundary. Actor systems (Erlang's `spawn`) give dynamic
process creation; self-modifying programs and reflection give live mutation; dynamic dataflow
frameworks give graphs built at run time.

The substrate's version differs on the axes that matter for an agent one has to *trust and debug*.
The action is a **typed description of a topology, not arbitrary code**. Execution belongs to the
**runtime, not the model**. Every run, every spawn and, under the research direction, every amendment
is a **recorded, replayable decision**.

---

## Status summary

| Capability | Mechanism | Status |
|---|---|---|
| Spawning that depends on the data | one recursive Trigger and a budget | ships, `examples/recursive_decomposition/` |
| A run as a tool | `topology_producer` | ships, `examples/code_synthesis/` |
| A tool loop whose tools are runs | the tool loop and `topology_producer` | sketch |
| A topology written as data | a translator to `Topology(...)` | not built |
| A run that writes and runs the next | the description as an event, and a builder Producer | not built |
| Changing a live topology | an amendment as a recorded decision | open research |
````

### Content assertions

- `sh -c '! grep -nE "embedded_substrate|build_from_spec|TopologyBuilder|kernel/|substrate.api|r3|walkthroughs/records|_topology[(]" docs/design/substrate-as-a-tool.md'`
- `sh -c 'for p in examples/code_synthesis/records/ci_mode.record examples/code_synthesis/records/ci_mode_inner.record examples/recursive_decomposition examples/tool_loop docs/tool-loop/tool-loop-futures.md; do test -e "$p" || exit 1; done'`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate import Export, first_divergence, topology_producer"`

### Command exit codes

- `git diff --check -- docs/design/substrate-as-a-tool.md` returns 0

## observation contract

None; documentation.

## rules

- 16: what ships is shown by an example in the repository, which has its own tests.

## done criteria

Every name the page calls shipped is in the code.

## notes

The old page named `kernel/composition.py`, `kernel/topology.py`, `reference/r3_codesynth.py` and `substrate-ui/builder.py`, none of which exists. Its claim that `build_from_spec` ships in substrate-ui was true of that file only: `git grep build_from_spec` finds it in records and archives of that repository and in no code. So the third meaning is now "not built".

The line on two deprecated forms, `embedded_substrate` and `TopologyBuilder`, becomes one on `topology_producer` and the Topology's constructor.

The reason replay needs a fixed topology is stated as the code has it: `Topology.manifest` is written into `RunStarted`.

Card 262 waits for this card, which takes the old records out of the page.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
