---
id: 559
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 559 — the fluctuation of one window is a function

*Committed in substrate-ui.*

## scope

`dfa` in `topologies/session/language_analysis/text_measurement/measures.py` asks `_fluctuation` for the spread of the walk in windows of one size, and fits the line itself. The pattern of the vowels stands with the other constants. The docstring loses a word of a plan.

## prerequisites

- 555

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/text_measurement/measures.py`
- `tests/language/test_language_measures_304.py`, `test_dfa_agrees_with_nolds`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The squares of the windows are added one window after another, with `+=`. `sum()` over the windows would correct its rounding (Python 3.12) and give other last digits.
- A size with no whole window, or with no spread, is left out of the fit, as today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/text_measurement/measures.py`
- `tests/language/test_language_measures_304.py`, one test more

### Edits

1. **`measures.py`**, the first line of its docstring. Old:

```python
"""Form measures on one text (kind 1), each to its published definition.
```

New:

```python
"""Measures of the form of one text, each to its published definition.
```

2. Its constants. Old:

```python
    "burstiness_occurrences": MIN_OCCURRENCES_BURSTINESS,
}
```

New:

```python
    "burstiness_occurrences": MIN_OCCURRENCES_BURSTINESS,
}

_VOWELS = re.compile(r"[aeiouy]+")
```

and, between `_cmu` and `syllables`, the line goes with the blank lines that follow it:

```python
_VOWELS = re.compile(r"[aeiouy]+")


```

3. `dfa`, the whole function. New:

```python
def _fluctuation(walk: Sequence[float], size: int) -> float:
    places = list(range(size))
    windows = len(walk) // size
    squares = 0.0
    for start in range(0, windows * size, size):
        window = walk[start : start + size]
        slope, intercept = _ols(places, window) if size > 1 else (0.0, window[0])
        squares += sum(
            (y - (slope * x + intercept)) ** 2 for x, y in zip(places, window, strict=True)
        )
    return math.sqrt(squares / (windows * size))


def dfa(series: Sequence[float], windows: Sequence[int] | None = None) -> float | None:
    sizes = list(windows) if windows is not None else dfa_windows(len(series))
    if len(sizes) < 2:
        return None
    mean = sum(series) / len(series)
    walk = list(accumulate(x - mean for x in series))
    spreads = [(size, _fluctuation(walk, size)) for size in sizes if size <= len(series)]
    fitted = [(math.log(size), math.log(spread)) for size, spread in spreads if spread > 0]
    if len(fitted) < 2:
        return None
    return _ols([size for size, _ in fitted], [spread for _, spread in fitted])[0]
```

4. Its imports. Old:

```python
from functools import cache
from importlib import resources
```

New:

```python
from functools import cache
from importlib import resources
from itertools import accumulate
```

5. **`tests/language/test_language_measures_304.py`**, after `test_dfa_agrees_with_nolds`:

```python


def test_dfa_leaves_out_a_window_longer_than_the_series_and_one_with_no_spread() -> None:
    series = [float(1 + (x * x) % 7) for x in range(40)]

    assert m.dfa(series, [4, 8, 400]) == m.dfa(series, [4, 8])
    assert m.dfa([1.0] * 40, [4, 8]) is None
    assert m.dfa(series, [4]) is None
```

### Content assertions

- `sh -c 'test "$(grep -c "^_VOWELS" topologies/session/language_analysis/text_measurement/measures.py)" -eq 1'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/text_measurement/measures.py tests/language/test_language_measures_304.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/text_measurement/measures.py tests/language/test_language_measures_304.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/language_analysis/text_measurement/measures.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/text_measurement/measures.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/language -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_dfa_agrees_with_nolds` compares three series with another program's, to nine places.

## rules

- 12: `itertools.accumulate` is the running total of the walk.
- 14: one function measures a size, and one fits the sizes.

## done criteria

`dfa` names its steps, and the numbers are those of today.

## notes

`accumulate` adds one value after another, as the loop did. The other measures of the module do one thing each and were read against rules 11 to 21 without a change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
