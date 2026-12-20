# Documentation

A reading order, not an alphabetical pile. If you're new, follow the **Learn** path top to bottom; reach for **Reference** when you need a specific answer; open **In depth** only when you want the contract behind a behaviour.

## Learn (in this order)

| Doc | For you if you want to… |
|---|---|
| [`tutorial.md`](tutorial.md) | **Start here.** Go from install to a running two-Producer topology, step by step. |
| [`demo.md`](demo.md) | See what the runtime does on real runs — the record *is* the run, read back. |
| [`../example_topologies/README.md`](../example_topologies/README.md) | Run one of the examples, with stand-ins or with a live model. |
| [`walkthroughs/`](walkthroughs/README.md) | See what the three reference topologies show with a live model, and where in the record. |
| [`adding-a-topology.md`](adding-a-topology.md) | Write your own topology against the public names in `substrate`, for stand-ins and live models. |

## Reference (look it up)

| Doc | Answers |
|---|---|
| [`api.md`](api.md) | The public surface — every name in `substrate.__all__`. |
| [`replay.md`](replay.md) | What "replay" actually verifies at each tier (read this before relying on it). |
| [`schema-evolution.md`](schema-evolution.md) | How to evolve an event schema without breaking old records. |

## In depth

| Path | Contents |
|---|---|
| [`specs/`](specs/) | The binding specs — the nine pieces, the requirements, the conformance suite, and the amendments. The source of truth when prose and code disagree. |
| [`proof/`](proof/) | The correctness arguments behind the kernel invariants. |

## Background (the *why*, skip to *use*)

`application-catalogue.md` says what each example is for and which are worth building next. Read it for the reasoning, not to learn the system.
