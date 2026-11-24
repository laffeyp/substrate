# Roadmap — stage 1, the safety net

Stage 1 of the substrate refactor sequence. Four cards in substrate, numbered 359–362, continuing substrate's own sprint sequence (stage 0's substrate card was 358). substrate-ui does not change. The stage ends with `scripts/ci_local.sh` and records substrate-ui's build-table commands 1–7 as the untouched starting state.

The cards form a short chain: 360 and 361 both use the comparator 359 builds, so 359 lands first; 360, 361 and 362 are independent of each other once 359 exists.

| Card | What | Closes when |
|---|---|---|
| 359 | The all-frames, name-map comparator. A new inspection function beside `first_divergence` that takes two record roots and a committed old→new name map, applies the map, and returns the full list of frame differences (kind, seq, schema, producer, payload) with the per-run identity and `t` excluded, not just the first. The committed map file and its shape are chosen here. | The comparator returns an empty list for two equivalent records; altering one payload field in one committed `ci_mode.record` makes it report that field, naming the frame and the field; renaming a producer and supplying the matching name map makes it report no difference. Shown, both directions. |
| 360 | Golden Master over the 18 records. A parametrized test that runs each of the 18 topologies' `ci_mode` path on today's code and asserts `first_divergence` against the committed `ci_mode.record` is `None` — generalising `test_session_topology_bundled.py`, which does this for `session` alone, to all eighteen. | All 18 topologies run and each is `first_divergence`-equivalent to its committed record; the test names any topology that diverges. `scripts/ci_local.sh` exits 0. |
| 361 | Characterization pinning for the paths the 18 single-run records miss: resume, interrupt, change of settings, MCP call, language measurement, and the kernel failure paths that write frames directly. Audit the existing tests (`test_resume`, `test_interrupt_e2e`/`_pending_355`, `test_mcp_channel_284`, the `test_language_*` set, `test_cli_failure_surfacing`, `test_fragment_source_failure_handling`); where a test checks a behaviour but not the frame stream, add frame-level pinning via the comparator; add the missing settings-change test. | Each listed path has a test that pins its frame stream on today's code and passes; the settings-change test exists; each new test fails if a frame it pins changes. |
| 362 | Park a session record produced by today's code as a committed fixture for the stages that change the session, and move the shared test helpers (`tests/_sandbox.py`, `tests/_text.py`, `tests/_ui_daemon.py`) into a `tests/support/` package, repointing their importers. | The parked record is committed at its chosen path and the comparator reads it; `tests/support/` holds the moved helpers; every importer resolves; `scripts/ci_local.sh` exits 0. |

## Grounding

The requirements survey (`REQUIREMENTS-2026-11-23-safety-net.md`) records the code as it stands: `first_divergence` is a public `substrate.api` name, the 18 `ci_mode.record` directories exist, `test_sidecar.py` already compares every frame with `t` normalised out but without a map, there is no `tests/support/` package, and no settings-change test. The comparator (359) is the one genuinely new mechanism; the rest applies it.

## substrate-ui

No change this stage. Before dispatching 359, substrate-ui's build-table commands 1–7 (ruff check, ruff format, `gen_kinds.py --check`, `npm run build`, `npm run test:unit`, `harness/vm_smoke.ts`, `npm run test:py`) are run once and the result recorded as the starting state, so a later stage that does change substrate-ui has a baseline to compare against.
