# Stage 8 (tools and ambient state) — requirements, round 2

2026-12-02. Round 2, correcting round 1 (`superseded/REQUIREMENTS-2026-12-02-stage8-tools.md`) against the verified plan review. Counts from the working tree at `bd381714`; each card re-takes its own list.

## 1. Inventory

### 1a. The tool argument and the wire format

`Tool` is a `NamedTuple` (`tools.py:167`), `run: Callable[[list[Any]], Any]`. The recorded `ToolCall.args` is a positional `list[Any]` (`__init__.py:90`; written at `__init__.py:244,261,289`; `ci_mode` record holds `args=[2,3]`). `parse_tool_call` (`tools.py:1103`) returns `_named_to_positional` output (`tools.py:1059`), with `None`-fill, the error sentinel `[{ARG_ERROR_KEY: ...}]` (`tools.py:1083`), or `[whole_dict]` for passthrough tools. Readers of the list: `__init__.py:326,595`, `session/__init__.py:1813`, `agency.py:150`, `cli.py:1049`, and substrate-ui `ToolCard.tsx:86-118,302`, `derive/inspector.ts:92,254`, `follow.ts:71`, `activity_files.ts:33`, `stream.ts:98`, `session_controller.ts:1933`.

DECISION (wire format): the record stays a positional list, byte-identical. The args Struct is the tool body's input only. `_named_to_positional` stays to build the recorded list; the body gets a Struct decoded from the same named dict. No vocabulary delta, no readers-before-writers, no TS cards — all of which round 1 missed by claiming a same-named Struct keeps the bytes (it encodes a named object, not a list).

Core suite (`full_suite`, `tools.py:773`): `read_file`, `read_image`, `fetch_url_image`, `list_dir`, `glob`, `grep`, `web_fetch`, `edit_file`, `write_file`, `bash`, `bash_output`, `bash_stop`, `bash_tasks`, plus CI `add`/`mul` (`tools.py:768` positional `Tool(` construction). Other `Tool(` sites: `delegate.py:403`, `session/skills.py` (make_skill_tool), `runs/hold.py` (make_run_tool) AND `runs/build.py:205`, `runs/review.py:185`, and `substrate_tools.py` makers (`:211,228,623,794,809,820,834`). Test and substrate-ui Python hold ~14 `Tool(` constructions; ~36 test files call `.run([...])`/`T._bash(...)`/`FULL_SUITE[...]`/`full_suite(`; `session/ci.py` uses `FULL_SUITE`/`CALCULATOR`. Removing the per-body positional unpacking rewrites these tests — owned by cards, not deferred.

The decode must reproduce today's coercions, each pinned by a test: `_as_bool` on the falsey spellings `"","false","0","no","off"` (`tools.py:201`, pinned `test_tool_loop_topology.py:312`); `positive_int(None)` meaning "use the default" (`tools.py:363`); `_named_to_positional`'s `None`-fill (`tools.py:1085`); unknown-key rejection (`tools.py:1077`, UI sprint 097, e.g. `grep(pattern=...)`); `add`/`mul` `int(a[0])` from a `"number"` schema (a float must behave as today). The Struct uses `strict=False` plus a `dec_hook`/`Annotated` for the custom bool and the None-as-default, and `forbid_unknown_fields=True`. A raw `msgspec.convert(strict=False)` does NOT match: it raises on `"no"`/`""`/`None`, drops unknown keys, and rejects floats — verified against msgspec 0.21.1.

### 1b. The ContextVars

`_BASH_PROGRESS_CTX` (`tools.py:142`), `_TOOL_CANCEL_HOOKS` (`tools.py:534`), kernel `_CURRENT_RUNTIME` (`__init__.py:162`). READERS, including the ones round 1 missed: `tools.py:636`; `delegate.py:278` (passes the hooks LIST into `_session_child`) and `:366` (re-reads for executor threads); `__init__.py:162`; `runs/hold.py:63-79` (`_caller_call_seq` reads BOTH `_CURRENT_RUNTIME` and `_BASH_PROGRESS_CTX` via lazy import), reached from `RunTable.start` via the build/review/run tools; `read_image` (`tools.py:251,304`) and `session/__init__.py:1087` read the record root via `current_record_root()`. `ToolContext` carries `runtime`, `record_root`, `call_id`, `report_progress`, `on_cancel`; the cancel path needs the hooks list for delegate, so `on_cancel` is a registrar AND the list is reachable — settled at the B2 card from the code. Threading `ctx` reaches `start_build`, `start_review`, `RunTable.start`, `make_run_topology`, not only the bodies.

SCOPE BOUNDARY: stage 8 removes the TOOL's reads of `_CURRENT_RUNTIME`; the kernel map `_ACTIVE_RUNTIMES_BY_RECORD_ROOT` (`runtime.py:102`) is orphaned (R4:492 assigned its removal to the Runtime work, not done; R4:798 gives it the session-service home) and is adopted by a Wave C card, not left unowned.

### 1c. The process-wide tables

`background.TABLE` (`background.py:283`) and `hold.TABLE` (`runs/hold.py:310`), read by `session_registry.py:1667`, `session/__init__.py:676,694`, and `make_run_tool` reads module `TABLE` directly (`hold.py:336`); `_CHANNELS` (`mcp_channel.py:66`), read by `handle_jsonrpc`/`deliver` from daemon HTTP threads (`server.py:5030`) with only a `session_id`; `_context_cache` (`transcript.py:68`), a process-wide Ollama `/api/show` TTL cache keyed by `(driver_class, model_tag)` — not session state; `_semaphores` (`rate_limit.py:104`, shared across wrappers with the same key, `_reset_semaphores_for_tests` at `:120`). Owners: the session service for `background`/`hold`/`_CHANNELS` (with a handle reachable from the daemon thread); a named driver-context cache object for `_context_cache`; a shared rate-limiter registry (not per-instance) for `_semaphores`. `_REGISTRY` (`kernel/topology.py:382`) is out (stage 12 / R4:798 CLI-values change).

## 2. Technique phases

Tool argument — Parallel Change: expand (`Tool` holds an args Struct; the decode produces both the recorded positional list and the body Struct); migrate (each tool family's bodies read the Struct, one card per family); contract (remove `_TOOL_SCHEMAS` and the per-body unpacking; schema from `msgspec.json.schema`; `_named_to_positional` STAYS). ToolContext — Introduce Parameter Object + Replace Query with Parameter. Tables — Encapsulate Variable then Move Field.

## 3. Vocabulary delta

None, AND the record is byte-identical — but only because the recorded `ToolCall.args` stays a positional list (§1a decision). `ToolContext`, the args Structs, and the tables are build-time or in-memory. Caveat: `ToolResult.error` text changes if a raw `ValidationError` surfaces (R4-silent); the decode maps it to today's `missing required argument(s): ...`/`ARG_ERROR_KEY` wording (`__init__.py:353`, `tools.py:1083`) so the recorded error bytes stay identical, OR the change is ratified — decided at the A-contract card, listed here so it is not missed.

## 4. Observation contract

Byte-identity sees only the calculator and the MCP path (the committed session record has no tool call — 2026-11-28 BLACKBOARD). So the contract adds: (1) a DETERMINISTIC per-tool table test, run once each side, feeding the same named-dict inputs — including `"no"`, `null`, unknown keys, under-specified calls, and the passthrough whole-dict — through old `parse_tool_call`+`run_tool` and the new path, comparing the `ToolCall.args` and `ToolResult` payload bytes; (2) a schema-equivalence assertion that each tool's emitted `parameters`/`inputSchema` (dereferenced, no `title`) equals today's `_TOOL_SCHEMAS` entry modulo `x-args-passthrough`, since `ollama_tools`/`mcp_channel.tool_list` feed the model; (3) the realmodel tool tests `test_realmodel_tool_{read,write,exec,network,comprehension}`, `test_realmodel_background_bash_103`, `_background_notice_104`, `test_realmodel_delegate_standing` (exec/background/delegate cover passthrough, bash, cancel, the ContextVar paths); (4) a replay check that an old list-shaped record still reads in `agency.py`, `cli.py`, and the TS readers; (5) `test_tool_progress`/`test_interrupt_e2e` for the progress and cancel hooks. Plus the golden master, the five characterization pins, the parked resume, `ci_local.sh 3.14`, `conformance --no-perf`, and substrate-ui build-table 1–16.

## 5. substrate-ui side

`substrate_boundary.py` imports `full_suite`/`Tool` (`:124`), `make_delegate` (`:112`), `make_skill_tool` (`:85`), `run_hold` (`:45`), `background.TABLE`/`TaskStatus` (`:109`), `handle_jsonrpc` (`:75`), `make_inspect_record`/`make_run_topology*` (`:115-122`); re-exports `TABLE` (`:182`). `server.py` uses `full_suite` (`:755`), `make_delegate` (`:963`), `make_skill_tool`, `run_hold.make_run_tool` (`:977`) and `run_hold.TABLE` (`:1074,1095,5619,5629,5633`), `_BG` (`:704,5569-5590`), reached through `app.registry` (`server.py:963-977`). Call signatures stay; the owned `background`/`hold`/`_CHANNELS` are exposed through the service handle; tests that patch `TABLE` take the owned object. A paired substrate-ui card per touched name.

## 6. Canonical homes

New: `Tool[Args]` and each args Struct (beside their bodies); `ToolContext` (`tool_loop/`); the session service's owned `background`/`hold`/`_CHANNELS`; the driver-context cache object; the shared rate-limiter registry. Retired (deprecation entries): `_TOOL_SCHEMAS`, the per-body positional unpacking, `_reset_semaphores_for_tests`, `_BASH_PROGRESS_CTX`, `_TOOL_CANCEL_HOOKS`, the tool's `_CURRENT_RUNTIME` read. KEPT: `_named_to_positional`, the `x-args-passthrough` schemas (record format), `required_params`/`ARG_ERROR_KEY` (recorded error text).

## 7. Consumers

`Tool[Args]` + the first args Struct land with `read_file`. `ToolContext` lands with `bash` (the `_BASH_PROGRESS_CTX` reader). The owned `background`/`hold` tables land with `session_registry.stop_owner` and `session_topology`'s end path (`session/__init__.py:676,694`). The orphan `_ACTIVE_RUNTIMES` adoption lands with `session_registry.py:1307`'s `find_active_runtime` caller. No type without its first real caller in the same card.
