# Substrate

![Substrate — a Python runtime that coordinates models and anything else you want through a single append-only log](.github/assets/substrate-banner-1600x400.png)

[![PyPI](https://img.shields.io/pypi/v/substrate-kernel)](https://pypi.org/project/substrate-kernel/)
[![License](https://img.shields.io/badge/license-PolyForm--NC--1.0.0-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](pyproject.toml)

An abstract computational orchestrator: a Python runtime that coordinates concurrent computations through a single append-only log. A topology declares the computations and the conditions that connect them. The log records all output, every lifecycle transition, each decision the runtime made.

```
pip3 install --upgrade substrate-kernel
python3 -m substrate install
substrate conformance
```

## An elementary model of computation

A computation proceeds by changing its state and emitting information. A computational system emerges when those emissions take part in determining the later states of other computations.

Consider one Producer that emits an Event. The Event enters a shared history called the Bus. A View selects entries from that history. A Predicate asks a question about the selection. When the answer is yes, a Route can supply the selection to an existing computation, a Trigger can start a new computation, or both.

The arrangement of these parts is a **topology**. This one contains a feedback loop and a branch.

```mermaid
flowchart TD
    Pk["<b>Producer P<sub>k</sub></b>"]
    Pl["<b>Producer P<sub>ℓ</sub></b>"]
    Ek["Event E<sub>k,j</sub>"]
    El["Event E<sub>ℓ,1</sub>"]
    Bus[("<b>Bus B</b><br/>b<sub>1</sub>, b<sub>2</sub>, … b<sub>n</sub>")]
    V["<b>View V<sub>k</sub></b><br/>entries 3 to 6"]
    Q{"<b>Predicate Q<sub>k</sub></b>"}
    R["<b>Route R<sub>k</sub></b>"]
    T["<b>Trigger T<sub>k</sub></b>"]

    Pk -- "emits" --> Ek
    Pl -- "emits" --> El
    Ek -- "append" --> Bus
    El -- "append" --> Bus
    Bus -- "select" --> V
    V -- "selection v<sub>k</sub>" --> Q
    Q -- "true" --> R
    Q -- "true" --> T
    R -. "deliver v<sub>k</sub> to input slot" .-> Pk
    T -. "start" .-> Pl
```

The Route returns the selection to the Producer that made it: a feedback loop. The Trigger starts a fresh Producer with its own identity: a branch. Both can follow from the same true Predicate. The Producer's inner workings stay private; the arrows say how the parts relate.

## All the parts

A **topology** is a typed declaration of which computations run and what connects them. It is a class that extends `Topology`, or a `Topology` called with its parts. It holds every part, the Bus included, and runs itself: `await topology.run(record_root)`.

A **Producer** takes typed input and emits typed output. The runtime treats it as opaque: it sees the input, the output, and nothing between. A model, a tool, a checker and a person at a keyboard are all Producers.

An **Event** is an immutable envelope around a typed payload. Two emissions of the same value are distinct Events, so they can be counted, ordered and collected.

The **Bus** is the ordered history. Its one operation is append: each entry records its position, the Producer that emitted it and the Event, and leaves everything before it intact. Each append updates Views, stages Routes, evaluates Triggers and schedules more work.

A **View** selects entries from the Bus: a window around a position, the latest entry, everything of one kind, or a running count.

A **Predicate** answers a yes-or-no question about a View's selection.

A **Route** supplies a selection to the input slot of a Producer.

A **Trigger** starts a new Producer each time its Predicate is true on an evaluation. It keeps no memory of earlier evaluations, and every start is recorded with the exact input it was given.

A **TerminationPolicy** decides when a run ends: a count of events, a pause for outside input, or quiescence, when no Producer is running and no Trigger can fire.

The **run record** is the Bus written to disk, checksummed and replayable. Its first entry holds the topology that ran.

## The same pattern at every scale

The research note *Substrate: an elementary model of computation* (20 December 2026) works the model by hand: an accumulator, windows over a history, a fish approaching a worm, five musicians keeping time, a river cutting its channel. The parts and arrows stay the same at each scale.

A topology can be a Producer, and a Producer can contain a topology. A set of Producers can be enclosed and presented as one, and one Producer can be expanded into a whole topology. A delegation, a fan-out with a judge and a single tool call are all drawn the same way.

So a computation can change its own organization. A Producer proposes a program, a grammar change or a new topology; a checker Producer tests it against earlier results; a Trigger starts the next invocation from the accepted definition. The note ends: **"A computational system becomes self-organizing when its computations participate in determining the relationships through which subsequent computation proceeds."**

## What else you can build with this

- A group of models on the same task, with another model
  adjudicating and the losing runs cancelled when appropriate.
- A pipeline that can retry on its own failure reasons, back off after failed attempts, and finish on its own preconditions. 
- An emulation of the pair coding process, but with LLMs, or a mix of humans and models. 
- An arbitrary planner that emits generalized subtasks, each emission triggering a solver that can itself emit more tasks — recursive decomposition to an arbitrary depth, but with the added benefit of arbitrary... well, let's say you can get fairly custom here. 
- A simulation of some kind. Many Producers acting each tick against a shared world-state, each action affecting future actions. 
- A simulated conversation between software participants as alternating (or any cadence, even nondeterministic) Producers, ended on a predetermined convergence condition. You could also have the condition to end the process generated by the process itself, if you should want that.  
- A general LLM harness as a chain of model → tool → model → user → model and so on, a chain of Producers operating in a predetermined topology. This is in essence the Session Topology, which is an example of the kind of custom harness you can make with Substrate.  

## Run an example

[`example_topologies/`](example_topologies/README.md) holds 20 topologies that run from the command line, among them a
debate, a pipeline that retries and pauses for a person, a search for better programs, the Game of
Life and a word count. The package installs them with the extra `examples`. From a
checkout, this runs a debate and replays it:

```sh
uv sync --locked --extra examples
uv run --locked python -m example_topologies.debate --root /tmp/substrate-debate
uv run --locked python -m substrate replay /tmp/substrate-debate --level 2
```

The two speakers are stand-ins that call no model. `--model llama3.2:1b` puts a model on this machine
in their place. See the [examples](example_topologies/README.md), the [tutorial](docs/tutorial.md), and the
[topology and runtime model](docs/architecture/topology-and-runtime.md).

## Install

```
pip3 install --upgrade substrate-kernel
python3 -m substrate install
substrate conformance
```

`python3 -m substrate install` links the `substrate` command into `~/.local/bin` and, if that folder
is not on PATH, adds it to the shell's startup file; a new terminal then has the command. The import
name is `substrate`.

From source:

```
uv sync --locked --extra dev --python 3.14.4
scripts/ci_local.sh
```

## Docs

| Doc | What |
|---|---|
| [tutorial.md](docs/tutorial.md) | Start here. Install to a running topology. |
| [demo.md](docs/demo.md) | Three topologies annotated against their records. |
| [adding-a-topology.md](docs/adding-a-topology.md) | Write a topology, test it and add it to the examples. |
| [example_topologies/](example_topologies/README.md) | The examples, their commands and their records. |
| [walkthroughs/](docs/walkthroughs/README.md) | The three reference topologies, run with a live model. |
| [replay.md](docs/replay.md) | The replay fidelity levels. |
| [api.md](docs/api.md) | The public API surface. |

## Layout

The distribution installs seven packages. `src/substrate/` is the core: the parts, the topology that arranges them, and the run record. Beside it in `src/` stand `substrate_language_models/`, the adapters for models; `substrate_tools/`, the tools a model may call; `substrate_testing/`, helpers for tests, with the conformance suite; `substrate_command_line/`, the command `substrate`; and `substrate_assays/`, the format of an assay's results. The core imports none of them. `example_topologies/` holds the example topologies. `docs/` explains how to use it. `CONTRIBUTING.md` is how to develop it. `RUNBOOK-2026-12-24-substrate-r9.md` is how to build, test, release and recover it. Four specs govern the code; the latest of each:

| Spec | Path |
|---|---|
| Kernel semantics | `docs/specs/kernel_spec/v17.md` (changes v15's piece count only; read `v15.md` and `v16_reconciliation_note.md` with it) |
| Product | `docs/specs/product_spec/draft9.md` |
| Technical | `docs/specs/technical_spec/draft7.md` |
| Design | `docs/specs/design_spec/draft3.md` |

Earlier drafts and their amendments stay beside the latest in each folder.

## Status

The source distribution is `substrate-kernel` version 2.0.0; its declared Python requirement remains 3.12+. Development and bundled-runtime verification use Python 3.14.4. This organization change does not itself publish a release.

---

## Licensing and use

This project is licensed under the **PolyForm Noncommercial License 1.0.0**.
Source-available; noncommercial use only.

Permitted uses include personal, research, educational, hobbyist,
government, and nonprofit charitable use. Commercial use of any kind
is not permitted under this license. See `LICENSE` for the full text
and the additional statements on AI-mediated derivation that ride
alongside it.

### Position on machine learning

The licensor does not consent to the use of this software, its
documentation, or its records as training data for AI or machine
learning systems. Training crawlers should honor the `robots.txt` and
`ai.txt` at the repository root or any hosted docs site.

A reimplementation produced by exposing this codebase to an AI or ML
system is a derivative work and is subject to the PolyForm Noncommercial
License in full — that is, no commercial use of the derivative work.

See `LICENSE` Sections A and B for the full statement.
