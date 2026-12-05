# Sprint 526 — split `substrate/session/` into the topology (under `topologies/session/`) and the service (at top-level `session/`) — corrects sprint 524

```yaml
---
id: 526
status: pending
phase: substrate-refactor-record (stage 12 correction — r4 target layout, properly applied)
pass_kind: architecture
depends_on: [524]
corrects: sprint-524-session-to-top-level.md (its card invented a "session is not a topology" citation absent from r4; sprint 524's move lifted the ENTIRE package, service + topology together; the project vocabulary v0.7 defines Topology as "a frozen, validated declaration built from the nine typed pieces" and session_topology(config) -> Topology satisfies that; design r4 §"Standard implementation" places session/ at top level but as the service; the topology side must sit under topologies/ like every other topology)
plan: user directive 2026-12-05 restating the dual classification (BOOTSTRAP Step 7): "session" names TWO things — the topology (Structs, vocabulary, Views, prompts, config, Producers, committed record) and the service (registry, runs/, delegate, bundles, naming, templates, workspace, mcp_channel, application_registry, opener). r4 §"Contents of `topologies/`" lists seven non-topology items; the session TOPOLOGY is not among them.
cross_repo: substrate + substrate-ui (substrate_boundary.py's 46 session-path tuples repoint per file; boundary contract counts preserved)
hard_rule_6_exception: YES — one atomic split, one concept, one commit per repo. Same precedent as cards 495, 500, 512, 513, 516, 519, 520, 521, 522, 524.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.
4. `process/BLACKBOARD.md`'s 2026-12-05 entries that record sprint 524's miscitation and this correction (the agent-resolved note recognizing the dual classification).

## Scope

Today `src/substrate/session/` holds 35 entries (files + directories). Per the project vocabulary (`session_topology` constructs a `Topology`) and the project's recorded decisions (BLACKBOARD: "many topologies, and one session topology ...", "the driven end of a turn is composed onto the one session topology", "new topologies start as a literal copy of session/"), session IS a topology. r4 §"Standard implementation" places a top-level `session/` in the package layout, but the matter the kit's BOOTSTRAP Step 7 flags as DUAL CLASSIFICATION applies: "session" names two different things sharing a word, and the split must be recorded, not silent.

**Split the 35 entries into two groups:**

### Group A — the TOPOLOGY, moves to `src/substrate/topologies/session/`

Files/dirs that build or belong to the session topology: event Structs, vocabulary, Views, Producers and their factories, prompts, config, committed records, and the topology constructor. Move each with `git mv`.

- `__init__.py` — holds `session_topology()` (the Topology constructor at line ~1014/1832), the main producer wiring, the re-exports of Structs. Move whole.
- `structs.py` — the 23+1 session event Structs.
- `vocabulary.py` — session vocabulary (SessionProducerKind, SessionTriggerId, enums, SESSION_KINDS, TURN_END_KINDS, LEGACY_SESSION_KINDS, Attachment, LanguagePairing, LanguageStream, RunOutcome, RunSession).
- `views.py` — Views.
- `ci.py` — CI session topology.
- `config.py` — SessionConfig.
- `context_slice.py` — context slice helper.
- `context_windows.py` — driver context lookup.
- `environment.py` — environment helpers.
- `handoff.py` — handoff Producer + helpers.
- `interrupt_fragment_producer.py` — Producer factory.
- `language_lines.py` — language line extractor.
- `language_producer.py` — language Producer.
- `language_view.py` — language View.
- `model_class.py` — model-class routing.
- `prompts/` — prompt-template files.
- `record.py` — SessionRecord read model.
- `records/` — committed records data.
- `roles.py` — role prompts.
- `run.py` — RunSpec, compose_run, first_message, write_report (sprint 506 moved these from runs/run.py here; compose_run is used inside session_topology's run branch, so it stays topology-side; the runs/ SERVICE imports RunSpec downward).
- `session_prompt_producer.py` — Producer.
- `skills.py` + `skills/` — skills fragment producer and templates.
- `transcript.py` — transcript renderer.
- `turn.py` — Phase enum + TurnState (if present).

### Group B — the SERVICE, stays at `src/substrate/session/`

Files/dirs that operate sessions: the registry, delegate tool, run operations, bundle loader, name validator, template interpolator, git workspace, MCP channels, application registry (TOML parser), and the opener. Do NOT move these; they stay at `substrate/session/` and the top-level `session/` package renames itself in `__init__.py`/`__all__` to describe its role as the session SERVICE.

- `registry.py` — SessionRegistry, SessionManifest, SessionStatus.
- `delegate.py` — the delegate tool implementation.
- `runs/` — build.py, review.py, hold.py, review_styles/, __init__.py (the build/review/hold operations).
- `bundles.py` + `bundles/` (fixture data).
- `naming.py`.
- `templates/` + `templates/*`.
- `workspace.py` (the git utility).
- `mcp_channel.py`.
- `application_registry.py` (TOML parser moved in sprint 518).
- `pair_coding_composite.py` (the opener moved in sprint 518).

The service's new top-level `__init__.py` holds a docstring explicitly naming it the session SERVICE and re-exporting the names the daemon and substrate-ui use: `SessionRegistry`, `SessionManifest`, `SessionStatus`, `make_delegate`, the runs operations, `load_bundle`, template interpolator, `ensure_repository`, `make_worktree`, `McpChannels`, `load_manifests`, `spec_to_wire`, `pair_coding_application`. Read today's `__init__.py` to see what is already re-exported and preserve the public surface.

### The split's internal cross-imports

After the split, the SERVICE depends on the TOPOLOGY (it runs the topology). Imports:
- Service files (registry.py, runs/*.py, delegate.py, bundles.py, etc.) that reach into topology pieces (session_topology, Structs, SessionConfig) will import them from `substrate.topologies.session`. Example: `runs/build.py` imports `from ..topologies.session import session_topology, SessionConfig`.
- Topology files MUST NOT import service files at module level. The topology's Producers can carry callbacks/parameters the service injects at runtime (session_topology already takes `runs: RunTable | None` via TYPE_CHECKING; keep that). If a topology file today imports service code at module level, it was an upward-pointing edge that's about to become a cross-package edge — find it and move it to function-local OR invert the dependency.

### Convert every moved file's own imports

Each moved file was at `src/substrate/session/*.py` and is now at `src/substrate/topologies/session/*.py`. Depth adjustments:
- `from ..X` → `from ...X` (one more dot up — topologies/session/ is one package deeper than session/).
- `from .X` within the moved file → stays `from .X` (intra-topology).
- `from ..session.Y` (self-reference, if any) → `from .Y` (intra-topology; Y moved too) OR `from ...session.Y` (if Y is a service file).
- `from ..topologies.X` → `from ..X` (one less dot — topologies/session/ is inside topologies/).
- Live-grep each moved file top-to-bottom and recompute every multi-dot import.

### Repoint external importers

Every `from substrate.session.X import Y` and `from substrate.session import Y` splits per file:
- If X is a topology file (Group A list) → `from substrate.topologies.session.X import Y`.
- If X is a service file (Group B list) → stays `from substrate.session.X import Y`.
- If Y is re-exported from `substrate.session.__init__` AND is a TOPOLOGY name (e.g. `SessionStarted`, `UserMessage`, `session_topology`) → `from substrate.topologies.session import Y`.
- If Y is re-exported from `substrate.session.__init__` AND is a SERVICE name (e.g. `SessionRegistry`, `make_delegate`, `load_bundle`) → stays `from substrate.session import Y`.

Live-grep `grep -rnE 'from substrate\.session|from \.session|from \.\.session' src/ tests/ scripts/ ../substrate-ui/` and classify each match.

### Update `pyproject.toml`

- Main `layers` contract: `substrate.session` stays at its current position (above topologies — it's the service and imports the topology). Line stays: `substrate.cli`, `substrate.app`, `substrate.assay | substrate.conformance`, **`substrate.session`**, `substrate.topologies | substrate.reference`, …
- Main `ignore_imports`: the lazy `substrate.api -> substrate.session.bundles` entry stays — bundles is a service file, still at `substrate.session.bundles`.
- Intra-topologies contract: add `session` back to the layer list. Current is `applications, tool_loop`. New: `applications, session, tool_loop`. Rename the contract back to `"topologies: session > tool_loop (applications on top)"`.
- Intra-topologies `ignore_imports`: restore the two function-local exceptions that were there before sprint 524:
  - `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry` — WAIT: `session.registry` is now the SERVICE (at `substrate.session.registry`), not the topology. The exception rename to `substrate.topologies.tool_loop.substrate_tools -> substrate.session.registry` — that's the correct form because registry lives in the service.
  - `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.bundled` — stays (bundled is still under topologies).

### Update `tests/substrate_ui_boundary_names.py`

Every `("substrate.session.X", "Y")` splits by whether X is topology (A) or service (B):
- Topology → `("substrate.topologies.session.X", "Y")`.
- Service → stays.
- Topology-name re-export from `__init__` → `("substrate.topologies.session", "Y")`.
- Service-name re-export → stays.

Read the file in full, classify each of the ~46 tuples that currently point at `substrate.session.X`, and repoint accordingly. Preserve the 103-name, 31-path counts.

### substrate-ui — `../substrate-ui/substrate_boundary.py`

Live-grep each `substrate.session.X` import and classify per Group A / Group B.

### DO NOT TOUCH

- Any file in `substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — installed snapshot.
- Any `web/vm/signals/*.json` — vocabulary data.
- `tests/golden/*/events-*.jsonl` — record fixtures (wire kinds are Struct class names and stay byte-identical after the move).
- The `substrate.api` lazy `__getattr__` — it already points at `substrate.session.bundles` which is the service and stays. No edit.

Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log naming this card as a hard-rule-6 atomic exception correcting sprint 524.

## Invariant

After your changes:
- `test -d src/substrate/topologies/session && test -d src/substrate/session`.
- Group A files/dirs exist under `src/substrate/topologies/session/`; Group B files/dirs stay at `src/substrate/session/`.
- `grep -rnE 'from substrate\.session import.*(SessionStarted|UserMessage|session_topology|SessionConfig|FileWritten|TopologyRunStarted|TopologyRunEnded)|from substrate\.topologies\.session\.(registry|delegate|bundles|workspace|naming|application_registry|pair_coding_composite|mcp_channel|runs)' src/ tests/ scripts/ ../substrate-ui/substrate_boundary.py` returns NOTHING (classifications wrong on either side).
- `lint-imports` passes with 3 kept, 0 broken. Intra-topologies contract names `applications, session, tool_loop`.
- `tests/test_substrate_ui_boundary_contract.py` passes with 103/31 unchanged.
- Every record on disk byte-identical.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

Substrate side:
- `python -c "from substrate.topologies.session import session_topology, SessionStarted, UserMessage; from substrate.session import SessionRegistry, make_delegate; print('split ok')"`.
- `python -m pytest tests/session/ tests/test_substrate_ui_boundary_contract.py tests/record/test_golden_master_18_360.py -q`.
- `python -m pytest -m "not realmodel" -q` — 0 failures.
- `substrate conformance --no-perf` — 15/0/1/1.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.

Substrate-ui side (paired worktree):
- `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q`.

## Done

The session topology lives at `substrate/topologies/session/`; the session service lives at `substrate/session/`; every importer in both repos reaches its correct target; the layer contracts reflect the split; both repos' suites green; the boundary pin counts 103/31 preserved.

## Notes

- Commit substrate first with `session: split topology (back to topologies/session/) from service (at substrate/session/) — corrects sprint 524 (sprint 526)`. Commit substrate-ui second with `substrate: session topology/service split (substrate-ui follow-on for sprint 526)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit each repo before returning; every gate exit 0 before returning; never report "running in background" and yield.
- If a topology file currently imports a service file at module level, flag it — that edge was wrong-direction in sprint 524's state and needs inversion (lift to function-local or move the depended-on type).
- If `lint-imports` flags a broken contract, STOP and name the broken edge. Do not weaken the contract to pass.

## Supervisor report shape

One paragraph: both commit SHAs; the invariant greps; the `split ok` one-liner; boundary contract 103/31 unchanged; the gate tally for both repos; any file touched beyond the card's list with its reason; any file whose topology-vs-service classification turned out to be ambiguous — report what you did and the ground for it.
