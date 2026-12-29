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

A computation proceeds by changing its state and emitting information. A computational system emerges when those emissions participate in determining the subsequent states of other computations.

Consider one Producer that emits an Event. The Event enters a shared history called the Bus. A View selects entries from that history. A Predicate asks a question about the selection. When the answer is yes, a Route can supply the selection to an existing computation, a Trigger can start a new computation, or both can occur.

The arrangement of these parts is a **topology**. The following topology contains a feedback loop and a branch.

![A topology with a feedback loop and a branch: Producer P_k emits an Event onto the Bus; View V_k selects entries 3 to 6; Predicate Q_k; Route R_k delivers the selection to P_k; Trigger T_k starts Producer P_ℓ](.github/assets/opening-topology.svg)

## All the parts

### 1. The Producer and the Event

A Producer can emit many Events. In $E_{k,j}$, the first subscript identifies the emitting Producer and the second counts its emissions. Two emissions of the same value are distinct occurrences.

The arrow means *emits*: $P_k\xrightarrow{\text{emits}}E_{k,j}$. The arrows tell us how the parts relate even when the internal operation of each Producer remains private.

### 2. The Bus

A Bus is an ordered sequence of entries, $B_n=(b_1,b_2,\ldots,b_n)$, where $b_i=(i,P_k,E_{k,j})$: the position on the Bus, the Producer responsible for the emission, and the particular Event, including its value.

The fundamental operation is Append, $B_{n+1}=\operatorname{Append}(B_n,b_{n+1})$. Append places the new entry after the last entry and leaves the preceding sequence intact.

### 3. The View

The View selects. A window from two positions before a reference position through one position after it:

$$V_k(B_n,i)=\lbrace b_m\mid 1\leq m\leq n,\ i-2\leq m\leq i+1\rbrace$$

At $i=5$, $v_k=V_k(B_8,5)=\lbrace b_3,b_4,b_5,b_6\rbrace$. Substitute any other four values at the same positions and this View makes exactly the same selection.

### 4. The Predicate

A Predicate answers a question about the selected entries. Here: are there four entries, and does every one contain either *Oak* or *Elm*?

$$Q_k(v_k)=\bigl[\,|v_k|=4\ \text{and}\ \forall b\in v_k,\ \operatorname{value}(b)\in D_k\,\bigr],\qquad D_k=\lbrace\text{Oak},\text{Elm}\rbrace$$

Replace the second *Oak* with *Birch* and the Predicate becomes false. The View still selects positions three through six.

### 5. The Route

The View has already selected the information. The Route specifies where it goes: $R_k=(P_k,\operatorname{Slot}_1)$, and $\operatorname{Deliver}(R_k,v_k)$ supplies the data to that destination.

### 6. The Trigger

A Trigger starts a computation whenever its Predicate is satisfied on an incoming evaluation. The Trigger has no memory of earlier evaluations.

$$T_k(v_k)=\begin{cases}\lbrace F_\ell\rbrace & \text{if }Q_k(v_k)\text{ is true},\\ \varnothing & \text{otherwise.}\end{cases}$$

Each start creates a fresh running instance with its own identity. If two consecutive selections satisfy the Predicate, the Trigger fires twice.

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
