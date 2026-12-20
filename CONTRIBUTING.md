# Contributing to Substrate

## Spec corpus

Four documents govern. The code answers to them.

- `docs/specs/kernel_spec/v17.md` — the nine pieces. It changes v15's piece count only; read `v15.md` (the append cycle, replay) and `v16_reconciliation_note.md` with it.
- `docs/specs/product_spec/draft8.md` — requirements, the 17 conformance checks, the reference topologies.
- `docs/specs/technical_spec/draft6.md` — byte layout, writer cycle, public API.
- `docs/specs/design_spec/draft2.md` — API ergonomics, CLI UX, error UX.

The drafts they replace (`draft7`, `draft5`, `draft1`) stay beside them.

### Amendments

A shipped spec is not edited. Changes land as amendment files next to the base draft; the base stays as the audit trail. Three amendments on file against product draft7:

- `draft7_amendment_A1_replay_3b.md` defers replay Level 3(b) and names the D-8 supplementary-metadata exclusion set.
- `draft7_amendment_A2_nperf1.md` re-baselines the N-PERF-1 throughput floor.
- `draft7_amendment_A3.md` collects the code-vs-spec reconciliations: check-5 wall-clock half, the F-LIFE-2 let-finish/subtree deferral, RunStarted-manifest fidelity, L1-replay scope, and the read-API naming.

## Signal-Driven Development

Built under SDD; the kit is at `../sdd-kit-3/` (earlier work ran under `../sdd-kit-2/`). Locked signal vocabulary: `process/signals/current.json`, a symlink to `0.8.json`; `0.1.json` through `0.7.json` and their rationale files stay on disk as the audit trail. Build, test and release steps are in `RUNBOOK-2026-12-19-substrate-r7.md`.

Implementation roadmap: `process/sprints/PHASE1_PLAN.md`. Per-wave records: `process/BLACKBOARD.md`.

## Gates

The default gate is local: `scripts/ci_local.sh`. It runs the full stack across Python 3.12, 3.13, and 3.14 in isolated envs. `scripts/ci_local_ubuntu.sh` covers the linux cells via Docker.

Hosted GitHub Actions has been unavailable since 2026-07-22 — Actions minutes exhausted. The verification bar cannot depend on a hosted runner. "Gates green" means the local matrix exiting 0, watched to conclusion. The workflow file at `.github/workflows/ci.yml` stays; when Actions returns it is a backstop, not the bar. Its shape is identical to the local matrix: {ubuntu, macOS} × Python {3.12, 3.13, 3.14}.

Every change keeps this green:

```
uv run ruff check          # lint
uv run ruff format --check # format
uv run mypy                # strict type-check
uv run pytest              # tests
uv run lint-imports        # the import contracts in pyproject.toml (import-linter)
uv run substrate conformance --no-perf   # the 17 conformance checks
```

`substrate conformance` is the release gate. CI passes `--no-perf` because check 15 (N-PERF-1, the throughput floor) is hardware-sensitive; on shared runners it is an honest SKIP. Verify the floor on controlled hardware:

```
SUBSTRATE_PERF_GATE=1 uv run pytest tests/substrate_testing/conformance/test_performance.py
```

or the default `uv run substrate conformance` without `--no-perf`.

`docs/api.md` is written by hand, and its `###` headings hold every name in `substrate.__all__`, each once. A change to the public names changes the page in the same commit; `tests/test_public_api.py` fails when the two differ. Each example has its committed run records in `example_topologies/<name>/records/`. `uv run python scripts/gen_topology_records.py example_topologies.<name>` writes them again, and `uv run python scripts/diff_regenerated_records.py` proves that fresh runs still match the committed records of every example, of `code_review` and of `swebench_repair`. The records in `tests/fixtures/records/` are written by `scripts/gen_fixture_records.py`.

## Post-1.0 deferrals

Named, not shipped, in v1.0. Each is deferred with cause.

**Replay Level 3(b)** — byte-identical substitution re-execution. Needs a replay-mode writer that replays recorded `t` (amendment A1.1). Levels 1, 2, and 3(a), and D-8 log-equivalence, all ship.

**`let_finish` (F-LIFE-2 recipe) plus the `let-finish` Decision** — the "drain in-flight, then finalise" terminal has no runtime dispatch branch. Shipping the enum value or the recipe would be a silent no-op. Removed for v1.0; deferred until the dispatch and admission-stop mechanism lands. `cancel_all_others`, `quiescence`, `threshold_count`, `all_completed`, `pause_await_input`, `any_of`, and `all_of` all ship.

**`subtree_cancellation`** — needs a sixth decision value plus a scope field. Vocab-blocked.

**A compiled JCS encoder** — the throughput lever beyond the current floor (A2).
