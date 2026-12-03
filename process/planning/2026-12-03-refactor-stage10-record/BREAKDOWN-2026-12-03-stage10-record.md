# Stage 10 (reading the record) — breakdown

2026-12-03. Stages 8 and 9 are complete. This stage builds a read model over the log. Patterns: design paper r4 § "Reading the record" (`:802-857`); order and substrate-ui effect: `SEQUENCE` stage 10. Card ids follow 456.

## Why this stage

A log is the write model; readers need a read model. Today `record.py` (623 lines) holds the writer and the readers, every function in `projections/` takes `record: Any` (a path or an iterable) and calls `load_envelopes` first, so two questions about one record read it twice. Projections parse lifecycle frames defensively (`env.get("kind")`, `isinstance(ref.get("instance"), str)`). `read_record`'s `resolve_blobs` defaults False, so every reader opts in. The topology manifest is nested dicts the writer builds and `topology_graph` reads back with `str(t.get("id","?"))` fallbacks — writer and reader share no type.

## What this stage delivers

- `Record.open(path)` owns the loaded frames (cached), the firing index, and the blob resolver; `record.events()` yields typed lifecycle Structs, `record.topology()` decodes the manifest Struct, `record.explain(instance)` replaces `explain_producer(path, instance)`. The ~10 `projections/` functions take a `Record`, not `record: Any`.
- Projections read typed events; the defensive `isinstance` checks go. A frame whose schema version the reader does not support raises a typed error naming the kind and version; older shapes still read through Struct defaults.
- One `TopologyManifest` Struct: `Topology` supplies it, `Runtime` writes it, `Record.topology()` decodes it, `TopologyGraph` IS that Struct. Initial Producers become a field (today `topology_graph` infers them from `__initial__` firings) — THE one record change.
- `SessionRecord(Record)` adds `.turns()` (typed `Turn`); `turn_replies`, `slice_kind_matches`, `turn_pairings` use it.
- `Record.events()` resolves blobs by default and lazily, with a raw path for integrity readers; `read_record` keeps today's flag behaviour while callers move. The `tool_loop`/`localize_elements` 16 KiB output caps are each re-judged on what they still do; stale "under the blob threshold" comments go.

## The one record change, and the rest byte-identical

The done-condition is "nothing in `projections/` takes `record: Any`, and every committed record differs ONLY by the new initial-Producers field." So all of this is byte-identical EXCEPT the manifest's initial-Producers field. That field is a vocabulary change: a typed proposal, a version bump, and the golden-master's 18 `ci_mode` records regenerated (their `RunStarted` manifest gains the field). Every OTHER card is a read refactor that reads the same bytes, golden-master-held.

## Out of this stage

The PHYSICAL module move (the writer to the kernel's log package, the reader to the public `substrate.record`, `record/inputs.py` to the Bus) is stage 12 (module organization); stage 10 builds the `Record` class logically where the readers live and leaves the file move to 12. `Registration` filling the manifest until stage 11 (builder removal) stays as is.

## Waves

### Wave A — the Record read model (byte-identical, Branch by Abstraction)

| Card | Scope | Depends on |
|---|---|---|
| A1 | `Record.open(path)`: owns the cached frames, the firing index, the blob resolver; `events()` (typed lifecycle Structs, blobs resolved by default + lazily, a raw path for integrity), `topology()`, `explain()`. A dict iterator stays for byte tooling. NO projection moved yet; NO writer/reader file split. | — |
| A2 | Move the FIRST projections — `narrate`, `explain_producer`/`trace_ancestry` (`inspect.py`) — onto `Record`; the defensive `isinstance` checks they no longer need go; each byte-identical output | A1 |
| A3 | Move `graph` (`topology_graph`, `run_graph`) and `replay`/`view_at`/`decisions_between` onto `Record`; defensive checks go | A1 |
| A4 | A frame whose schema version the reader does not support raises a typed error (kind + version); older shapes read through Struct defaults (test both) | A1 |
| A-contract | No `projections/` function takes `record: Any`; the flag-reading `load_envelopes` callers in projections are gone; `read_record`/`resolve_blobs` stays for external callers | A2, A3, A4 |

### Wave B — the manifest Struct (the one record change)

| Card | Scope | Depends on |
|---|---|---|
| B0 | Vocabulary proposal + version bump: `TopologyManifest` Struct with the initial-Producers field; the rationale-doc entry; this is the stated record addition | A1 |
| B1 | `Topology` supplies `TopologyManifest`; `Runtime._manifest` writes it (with the run's fields AND initial Producers); `Record.topology()` decodes it; `TopologyGraph` becomes that Struct; `topology_graph` stops inferring initial Producers from `__initial__`. Regenerate the golden master's 18 `ci_mode` records — they differ ONLY by the initial-Producers field; assert that diff and nothing else | B0, A3 |

### Wave C — SessionRecord and blob caps

| Card | Scope | Depends on |
|---|---|---|
| C1 | `SessionRecord(Record).turns()` (typed `Turn`); `turn_replies` (`vocabulary.py`), `slice_kind_matches` (`context_slice.py`), `turn_pairings` use it; byte-identical | A1 |
| C2 | Re-judge the `tool_loop`/`localize_elements` 16 KiB output caps on what they still do now that live Triggers receive the full payload; remove the stale "under the blob-offload threshold" comments (keep a cap only for a reason that still holds, stated) | A1 |

### Wave D — integration

| Card | Scope | Depends on |
|---|---|---|
| D1 | The observation contract: every `projections/` function takes `Record`; the golden master's records differ only by the initial-Producers field (asserted); `conformance --no-perf`; the substrate-ui dict readers (`substrate_boundary.py` exports built on `Record`, per SEQUENCE stage 10) still return the same dicts; both repos' suites | all |

## substrate-ui

SEQUENCE stage 10: `api.read_record` (44 uses), `api.attach`/`narrate`/`narration_summary`/`topology_graph`/`run_graph`/`first_divergence`/`trace_ancestry`/`explain_producer`, `read_last_envelope`, and server.py's record-summary code keep working because `substrate_boundary.py` exports dict readers built on `Record`. A paired substrate-ui card lands with any boundary-name change; the dict shape the front end reads is unchanged.

## Risks

The initial-Producers field is the only sanctioned record change — any OTHER record byte moving is a regression, caught by regenerating the golden master and asserting the diff is that field alone. `record.events()` resolving blobs by default while `read_record` keeps the flag is a split-behaviour window — the integrity raw path must be used where bytes-as-written matter (torn-tail, blob-integrity checks). Typed events depend on the lifecycle Structs from stage 3 being complete; A1 confirms `Event.from_envelope` covers every kind the projections read before removing the defensive parsing.

## Done when (sequence)

Nothing in `projections/` takes `record: Any`; every committed record differs only by the initial-Producers field; the golden master (regenerated) asserts that single diff; both repositories' checks pass.
