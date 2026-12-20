---
id: 946
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 946 — the tests of the server, its drivers and its runs have their folders

*Committed in substrate-ui.*

## scope

Twenty-five files leave the top of `tests/`. The 14 that test a module at the top of `backend/` go to `tests/backend/`, two go to `tests/backend/drivers/`, and nine to `tests/backend/runs/`. Those whose name ends in a sprint's number, or does not say what they test, get a name that does. Only paths change.

## prerequisites

- 941 (the helpers), 942 (the fixtures), 943 (the limit)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-layout.md`, "The map", `backend/`, `backend/drivers/`, `backend/runs/`
- `tests/test_server.py`, `CODE_REVIEW_RECORD`, as card 942 leaves it
- `tests/test_daemon_descriptor_bound.py`, `REPO` and `FAKE_CLI`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- No line of a test changes but one that names a test by its path, and those that work out a place from the test's own.
- Every file name is unique in `tests/`.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/backend/`, 14 files at its top; `tests/backend/drivers/`, two; `tests/backend/runs/`, nine; by `git mv`

### Files modified

- by commands: `scripts/checks/baselines/names.json`, `WORKING_AGREEMENT.md`, `tests/fixtures/fake_cli.py`, one comment in `harness/shakeout/`, and the own places of eight of the moved tests

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-946.txt"
test -s "${TMPDIR:-/tmp}/tests-before-946.txt"
```

2. The moves:

```
mkdir -p tests/backend/drivers tests/backend/runs
git mv tests/test_daemon_listen_queue.py tests/test_daemon_open_file_limit.py tests/test_handler_dispatch.py tests/test_second_daemon_refused.py tests/test_server_faults.py tests/test_server_signals.py tests/test_server_uds_transport.py tests/test_stream_frames.py tests/backend/
git mv tests/test_server_applications_223.py tests/backend/test_server_applications.py
git mv tests/test_server_composition_111.py tests/backend/test_server_composition.py
git mv tests/test_server_long_state_path_106.py tests/backend/test_server_long_state_path.py
git mv tests/test_server_orphan_reaper_515.py tests/backend/test_server_orphan_reaper.py
git mv tests/test_server_security_boundary_110.py tests/backend/test_server_security_boundary.py
git mv tests/test_server_sigterm_109.py tests/backend/test_server_sigterm.py
git mv tests/test_daemon_descriptor_bound.py tests/backend/drivers/
git mv tests/test_pty_routes_characterization.py tests/backend/drivers/test_pty_routes.py
git mv tests/test_api_record_projection.py tests/test_assay_report_route.py tests/test_record_routes.py tests/test_runs_clear_during_start.py tests/test_server_records_bundles.py tests/backend/runs/
git mv tests/test_pair_coding_composite_225c.py tests/backend/runs/test_pair_coding_composite.py
git mv tests/test_server.py tests/backend/runs/test_read_api.py
git mv tests/test_server_topology_run_225a.py tests/backend/runs/test_server_topology_run.py
git mv tests/test_server_topology_status_225d.py tests/backend/runs/test_server_topology_status.py
find tests -name __pycache__ -type d -prune -exec rm -r {} +
```

3. What names a moved file by its path, or by a file name that changed:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
export MOVED=$(mktemp)
git diff --cached -M100% --diff-filter=R --name-status -- tests | cut -f2,3 > "$MOVED"
test "$(wc -l < "$MOVED")" -eq 25
git grep -Ilz 'test' -- "${LIVE[@]}" | xargs -0 perl -pi -e '
  BEGIN {
    open my $list, "<", $ENV{MOVED} or die;
    while (<$list>) {
      chomp; my ($old, $new) = split /\t/; $path{$old} = $new;
      s{.*/}{} for $old, $new; $file{$old} = $new if $old ne $new;
    }
    ($paths, $files) = map { join "|", map { quotemeta } sort { length $b <=> length $a } keys %$_ } \%path, \%file;
  }
  next if /^\| 20\d\d-/;
  s{(?<![\w./-])((?:substrate-ui/)?)($paths)(?![\w/])}{$1$path{$2}}g;
  s{(?<![\w./-])($files)(?![\w/])}{$file{$1}}g if $files;
'
```

4. The places a test works out from its own:

```
perl -pi -e 's{Path\(__file__\)\.resolve\(\)\.parent\.parent}{Path(__file__).resolve().parents[2]}' tests/backend/test_daemon_open_file_limit.py tests/backend/test_server_composition.py tests/backend/test_server_long_state_path.py tests/backend/test_server_orphan_reaper.py tests/backend/test_server_sigterm.py
perl -pi -e 's{Path\(__file__\)\.resolve\(\)\.parent\.parent}{Path(__file__).resolve().parents[3]}' tests/backend/drivers/test_daemon_descriptor_bound.py
perl -pi -e 's{Path\(__file__\)\.parent(?= / "fixtures")}{Path(__file__).parents[2]}' tests/backend/drivers/test_daemon_descriptor_bound.py tests/backend/drivers/test_pty_routes.py
perl -0777 -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parent(?=\s*/ "fixtures")}{$1.parents[2]}' tests/backend/runs/test_read_api.py
```

5. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git diff --name-only -z -- '*.ts' ':(exclude)*.gen.ts' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.ts' ':(exclude)*.gen.ts' | xargs -0 npx prettier --write --log-level warn
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-946.txt" -'
```

- `test "$(git ls-files tests/backend | grep -cE '^tests/backend/[^/]+\.py$')" -eq 14`
- `test "$(git ls-files 'tests/backend/drivers/*.py' | wc -l)" -eq 2 && test "$(git ls-files 'tests/backend/runs/*.py' | wc -l)" -eq 9`
- No moved test still counts its place from the top of `tests/`: `sh -c '! git grep -nE "Path\(__file__\)(\.resolve\(\))?\.parent( |\.|$)" -- tests/backend'`
- `sh -c '! git grep -nE "tests/test_(server|pty_routes|handler_dispatch|daemon_)" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-" | grep -vE "test_server_(daemon_shutdown|shutdown_skips)"'`
- `test -z "$(git ls-files 'tests/*.py' | xargs -n1 basename | grep -v '^conftest\.py$' | sort | uniq -d | grep -v '^test_catalog\.py$')"`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "*.ts" ":(exclude)*.gen.ts" | xargs -0 npx prettier --check --log-level warn'` returns 0
- `npm run --silent typecheck` returns 0
- `sh -c 'uv run --project . python -m pytest tests/backend/test_*.py tests/backend/drivers tests/backend/runs -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior. Five of the moved tests start a real server, and find it by the new count of folders.

## rules

- 10: test folders mirror the package. A test of a module at the top of a package stands at the top of that package's folder of tests.

## done criteria

Every test of the top of `backend/`, of `backend/drivers/` and of `backend/runs/` stands in the folder of the same name.

## notes

Whose behavior each file at the top checks: `listeners.py` (`listen_queue`, `uds_transport`, `long_state_path`, `second_daemon_refused`), `process.py` (`open_file_limit`, `orphan_reaper`, `sigterm`), `handler.py` (`handler_dispatch`, `server_applications`), `exchange.py` (`security_boundary`, `stream_frames`), `trace.py` (`faults`, `signals`), and the server as it is put together (`composition`).

`test_server.py` says nothing of what it tests. It reads the records over HTTP, and is `test_read_api.py` now. The deck lists it among the files the next writers cut.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Files moved to the folders of what they test: one concept.
