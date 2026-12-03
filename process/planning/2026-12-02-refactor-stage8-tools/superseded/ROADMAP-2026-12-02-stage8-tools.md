# Stage 8 (tools and ambient state) — roadmap

2026-12-02. Step 1 of the epic, per `RESEARCH-2026-11-09-refactor-breakdown-workflow.md`. The patterns and forms are in the design paper r4 (§ "Tool arguments", § "Results and errors", § "ContextVars", § "Process-wide tables"); the order and the substrate-ui effect are in `SEQUENCE-2026-11-09-substrate-refactor.md` stage 8. This document frames the epic; the requirements research and the breakdown follow.

## Why this epic

A tool's shape is stated in five places and decoded by hand. `Tool` is a `NamedTuple` whose `run` is `Callable[[list[Any]], Any]` (`tool_loop/tools.py:167`). The model's tool call arrives as a named dict; `_named_to_positional` maps it to a positional list with `None` filling the gaps (`tools.py:879`), and each body unpacks again as `a[1] if len(a) > 1 else None`. Eight tools set `x-args-passthrough` to opt out of the round trip (`tools.py:1046`). `_TOOL_SCHEMAS` (`tools.py:881`) restates every tool's parameter schema beside the name constants, the suite keys, and the description strings. `edit` coerces `"false"` by hand.

Per-call state travels as ambient ContextVars: `_BASH_PROGRESS_CTX` (`tools.py:142`), `_TOOL_CANCEL_HOOKS` (`tools.py:534`), and the kernel's `_CURRENT_RUNTIME` the tool reads to find its runtime (`tool_loop/__init__.py:160`). The tool producer sets two of them by hand around each call (`__init__.py:419,424`), and a test sets one in a thread. A dependency reached through a global is visible only on reading the body.

Module-level mutable tables carry session state off any owner: `background.TABLE = TaskTable()` (`background.py:283`) and `hold.TABLE = RunTable()` (`runs/hold.py:310`), read by `session_registry.py:1667` and `session/__init__.py:694`; `_CHANNELS` (`session/mcp_channel.py:66`); `_context_cache` (`session/transcript.py:68`); and `_semaphores` in the rate limiter (`adapters/rate_limit.py:104`). Tests reach them with `hold.TABLE = table` under try/finally and `_reset_semaphores_for_tests()`.

## What this epic delivers

One declaration per tool carries the name, the description, the JSON Schema, and the decoder: `class ReadFile(Struct, frozen=True)` with `read_file = Tool(ReadFile, run=_read_file, deterministic=True)`. `msgspec.json.schema(T)` produces the schema; `msgspec.convert({...}, T, strict=False)` decodes the model's named dict and coerces `"false"` to `False`, with a path-bearing `ValidationError`. The five restatements, `_named_to_positional`, the `x-args-passthrough` flag, and `_TOOL_SCHEMAS` go away. Recorded tool-call and tool-result bytes stay the same, because a Struct with the same field names encodes to the same JSON.

A `ToolContext` Struct passed as the tool body's second parameter replaces the ContextVars: `def run(args: ReadFile, ctx: ToolContext) -> str`, carrying `runtime`, `call_id`, `report_progress`, `on_cancel`. The tool producer builds it once per call instead of setting ContextVars by hand.

Each process-wide table moves to the object that decides about it. The session service owns the session tables (`background`, `hold`, `_CHANNELS`, `_context_cache`) and hands them to what needs them; the rate limiter owns its `_semaphores`. The module globals and the test-only reset helpers go.

## What lies outside this epic

`_REGISTRY`, the bundled-topology registry (`kernel/topology.py:382`), moves to `topologies/__init__.py` at stage 12 (module organization). `_ACTIVE_RUNTIMES_BY_RECORD_ROOT` and the `_CURRENT_RUNTIME` ContextVar on the kernel side (`kernel/runtime.py:102`) are the kernel's global runtime map; the design assigns their removal to the Runtime work, and whether any of it remains after stage 4 is a requirements-research question, not assumed here. `api.py`/`app.py` and the import paths are stage 12. The result-and-error tagged unions (§ "Results and errors") are taken only where they touch a tool's own two-failure-path shape; the broader union work is its own change.

## Preconditions

Stages 5 (topology conversion, `tool_loop` converted), 6 (model interface, one `respond`), and 7 (session on the new forms) are complete — stage 7 closed 2026-12-02 (BLACKBOARD). Stage 8 changes every tool signature at once, and session is the largest caller, so it follows the session stage.

## Technical decisions

Parallel Change for the tool argument: `Tool` accepts an argument Struct or the old list (expand); each tool migrates (migrate); the list path, `_named_to_positional`, the passthrough flag, and `_TOOL_SCHEMAS` are removed (contract). Introduce Parameter Object and Replace Query with Parameter for `ToolContext`: `Tool.run` gains the context object by Parallel Change, each tool moves over, the ContextVars go. Encapsulate Variable then Move Field for the tables: every use goes through one function first, then the field moves onto the owning object, and a caller that reached the table directly takes it as a parameter.

## Order of work

The tool-argument Struct comes first and is the largest wave: it changes every tool body and the decode seam, and the model wire format must still decode. `ToolContext` follows, because it also changes every tool body and is cleaner to land once each body already takes a typed args Struct. The table moves come last and are independent of the first two. A paired substrate-ui card lands with any substrate card that changes a name `substrate_boundary.py` imports (`full_suite`, `make_delegate`, `make_skill_tool`, `run_hold`, `background.TABLE`, `Tool`).

## Risks

Every tool signature changes at once; a missed body is a run-time tool failure, not a type error, unless the Struct seam is typed end to end. The model's named-dict tool call must decode to the same positional behaviour the tests pin, including the `"false"` coercion and the passthrough tools' whole-dict argument. The recorded `ToolCall`/`ToolResult` bytes must stay byte-identical (the golden master and the characterization pins guard this). The session owns the background and hold tables that a quit drains; moving them must keep the quit-time drain and the parked-session resume working.
