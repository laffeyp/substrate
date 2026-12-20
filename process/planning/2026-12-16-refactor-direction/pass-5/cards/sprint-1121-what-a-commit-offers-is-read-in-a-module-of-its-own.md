---
id: 1121
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1121 — what a commit offers is read in a module of its own

*Committed in substrate.*

## scope

`scripts/offers.py` holds what reads the offers of a commit: the kinds, the sources and the readers. `scripts/compare_offers.py` keeps the rulings, the comparison and the command. No line between the two changes, and the command gives the same output.

## prerequisites

- 1088, 1089, 1090 and every other card of `DECK-closing-a.md` that changes `scripts/compare_offers.py` or its test
- 1087 (writes the row of the working agreement)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/compare_offers.py`, `tests/scripts/test_compare_offers.py`
- `scripts/diff_regenerated_records.py`, which also imports the module beside it
- `tests/scripts/test_wrap_typescript.py`, which also puts `scripts/` on the path

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The command, its arguments, its output and its exit codes stay as they are.

## artifact contract

### Files created

- `scripts/offers.py`

### Files modified

- `scripts/compare_offers.py`
- `tests/scripts/test_compare_offers.py`, its imports
- `process/WORKING_AGREEMENT.md`, one row

### Edits

Run from the root of the repository.

1. What the command says today, for the comparison at the end:

```
uv run --locked --extra dev --python 3.12 python scripts/compare_offers.py pass1-before-build HEAD scripts/offer_changes.toml > "${TMPDIR:-/tmp}/offers-1121"
```

2. The move. Everything from the line `CLICK_PACKAGES = (…` to the line before `class Change(NamedTuple):` goes to the new file, below its own head:

```
uv run --locked --extra dev --python 3.12 python - <<'PY'
from pathlib import Path

FIRST, LAST = "\nCLICK_PACKAGES = (", "\nclass Change(NamedTuple):"
HEAD = '''"""Reads what a repository offers at a commit, from the text of its files."""

from __future__ import annotations

import ast
import io
import subprocess
import tarfile
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from enum import StrEnum
from pathlib import Path
from typing import NamedTuple
'''
IMPORTS = '''from __future__ import annotations

import argparse
import sys
import tomllib
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import NamedTuple

from offers import Declaration, Offer, offers_of, sources_at

'''

command = Path("scripts/compare_offers.py")
text = command.read_text(encoding="utf-8")
assert text.count(FIRST) == text.count(LAST) == 1
before, _, rest = text.partition(FIRST)
moved, _, kept = rest.partition(LAST)
license_lines = "".join(text.splitlines(keepends=True)[:2])
description = before[: before.index("from __future__ import annotations")]
Path("scripts/offers.py").write_text(
    license_lines + HEAD + FIRST + moved.rstrip() + "\n", encoding="utf-8"
)
command.write_text(description + IMPORTS + LAST + kept, encoding="utf-8")
PY
```

3. **`tests/scripts/test_compare_offers.py`**. Old:

```python
import subprocess

import pytest

from scripts.compare_offers import main
```

New:

```python
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))

from compare_offers import main  # noqa: E402
```

4. **`process/WORKING_AGREEMENT.md`**, in the row that begins `| What one commit offered and another does not |`. Old:

```
| `scripts/compare_offers.py`; `scripts/offer_changes.toml` |
```

New:

```
| `scripts/compare_offers.py`, with `scripts/offers.py`, which reads the offers of a commit; `scripts/offer_changes.toml` |
```

5. The format and the new file known to git:

```
uv run --locked --extra dev --python 3.12 ruff format scripts/offers.py scripts/compare_offers.py tests/scripts/test_compare_offers.py
git add scripts/offers.py
```

### Content assertions

- The command gives what it gave: `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/compare_offers.py pass1-before-build HEAD scripts/offer_changes.toml | diff "${TMPDIR:-/tmp}/offers-1121" -'`
- Every class and function stands once, as it stood:

```
uv run --locked --extra dev --python 3.12 python - <<'PY'
import ast
import subprocess
from pathlib import Path


def declared(text):
    return [ast.dump(node) for node in ast.parse(text).body if isinstance(node, ast.ClassDef | ast.FunctionDef)]


old = subprocess.run(["git", "show", "HEAD:scripts/compare_offers.py"], capture_output=True, text=True, check=True).stdout
new = declared(Path("scripts/offers.py").read_text()) + declared(Path("scripts/compare_offers.py").read_text())
assert new == declared(old)
PY
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/offers.py scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/offers.py scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/offers.py scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy --strict scripts/offers.py scripts/compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_compare_offers.py tests/test_structure.py` returns 0

## observation contract

The comparison of two real commits prints the same lines before and after.

## rules

- 11: how an offer is read from the text of a file is one decision, and how two lists of offers are compared is another.
- 14: the size check of substrate-ui reads substrate's files too, and card 1122 would take the one file over its limit of 500 lines.

## done criteria

The readers stand in `scripts/offers.py`, the comparison in `scripts/compare_offers.py`, and the command answers as before.

## notes

The move goes by two lines of the program and quotes nothing between them, so a late correction of card 1088 there does not break it.

`python scripts/compare_offers.py` finds `offers` because Python puts the folder of a script on its path. A test that imports the command as `scripts.compare_offers` would not, so the test puts the folder there itself, as the test of `wrap_comments.py` does.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files of code, one concept.
