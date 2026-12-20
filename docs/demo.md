# Demo — Substrate on real runs

A guided read of three committed records. `uv run bash demo.sh` prints everything this page talks
about, and calls no model. The Producers in these runs were deterministic stand-ins, so running an
example again, `python -m example_topologies.ensemble`, writes the same events in the same order. The run id,
the instance ids and the times differ (the D-8 relation). The record *is* the run; it is read back.

The vocabulary, since every line uses it:

- **Producer** — a callable that takes typed input and emits typed **Events**. An LLM, a parser, a
  transform. Here, deterministic stand-ins.
- **Event** — one numbered fact on the log (`Candidate`, `Row`).
- **Trigger** — starts a new Producer when a condition over the log holds. The
  `substrate.TriggerFired` line records *what input it saw* when it fired.
- **Route** — carries data from past events into a future Producer's input.
- **TerminationPolicy** — decides when the run ends or pauses for outside input.
- Every line prefixed `substrate.*` is a decision the runtime made, written to the same log as the
  data. Nothing lives in memory.

Four commands read a record: `tail` (the whole log in order), `replay` (rebuild state and check
every decision again), `inspect` (questions of provenance) and `narrate` (the story without the
bookkeeping). All cite sequence numbers. `conformance` is the release gate.

---

## 1. Ensemble and adjudicator

```
substrate tail   example_topologies/ensemble/records/ci_mode.record
substrate replay example_topologies/ensemble/records/ci_mode.record --level 2
```

Five Producers, `answer-m0` to `answer-m4`, race on the same question. A Trigger starts the
adjudicator as soon as three answers are in.

- The record opens with `substrate.RunStarted`, which holds the whole topology, and five
  `substrate.TriggerFired` with the key `__initial__`: the five members start.
- Each member leaves a `substrate.ProducerStarted`, a `ModelUsage`, which names the model that
  answered, a `Candidate` and a `substrate.ProducerCompleted`.
- After the third `Candidate` comes the firing of `adjudicate-ready-on-candidate`. Its
  `resolved_input` names the candidates it saw, and no later one. The members that had not answered
  by then are still at work, and their candidates have higher numbers.
- The adjudicator emits one `Verdict`, and `substrate.TerminationMatched` names the policy that ended
  the run.

Concurrency and the condition "once enough are in" both read straight off the log.

Replay at level 2 rebuilds every intermediate state and checks each decision's input against the
hash that was recorded with it. It prints how many frames it replayed and how many decisions it
verified.

---

## 2. Retry, escalate, pause for a person

```
substrate tail   example_topologies/pipeline/records/ci_mode.record
substrate replay example_topologies/pipeline/records/ci_mode.record --level 2
```

Four rows are transformed, and three of them have a fault. Each fault is legible.

- **Row 3 cannot be read.** Building the transformer's input raises, and the record has a
  `substrate.InputBuildFailed` with the error. No other row is stopped.
- **Row 1 is refused once.** Its Producer emits an event of a kind it never declared. The runtime
  keeps it off the log as data and records `substrate.ProducerEmittedInvalidEvent` with the reason
  `unknown_kind`. A Route stages that reason, which is the `substrate.InjectionApplied` line. The
  Trigger `transform-may-retry-on-producer-emitted-invalid-event` fires with the reason in its
  input, and the second attempt gives a `Transformed` with `attempt` 2.
- **Row 2 is refused twice.** The Trigger whose Predicate is the inverse of the first one's starts
  the escalation, and the record has one `RetryExhausted`.
- **The run pauses.** When only a person can go on, `substrate.TerminationMatched` says
  `pause-await-input` and names `OperatorOverride` as what it waits for. The run was then resumed,
  and goes on in the same log without a gap in the numbers. An input Producer brings in the
  `OperatorOverride`, which starts the Producer that emits `Recovered`. Then the run is finalised.

---

## 3. Code checked while it is written

```
substrate tail   example_topologies/code_synthesis/records/ci_mode_inner.record
substrate replay example_topologies/code_synthesis/records/ci_mode_inner.record --level 2
```

One Producer writes two functions, a few characters at a time, so that each function is split between
chunks. The first one is announced and checked while the second is still being written: its
`DeclarationChecked` has a lower number than the last `CodeChunk`.

- One `ModelUsage` comes first and names the model that wrote the code.
- The `CodeChunk` events hold the text. The last one says that it is the last.
- `announce-has-new-declarations-on-code-chunk` fires for a chunk that shows a function to be whole:
  the one in which the next function begins, or the last. `Declaration` holds the function's source.
- `check-on-declaration` fires for each one, and `DeclarationChecked` says whether it is valid
  Python.
- `ArtifactReady` comes once, when the code is whole and every function in it is valid. It counts
  them.

This record is of a run inside another run. The outer one,
`example_topologies/code_synthesis/records/ci_mode.record`, has one event of its own, `OuterArtifact`, and
none of the events of the writing. That is composition: a Topology inside a Producer, with a record
of its own.

---

## 4. Provenance — causality read off the log

Every decision is on the log, so a record can be asked why any Producer exists. The instance ids
differ in every record, so the first command finds the Producer that published the artifact:

```
substrate tail example_topologies/code_synthesis/records/ci_mode_inner.record --kind ArtifactReady
substrate inspect example_topologies/code_synthesis/records/ci_mode_inner.record --producer "publish[01J...]" --ancestry
```

The answer is a chain. `publish` was started by the firing of
`publish-is-whole-and-valid-on-declaration-checked`, `check` by `check-on-declaration`, `announce` by
its own Trigger, and `write` by the start of the run. Each line cites a sequence number, so every
claim can be checked against `tail`. `--why` gives the last link alone.

---

## 5. The release gate — conformance

The three runs above show the runtime doing things. Conformance is the standing check that it does
the *required* things: one topology for each property of the spec.

```
substrate conformance --no-perf
```

It runs 17 checks and ends with `15 passed, 0 failed, 1 deferred, 1 skipped. No check FAILED.` Two
of them are not passes, and both are deliberate.

Check 6 (replay round-trip) is deferred, not passed. Level 2 replay, state and decisions rebuilt and
verified by hash, ships and passes. Full byte-for-byte re-execution (Level 3b) is post-1.0 under
spec amendment A1.1. The suite reports it as deferred rather than quietly counting it green.

Check 15 (performance floor) depends on the hardware, so it is left out of CI (`--no-perf`) and run
on controlled hardware. The floor is 40,000 appends a second; the implementation measured around
56,000 when the floor was set (product amendment A2). The dominant cost of an append is the RFC 8785
canonical-JSON encoding, which correctness needs. Checks 1–14 and 16–17 pass everywhere.

---

## Run it yourself

The records are in a checkout of the repository. From its root:

```
uv sync --locked --extra dev
uv run bash demo.sh                # the whole walk, over the committed records
uv run pytest                      # the full suite; the realmodel tests run when Ollama is present
uv run substrate conformance       # the release gate, with the performance floor
```

With a pip install (`pip3 install --upgrade substrate-kernel`, then `python3 -m substrate install`),
`substrate conformance` runs the release gate without a checkout.

These records are of stand-ins. [The walkthroughs](walkthroughs/README.md) run the same three
topologies with a model on this machine, and [the examples](../example_topologies/README.md) are all run the
same way.
