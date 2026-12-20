---
id: 942
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 942 — the fixtures of the tests are in one folder

*Committed in substrate-ui.*

## scope

What `tests/orchestration/fixtures/` holds moves into `tests/fixtures/`: the committed records, the pinned streams, the heads, the tables and `session_ci_topology.py`. The tests that read them, the two scripts that write records and the documents follow. No fixture changes by a byte. `tests/conftest.py` no longer puts `tests/orchestration` on the path.

## prerequisites

- 941 (`support` is found in `tests/`)
- 854 (leaves the lines of `tests/conftest.py`), 887 (leaves the two scripts)

## context_files

- `../standards/python-form.md`, rules 7 and 10
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Tests"
- `tests/conftest.py`
- `scripts/generate/gen_ci_records.py`, `scripts/generate/gen_parked_session_record.py`
- `scripts/checks/smallest_test_set.ts`, `PY_SEARCH_ROOTS`
- `tests/test_server.py`, `CODE_REVIEW_RECORD`; `tests/test_damage_inside_a_record.py`, `FIXTURE_RECORD`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- Every fixture keeps its bytes and its name. The two folders `tool_args/` hold files of different names, and become one.
- No test that compares with a committed file passes over it because the file is missing.
- The record scripts write to the folder the tests read.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- the contents of `tests/orchestration/fixtures/` in `tests/fixtures/`, by `git mv`

### Files modified

- the tests that read a fixture by a path, by commands
- `scripts/generate/gen_ci_records.py`, `scripts/generate/gen_parked_session_record.py`, `scripts/checks/baselines/names.json`, `WORKING_AGREEMENT.md`, by commands
- by hand: `tests/conftest.py`, `scripts/checks/smallest_test_set.ts`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything moves:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-942.txt"
test -s "${TMPDIR:-/tmp}/tests-before-942.txt"
```

2. The moves. The one test in the folder stays until card 943:

```
git mv tests/orchestration/fixtures/characterization tests/orchestration/fixtures/heads tests/orchestration/fixtures/name_map_session.json tests/orchestration/fixtures/parked_session.record tests/orchestration/fixtures/pattern_records tests/orchestration/fixtures/records tests/orchestration/fixtures/session_ci_topology.py tests/orchestration/fixtures/sessions tests/orchestration/fixtures/three_turns.json tests/fixtures/
git mv tests/orchestration/fixtures/tool_args/skill_and_runs.json tests/fixtures/tool_args/skill_and_runs.json
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. What names the folder by its path:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)handoffs' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' ':(exclude)package-lock.json')
git grep -Ilz 'tests/orchestration/fixtures' -- "${LIVE[@]}" | xargs -0 perl -pi -e 'next if /^\| 20\d\d-/; s{(?<!substrate/)tests/orchestration/fixtures\b}{tests/fixtures}g'
perl -pi -e 's{"tests" / "orchestration"}{"tests"}g' scripts/generate/gen_ci_records.py scripts/generate/gen_parked_session_record.py
```

4. The paths a test works out from its own place. A test in a folder of `tests/orchestration/` found the fixtures one folder up, and finds them two folders up:

```
git grep -lz '__file__' -- 'tests/orchestration/*/*.py' | xargs -0 perl -0777 -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[1\](?=\s*/ "fixtures)}{$1.parents[2]}g; s{Path\(__file__\)\.parent\.parent(?=\s*/ "fixtures")}{Path(__file__).parents[2]}g'
perl -pi -e 's{"orchestration/fixtures/}{"fixtures/}' tests/test_damage_inside_a_record.py
perl -0777 -pi -e 's{\s*/ "orchestration"(?=\s*/ "fixtures")}{}' tests/test_server.py
```

5. **`tests/conftest.py`**. `support` and `fixtures` are both found in `tests/`, which pytest puts on the path. This line goes:

```python
sys.path.insert(0, os.path.join(_REPO, "tests", "orchestration"))
```

6. **`scripts/checks/smallest_test_set.ts`**, in `PY_SEARCH_ROOTS`. This line goes:

```ts
  "tests/orchestration",
```

7. The format of what changed, and the new files known to git:

```
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff --name-only -z -- '*.py' ':(exclude)signals_gen.py' | xargs -0 uv run --project . ruff format
npx prettier --write --log-level warn scripts/checks/smallest_test_set.ts
git add -A tests
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-942.txt" -'
```

- `test "$(git ls-files tests/orchestration/fixtures)" = "tests/orchestration/fixtures/test_defect_ci_topology_empty_turns.py"`
- Every fixture has its bytes: `sh -c 'test "$(git ls-tree -r HEAD tests/orchestration/fixtures tests/fixtures | grep -v "\.py" | cut -d" " -f3 | cut -f1 | sort)" = "$(git ls-files -s tests/fixtures | grep -v "\.py" | cut -d" " -f2 | sort)"'`
- No test looks for a fixture where none is: `sh -c '! git grep -nE "parents\[1\] / \"fixtures|parent\.parent / \"fixtures|\"orchestration\"" -- tests scripts'`
- The record scripts find the topology and name the folder the tests read: `uv run --project . python -c 'import sys; sys.path[:0] = ["scripts/generate"]; import gen_ci_records, gen_parked_session_record; assert all(gen_ci_records.session_record_root(name).is_dir() for name in gen_ci_records.CI_SESSION_RECORDS); assert gen_parked_session_record.PARKED_RECORD.is_dir()'`
- `sh -c '! git grep -n "tests/orchestration/fixtures" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests scripts` returns 0
- `uv run --project . ruff format --check tests scripts` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `npx prettier --check --log-level warn scripts/checks/smallest_test_set.ts` returns 0
- `npx tsc -p scripts` returns 0
- `sh -c 'git grep -lzE "\"fixtures|fixtures[./]|ci_session" -- "tests/test_*.py" "tests/language/test_*.py" "tests/orchestration/**/test_*.py" | xargs -0 uv run --project . python -m pytest -q -p no:cacheprovider -m "not realmodel"'` returns 0

## observation contract

None; the card changes no behavior. The last command runs every test that reads a fixture.

## rules

- 10: the form names one `tests/fixtures/`.
- 12: one folder of fixtures, not two with the same name on one path.

## done criteria

Every committed fixture of the tests stands in `tests/fixtures/`, and one path leads to it.

## notes

Two folders named `fixtures` were one package to Python, because both `tests/` and `tests/orchestration/` were on the path. After this card there is one, but for the test that card 943 moves.

`gen_parked_session_record.py` is not run: the record stands for an earlier version and is never written again. The assertion only asks where the script would write.

`tests/fixtures/language/` was there already, and the studies in `scripts/archive/` read it where it is.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder filled, with what names its files: one concept.
