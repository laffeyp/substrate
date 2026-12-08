---
id: 06
status: pending
phase: 1
pass_kind: observation
---

## scope

Re-pin the seven committed fixtures that a legitimate manifest change in sprint 03 invalidated. Sprint 03 made the session model producer declare `ModelReplyFragment` as an output kind, so `RunStarted.topology` now lists `/producer_kinds[model]/schemas/ModelReplyFragment`. Every fixture that pins the session topology manifest lacks that one entry and fails; nothing else differs (the producer fingerprint and all later frames match, verified — no per-turn record changed). Regenerate the five characterization fixtures through their per-test regen flag, and regenerate only the session topology's committed record (not the whole bundled-topology tree) for the two record tests. Confirm the only semantic change in each fixture is the added `ModelReplyFragment` schema entry; wall-clock `t` churn is expected and ignored by the tests (D-8 excludes `t`). Done when: the seven named tests pass, the full non-realmodel suite is green, and the fixture diffs show the schema addition and nothing surprising.

## prerequisites

- sprint 03 (the registration that changed the manifest)

## context_files

- `../sdd-kit-3/AGENTS.md` — the working agreement (read in full).
- `process/WORKING_AGREEMENT.md` — the record-as-observation-surface override; the refactor-safety-net golden-master is re-pinned when the manifest legitimately changes; build commands.
- `tests/_characterization_361.py` — the `pin_or_regen` hook and its `SUBSTRATE_REGEN_CHARACTERIZATION_361=1` flag; `all_divergences`.
- `scripts/gen_topology_records.py` — read its docstring: it regenerates ALL bundled topology records and churns `t`; the tests assert sequence and decision hashes, not `t`. You will NOT run it whole; you regenerate only the session topology's record.
- `src/substrate/topologies/bundled.py` — `names()`, `BUNDLED`, `record_path(name)`; find the session topology's bundled key so you can regenerate only its record.
- The seven failing tests: `tests/language/test_language_producer_310.py::test_language_frame_stream_is_pinned`, `tests/session/test_fragment_source_failure_handling.py::test_fragment_failure_frame_stream_is_pinned`, `tests/session/test_interrupt_e2e.py::test_interrupt_frame_stream_is_pinned`, `tests/session/test_mcp_channel_284.py::test_mcp_frame_stream_is_pinned`, `tests/session/test_settings_change_characterization_361.py::test_settings_change_frame_stream_is_pinned`, `tests/session/test_session_declared_389.py::test_declaration_equals_committed_record_under_name_map`, `tests/session/test_session_topology_bundled.py::test_bundled_session_matches_committed_record`.

## signal contract

### Emits

- None. This is an observation/integration sprint: it regenerates data fixtures and runs tests; it authors no code and emits no runtime signal.

### Consumes

- The characterization fixtures under `tests/fixtures/characterization/*.frames.json`; the session topology's committed record under the path `bundled.record_path(<session key>)`.

### Invariants

- No source file under `src/` changes. No test logic changes. Only committed fixture data is rewritten.
- The only semantic frame difference introduced in any fixture is the added `ModelReplyFragment` schema entry under the model producer in `RunStarted.topology`. If a fixture diff shows any other semantic change (a changed sequence, a changed decision hash, a changed payload), STOP and report it — that would mean sprint 03 changed behavior, not just the manifest.
- `scripts/gen_topology_records.py` is NOT run whole (it would churn every bundled topology's record). Only the session topology's record is regenerated.

## artifact contract

### Files created

- none

### Files modified

- The five `tests/fixtures/characterization/*.frames.json` the five characterization tests pin.
- The session topology's committed record files under `bundled.record_path(<session key>)`.

### Content assertions

- Each regenerated characterization fixture contains a `ModelReplyFragment` key under the model producer's `schemas` in the `RunStarted.topology` frame where it did not before.
- A `git diff` of each fixture, read with `t` churn set aside, shows the `ModelReplyFragment` schema addition and no other semantic change.
- No file under `src/` appears in `git status`.

### Command exit codes

- `SUBSTRATE_REGEN_CHARACTERIZATION_361=1 uv run pytest <the five characterization tests>` returns 0 (the flag writes the fixtures and the tests then pass)
- The targeted session-record regeneration (a short `uv run python -c "..."` that calls `Runtime(bundled.record_path(<session key>)).run(bundled.BUNDLED[<session key>]())`, or an equivalent one-topology invocation) completes without error
- `uv run pytest` over the seven named tests returns 0
- `uv run pytest tests/ -q -p no:cacheprovider -m "not realmodel and not swebench_harness"` returns 0 (full non-realmodel suite green)
- `uv run mypy` returns 0 and `uv run ruff check .` returns 0

## observation contract

### Driving steps

- Regenerate the five characterization fixtures via the flag; regenerate only the session record.
- `git diff --stat` and a per-file `git diff` on each changed fixture.

### Expected record events

- In each changed fixture, the `RunStarted.topology` frame's model producer gains one `schemas` entry, `ModelReplyFragment`; sequence, decision hashes and every non-`RunStarted` frame are unchanged.

### Expected runtime signals

- None (fixture regeneration).

## done criteria

The seven fixtures carry the `ModelReplyFragment` manifest entry, the full non-realmodel suite is green, and no source or test-logic file changed.

## notes

- Write zero comments and zero docstrings in anything you touch. These are JSON data fixtures; do not add commentary to them. If you write a throwaway regen one-liner, it is a shell/`-c` invocation, not a committed file.
- The `t` churn is inherent: these fixtures store concrete wall-clock `t`, and regeneration writes fresh values, so the git diff is noisy with `t` changes the tests ignore. That noise is acceptable; a changed sequence number or decision hash is not — that is the stop-and-report line.
- Regenerate only the session topology's record. If you cannot identify the session key in `bundled.names()`, report what you find rather than running the whole-tree script.
- This sprint closes sprint 03's gate: once these fixtures are re-pinned, 03's "full gate green" contract holds.

## self-review checklist

- [ ] Scope names one verifiable property: seven fixtures re-pinned for the one manifest addition, suite green.
- [ ] `context_files` covers the regen hook, the record script, the bundled registry, and names the seven tests.
- [ ] Emits is honest (none).
- [ ] Artifact contract is gradable; the stop-and-report line (any non-manifest semantic diff) is explicit.
- [ ] Observation contract present.
- [ ] No `src/` or test-logic change; fixtures only.
