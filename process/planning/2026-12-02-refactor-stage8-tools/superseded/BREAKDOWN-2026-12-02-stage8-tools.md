# Stage 8 (tools and ambient state) — breakdown

2026-12-02. Step 3 of the method, following `REQUIREMENTS-2026-12-02-stage8-tools.md`. Each item is a card at two files and one concept, or a chain where one concept spans more; points of 1, 2, 3, 5 or 8, anything above 5 split. Order: the shared contract first (Wave 0 carry), readers/bodies migrated in a chain, the old path removed last; a real check closes the epic. A paired substrate-ui card sits beside each substrate card that changes a name `substrate_boundary.py` imports. substrate numbers follow the last kernel card (430 → 431); substrate-ui follows its last.

## Wave A — the tool argument (Parallel Change)

Introduce Parameter Object on `Tool`, then migrate each tool, then remove the list path. The expand card is the Wave 0 carry: the shared `Tool[Args]` contract and the decode seam every later card reads.

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| A0 | `Tool[Args]`: `Tool` carries an args `Struct` type; the decode seam accepts the model's named dict via `msgspec.convert(..., strict=False)` OR the old positional list (expand); `read_file` is its first consumer (`ReadFile` Struct, body reads fields). `msgspec.json.schema` gives the schema. | `tool_loop/tools.py` | 5 | — |
| A1 | Migrate the read family: `read_image`, `fetch_url_image`, `list_dir`, `glob`, `grep` — each gets its args Struct, body reads fields | `tool_loop/tools.py` | 3 | A0 |
| A2 | Migrate `edit_file`, `write_file`; `edit_file`'s `"false"` hand-coercion becomes `strict=False` decode | `tool_loop/tools.py` | 3 | A0 |
| A3 | Migrate the bash family: `bash`, `bash_output`, `bash_stop`, `bash_tasks` | `tool_loop/tools.py` | 3 | A0 |
| A4 | Migrate `web_fetch`, and the CI demo `add`/`mul` | `tool_loop/tools.py` | 2 | A0 |
| A5 | Migrate `make_delegate`, `make_skill_tool`, `run_hold.make_run_tool`, and the `substrate_tools` makers | `delegate.py`, `session/skills.py`, `runs/hold.py`, `substrate_tools.py` (chain, one per card) | 5 | A0 |
| A-contract | Remove the positional-list path, `_named_to_positional`, the `x-args-passthrough` flag, `_TOOL_SCHEMAS`; the schema is `msgspec.json.schema` on each tool's Struct | `tool_loop/tools.py` | 3 | A1–A5 |
| A-ui | `substrate_boundary.py` re-exports `Tool`/`full_suite` under the same names; a double that constructs a `Tool` by hand (if any) moves to the Struct form | `substrate-ui/substrate_boundary.py`, the affected substrate-ui tests | 2 | A-contract |

## Wave B — ToolContext (Introduce Parameter Object, Replace Query with Parameter)

The ambient ContextVars become one `ToolContext` the producer builds per call. Lands after Wave A, since each body already takes a typed args Struct.

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| B0 | `ToolContext` Struct (`runtime`, `call_id`, `report_progress`, `on_cancel`); `Tool.run` gains it as the second parameter (expand); the producer builds it once per call; bodies that ignore it are unchanged | `tool_loop/tools.py`, `tool_loop/__init__.py` | 5 | A-contract |
| B1 | `bash` reads `ctx` for progress instead of `_BASH_PROGRESS_CTX` | `tool_loop/tools.py` | 2 | B0 |
| B2 | The cancel path reads `ctx.on_cancel` instead of `_TOOL_CANCEL_HOOKS`; `delegate.py` moves over | `tool_loop/tools.py`, `tool_loop/delegate.py` | 3 | B0 |
| B3 | The runtime-needing body reads `ctx.runtime` instead of the `_CURRENT_RUNTIME` ContextVar | `tool_loop/__init__.py` | 2 | B0 |
| B-contract | Remove `_BASH_PROGRESS_CTX`, `_TOOL_CANCEL_HOOKS`, and the tool's read of `_CURRENT_RUNTIME` (deprecation entries); the producer's by-hand set/reset goes | `tool_loop/tools.py`, `tool_loop/__init__.py` | 3 | B1–B3 |

## Wave C — process-wide tables (Encapsulate Variable, Move Field)

Each table moves to the object that decides about it. Independent of A and B.

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| C1 | `background.TABLE` and `hold.TABLE` move onto the session service; `session_registry.stop_owner` and `session_topology`'s end path take the owned objects; the test-reset pattern takes an owned object | `tool_loop/background.py`, `runs/hold.py`, `session_registry.py` | 5 | — |
| C2 | `_CHANNELS` moves onto the session service | `session/mcp_channel.py`, `session_registry.py` | 3 | — |
| C3 | `_context_cache` moves onto its owner (the transcript reader the session service holds) | `session/transcript.py` | 2 | — |
| C4 | `_semaphores` moves onto the rate limiter object; `_reset_semaphores_for_tests` goes | `adapters/rate_limit.py` | 3 | — |
| C-ui | `substrate_boundary.py` exposes the owned `background` and `hold` tables; tests that patch `TABLE` take the owned object | `substrate-ui/substrate_boundary.py`, the two patch tests | 2 | C1 |

## Wave D — integration

| Card | Scope | Files | Points | Depends on |
|---|---|---|---|---|
| D1 | The epic's observation contract in full: the comparator over every record, the five characterization pins, the parked-session fixture, `ci_local.sh 3.14` with the realmodel tool suite, `substrate conformance --no-perf`, substrate-ui build-table 1–16 | a check card, no source | 3 | all |

## Ordering

A before B, because each tool body takes a typed args Struct before it also takes a context. C runs in parallel with A/B (different files). Within Wave A the migrate cards (A1–A5) can run in any order after A0 and before A-contract. The paired substrate-ui card lands with its substrate card. D1 is last. No card exceeds 5 points; A5 and C1 sit at 5 and split into a chain if a card's own requirements, read from the code when it is written, put it over two files or one concept.

## Done when (from the sequence)

No tool takes a positional list; no module-level mutable table remains in `session`, `tools` or `runs`; the parked-session fixture resumes; both repositories' checks and the packaged app's tool paths pass.
