# Requirements — stage 1, the safety net

Stage 1 of the fourteen-stage substrate refactor (`SEQUENCE-2026-11-09-substrate-refactor.md`). The safety net pins today's behaviour so every later stage that claims to preserve it can be checked. This survey records what exists in the code today, so the cards rest on the code and not on a summary of it.

## What the stage must deliver

From the sequence doc, stage 1:

- A comparator that takes a committed old→new name map, compares every frame after the mapping, and reports all differences — so a renaming conversion is checked before its record regenerates.
- Golden Master: the 18 committed records compared by equivalence through `first_divergence`, which already excludes the per-run identity (ULIDs differ each run).
- Characterization tests for the session paths the 18 records do not reach: resume, interrupt, change of settings, MCP call, language measurement; and for the kernel's failure paths that write frames directly.
- A session record parked by today's code, kept as a fixture.
- Shared test helpers moved to `tests/support/`.

Closes when altering one payload field in one committed record makes the comparator report it, and each new characterization test passes on today's code. substrate-ui does not change; its build-table commands 1–7 are recorded as the starting state.

## The ground as it stands today

### The 18 records

Eighteen `ci_mode.record` directories, one per topology, under `src/substrate/topologies/<name>/records/ci_mode.record/`:

`adversarial_pair, best_of_n_verified, code_review, daily, debate, fanout_review, game_of_life, game_of_life_glider, intel_asymmetry, natural_conversation, natural_conversation_bare, pair_coding, prisoners_dilemma, recursive_decomposition, research_sweep, session, swebench_repair, tool_loop`.

Each is a directory holding `events-000001.open.jsonl` (the frame stream). `tests/golden/heads/` holds head snapshots for eight of them (`harness, code_review, standard-low, standard, best_of_n_verified, pair_coding, research_sweep, standard-medium`).

### first_divergence

`first_divergence` is a public `substrate.api` name — an inspection function already used by `tests/test_metering.py`, `tests/test_sidecar.py`, and `tests/test_session_topology_bundled.py`. It returns the first differing frame or `None` when two records are equivalent, excluding the inherent per-run identity (`run_id`, instance ids, `t`). `test_session_topology_bundled.py` is the one topology that already asserts `first_divergence` against its committed `ci_mode.record` on a fresh run. The other seventeen have no such test.

`test_sidecar.py` compares every frame with `t` normalised out — kind, seq, schema, producer, payload, crc-modulo-t — so the per-frame equivalence predicate exists in test code; what is missing is a reusable comparator that reports every difference and applies a name map.

### What does not exist yet

- **A map-aware, all-frames comparator.** `first_divergence` stops at the first difference and applies no rename map. Nothing takes an old→new name map and reports the full list of post-mapping differences. This is the stage's core new artifact.
- **A settings-change characterization test.** No test under `tests/` is named for a settings/profile change to a running session.
- **`tests/support/`.** The shared helpers are loose top-level modules: `tests/_sandbox.py`, `tests/_text.py`, `tests/_ui_daemon.py` (and `conftest.py`). No `tests/support/` package exists.

### What already pins the gap paths (to audit, not assume)

- resume — `tests/test_resume.py`
- interrupt — `tests/test_interrupt_e2e.py`, `tests/test_interrupt_pending_355.py`
- MCP call — `tests/test_mcp_channel_284.py`
- language measurement — `tests/test_language_measures_304.py`, `test_language_drift_305.py`, `test_language_lines_308.py`, `test_language_producer_310.py`, `test_language_catalog_312.py`, `test_harness_prompt_measured_350.py`
- kernel failure paths — `tests/test_cli_failure_surfacing.py`, `tests/test_fragment_source_failure_handling.py`

These assert behaviours; stage 1 needs them to pin the frame stream a refactor must preserve. Each card audits whether the existing test already pins the record and adds frame-level pinning where it only checks a behaviour.

## Open decisions for the cards

- **Where the comparator lives.** `first_divergence` is in the projections/inspect surface behind `substrate.api`. The new comparator is a sibling inspection function; the card settles its home against the canonical-home registry in `WORKING_AGREEMENT.md`.
- **Name-map format.** The map is committed data (old name → new name) read by the comparator. The card picks the file and shape; a later renaming stage writes its map there before regenerating a record.
- **Which parked session record.** One session record produced by today's code, kept as a fixture for the stages that change the session. The card picks the topology run and the fixture path.
