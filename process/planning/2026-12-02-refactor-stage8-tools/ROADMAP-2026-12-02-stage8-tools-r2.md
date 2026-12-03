# Stage 8 (tools and ambient state) — roadmap, round 2

2026-12-02. Round 2, after a Sonnet plan review verified against the code. Round 1 (`superseded/ROADMAP-2026-12-02-stage8-tools.md`) rested on a wrong wire-format claim; this round corrects it. The patterns are the design paper r4 (§ "Tool arguments", § "Results and errors", § "ContextVars", § "Process-wide tables", § "Runtime"); the order and the substrate-ui effect are `SEQUENCE` stage 8.

## Why this epic

A tool's shape is stated in five places and decoded by hand. `Tool` is a `NamedTuple` (`tool_loop/tools.py:167`) whose `run` is `Callable[[list[Any]], Any]`. The model's tool call arrives as a named dict; `_named_to_positional` (`tools.py:1059`) maps it to a positional list with `None` filling gaps, and each body unpacks again. Eight schemas set `x-args-passthrough` to opt out (`substrate_tools.py` 96/107/276/658, `delegate.py:491`, `runs/build.py:172`, `runs/hold.py:323`, `runs/review.py:162`). `_TOOL_SCHEMAS` (`tools.py:881`) restates every parameter schema; `edit_file` coerces the falsey bool spellings by hand (`_as_bool`, `tools.py:201`).

Per-call state travels as ambient ContextVars: `_BASH_PROGRESS_CTX` (`tools.py:142`), `_TOOL_CANCEL_HOOKS` (`tools.py:534`), and the kernel's `_CURRENT_RUNTIME` the tool reads to find its runtime and its record root (`tool_loop/__init__.py:162`, `runs/hold.py:63-79`, `read_image` at `tools.py:251`). Module-level mutable tables carry session state off any owner: `background.TABLE` (`background.py:283`), `hold.TABLE` (`runs/hold.py:310`), `_CHANNELS` (`mcp_channel.py:66`), `_context_cache` (`transcript.py:68`), `_semaphores` (`rate_limit.py:104`).

## What this epic delivers, and the wire-format decision

One declaration per tool carries the name, the description, the JSON Schema, and the decoder: `class ReadFile(Struct, frozen=True)`, `read_file = Tool(ReadFile, run=_read_file, deterministic=True)`. `msgspec.json.schema(T)`, dereferenced to an inline object with no `title`, produces the parameter schema; the tool body reads typed fields from the Struct.

THE RECORD FORMAT IS UNCHANGED. The recorded `ToolCall.args` is a positional `list[Any]` (`__init__.py:90`; the committed `ci_mode` record holds `args=[2,3]`), read by the Python readers (`__init__.py:326,595`, `session/__init__.py:1813`, `agency.py:150`, `cli.py:1049`) and the substrate-ui front end (`ToolCard.tsx`, `derive/inspector.ts`, `follow.ts`, `activity_files.ts`, `stream.ts`, `session_controller.ts`). Committed records and the parked session hold list-shaped args. So the producer keeps recording the positional list, byte for byte: `_named_to_positional` stays, builds the recorded list from the model's named dict, and the tool body receives a Struct decoded from the same named dict. Two outputs from one named dict: the raw positional list for the record (unchanged), the typed Struct for the body. This keeps the golden master byte-identical, the front end untouched, and no vocabulary card, and it is why there is NO record change and NO TS work in this epic.

What stage 8 removes is narrower than round 1 said: `_TOOL_SCHEMAS` (replaced by `msgspec.json.schema` on each Struct), the per-body positional unpacking (bodies read the Struct), and the hand coercions (`_as_bool`, `positive_int(None)` defaulting) move into the Struct's `dec_hook`/`Annotated` types. `_named_to_positional` and the `x-args-passthrough` schemas stay as long as the record is a positional list; retiring them is a later, record-changing epic, out of scope here.

A `ToolContext` Struct — `runtime`, `record_root`, `call_id`, `report_progress`, `on_cancel` — passed as the body's second parameter replaces the ContextVars. `record_root` is on it because `read_image` and `hold.py` read the record root today; `ToolContext` carries it rather than each body deriving it from `ctx.runtime`.

Each process-wide table moves to the object that decides about it: the session service owns `background`, `hold`, `_CHANNELS`; `_context_cache` is a process-wide Ollama `/api/show` TTL cache, not session state, so it moves to an owner named at card time (a driver-context cache object), not "the session service"; `_semaphores` moves to a SHARED rate-limiter registry object passed to the wrappers, not onto each `RateLimitedResponder` (two wrappers for one model must share one gate, `rate_limit.py:100`).

## What lies outside this epic

`_named_to_positional`, the `x-args-passthrough` schemas, and the positional-list record format stay (retiring them changes the record — a separate epic). `_REGISTRY` (`kernel/topology.py:382`): R4:798 says "registries become values passed to the CLI"; that is the change, and the module move to `topologies/__init__.py` is stage 12 — stage 8 does not touch it. `_ACTIVE_RUNTIMES_BY_RECORD_ROOT`: R4 names it twice — R4:492 (§ Runtime) assigns the global-map/ContextVar removal to the Runtime work, and R4:796–798 (§ Process-wide tables) says the session service already holds the child handle. Stage 4 did not remove it and `session_registry.py:1307` still uses `find_active_runtime` for the descent-scope interrupt, so it is orphaned; stage 8 ADOPTS it, moving the map onto the session service that holds the handles (a card in Wave C), rather than leaving it unowned. The "Results and errors" tagged unions and the stderr event channel (R4 § "Record types and the stderr event channel") are OUT: `inspect_record`'s `{"ok": False}`-vs-raise shape (`substrate_tools.py:425`) would change recorded `ToolResult` bytes, so it belongs to a record-changing epic, not this behaviour-preserving one.

## Preconditions

Stages 5, 6, 7 complete (stage 7 closed 2026-12-02). Stage 8 changes every tool signature; session is the largest caller.

## Order of work

The args-Struct wave first (every body, the decode seam), `ToolContext` after (each body already typed), the table moves in parallel where files do not collide. `tools.py` is edited by most args and context cards, so those are serial, not parallel. A paired substrate-ui card lands with any substrate card that changes a name `substrate_boundary.py` imports.

## Risks

Every tool signature changes; a missed body is a run-time tool failure, caught only if the Struct seam is typed end to end AND a deterministic per-tool byte-comparison test runs old-path against new-path. The `dec_hook` must reproduce `_as_bool` (the falsey spellings), `positive_int(None)`-as-default, and the unknown-key rejection (`forbid_unknown_fields=True`, which `tools.py:1077` relies on to report `grep(pattern=...)`); each is pinned by an existing test. `msgspec.json.schema` output differs from `_TOOL_SCHEMAS` (it carries `$ref`/`$defs`/`title`); what Ollama and MCP are shown must stay equivalent, which a byte pin on records does not see — an explicit schema-equivalence assertion is required. `ToolResult.error` strings change under a raw `ValidationError`; the error text is either mapped to today's wording or ratified. The golden master is only the calculator and the MCP path (the committed session record has no tool call, per the 2026-11-28 BLACKBOARD note), so behaviour on `read_file`/`bash`/`edit_file`/`delegate` rests on the realmodel tool tests and the per-tool byte table, not on byte-identity alone.
