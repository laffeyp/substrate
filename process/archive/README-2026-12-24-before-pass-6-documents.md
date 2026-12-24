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

## All the parts

A **topology** is a typed declaration of which computations run and what connects them. It is a class that extends `Topology`, or a `Topology` called with its parts. It holds every part, the Bus included, and runs itself: `await topology.run(record_root)`. The declaration is built from the following ideas.

A **Producer** takes typed input and yields typed output. The runtime treats it as opaque — it sees the input, the output, and nothing between.

An **Event** is an immutable envelope around a typed payload. Producers yield payloads; the Bus assigns ordered envelopes to them.

The **Bus** admits producer output and advances the ordered append cycle: record the event, update Views, stage Routes, evaluate Triggers, and schedule more work. Its durable record is the history of what happened. Producers submit their output to this cycle. 

A **View** is any projection of the Bus: a count, a filtered list, or the latest value of some kind. 

A **Predicate** examines the Views and returns yes or no given some condition. 

A **Trigger** watches the Bus and starts a new Producer when its Predicate passes. 

A **Route** subscribes to the Bus much like a View does, but instead of projecting a summary it extracts values and stages them as input for future producers.  

A **TerminationPolicy** decides ending conditions: count events, pause for outside input, or wait for quiescence — the state where no Producers are running and no Triggers can fire. 

The **run record** is the Bus written to disk, checksummed and replayable. 

### A toy topology

A generator of some kind yields items. After three items, a Trigger starts a Processor with the latest item as input. When finally no Producers can run and no Triggers can fire, the TerminationPolicy ends the run. 

```mermaid
flowchart TD
    Gen["<b>Generator</b><br/>Producer"]
    Proc["<b>Processor</b><br/>Producer"]

    Gen -- "yields item Events" --> Bus
    Proc -- "yields result Events" --> Bus

    Bus(["<b>Bus</b><br/>append-only log"])

    Bus -- "projects into" --> ItemCount["<b>ItemCount</b><br/>View · count of items"]
    Bus -- "projects into" --> Latest["<b>LatestItem</b><br/>View · most recent item"]

    ItemCount -- "count ≥ 3 ?" --> Pred{"<b>Predicate</b>"}
    Pred -- "yes →" --> Trig["<b>StartProcessor</b><br/>Trigger"]
    Trig -- "starts" --> Proc

    Latest -- "fills slot" --> Route["<b>latest_item</b><br/>Route"]
    Route -- "input to" --> Proc

    ItemCount -- "read by" --> TP["<b>quiescence()</b><br/>TerminationPolicy"]
    Latest -- "read by" --> TP
    TP -- "FINALISE_RUN" --> Halt(("halt"))

    Bus -. "serialized to disk" .-> RR["<b>run record</b><br/>checksummed JSONL"]
```

As you can see here, it's possible to get a precise yet legible implementation of whatever you want to happen. Then once you set a topology up, you can run multiple at the same time, compare them, make a different one and then chain them together, or whatever you want. Then observe the bus at all times and replay the entire topology at any time. It gets more interesting when you consider that with a capable LLM, a topology can be made to modify itself by giving the LLM the proper interface to the topology, in essence a self modifying harness.  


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

The distribution installs seven packages. `src/substrate/` is the core: the parts, the topology that arranges them, and the run record; its `runtime/` holds deprecated paths. Beside it in `src/` stand `substrate_language_models/`, the adapters for models; `substrate_tools/`, the tools a model may call; `substrate_testing/`, helpers for tests, with the conformance suite; `substrate_command_line/`, the command `substrate`; and `substrate_assays/`, the format of an assay's results. The core imports none of them. `example_topologies/` holds the example topologies. `docs/` explains how to use it. `CONTRIBUTING.md` is how to develop it. `RUNBOOK-2026-12-20-substrate-r8.md` is how to build, test, release and recover it. Four specs govern the code; the latest of each:

| Spec | Path |
|---|---|
| Kernel semantics | `docs/specs/kernel_spec/v17.md` (changes v15's piece count only; read `v15.md` and `v16_reconciliation_note.md` with it) |
| Product | `docs/specs/product_spec/draft8.md` |
| Technical | `docs/specs/technical_spec/draft6.md` |
| Design | `docs/specs/design_spec/draft2.md` |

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
