# REQUIREMENTS — the import boundary in substrate-ui (stage 0)

*2026-11-23. The facts the cards need, re-taken from the code today. Measured by `grep -rlE '^\s*(from|import)\s+substrate(\.|\s|$)' substrate-ui --include='*.py'`, excluding `substrate-ui/_deprecated/` and the bundled wheel under `substrate-ui/build/python/`.*

## What imports substrate

- **8 non-test files**: `server.py`, `session_errors.py`, `demo_topologies.py`, `gen_demo_records.py`, `scripts/gen_kinds.py`, `scripts/read_trace.py`, `harness/shakeout/fixtures/write_session_shapes.py`, `harness/shakeout/lib/prompt_after_change.py`.
- **54 test files** under `substrate-ui/tests/` and the harness. (The sequence's 2026-11-09 figure was 47; substrate-ui has moved from sprint 402 to 539 since, and seven test files were added.)
- Total: 62 Python files.

## What they import

~44 distinct substrate paths. The public surface `substrate.api` is imported 24 times, but substrate-ui also reaches ~43 internal paths past it:

- `substrate.api` (24), `substrate.app` (12), `substrate.adapters` and `substrate.adapters.models` / `.harness_streams`, `substrate.testing`, `substrate.constants`, `substrate.errors`, `substrate.bundles`, `substrate.cli`.
- `substrate.session_registry` and `substrate.topologies.session_registry` (23), `substrate.topologies.session` (21) and its submodules (`vocabulary`, `model_class`, `transcript`, `skills`, `roles`, `mcp_channel`, `environment`).
- `substrate.topologies.applications.registry` (10) and the four application modules; `substrate.topologies.tool_loop` and its `background`, `delegate`, `tools`, `substrate_tools`; `substrate.topologies.code_review`, `.bundled`, `.runs.run`.
- `substrate.kernel.runtime`, `substrate.kernel.runstate`; `substrate.language` and `.text`, `.lexicon`, `.measures`, `.profile`; `substrate.assay.cells`.

The reach past `substrate.api` into topology, kernel, and adapter internals is why the boundary module is needed: a later rename of any of those internal names would otherwise change many substrate-ui files.

## Outside the contract

Python held in strings, which no import-linter contract reads, stays outside and is listed, not moved: `harness/shakeout/handoff_live.ts`, `harness/shakeout/topologies_live.ts`, `scripts/fetch-python-runtime.sh`. All three exist.

## The exact name list

Each card that creates or checks the boundary module enumerates the imported *names* (not just paths) from the 62 files' import statements; the list is committed in substrate as the contract-test fixture (card 358). The name count is taken when the module is built, because it is the authority, not this survey's path count.
