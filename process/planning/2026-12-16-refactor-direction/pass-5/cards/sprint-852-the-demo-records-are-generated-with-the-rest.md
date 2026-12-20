---
id: 852
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 852 — the demo records are generated with the rest

*Committed in substrate-ui.*

## scope

`demo_topologies.py` and `gen_demo_records.py` leave the root of the repository for `scripts/generate/`. Every setting and test that names them follows. The records they make, and the command that makes them, stay as they are.

## prerequisites

- 413, 419 (leave the imports of the two files as quoted here)
- 851 (makes the folder, and the checks read `scripts/*/*.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, the row of the two files
- `demo_topologies.py`, `gen_demo_records.py`
- `electron-builder.config.js`, `.jscpd.json`, `setup.cfg`, `.gitignore`
- `scripts/checks/check_complexity.py`, `scripts/checks/check_dead_code.py`, `scripts/checks/mutate_changed.sh`
- `tests/conftest.py`, `_demo_records`; `tests/test_server_composition_111.py`; `tests/test_check_dead_code.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `gen_demo_records.py <runs-dir>` writes the same records under the same names, and refuses to run without a folder.
- The packed app holds `demo_topologies.py`, as it does today, at its new path. Nothing in the app reads it.
- The complexity, dead-code, duplicate and mutation checks read both files still: each of them reads `scripts/`.

## artifact contract

### Files created

- `scripts/generate/demo_topologies.py`, `scripts/generate/gen_demo_records.py`, by `git mv`

### Files modified

- `scripts/generate/gen_demo_records.py`
- what names the two files: `electron-builder.config.js`, `.jscpd.json`, `setup.cfg`, `.gitignore`, `scripts/checks/check_complexity.py`, `check_dead_code.py`, `mutate_changed.sh`, `complexity_baseline.json`, `dead_code_baseline.json`, `baselines/names.json`, `tests/test_server_composition_111.py`, `tests/test_check_dead_code.py`, two paragraphs of `WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The moves:

```
git mv demo_topologies.py gen_demo_records.py scripts/generate/
```

2. The lists in which each name has a line of its own, and which hold `scripts` already:

```
perl -ni -e 'print unless /^\s*"?(demo_topologies|gen_demo_records)\.py"?,?\s*$/' .jscpd.json setup.cfg scripts/checks/check_complexity.py scripts/checks/check_dead_code.py
```

3. The paths:

```
perl -pi -e 's{"demo_topologies\.py"}{"scripts/generate/demo_topologies.py"}' electron-builder.config.js
perl -pi -e 's{"(file|path)": "(demo_topologies|gen_demo_records)\.py"}{"$1": "scripts/generate/$2.py"}' scripts/checks/complexity_baseline.json scripts/checks/dead_code_baseline.json
perl -pi -e 's{"substrate-ui/(demo_topologies|gen_demo_records)\.py"}{"substrate-ui/scripts/generate/$1.py"}' scripts/checks/baselines/names.json
perl -pi -e 's{via gen_demo_records\.py}{via scripts/generate/gen_demo_records.py}' .gitignore
perl -pi -e 's{REPO / "gen_demo_records\.py"}{REPO / "scripts" / "generate" / "gen_demo_records.py"}' tests/test_server_composition_111.py
perl -pi -e 's{, demo_topologies\.py is demo_topologies\.\*}{}' scripts/checks/mutate_changed.sh
perl -pi -e 'next if /^\| 20\d\d-/; s{, `demo_topologies\.py`, `gen_demo_records\.py` and `scripts/` at}{ and `scripts/` at}; s{names `demo_topologies\.py`, `gen_demo_records\.py` and `scripts/`}{names `scripts/`}' WORKING_AGREEMENT.md
```

4. **`scripts/generate/gen_demo_records.py`**. A script finds its neighbors beside it, and no longer the packages at the root. Old:

```python
from topologies.session.session_vocabulary.kinds import SUBSTRATE_LAUNCH_VARS
```

The line goes. Old:

```python
import asyncio
import shutil
from pathlib import Path
```

New:

```python
import asyncio
import shutil
import sys
from pathlib import Path
```

Old:

```python
from demo_topologies import resumable_topology, scripted_calls_topology
```

New:

```python
from demo_topologies import resumable_topology, scripted_calls_topology

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from topologies.session.session_vocabulary.kinds import SUBSTRATE_LAUNCH_VARS  # noqa: E402
```

Old:

```python
if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
```

New:

```python
if __name__ == "__main__":
    if len(sys.argv) != 2:
```

In the docstring. Old:

```
    SUBSTRATE_HOME=/tmp/demo-home uv run python ../substrate-ui/gen_demo_records.py
```

New:

```
    SUBSTRATE_HOME=/tmp/demo-home uv run python scripts/generate/gen_demo_records.py
```

5. **`tests/test_check_dead_code.py`**. The line goes, and `"scripts"`, which covers the file now, is asked for in its place. Old:

```python
    assert "gen_demo_records.py" in command
```

New:

```python
    assert "scripts" in command
```

6. The format:

```
uv run --project . ruff format scripts/generate/gen_demo_records.py tests/test_server_composition_111.py
```

### Content assertions

- `sh -c 'test "$(ls *.py | tr "\n" " ")" = "server.py signals_gen.py vulture_whitelist.py "'`
- No live file names them at the root:

```
sh -c '! git grep -nP "(?<!scripts/generate/)(?<![\w.])(demo_topologies|gen_demo_records)\.py" -- "*.js" "*.json" "*.cfg" "*.sh" .gitignore scripts/checks WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:(\| 20[0-9]{2}-|\| The program)"'
```

- The package still takes the file, and the file is there:

```
node -e 'const built = require("./electron-builder.config.js"); const named = "scripts/generate/demo_topologies.py"; for (const list of [built.asarUnpack, built.files]) if (!list.includes(named) || list.includes("demo_topologies.py")) process.exit(1); require("node:fs").accessSync(named)'
```

- The script writes every record it wrote:

```
sh -c 'runs="$(mktemp -d)"; uv run --project . python scripts/generate/gen_demo_records.py "$runs" && test "$(LC_ALL=C ls "$runs" | tr "\n" " ")" = "demo_broken.record demo_delegate.record demo_delegate_child.record demo_delegate_child2.record demo_diff_a.record demo_diff_b.record demo_failed.record demo_paused.record demo_resumable.record demo_solo_chat.record demo_torn.record " || { ls "$runs"; exit 1; }'
```

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/checks/mutate_changed.sh` returns 0
- `uv run --project . python -m pytest tests/test_server_composition_111.py tests/test_check_dead_code.py tests/test_check_complexity.py tests/test_substrate_import_boundary.py tests/test_server.py tests/test_server_records_bundles.py -q -p no:cacheprovider` returns 0

## observation contract

Every test run makes the demo records first, through `tests/conftest.py`, so each test command above runs both files.

For the close of the pass: the packed app, whose list of files this card changes.

## rules

- The form: the two files make records for tests, and stand in `scripts/generate/`.
- 9: `topologies` is imported after the root is on the path, as the other scripts of the folder import it.

## done criteria

The root holds the script of the server, the generated names and the whitelist of vulture, and the demo records are made as before.

## notes

`tests/conftest.py` does not change: card 851 put `scripts/generate` on its path.

One assertion named the old path (C12). What it asked, that vulture scans the file, the folder answers now.

`scripts` is a package to import-linter, and the root was none. The two files come under the contracts `public-names-only` and `no-test-helpers-or-command-line-of-substrate`. They use public names alone, and the run of `lint-imports` shows it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files moved, with what names them: one concept.
