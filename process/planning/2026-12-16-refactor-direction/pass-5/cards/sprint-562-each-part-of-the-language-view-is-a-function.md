---
id: 562
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 562 — each part of the language view is a function

*Committed in substrate-ui.*

## scope

`language_view` in `topologies/session/language_analysis/view.py` names what it gathers: the turn of each event, the changes, the shifts and the lanes. Each is a function of the events or the lines. The view is the one of today, byte for byte.

## prerequisites

- 558 (`warmup_span` and `DEFAULT_DRIFT` stay)
- 560 (leaves `language_lines`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/view.py`
- `tests/orchestration/language/test_language_view.py`, `test_defect_final_reply_rule.py`
- `tests/test_language_in_child_722.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The keys of the view and of each row keep their order: the daemon and the child are compared byte for byte.
- `view.read_record` stays a name of the module; a test replaces it.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/view.py`

### Edits

1. **`view.py`**, from `def _series_lines` (line 25) to the end of `_lane` (line 63). New:

```python
def _series_lines(lines: list[dict[str, Any]], stream: LanguageStream) -> list[dict[str, Any]]:
    of_stream = [line for line in lines if line["stream"] == stream]
    if stream is LanguageStream.USER:
        return of_stream
    by_turn: defaultdict[int, list[dict[str, Any]]] = defaultdict(list)
    for line in of_stream:
        by_turn[int(line["turn"])].append(line)
    return [_final_line(by_turn[turn]) for turn in sorted(by_turn)]


def _final_line(replies: list[dict[str, Any]]) -> dict[str, Any]:
    finals = [line for line in replies if is_closing_stop_reason(line.get("stop_reason"))]
    return (finals or replies)[-1]


def _lane(series: list[dict[str, Any]], measure: str) -> dict[str, Any]:
    points = [
        (line, float(value))
        for line in series
        if (value := line["values"]["text"].get(measure)) is not None
    ]
    values = [value for _, value in points]
    span = warmup_span(values, DEFAULT_DRIFT.warmup)
    mean = statistics.fmean(values[:span]) if span is not None else None
    deviation = statistics.stdev(values[:span]) if span is not None else None
    return {
        "warmup_span": span,
        "warmup_end_seq": points[span - 1][0]["seq"] if span is not None else None,
        "mean": mean,
        "sd": deviation,
        "points": [
            {
                "seq": line["seq"],
                "turn": line["turn"],
                "value": value,
                "window": _window_value(line, measure),
                "deviation": (value - mean) / deviation if mean is not None and deviation else None,
            }
            for line, value in points
        ],
    }
```

2. From `def language_view` (line 76) to the end of the file. New:

```python
def language_view(record: Path) -> dict[str, Any]:
    events = list(read_record(record, resolve_blobs=True))
    lines = list(language_lines(events))
    turns = _turn_by_seq(events)
    return {
        "lines": lines,
        "lanes": _lanes(lines),
        "shifts": [
            {
                "seq": event["seq"],
                "turn": turns.get(int(event["payload"]["source_seq"]), -1),
                **event["payload"],
            }
            for event in events
            if event["kind"] == LanguageDrift.__name__
        ],
        "changes": [
            {"seq": event["seq"], "turn": turns[int(event["seq"])], **event["payload"]}
            for event in events
            if event["kind"] == SessionChanged.__name__
        ],
        "warmup": DEFAULT_DRIFT.warmup,
        "last_seq": int(events[-1]["seq"]) if events else -1,
    }


def _turn_by_seq(events: list[dict[str, Any]]) -> dict[int, int]:
    turn = -1
    turns: dict[int, int] = {}
    for event in events:
        if event["kind"] == UserMessage.__name__:
            turn = int(event["payload"]["turn_index"])
        turns[int(event["seq"])] = turn
    return turns


def _lanes(lines: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    lanes: dict[str, dict[str, Any]] = {}
    for stream in (LanguageStream.USER, LanguageStream.MODEL):
        series = _series_lines(lines, stream)
        lanes[str(stream)] = {measure: _lane(series, measure) for measure in WATCHED}
    return lanes
```

3. Its imports. Old:

```python
import statistics
from collections.abc import Mapping
```

New:

```python
import statistics
from collections import defaultdict
from collections.abc import Mapping
```

### Content assertions

- `sh -c '! grep -nE "def _payload|setdefault" topologies/session/language_analysis/view.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/view.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/view.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/language_analysis/view.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/view.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/language tests/test_language_route_168.py tests/test_language_shift_route_172.py tests/test_reread_language_characterization.py tests/test_language_in_child_722.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests read the mean, the spread and each deviation of a lane, the turn of a shift and of a change, and an empty record's view.

## rules

- 12: `defaultdict` groups the lines of a turn.
- 14: the view names its parts, and each part is worked out in one place.

## done criteria

`language_view` holds one expression for each key of the view.

## notes

`_payload` would have given an empty dict for a payload that is no mapping, but no record ever got one from it. A `SessionChanged` with such a payload fails before it, in `language_lines`, which reads its `field` first; a `LanguageDrift` fails at `source_seq`. The writer gave today's view `null`, a list, a string and a number as the payload of each: all eight raise. So the guard goes, and a record that has a view today has the same one.

The lines of a lane were gathered again for each of the thirteen watched measures; they are gathered once.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, one concept.
