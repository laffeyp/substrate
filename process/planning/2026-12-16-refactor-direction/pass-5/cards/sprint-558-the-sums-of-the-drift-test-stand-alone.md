---
id: 558
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 558 — the sums of the drift test stand alone

*Committed in substrate-ui.*

## scope

In `topologies/session/language_analysis/text_measurement/drift.py` the running sums of the Page-Hinkley test are a class of their own, `_Deviations`. `PageHinkley` adds the warm-up and the alarm to it, and `trajectory` uses the sums without reaching into the detector. Every alarm and every statistic is the one of today.

## prerequisites

- 555

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/text_measurement/drift.py`
- `tests/language/test_language_drift_305.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The arithmetic keeps its order: the mean moves first, then the deviation is taken from the new mean, then each sum, then its extreme.
- The sums stay running totals. `sum()` of floats corrects its rounding since Python 3.12 and would give other last digits.
- `detect` and `trajectory` refuse a warm-up below 2 with the text of today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/text_measurement/drift.py`
- `tests/language/test_language_drift_305.py`, one test more

### Edits

1. **`drift.py`**, from `class PageHinkley:` (line 51) to the end of `detect` (line 106). New:

```python
class _Deviations:
    def __init__(self, delta: float) -> None:
        self._delta = delta
        self._count = 0
        self._mean = 0.0
        self._up = 0.0
        self._down = 0.0
        self._least_up = math.inf
        self._most_down = -math.inf

    def add(self, value: float) -> tuple[float, float]:
        self._count += 1
        self._mean += (value - self._mean) / self._count
        deviation = value - self._mean
        self._up += deviation - self._delta
        self._down += deviation + self._delta
        self._least_up = min(self._least_up, self._up)
        self._most_down = max(self._most_down, self._down)
        return self._up - self._least_up, self._most_down - self._down


def _refuse_a_short_warmup(params: DriftParams) -> None:
    if params.warmup < 2:
        raise ValueError(f"PageHinkley: warmup must be at least 2, got {params.warmup}")


class PageHinkley:
    def __init__(self, params: DriftParams) -> None:
        _refuse_a_short_warmup(params)
        self.params = params
        self._waiting: list[float] = []
        self._scale: float | None = None
        self._deviations = _Deviations(params.delta)

    def update(self, x: float, index: int) -> Alarm | None:
        statistics = self._statistics_after(x)
        if statistics is None:
            return None
        up, down = statistics
        if up > self.params.threshold:
            alarm = Alarm(index, Direction.UP, up)
        elif down > self.params.threshold:
            alarm = Alarm(index, Direction.DOWN, down)
        else:
            return None
        self._start_again()
        return alarm

    def _statistics_after(self, x: float) -> tuple[float, float] | None:
        if self._scale is not None:
            return self._deviations.add(x / self._scale)
        self._waiting.append(x)
        if len(self._waiting) < self.params.warmup:
            return None
        scale = _sample_sd(self._waiting)
        if scale == 0:
            return None
        self._scale = scale
        waited, self._waiting = self._waiting, []
        return [self._deviations.add(value / scale) for value in waited][-1]

    def _start_again(self) -> None:
        self._waiting = []
        self._scale = None
        self._deviations = _Deviations(self.params.delta)


def detect(series: list[float], params: DriftParams) -> list[Alarm]:
    detector = PageHinkley(params)
    alarms = (detector.update(x, index) for index, x in enumerate(series))
    return [alarm for alarm in alarms if alarm is not None]
```

2. `trajectory`, at the end of the file. Old:

```python
def trajectory(series: list[float], params: DriftParams) -> list[tuple[float, float]]:
    ph = PageHinkley(params)
    scale = warmup_scale(series, params.warmup)
    if scale is None:
        return [(0.0, 0.0)] * len(series)
    ph._scale = scale
    return [ph._step(x / scale) for x in series]
```

New:

```python
def trajectory(series: list[float], params: DriftParams) -> list[tuple[float, float]]:
    _refuse_a_short_warmup(params)
    scale = warmup_scale(series, params.warmup)
    if scale is None:
        return [(0.0, 0.0)] * len(series)
    deviations = _Deviations(params.delta)
    return [deviations.add(x / scale) for x in series]
```

3. **`tests/language/test_language_drift_305.py`**, at the end of the file:

```python


def test_an_alarm_carries_the_statistic_of_the_trajectory() -> None:
    series = [10.0, 11.0, 9.0, 10.5, 9.5] * 4 + [30.0] * 10

    first = detect(series, DEFAULT_DRIFT)[0]

    up, _down = trajectory(series, DEFAULT_DRIFT)[first.index]
    assert first.direction is Direction.UP and first.statistic == up
```

### Content assertions

- `sh -c '! grep -nE "ph\._|_reset" topologies/session/language_analysis/text_measurement/drift.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/text_measurement/drift.py tests/language/test_language_drift_305.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/text_measurement/drift.py tests/language/test_language_drift_305.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/language_analysis/text_measurement/drift.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/text_measurement/drift.py tests/language/test_language_drift_305.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/language/test_language_drift_305.py tests/orchestration/language/test_language_producer.py tests/orchestration/language/test_language_view.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_both_directions_agree_with_river` compares 600 first alarms with another program's detector.

## rules

- 11 and 15: the sums hide their state, and the detector is built from them.
- 15: `_reset` set attributes that `__init__` did not show; each is now set in `__init__`.

## done criteria

Nothing in the module reads a private attribute of another object.

## notes

`trajectory` is called by the tests alone and keeps its entry in the dead-code baseline. `params` is the word of `DriftParams`, and the four names of this file stay in the baseline of names.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
