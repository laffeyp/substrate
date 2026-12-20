# Adding a topology

The [tutorial](tutorial.md) builds a two-Producer run from scratch. This guide is the next step: writing a real topology as a `Topology` value behind a factory function, running it from the CLI, making it dual-mode (deterministic in CI, real models beside it), and adding it to the examples. `src/substrate/topologies/code_review/topology.py` is a working template alongside.

Prerequisites: the tutorial's mental model. Producers emit typed Events. A Trigger fires a Producer when its `when` predicate holds over the Views. A TerminationPolicy ends the run.

## A topology is a `Topology` value

A topology is one frozen dataclass, `substrate.Topology`, built from typed pieces:

| Field | Holds | Piece |
|---|---|---|
| `producers` | every Producer the run may start | `Producer(body, emits, ...)` |
| `views` | running projections the predicates read | `View`, from `kind_buffer(Struct)` |
| `triggers` | when a Producer starts, and with what input | `Trigger(on, start, input, when, policy)` |
| `routes` | event data staged into a typed slot for a later Trigger | `Route(on, into, transform)`, `Slot(Struct)` |
| `initial` | the Producers started at run open | `Initial(producer, input)` |
| `termination` | when the run ends | a `TerminationPolicy` |

`baseline` is optional, a dict recorded in `RunStarted`. Events that arrive from outside the topology come from a Producer as well: `input_producer(Message)` among the `producers` declares that a `Message` may come from outside. A reusable bundle of Producers, Views, Triggers and Routes is a `Topology` with no `initial`; `Topology(includes=(bundle,), ...)` takes its parts beside the topology's own, and `bundle.namespaced(member)` prefixes every piece name with a closed-enum value so two copies compose without colliding.

`await topology.run("./run")` runs the value. The constructor validates it before any run and raises `ValueError` for two Producers deriving one kind, two Triggers deriving one id, a Trigger starting a Producer outside `producers`, and a Trigger or Route on a kind nothing emits. A run of a topology with an empty `initial` is refused with a `RegistrationError`. The declaration holds no run state: each run folds fresh Views and counts its own firings, so one value runs many times.

Names are derived, never typed. A Producer's kind comes from its body function (`review` plus `key="alice"` gives `review-alice`; `pin name=` to a closed `StrEnum` where the kind is a contract on the record). A Trigger's id is `<what-it-starts>-on-<event>`. A View's name comes from its type (`kind-buffer-note`).

Here is a minimal one. Two reviewers each emit a `Note`; once both are in, a summarizer fires. Save as `review_poll.py`:

```python
from collections.abc import AsyncIterator

from msgspec import Struct

from substrate import (
    Initial,
    Once,
    Predicate,
    Producer,
    Topology,
    Trigger,
    all_completed,
    any_of,
    cancel_all_others,
    completed,
    kind_buffer,
)
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelRequest, Responder


# 1. The events. Producer event schemas are frozen msgspec Structs. The bus validates every
#    emission against the Producer's declared `emits`, so a wrong type becomes a logged
#    ProducerEmittedInvalidEvent, not silent corruption.
class Note(Struct, frozen=True):
    reviewer: str
    text: str


class Summary(Struct, frozen=True):
    text: str


# The summarizer's typed input: the Notes gathered so far. The Trigger's `input` builds it and
# the body reads typed fields.
class Summarize(Struct, frozen=True):
    notes: tuple[Note, ...]


# 2. The Producers. A body is an async generator taking one positional input and yielding payload
#    Structs. The MODEL SEAM: bodies are written against a Responder (`respond(request)`),
#    never a specific model. CI hands in a DeterministicResponder (seeded, no network); a
#    walkthrough hands in a real OllamaResponder. Config (the reviewer's name, the responder) is
#    closed over by the function that builds the Producer.
def reviewer(name: str, responder: Responder) -> Producer[None, Note]:
    async def review(_: None, /) -> AsyncIterator[Note]:
        reply = await responder.respond(ModelRequest(prompt=f"review as {name}"))
        yield Note(reviewer=name, text=reply.text[:60])

    return Producer(review, (Note,), key=name, deterministic=True)  # kind: review-<name>


def summarizer(responder: Responder) -> Producer[Summarize, Summary]:
    async def summarize(inp: Summarize, /) -> AsyncIterator[Summary]:
        names = " ".join(n.reviewer for n in inp.notes)
        reply = await responder.respond(ModelRequest(prompt=f"summarize {names}"))
        yield Summary(text=reply.text[:60])

    return Producer(summarize, (Summary,), deterministic=True)  # kind: summarize


# 3. The topology. Declare the Producers, start the two reviewers, and add one Trigger that
#    fires the summarizer once two Notes are on the bus.
def review_poll(responder: Responder | None = None) -> Topology:
    r = responder or DeterministicResponder(seed=0)
    reviewers = tuple(reviewer(n, r) for n in ("alice", "bob"))
    summ = summarizer(r)
    notes = kind_buffer(Note)                       # a running tuple of every Note payload
    return Topology(
        producers=(*reviewers, summ),
        views=(notes,),
        triggers=(
            Trigger(
                on=Note,                            # only consulted on a Note
                start=summ,
                when=Predicate(lambda c: len(c[notes]) >= 2),  # both reviewers in
                input=lambda c: Summarize(c[notes]),  # recorded; the Producer gets its own copy
                policy=Once(),                      # fire once, not per Note
            ),
        ),
        initial=tuple(Initial(p, None) for p in reviewers),  # initial Producers start at run begin
        termination=any_of(                     # finalise when the summarizer completes
            cancel_all_others(completed(summ)),  # (and cancel anything still running),
            all_completed(),                    # or when every Producer has ended
        ),
    )


topology = review_poll()
```

A Trigger is `(on, start, input, when, policy)`. `on` pre-filters which events consult `when`, which keeps predicate evaluation cheap. `when` is a `Predicate`; its rule and `input` both take one `Ctx`, `c`. `c.event` is the typed payload of the event that fired it; `c[view]` reads a declared View's typed value; `c[slot]` reads a Route slot's staged value or `None`; `c.seq` and `c.producer` are the envelope's fields. The `input` return value is sealed: frozen at instantiation and recorded in the `TriggerFired` event, so replay knows exactly what the summarizer was given.

## Run it and read the record

No registration needed to run a module directly. `--topology-module` names a module attribute that is a `Topology`:

```
$ substrate run --topology-module review_poll.py:topology --root ./run
[finalised] ./run
$ substrate tail ./run --kind Note,Summary
```

The record is the point. Every consequential step is a typed, numbered event:

```
seq=1   substrate.TriggerFired   factory=review-alice   firing_key=__initial__
seq=4   Note                     reviewer=alice  text=stub[0]:261360c13c09
seq=7   Note                     reviewer=bob    text=stub[0]:5b8305e9b9c0
seq=8   substrate.TriggerFired   factory=summarize  firing_key=None
seq=11  Summary                  text=stub[0]:a164e81ab55a
seq=14  substrate.RunFinalised
```

`stub[0]:...` is the DeterministicResponder. The wiring runs reproducibly, no model.

Ask the record why the summarizer started. `--producer` takes the full instance id (`summarize[01J...]`, copied from `tail` or `narrate`), not the bare kind name:

```
substrate inspect ./run --producer "summarize[01J...]" --why
```

It points at the firing at seq 8, trigger `summarize-on-note`, and the input hash it resolved.

## Make it dual-mode (real models)

CI proves the wiring. It does not prove the claim — a deterministic stub does not review anything. Product spec §8 requires every reference topology to be **dual-mode**: the same topology, handed real models, demonstrates what it exists for. Every example that calls a model is held to the same.

The only change is which Responder the Producers get. `review_poll` above already takes the Responder as a parameter and defaults to the seeded stub:

```python
topology = review_poll()                                # CI default: DeterministicResponder(seed=0)
live = review_poll(OllamaResponder("llama3.2:1b"))      # a walkthrough: the same declaration, a real model
```

`OllamaResponder` is in `substrate_language_models.ollama.responder`. It sets `think=False` plus `num_ctx` plus retry so real local models work. `src/substrate/topologies/code_review/topology.py` is the fuller worked example: per-role reviewers, an adjudicating judge, and cancel-all-others when the quorum fires. [The walkthroughs](walkthroughs/README.md) run the three reference topologies with a live model.

The catalogue's rule of thumb: a Producer is a **model** only where the work is generative or judgement — a reviewer, a writer, a debater. Everything deterministic (a validator, a payoff calculator, a typechecker, a transform) is plain code. Producers are heterogeneous by design. Reaching for a model to do a deterministic job is the wrong tool.

## Add it to the examples

A topology of one's own is run by its module path, `substrate run --topology-module path/to/review_poll.py:topology`, where the attribute is a `Topology` value. An example is a folder of the repository's [`example_topologies/`](../example_topologies/README.md) and runs by its own command, `python -m example_topologies.<name>`. `example_topologies/debate/` is a small one to copy.

1. **Write the topology as a named class.** `topology.py` holds `class ReviewPoll(Topology)`. Its `__init__` takes the topology's own parameters, the Responders among them, builds the parts and hands them to `super().__init__(...)`. It opens no file and chooses no model. `__init__.py` imports the class and its public events.
2. **Put the prompts in files.** Each is a Jinja2 template in `templates/`, and the class is handed the environment that reads them, `prompt_environment` of `example_topologies/prompts.py`.
3. **Give it its command.** `command_line.py` holds the arguments and `main()`. `--root`, which every example takes, and `--model`, which one that calls a model takes, come from `example_topologies/command_line.py`, and the model a name stands for from `example_topologies/responders.py`. `__main__.py` calls `main()`.
4. **Commit a CI record.** `ci_configuration.py` offers `RUNS`, the runs on deterministic stand-ins, and `RECORDS`, the folder of their records. `uv run python scripts/gen_topology_records.py example_topologies.<name>` writes them. The record holds run ids, instance ids and times, so its bytes change with every run; equivalence is by D-8, not byte identity, and a test compares a fresh run with the committed record that way.
5. **Test what it claims.** The tests are in `tests/example_topologies/<name>/`. Run the topology and read its record. Assert substance, that the claim happened, and not only that an event exists.
6. **If it calls a model, test it with one.** `test_real_model.py` is marked `realmodel`. It skips when the model is absent, fails when the model is present and the claim is not shown, and reads the claim from the record with a deterministic check. Never an LLM-as-judge.

Then the folder takes its line in `__all__` of `example_topologies/__init__.py`, its row in `example_topologies/README.md` and its branch in the tree that `tests/test_structure.py` reads.

## Where to look

- `src/substrate/topologies/code_review/topology.py` — canonical template (roles, adjudication, cancellation).
- `example_topologies/README.md` — the examples, their commands and their records.
- `example_topologies/pipeline/topology.py` — a named class with a retry, a Route, a pause and an input Producer.
- `src/substrate/__init__.py` — every public name: `Topology`, `Producer`, `View`, `Trigger`, `Route`, `Slot`, `Initial` and their fields.
- `src/substrate/topologies/coding_flow/topology.py` — a `Topology` that includes `best_of_n_topology`.
- `docs/api.md` — the full public surface: the firing policies, the standard Views and policies, the record/inspection functions.
- `docs/specs/product_spec/draft8.md` §8 — the dual-mode discipline, normatively.
