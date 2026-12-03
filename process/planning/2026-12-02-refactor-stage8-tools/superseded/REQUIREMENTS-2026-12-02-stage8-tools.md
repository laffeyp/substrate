# Stage 8 (tools and ambient state) — requirements

2026-12-02. Step 2 of the epic, the research from the code, per `RESEARCH-2026-11-09-refactor-breakdown-workflow.md` § "The research each epic needs". Counts are taken from the working tree at `8250cd17` (substrate) / `b78bc87` (substrate-ui); each card re-takes its own exact file list when it is written. The seven research items follow.

## 1. Inventory

### 1a. The tool argument

`Tool` is a `NamedTuple` (`tool_loop/tools.py:167`) with `run: Callable[[list[Any]], Any]` (`:171`). The model's named-dict tool call reaches it through `_named_to_positional` (`tools.py:879`), which maps names to positions with `None` filling gaps; `_TOOL_SCHEMAS` (`tools.py:881`) restates every tool's parameter schema; `x-args-passthrough` (`tools.py:1046`) makes eight tools take the whole named dict as one positional element; `edit_file` coerces `"false"` by hand.

The core suite (`full_suite`, `tools.py:773`) builds a dict of these tools: `read_file`, `read_image`, `fetch_url_image`, `list_dir`, `glob`, `grep`, `web_fetch`, `edit_file`, `write_file`, `bash`, `bash_output`, `bash_stop`, `bash_tasks`, and the CI demo `add`/`mul`. Each body is `def _name(root, a: list[Any])` or `def _name(a: list[Any])`. Beyond the suite: `make_delegate` (`delegate.py:403`), `make_skill_tool` (`session/skills.py`), `run_hold.make_run_tool` (`runs/hold.py`), and the makers in `substrate_tools.py` (`:211,228,623,794,809,820,834`). The target per tool is a frozen args `Struct`, `Tool(ReadFile, run=_read_file, deterministic=True)`, `msgspec.json.schema(T)` for the schema and `msgspec.convert(..., T, strict=False)` for the decode. Count to re-take at card time: every `Tool(` construction and every `*(a: list[Any])` body.

### 1b. The ContextVars

Three: `_BASH_PROGRESS_CTX` (`tools.py:142`), `_TOOL_CANCEL_HOOKS` (`tools.py:534`), and the kernel's `_CURRENT_RUNTIME` the tool reads to find its runtime (`tool_loop/__init__.py:160`, `kernel/runtime.py`). The tool producer sets `_BASH_PROGRESS_CTX` and `_TOOL_CANCEL_HOOKS` by hand around each call (`__init__.py:419,424,435,436`); readers are `tools.py:636`, `delegate.py:278,366`, `__init__.py:162`. The target is a `ToolContext` Struct — `runtime`, `call_id`, `report_progress`, `on_cancel` — passed as the body's second parameter. SCOPE BOUNDARY: stage 8 removes the TOOL's read of `_CURRENT_RUNTIME` by giving `ToolContext.runtime`; the kernel's own `_CURRENT_RUNTIME`/`_ACTIVE_RUNTIMES_BY_RECORD_ROOT` map (`kernel/runtime.py:102,335,396`) is the Runtime work the design assigns to the kernel stage, and whether any of it survived stage 4 is checked at card time, not removed here unless the inventory shows the tool was its only reader.

### 1c. The process-wide tables

`background.TABLE = TaskTable()` (`background.py:283`) and `hold.TABLE = RunTable()` (`runs/hold.py:310`), read by `session_registry.py:1667` (`hold.TABLE.stop_owner`) and `session/__init__.py:694` (`_hold.TABLE.drain_ended`); `_CHANNELS` (`session/mcp_channel.py:66`); `_context_cache` (`session/transcript.py:68`); `_semaphores` (`adapters/rate_limit.py:104`, with `_reset_semaphores_for_tests` at `:120`). Target: the session service owns the session tables and hands them to callers; the rate limiter owns its semaphores; the module globals and the test-reset helpers go. `_REGISTRY` (`kernel/topology.py:382`) is the bundled-topology registry and is stage 12, out of scope.

## 2. Technique phases

- **Tool argument — Parallel Change.** Expand: `Tool` accepts an args Struct or the old list, both decoding to the same body input. Migrate: each tool gains its Struct and its body reads fields. Contract: remove the list path, `_named_to_positional`, the `x-args-passthrough` flag, `_TOOL_SCHEMAS`, the hand coercion. Each phase is a wave; the migrate wave is a chain of cards grouped by tool family (read/list/glob/grep; edit/write; bash family; web/image; delegate/skill/run; add/mul).
- **ToolContext — Introduce Parameter Object + Replace Query with Parameter.** `Tool.run` gains the context object (expand), each tool moves over (migrate), the ContextVars go (contract).
- **Tables — Encapsulate Variable then Move Field.** Each table's uses go through one accessor first; the field moves onto the owning object (session service, rate limiter); a direct reader takes it as a parameter; the global and the test-reset helper go.

## 3. Vocabulary delta

None. A tool's args Struct with the same field names encodes to the same `ToolCall` payload; the `ToolResult` payload is unchanged; `ToolContext`, the args Structs, and the tables are build-time or in-memory, never on the wire. No typed proposal, no version bump, no deprecation entry. The golden master and the characterization pins stay byte-identical, as in stage 7's structural waves.

## 4. Observation contract

The comparator over every committed record (golden master byte-identity; the tool-bearing `ci_mode` and the MCP characterization pins exercise the tool path); the five frame-stream characterization pins that embed the topology manifest regenerate only if a producer schema changes, which a same-named args Struct must not cause; the parked-session fixture resumes; `scripts/ci_local.sh 3.14` with the realmodel tool suite (`test_realmodel_tool_read`/`_spawn`/`_write`, which drive real tool calls); `substrate conformance --no-perf`; and substrate-ui's build-table 1–16, the packaged-app tool paths included. A tool whose decode changed behaviour shows as a realmodel-tool failure or a pin divergence, not a type error — so the args-Struct seam is typed end to end and the realmodel tool tests run at each migrate card's close.

## 5. substrate-ui side

`substrate_boundary.py` imports `full_suite` and `Tool` (`:124`), `make_delegate` (`:112`), `make_skill_tool` (`:85`), `run_hold` (`:45`), and `background.TABLE`/`TaskStatus` (`:109`); `server.py` calls `full_suite(workspace, owner=session_id)` (`:755`), `make_delegate` (`:963`), `make_skill_tool`, `run_hold.make_run_tool` (`:977`), and the background table through `_BG` (`:704`). Per the sequence, those call signatures stay; `substrate_boundary.py` exposes the now-owned `background` and `run_hold` tables, and tests that patch `TABLE` take an owned object. Each substrate card that changes one of these names pairs with a `substrate_boundary.py` card, tested in the worktree pair.

## 6. Canonical homes

New rows for `WORKING_AGREEMENT.md`: `Tool[Args]` and each tool's args Struct (tools' own modules, beside their bodies); `ToolContext` (`tool_loop/` or `tools/` per stage 12's target); the `background` and `hold` tables' new owner (the session service); the rate limiter's semaphores (the limiter object). Retired: `_named_to_positional`, `_TOOL_SCHEMAS`, `x-args-passthrough`, `_reset_semaphores_for_tests`, and the three ContextVars (deprecation entries, not silent removals).

## 7. Consumers

Each new type names its production consumer in the same card. `Tool[Args]` and the first args Struct land with `read_file` migrated to them. `ToolContext` lands with the first tool body that takes it (`bash`, the `_BASH_PROGRESS_CTX` reader). The owned `background`/`hold` tables land with the session service method that drains them at quit (`session_registry.stop_owner`, `session_topology`'s end path). No type is added without its first real caller in the same card.
