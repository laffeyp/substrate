---
id: 851
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 851 — each script stands in the folder of its purpose

*Committed in substrate-ui.*

## scope

Every script of `scripts/` moves into `scripts/checks/`, `generate/`, `release/`, `development/` or `archive/`, by the form's table, with the baselines of the checks. Everything that names an old path follows in the same commit: the commit hook, CI, `package.json`, the settings, the gates, the harness, the tests, the documents that are not history, and the path each script works out from its own place. Every script does what it did.

## prerequisites

- 401–404, 414, 416, 419, 443, 446, 452, 453 (change the scripts this card moves)
- 601, 602, 691, 692, 821–823, 825 (leave the settings and the scripts as quoted here)
- 462, 463, 501–583 and the cards of `backend` (change the baselines at their old place)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Scripts" and "What a move takes with it"
- `WORKING_AGREEMENT.md`, "Comments" and "Build and verification commands"
- `scripts/check_complexity.py`, `check_dead_code.py`, `check_shape.py`, `source_files.py`, `fold_entries.py`, `baselines/entries.py`, `mutate_changed.sh`, `smallest_test_set.ts`, `gen_signals.py`
- `.coveragerc`, `.dependency-cruiser.cjs`, `scripts/tsconfig.json`
- `tests/conftest.py`, `tests/test_check_complexity.py`, `tests/test_check_dead_code.py`, `tests/test_runtime_packaging.py`, `tests/test_installed_substrate_boundary.py`, `tests/test_shell_scripts_name_real_modules.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every script keeps its name, its options, its output, the files it writes, its exit codes and the environment variables it reads, but for the path by which it names itself.
- Each check reads the files it read. `check_complexity.py` read the scripts that stood in `scripts/` and not `baselines/entries.py`; it reads the same ones.
- Coverage still counts a script no test loads.
- `npm run pack:runtime`, `npm run release` and `npm run signals` keep their names.
- No installed app is touched: none runs a script of this repository. `sync-kernel.sh` is started by a person, from a checkout, and replaces only an app built from that checkout's own commit.
- `../substrate/scripts/…` names the other repository's scripts and stays.
- `BLACKBOARD.md`, `KIT_DIARY.md`, the rows of `WORKING_AGREEMENT.md` that open with a date, `process/`, `runs/`, `captures/`, `handoffs/`, `_deprecated/`, `harness/fixtures/`, the locked vocabulary and `gitleaks-baseline.json` do not change. Nor does `tests/test_plan_waves.py`, whose paths are made up.

## artifact contract

### Files created

- the five folders, by `git mv`

### Files modified

- every tracked file that names a script by its path, by the commands
- by hand: `scripts/archive/check_shape.py`, `scripts/generate/gen_signals.py`, `scripts/tsconfig.json`, `scripts/checks/smallest_test_set.ts`, `.coveragerc`, and six tests

### Edits

Run from the root of the repository, in one `bash` shell, in this order. Step 3 uses the list that step 2 sets.

1. The moves:

```
mkdir -p scripts/checks scripts/generate scripts/release scripts/development scripts/archive
git mv scripts/check_code_unchanged.py scripts/check_complexity.py scripts/check_dead_code.py scripts/check_file_size.py scripts/check_gate_index.py scripts/check_names.py scripts/check_private_imports.py scripts/check_server_refs.py scripts/check_vocabulary_parity.ts scripts/fold_entries.py scripts/source_files.py scripts/smallest_test_set.ts scripts/mutate_changed.sh scripts/abbreviations.json scripts/complexity_baseline.json scripts/dead_code_baseline.json scripts/baselines scripts/checks/
git mv scripts/gen_ci_records.py scripts/gen_kinds.py scripts/gen_parked_session_record.py scripts/gen_signals.py scripts/build_syllables_cmudict.py scripts/make_icon.py scripts/render_design_frames.ts scripts/generate/
git mv scripts/release.sh scripts/fetch-python-runtime.sh scripts/install-local-substrate.sh scripts/sync-kernel.sh scripts/release/
git mv scripts/read_trace.py scripts/relaunch.sh scripts/run_best_of_n_verified.py scripts/run_fanout_review.py scripts/run_research_sweep.py scripts/development/
git mv scripts/assay_length_drift.py scripts/assay_length_drift_report.py scripts/language_crosscheck_textstat.py scripts/language_drift_table.py scripts/language_window_minimums.py scripts/add_spdx_headers.py scripts/check_layer_plan_rows.py scripts/check_shape.py scripts/archive/
rm -rf scripts/__pycache__ scripts/baselines
test "$(git ls-files 'scripts/*' | grep -cE '^scripts/[^/]+$')" -eq 1
```

The one file left in `scripts/` itself is `tsconfig.json`.

2. The files that are not history:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json' ':(exclude)tests/test_plan_waves.py')
```

3. The paths, in commands, settings, baselines, generated headers, strings, comments and documents:

```
git grep -lz 'scripts/' -- "${LIVE[@]}" |
  xargs -0 perl -pi -e '
    BEGIN {
      %home = (
        checks => q(check_(?:code_unchanged|complexity|dead_code|file_size|gate_index|names|private_imports|server_refs|vocabulary_parity)|fold_entries|source_files|smallest_test_set|mutate_changed|abbreviations|complexity_baseline|dead_code_baseline|baselines),
        generate => q(gen_(?:ci_records|kinds|parked_session_record|signals)|build_syllables_cmudict|make_icon|render_design_frames),
        release => q(release\.sh|fetch-python-runtime|install-local-substrate|sync-kernel),
        development => q(read_trace|relaunch|run_(?:best_of_n_verified|fanout_review|research_sweep)),
        archive => q(assay_length_drift(?:_report)?|language_(?:crosscheck_textstat|drift_table|window_minimums)|add_spdx_headers|check_layer_plan_rows|check_shape),
      );
    }
    next if /^\| 20\d\d-/;
    for my $folder (sort keys %home) {
      s{(?<!substrate/)(?<![\w-])scripts/(?=(?:$home{$folder})\b)}{scripts/$folder/}g;
    }
  '
```

4. The paths written as words, and the module names:

```
perl -pi -e 's{"scripts", "baselines"}{"scripts", "checks", "baselines"}' .dependency-cruiser.cjs
perl -pi -e 's{"scripts", "read_trace\.py"}{"scripts", "development", "read_trace.py"}' harness/shakeout/trace_reader.ts
perl -pi -e 's{"scripts" / "(complexity_baseline\.json|dead_code_baseline\.json|baselines|check_server_refs\.py)"}{"scripts" / "checks" / "$1"}' scripts/checks/check_complexity.py scripts/checks/check_dead_code.py scripts/checks/fold_entries.py tests/test_check_complexity.py tests/test_check_dead_code.py tests/test_check_server_refs.py
perl -pi -e 's{"scripts" / "(fetch-python-runtime|install-local-substrate)\.sh"}{"scripts" / "release" / "$1.sh"}' tests/test_runtime_packaging.py tests/test_installed_substrate_boundary.py
perl -pi -e 's{\bscripts\.(?=gen_kinds\b|gen_parked_session_record\b)}{scripts.generate.}g; s{\bscripts\.(?=check_complexity\b)}{scripts.checks.}g unless /^\| 20\d\d-/' scripts/checks/mutate_changed.sh tests/orchestration/session/test_parked_session_resumes.py WORKING_AGREEMENT.md
perl -pi -e 's{scripts/\*\.py}{scripts/*/*.py}g unless /^\| 20\d\d-/' .pre-commit-config.yaml scripts/checks/check_complexity.py scripts/checks/mutate_changed.sh WORKING_AGREEMENT.md
```

5. The root of the repository, which each script works out from its own place:

```
git ls-files -z 'scripts/*/*.py' | xargs -0 perl -pi -e 's{resolve\(\)\.parent\.parent\b}{resolve().parents[2]}g; s{resolve\(\)\.parents\[1\]}{resolve().parents[2]}g'
perl -pi -e 's{(dirname (?:-- )?"\$(?:0|\{BASH_SOURCE\[0\]\})"\))/\.\.}{$1/../..}; s{"\$script_dir/\.\."}{"\$script_dir/../.."}' scripts/checks/mutate_changed.sh scripts/development/relaunch.sh scripts/release/*.sh
perl -pi -e 's{join\(__dirname, "\.\."\)}{join(__dirname, "..", "..")}' scripts/checks/check_vocabulary_parity.ts scripts/generate/render_design_frames.ts
perl -pi -e 's{"\.\./harness/gate_index"}{"../../harness/gate_index"}' scripts/checks/smallest_test_set.ts
```

6. The scripts a check finds by a pattern. **`scripts/checks/check_complexity.py`**, in `run_ruff`. Old:

```python
        *sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "scripts").glob("*.py")),
```

New:

```python
        *sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "scripts").glob("*/*.py")),
```

**`scripts/checks/mutate_changed.sh`**, in `changed_py`. Old:

```bash
  changed_paths | grep -E '^(scripts/)?[^/]+\.py$' | grep -vE '^signals_gen\.py$' || true
```

New:

```bash
  changed_paths | grep -E '^(scripts/[^/]+/)?[^/]+\.py$' | grep -vE '^signals_gen\.py$' || true
```

**`scripts/checks/smallest_test_set.ts`**. A test imports a script by its bare name, from the folders `tests/conftest.py` puts on the path. Old:

```ts
const PY_SEARCH_ROOTS = ["", "tests", "tests/orchestration", "scripts"];
```

New:

```ts
const PY_SEARCH_ROOTS = [
  "",
  "tests",
  "tests/orchestration",
  "scripts/checks",
  "scripts/generate",
  "scripts/development",
];
```

**`scripts/tsconfig.json`**. Old:

```json
  "include": ["*.ts"]
```

New:

```json
  "include": ["*/*.ts"]
```

**`.coveragerc`**, lines 5 and 6 as card 602 leaves them. coverage.py looks for files nobody loaded in the folders named here, and goes into none below them that has no `__init__.py`. Old:

```
# Include the UI modules and packages, including topologies and backend. Listing scripts/ separately
# lets coverage.py report its unexecuted modules even though it has no __init__.py.
```

New:

```
# Include the UI modules and packages, including topologies and backend. Listing the folders of
# scripts/ lets coverage.py report their unexecuted modules even though they have no __init__.py.
```

Old:

```
    .
    scripts
```

New:

```
    .
    scripts/archive
    scripts/checks
    scripts/development
    scripts/generate
```

7. **`scripts/archive/check_shape.py`**, which imports a check. Old:

```python
from check_names import findings
```

New:

```python
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))

from check_names import findings  # noqa: E402
```

8. **`scripts/generate/gen_signals.py`**, the last line of `NOTE`, which the longer path takes past 100 columns in `signals_gen.py`. Old, as step 3 leaves it:

```python
    "Regenerate: python3 scripts/generate/gen_signals.py. tests/test_signals_generated.py fails when stale."
```

New:

```python
    "Regenerate: python3 scripts/generate/gen_signals.py.\n"
    "tests/test_signals_generated.py fails when stale."
```

9. The tests.

**`tests/conftest.py`**. Old:

```python
sys.path.insert(0, os.path.join(_REPO, "scripts"))
```

New:

```python
for _folder in ("checks", "development", "generate"):
    sys.path.insert(0, os.path.join(_REPO, "scripts", _folder))
```

**`tests/test_check_complexity.py`**. Old:

```python
    (tmp_path / "scripts").mkdir()
```

New:

```python
    (tmp_path / "scripts" / "checks").mkdir(parents=True)
```

Old:

```python
    (repo / "scripts" / "b_tool.py").write_text("", encoding="utf-8")
    (repo / "scripts" / "a_tool.py").write_text("", encoding="utf-8")
```

New:

```python
    (repo / "scripts" / "checks" / "b_tool.py").write_text("", encoding="utf-8")
    (repo / "scripts" / "checks" / "a_tool.py").write_text("", encoding="utf-8")
```

Old:

```python
    assert files == [*cc.MODULES, "scripts/a_tool.py", "scripts/b_tool.py"]
```

New:

```python
    assert files == [*cc.MODULES, "scripts/checks/a_tool.py", "scripts/checks/b_tool.py"]
```

**`tests/test_check_dead_code.py`**. Old:

```python
    (tmp_path / "scripts").mkdir()
```

New:

```python
    (tmp_path / "scripts" / "checks").mkdir(parents=True)
```

**`tests/test_runtime_packaging.py`**, in `test_version_mismatch_stops_before_building`. Old:

```python
    scripts = tmp_path / "scripts"
    scripts.mkdir()
```

New:

```python
    scripts = tmp_path / "scripts" / "release"
    scripts.mkdir(parents=True)
```

**`tests/test_installed_substrate_boundary.py`**, in `test_refresh_verifier_refuses_stale_package_content`. Old:

```python
    script = ui / "scripts" / REFRESH.name
```

New:

```python
    script = ui / "scripts" / "release" / REFRESH.name
```

**`tests/test_shell_scripts_name_real_modules.py`**. Old:

```python
    for script in sorted(SCRIPTS.glob("*.sh")):
```

New:

```python
    for script in sorted(SCRIPTS.glob("*/*.sh")):
```

10. The generated files, the format, and the new files known to git:

```
git add -A scripts
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' '*.tsx' ':(exclude)*.gen.ts' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' '*.tsx' ':(exclude)*.gen.ts' | xargs -0 npx prettier --write --log-level warn
uv run --project . python scripts/generate/gen_signals.py
uv run --project . python scripts/generate/gen_kinds.py
git add -A scripts
```

### Content assertions

- Every script moved and none was lost, before the commit:

```
sh -c 'test "$(git ls-files scripts | xargs -n1 basename | sort)" = "$(git ls-tree -r --name-only HEAD scripts | xargs -n1 basename | sort)"'
```

- No live file names a moved script at its old path:

```
sh -c '! git grep -nP "(?<!substrate/)(?<![\w-])scripts/(?:abbreviations|add_spdx|assay_length|baselines|build_syllables|check_|complexity_baseline|dead_code_baseline|fetch-python|fold_entries|gen_(?:ci|kinds|parked|signals)|install-local|language_|make_icon|mutate_|read_trace|relaunch|release\.sh|render_|run_(?:best|fanout|research)|smallest_|source_files|sync-kernel)" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)gitleaks-baseline.json" ":(exclude)package-lock.json" ":(exclude)tests/test_plan_waves.py" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'
```

- Every script `package.json` and the hook name is a file:

```
sh -c 'git grep -hoE "(^|[ \"])scripts/[a-z]+/[A-Za-z_.-]+\.(py|sh|ts)" -- package.json .pre-commit-config.yaml | tr -d "\" " | sort -u | while read -r named; do test -f "$named" || { echo "$named"; exit 1; }; done'
```

- The contracts of `.importlinter` still see the scripts. The command puts the file back, and exits 0 only when `lint-imports` exits 1:

```
sh -c 'cp scripts/checks/source_files.py "$TMPDIR/source_files.py.kept"; printf "import substrate.utils\n" >> scripts/checks/source_files.py; uv run --project . lint-imports >/dev/null; code=$?; cp "$TMPDIR/source_files.py.kept" scripts/checks/source_files.py; test "$code" -eq 1'
```

- The dead-code check fails on an unused name in a script, and names its new path. The command puts the file back:

```
sh -c 'cp scripts/checks/source_files.py "$TMPDIR/source_files.py.kept"; printf "\n\ndef zz_planted():\n    return 1\n" >> scripts/checks/source_files.py; uv run --project . python scripts/checks/check_dead_code.py > "$TMPDIR/dead.out"; cp "$TMPDIR/source_files.py.kept" scripts/checks/source_files.py; grep -q "^scripts/checks/source_files.py:.* zz_planted (not in baseline)" "$TMPDIR/dead.out"'
```

- The release script finds both repositories, and refuses a word it does not know before it does anything: `sh -c 'bash scripts/release/release.sh --nothing 2>"$TMPDIR/release.err"; test $? -eq 2 && grep -q "release: unknown argument --nothing" "$TMPDIR/release.err"'`
- The update finds the checkout's interpreter, and stops at a folder of applications that is not there: `sh -c 'SUBSTRATE_APPLICATIONS_DIR=/nonexistent bash scripts/release/sync-kernel.sh 2>"$TMPDIR/sync.err"; test $? -eq 1 && grep -q "^sync-kernel: .*/nonexistent" "$TMPDIR/sync.err"'`
- `grep -qF 'REPO="$(cd "$(dirname "$0")/../.." && pwd)"' scripts/development/relaunch.sh`

### Command exit codes

- `bash scripts/release/install-local-substrate.sh` returns 0
- `sh -c 'for script in scripts/*/*.sh; do bash -n "$script" || exit 1; done'` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/checks/mutate_changed.sh scripts/development/relaunch.sh scripts/release/fetch-python-runtime.sh scripts/release/install-local-substrate.sh scripts/release/release.sh scripts/release/sync-kernel.sh` returns 0
- `npm run build` returns 0 (tsc, mypy, ESLint over `scripts/`, Vite)
- `npx tsc -p scripts` returns 0
- `npm run --silent signals` returns 0
- `npm run --silent cycles` returns 0 (reads the entries of the baselines)
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "*.ts" "*.tsx" ":(exclude)*.gen.ts" | xargs -0 npx prettier --check --log-level warn'` returns 0
- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uvx pre-commit@4.7.0 run status-literals --all-files` returns 0
- `uv run --project . python scripts/generate/gen_signals.py --check` returns 0
- `uv run --project . python scripts/generate/gen_kinds.py --check` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python scripts/checks/check_file_size.py` returns 0
- `uv run --project . python scripts/checks/check_gate_index.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `uv run --project . python scripts/archive/check_shape.py` returns 0
- `npx tsx scripts/checks/smallest_test_set.ts` returns 0
- `uv run --project . python scripts/development/read_trace.py --help` returns 0
- `uv run --project . python scripts/development/run_best_of_n_verified.py --help` returns 0
- `uv run --project . python scripts/development/run_fanout_review.py --help` returns 0
- `uv run --project . python scripts/development/run_research_sweep.py --help` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/test_check_baseline_gates.py tests/test_check_complexity.py tests/test_check_dead_code.py tests/test_check_server_refs.py tests/test_fold_entries.py tests/test_signals_generated.py tests/test_envelope_kinds_generated_096.py tests/test_read_trace.py tests/test_runtime_packaging.py tests/test_installed_substrate_boundary.py tests/test_shell_scripts_name_real_modules.py tests/test_sync_kernel.py tests/orchestration/session/test_parked_session_resumes.py tests/orchestration/applications/test_golden_master.py -q -p no:cacheprovider` returns 0
- `npx tsx harness/run_gates.ts --names trace_reader` returns 0, after `npm run build`

## observation contract

The install script runs whole. `test_sync_kernel.py` starts `sync-kernel.sh` in a disposable checkout and runs the whole update on disposable bundles; `test_runtime_packaging.py` starts the packager in one. The gate `trace_reader` reads a launch of the built app with the moved script.

For the close of the pass: `scripts/release/fetch-python-runtime.sh` and the packed app, as `RUNBOOK.md` gives them.

## rules

- The form, "Scripts": one folder for each purpose (comment 26; CPython's `Tools/`).
- 12: every script, check and baseline stays; only the paths they are given change.

## done criteria

`scripts/` holds five folders and its `tsconfig.json`, and nothing outside history names a script where it stood.

## notes

A change that commands make whole is one card (direction 25).

The imports between the checks (`baselines.entries`, `source_files`, `check_names`) keep their names, because those files stand together.

The lexicons of the language measures say `built_by = "scripts/build_lexicon_…"`. Those two scripts are in substrate and have not moved.

`build_syllables_cmudict.py` writes its own path into the head of the table it makes, so a table made from now on names the new one. The committed table is not made again.

`scripts/checks/baselines/entries/.gitkeep` moves here. The card of the checks that takes it away comes later.

`../substrate` names the install script in three documents. They are in the other repository, so card 853 has them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder ordered, with what names its files: one concept.
