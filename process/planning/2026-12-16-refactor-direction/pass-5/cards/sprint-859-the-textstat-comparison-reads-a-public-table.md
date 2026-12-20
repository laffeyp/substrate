---
id: 859
status: pending
phase: 5
pass_kind: functional
---

# Sprint 859 — the comparison with textstat reads a public table

*Committed in substrate-ui.*

## scope

`language_crosscheck_textstat.py` read the private `_cmu` of `measures.py`. The table of known syllable counts has a public name, `known_syllables`, and the script finds the root of the repository again.

## prerequisites

- 559 (changes the lines beside `_cmu`)
- 851 (moves the script)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `scripts/archive/language_crosscheck_textstat.py`
- `topologies/session/language_analysis/text_measurement/measures.py`, `_cmu` and `syllables`
- `tests/language/test_language_measures_304.py`, line 209

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- The table, the syllable count of every word and the two printed lines stay.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/text_measurement/measures.py`
- `tests/language/test_language_measures_304.py`
- `scripts/archive/language_crosscheck_textstat.py`

### Edits

1. The name, in its module and its test:

```
perl -pi -e 's/\b_cmu\b/known_syllables/g' topologies/session/language_analysis/text_measurement/measures.py tests/language/test_language_measures_304.py
```

2. **`scripts/archive/language_crosscheck_textstat.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Compare the app's readability measures with those of textstat on 600 recorded replies.

It prints how far the two dictionaries agree on the syllables of the words both hold, and the
difference in Flesch reading ease for each reply; docs/language/measures.md holds the result. It is
no test: textstat downloads a dictionary at its first use. textstat is no dependency of the project
either, because its wheel installs a package named `tests`, which hides this repository's. Run:

    uv run --with textstat==0.7.13 python scripts/archive/language_crosscheck_textstat.py
"""

from __future__ import annotations

import json
import statistics
import sys
import warnings
from pathlib import Path

import textstat
from textstat.backend.utils._get_cmudict import get_cmudict

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from topologies.session.language_analysis.text_measurement import parse, words  # noqa: E402
from topologies.session.language_analysis.text_measurement.measures import (  # noqa: E402
    known_syllables,
    readability,
)

REPLIES = ROOT / "tests/fixtures/language/replies/length_drift_2026-10-12_k299"
REPLY_FILES = ("glm-5.2_cloud.jsonl", "kimi-k2.7-code_cloud.jsonl")


def recorded_replies() -> list[str]:
    lines = [
        line
        for name in REPLY_FILES
        for line in (REPLIES / name).read_text(encoding="utf-8").splitlines()
    ]
    if len(lines) != 600:
        raise AssertionError(f"expected 600 replies, found {len(lines)}")
    return [json.loads(line)["text"] for line in lines]


def vowel_count(pronunciation: list[str]) -> int:
    return sum(sound[-1].isdigit() for sound in pronunciation)


def dictionaries_line() -> str:
    theirs, ours = get_cmudict("en_US") or {}, known_syllables()
    shared = [word for word in theirs if word in ours]
    same = sum(ours[word] == vowel_count(theirs[word][0]) for word in shared)
    return (
        f"dictionaries: ours {len(ours)}, NLTK {len(theirs)}, "
        f"shared {len(shared)}, same count {same}"
    )


def flesch_difference(text: str) -> float:
    parsed = parse(text)
    ours = readability(words(parsed), len(parsed.sentences))["flesch_reading_ease"]
    return ours - textstat.flesch_reading_ease(text)


def flesch_line(replies: list[str]) -> str:
    differences = [flesch_difference(text) for text in replies]
    low, _, high = statistics.quantiles(differences, n=4)
    return (
        f"flesch, ours - textstat over {len(differences)} replies: "
        f"median {statistics.median(differences):.2f}, quartiles {low:.2f} / {high:.2f}, "
        f"range {min(differences):.2f} to {max(differences):.2f}"
    )


def main() -> None:
    warnings.filterwarnings("ignore")
    replies = recorded_replies()
    print(dictionaries_line())
    print(flesch_line(replies))


if __name__ == "__main__":
    main()
```

3. `uv run --project . ruff format scripts/archive topologies/session/language_analysis tests/language`

### Content assertions

- `sh -c '! git grep -n "\b_cmu\b" -- "*.py" ":(exclude)_deprecated" ":(exclude)process"'`
- The script reads the replies and gets past its imports, with a textstat written here that gives each text the score of the app less one:

```
uv run --project . python - <<'PY' | tee "$TMPDIR/crosscheck.out"
import runpy
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from topologies.session.language_analysis.text_measurement import parse, words
from topologies.session.language_analysis.text_measurement.measures import readability


def ease(text):
    parsed = parse(text)
    return readability(words(parsed), len(parsed.sentences))["flesch_reading_ease"] - 1


for name in ("textstat", "textstat.backend", "textstat.backend.utils", "textstat.backend.utils._get_cmudict"):
    sys.modules[name] = types.ModuleType(name)
sys.modules["textstat"].flesch_reading_ease = ease
sounds = {"hash": [["HH", "AE1", "SH"]], "zzqx": [["Z"]]}
sys.modules["textstat.backend.utils._get_cmudict"].get_cmudict = lambda language: sounds
runpy.run_path("scripts/archive/language_crosscheck_textstat.py", run_name="__main__")
PY
grep -q "NLTK 2, shared 1, same count 1" "$TMPDIR/crosscheck.out"
grep -q "600 replies: median 1.00, quartiles 1.00 / 1.00, range 1.00 to 1.00" "$TMPDIR/crosscheck.out"
```

### Command exit codes

- `uv run --project . ruff check scripts/archive topologies/session/language_analysis tests/language` returns 0
- `uv run --project . ruff format --check scripts/archive topologies/session/language_analysis tests/language` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 scripts/archive/language_crosscheck_textstat.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/archive/language_crosscheck_textstat.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/language/test_language_measures_304.py -q -p no:cacheprovider` returns 0

## observation contract

None; the app counts syllables as it did. The run against the real textstat downloads a dictionary, and is a person's.

## rules

- 11 and 14: the description tells what the script does, and each printed line has its function.
- 17: `_cmu` named a source; the function gives the syllables that are known.

## done criteria

No script reads a private name of the app, and the comparison can be run again.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One script, and one name in its module and its test: one concept.
