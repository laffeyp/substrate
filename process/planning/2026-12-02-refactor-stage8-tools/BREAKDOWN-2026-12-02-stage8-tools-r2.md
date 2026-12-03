# Stage 8 (tools and ambient state) — breakdown, round 2

2026-12-02. Round 2, following `REQUIREMENTS-...-r2.md`. Corrects round 1 (`superseded/`): the record stays a positional list; A5 splits; the missed callers and the per-tool byte test are carded; table owners are named. substrate numbers follow 431; substrate-ui follows its last.

## Wave A — the tool argument (Parallel Change; record unchanged)

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| A0a | `Tool[Args]`: `Tool` carries an args `Struct` type; the decode seam produces BOTH the recorded positional list (`_named_to_positional`, unchanged) AND a body Struct via `msgspec.convert(strict=False)` with a `dec_hook`/`Annotated` reproducing `_as_bool`, `positive_int(None)`-as-default and `forbid_unknown_fields=True`; `msgspec.json.schema` dereferenced (no `title`) replaces `_TOOL_SCHEMAS` lookup. No body migrated yet. | `tool_loop/tools.py` | 5 | — |
| A0b | The behaviour-preservation harness: a deterministic per-tool table feeding named-dict inputs (incl. `"no"`, `null`, unknown keys, under-specified, passthrough whole-dict) through old `parse_tool_call`+`run_tool` and the new path, asserting equal `ToolCall.args` and `ToolResult` bytes; plus a schema-equivalence assertion vs `_TOOL_SCHEMAS` modulo passthrough | `tests/` (new) | 3 | A0a |
| A1 | Migrate `read_file`, `read_image`, `fetch_url_image`, `list_dir`, `glob`, `grep` to read their args Struct | `tool_loop/tools.py` | 3 | A0b |
| A2 | Migrate `edit_file`, `write_file`; `edit_file`'s `_as_bool` becomes the Struct's bool `dec_hook` (the falsey spellings test stays green) | `tool_loop/tools.py` | 3 | A0b |
| A3 | Migrate the bash family: `bash`, `bash_output`, `bash_stop`, `bash_tasks` | `tool_loop/tools.py` | 3 | A0b |
| A4 | Migrate `web_fetch`, `add`, `mul` (float behaviour preserved) | `tool_loop/tools.py` | 2 | A0b |
| A5a | Migrate `make_delegate` | `delegate.py` | 3 | A0b |
| A5b | Migrate `make_skill_tool` | `session/skills.py` | 2 | A0b |
| A5c | Migrate the run/build/review tools (`make_run_tool`, `start_build`, `start_review` Tool sites) | `runs/hold.py`, `runs/build.py`, `runs/review.py` (chain) | 5 | A0b |
| A5d | Migrate the `substrate_tools` makers (7) | `substrate_tools.py` | 3 | A0b |
| A-tests | Rewrite the ~36 test files that call `.run([...])`/`FULL_SUITE[...]`/`T._bash(...)` onto the Struct form (chain by test area) | `tests/` | 5 | A1–A5 |
| A-contract | Remove `_TOOL_SCHEMAS` and the per-body positional unpacking; keep `_named_to_positional` and the `x-args-passthrough` schemas (record format); the MCP path at `session/__init__.py:949,1004` keeps working; decide and implement the `ToolResult.error` text (map to today's wording to keep recorded bytes, or ratify) | `tool_loop/tools.py`, `session/__init__.py` | 5 | A1–A5d, A-tests |
| A-ui | `substrate_boundary.py` re-exports `Tool`/`full_suite` under the same names (signatures unchanged); any substrate-ui Python `Tool(` construction moves to the keyword form | `substrate-ui/substrate_boundary.py`, affected tests | 2 | A-contract |

## Wave B — ToolContext

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| B0a | `ToolContext` Struct (`runtime`, `record_root`, `call_id`, `report_progress`, `on_cancel`) | `tool_loop/tools.py` | 2 | A-contract |
| B0b | `Tool.run` gains `ctx` as the second parameter; the producer builds `ToolContext` once per call in place of the by-hand ContextVar set/reset | `tool_loop/__init__.py` | 3 | B0a |
| B1 | `bash` reads `ctx` for progress instead of `_BASH_PROGRESS_CTX` | `tool_loop/tools.py` | 2 | B0b |
| B2 | The cancel path reads `ctx.on_cancel`/the hooks list instead of `_TOOL_CANCEL_HOOKS`; `delegate.py:278,366` move over (the signature decision for the hooks list made from the code here) | `tool_loop/tools.py`, `tool_loop/delegate.py` | 3 | B0b |
| B3 | `read_image`, `_caller_call_seq` (`runs/hold.py:63-79`) and `session/__init__.py:1087` read `ctx.record_root`/`ctx.runtime` instead of `_CURRENT_RUNTIME`/`current_record_root()`; thread `ctx` through `RunTable.start`, `start_build`, `start_review` | `tool_loop/tools.py`, `runs/hold.py`, `runs/build.py`, `runs/review.py`, `session/__init__.py` (chain) | 5 | B0b |
| B-contract | Remove `_BASH_PROGRESS_CTX`, `_TOOL_CANCEL_HOOKS`, and the tool's read of `_CURRENT_RUNTIME` (deprecation entries) | `tool_loop/tools.py`, `tool_loop/__init__.py` | 3 | B1–B3 |

## Wave C — process-wide tables (Encapsulate Variable, Move Field)

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| C1 | `background.TABLE` and `hold.TABLE` move onto the session service; `session_registry.stop_owner`, `session/__init__.py:676,694` and `make_run_tool` (`hold.py:336`) take the owned objects; the test-reset pattern takes an owned object | `tool_loop/background.py`, `runs/hold.py`, `session_registry.py`, `session/__init__.py` | 5 | — |
| C2 | `_CHANNELS` moves onto the session service with a handle reachable from the daemon HTTP thread (`handle_jsonrpc`/`deliver`) | `session/mcp_channel.py`, `session_registry.py` | 3 | — |
| C3 | `_context_cache` moves onto a named process-wide driver-context cache object (it is an Ollama `/api/show` TTL cache, not session state) | `session/transcript.py` | 2 | — |
| C4 | `_semaphores` moves onto a SHARED rate-limiter registry object passed to the wrappers (one gate per key preserved); `_reset_semaphores_for_tests` goes | `adapters/rate_limit.py` | 3 | — |
| C5 | Adopt the orphan `_ACTIVE_RUNTIMES_BY_RECORD_ROOT` onto the session service that holds child handles; `session_registry.py:1307`'s `find_active_runtime` caller moves | `kernel/runtime.py`, `session_registry.py` | 3 | C1 |
| C-ui | `substrate_boundary.py` exposes the owned `background`/`hold`/`_CHANNELS` through the service handle (reached via `app.registry`); `server.py`'s `run_hold.TABLE` and `_BG` uses and `handle_jsonrpc` resolve; the two patch tests take the owned object | `substrate-ui/substrate_boundary.py`, `server.py`, the patch tests | 3 | C1, C2 |

## Wave D — integration

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| D1 | The epic's observation contract: the per-tool byte table (A0b) re-run, the schema-equivalence assertion, the realmodel tool suite (`read/write/exec/network/comprehension/background/delegate`), the replay check for old list-shaped records in `agency.py`/`cli.py`/TS readers, the progress/interrupt tests, the golden master, the five characterization pins, the parked resume, `ci_local.sh 3.14`, `conformance --no-perf`, substrate-ui build-table 1–16 | a check card, no source | 3 | all |

## Ordering

`tools.py` is edited by A0a, A1–A4, A-contract, B0a, B1, B2, B-contract — serial, not parallel. A5c/B3 both edit `runs/hold.py`, and C1/C5 edit `session_registry.py`, so A→B→C on those files is serial; C3/C4 are independent and parallel. A before B. No card over 5 points; A5c and C1 sit at 5 and split if the code at card-writing time puts them over two files or one concept.

## Done when (sequence)

No tool body takes a positional list (the record still does); no module-level mutable table remains in `session`, `tools`, `runs`, and the orphan kernel runtime map is owned; the parked-session fixture resumes; the per-tool byte table and both repositories' checks pass.
