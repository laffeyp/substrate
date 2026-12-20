---
id: 957
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 957 — the old folder of the session tests is gone

*Committed in substrate-ui.*

## scope

The last two files leave `tests/orchestration/`. `test_parked_session_record_sources_agree.py` goes to the tests of the session's records. `test_background_four_steps.py` goes, because card 956 has put its test in substrate, whose tools it checks. The folder is gone, and nothing names it but history.

## prerequisites

- 942 (the fixtures), 943 (`LIMITED_FOLDERS`), 953 (the folder of the records), 955 (leaves the two files alone)
- 956, committed in substrate (the new place of the four steps)

## context_files

- `../standards/python-form.md`, rule 10
- `../sdd-kit-3/AGENTS.md`
- `tests/orchestration/session/test_parked_session_record_sources_agree.py`, as card 942 leaves it
- `tests/orchestration/background_work/test_background_four_steps.py`
- `../substrate/tests/substrate_tools/test_background_server.py`
- `tests/conftest.py`, `LIMITED_FOLDERS`
- `tests/topologies/session/test_background_bash_real_model.py`, its docstring
- `WORKING_AGREEMENT.md`, the row of the Python tests, as card 955 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, but for `test_a_background_server_is_started_read_fetched_and_stopped`. It names tools that are not of this repository, and card 956 holds its four steps and every assertion (C12).
- Every other test keeps its limit of 30 seconds.
- `tests/test_substrate_import_boundary.py` stays at the top of `tests/`. It checks the modules at the root, as `tests/test_structure.py` stands at the top in substrate.
- History does not change: the list is in card 941.

## artifact contract

### Files created

- `tests/topologies/session/session_records/test_parked_session_record_sources_agree.py`, by `git mv`

### Files removed

- `tests/orchestration/background_work/test_background_four_steps.py`

### Files modified

- `tests/conftest.py`, one line; `tests/topologies/session/test_background_bash_real_model.py`, its docstring; `WORKING_AGREEMENT.md`, one row

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The new test is in substrate, and the names of the tests here are written down before anything moves:

```
git -C ../substrate cat-file -e HEAD:tests/substrate_tools/test_background_server.py
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-957.txt"
test -s "${TMPDIR:-/tmp}/tests-before-957.txt"
```

If the first command fails, the builder stops: card 956 is not committed.

2. The move and the removal:

```
git mv tests/orchestration/session/test_parked_session_record_sources_agree.py tests/topologies/session/session_records/
git rm -q tests/orchestration/background_work/test_background_four_steps.py
find tests -name __pycache__ -type d -prune -exec rm -r {} +
find tests -type d -empty -delete
```

3. The fixtures, three folders up now:

```
perl -pi -e 's{(Path\(__file__\)\.resolve\(\))\.parents\[2\](?= / "fixtures")}{$1.parents[3]}' tests/topologies/session/session_records/test_parked_session_record_sources_agree.py
```

4. **`tests/conftest.py`**, in `LIMITED_FOLDERS`. This line goes:

```python
        "orchestration",
```

5. **`tests/topologies/session/test_background_bash_real_model.py`**, its docstring. Old:

```
made in every try got a right result; `test_background_four_steps.py` holds the same four steps
with scripted calls, which is where the product's part is proved.
```

New:

```
made in every try got a right result. Substrate's `test_background_server.py` holds the same four
steps with scripted calls.
```

6. **`WORKING_AGREEMENT.md`**, the row of the Python tests. Old:

```
then `tests/harness/` and `tests/scripts/`;
```

New:

```
then `tests/harness/` and `tests/scripts/`, and at the top the tests of the modules at the root;
```

7. The format, and the files known to git:

```
uv run --project . ruff format tests/conftest.py tests/topologies/session/session_records/test_parked_session_record_sources_agree.py tests/topologies/session/test_background_bash_real_model.py
git add -A tests
```

### Content assertions

- **The folder is gone:** `test ! -e tests/orchestration && test -z "$(git ls-files tests/orchestration)"`
- The same tests are collected, by name, but for the one that is in substrate:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff <(grep -vx "test_a_background_server_is_started_read_fetched_and_stopped" "${TMPDIR:-/tmp}/tests-before-957.txt") -'
```

- Only that one line was taken out: `test "$(grep -cx 'test_a_background_server_is_started_read_fetched_and_stopped' "${TMPDIR:-/tmp}/tests-before-957.txt")" -eq 1`
- `test "$(git ls-files tests | grep -E '^tests/[^/]+$' | tr '\n' ' ')" = "tests/conftest.py tests/test_substrate_import_boundary.py "`
- Every test in a limited folder has a limit:

```
uv run --project . python - tests/backend/applications tests/command_line tests/fixtures tests/support tests/topologies <<'PY'
import sys

import pytest


class Limits:
    def pytest_collection_finish(self, session):
        unlimited = [i.nodeid for i in session.items if i.get_closest_marker("timeout") is None]
        assert session.items and not unlimited, unlimited


options = ["--collect-only", "-q", "-p", "no:cacheprovider"]
raise SystemExit(pytest.main([*sys.argv[1:], *options], plugins=[Limits()]))
PY
```

- Nothing but history names the old folder or the test that went:

```
sh -c '! git grep -nE "tests/orchestration|\"orchestration\"|test_background_four_steps" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)gitleaks-baseline.json" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'
```

### Command exit codes

- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests/topologies/session/session_records tests/test_substrate_import_boundary.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: a test stands in the folder of the module whose behavior it checks. The parked session's record is the session's, and the bash tools are substrate's.

## done criteria

`tests/orchestration/` does not exist, and `tests/` is laid out as the code is.

## notes

The four steps are tested in substrate by `tests/substrate_tools/test_background_server.py`. Here the test with a live model takes them through a session.

`check_names.py` and `check_private_imports.py` also read substrate's files. The new test there has no finding that the baselines would have to hold.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One folder emptied, with what names it: one concept.
