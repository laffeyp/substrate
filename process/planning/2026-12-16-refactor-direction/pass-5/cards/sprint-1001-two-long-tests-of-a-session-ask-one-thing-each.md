---
id: 1001
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1001 — two long tests of a session ask one thing each

*Committed in substrate-ui.*

## scope

`test_language_answers_the_kernels_view_of_the_record_whole` has 144 lines and checks five parts of one answer. Each part has its test over the same answer. `test_esc_while_a_long_session_loads` has 72 lines and is one story; its steps become functions, and the test tells the story.

## prerequisites

- 410, 448, 453, 562, 613, 617, 618 (change the tests or what they check)
- 945 (the place of the files)
- 961, 965, 971, 972 (change the tests again)

## context_files

- `../standards/python-form.md`, rules 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/sessions/test_language_answers.py`, `tests/backend/sessions/test_esc_while_a_long_session_loads.py`
- `tests/conftest.py`, the fixture `busy`
- `tests/support/reread.py`, `serving.py`, `record_frames.py`, `file_routes.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both tests keep their names. Five are added, and every assertion of today stands in one of them.

## artifact contract

### Files created

- none

### Files modified

- the two tests under `context_files`

### Edits

1. **`tests/backend/sessions/test_language_answers.py`**. The test `test_language_answers_the_kernels_view_of_the_record_whole`, whole. New, in its place:

```python
@pytest.fixture(scope="module")
def language(busy: Busy) -> dict[str, Any]:
    status, answer = call("GET", busy.url("language"))
    assert status == 200
    assert isinstance(answer, dict)
    return answer


def _seqs(entries: list[dict[str, Any]]) -> list[int]:
    return [entry["seq"] for entry in entries]


def _lines_of(language: dict[str, Any], stream: str) -> list[dict[str, Any]]:
    return [line for line in language["lines"] if line["stream"] == stream]


def test_language_answers_the_kernels_view_of_the_record_whole(
    busy: Busy, language: dict[str, Any]
) -> None:
    assert list(language) == ["lines", "lanes", "shifts", "changes", "warmup", "last_seq"]
    assert language == json.loads(json.dumps(language_view(busy.record_root)))
    assert language["last_seq"] == max(_seqs(busy.frames)) == busy.frames[-1]["seq"]
    assert language["warmup"] == 20
    assert language["shifts"] == []
    (changed,) = frames_of_kind(busy.frames, "SessionChanged")
    assert language["changes"] == [
        {"seq": changed["seq"], "turn": 1, "field": "length", "new": "terse", "old": "normal"}
    ]


def _turn_lines(turn: int, steps: int) -> list[tuple[str, int | None, str | None]]:
    step = [("composed", None, None), ("model", turn, None)]
    relations = [("relation", turn, "final"), ("relation", turn, "turn")]
    return [("user", turn, None), *step * steps, *relations]


def test_language_has_a_line_for_each_text_and_each_relation(
    busy: Busy, language: dict[str, Any]
) -> None:
    shown = [
        (line["stream"], line.get("turn"), line.get("pairing")) for line in language["lines"]
    ]
    assert shown == _turn_lines(0, 7) + _turn_lines(1, 2)
    for stream, kind in (
        ("user", "UserMessage"),
        ("composed", "PromptComposed"),
        ("model", "ModelReply"),
    ):
        assert _seqs(_lines_of(language, stream)) == _seqs(frames_of_kind(busy.frames, kind))
    profiles = [frame["payload"] for frame in frames_of_kind(busy.frames, "LanguageProfile")]
    relations = [profile for profile in profiles if profile["stream"] == "relation"]
    assert [
        (line["seq"], line["turn"], line["pairing"]) for line in _lines_of(language, "relation")
    ] == [
        (profile["source_seq"], profile["turn_index"], profile["pairing"]) for profile in relations
    ]


def test_each_line_has_its_time_its_session_and_the_settings_it_was_written_under(
    busy: Busy, language: dict[str, Any]
) -> None:
    times = {frame["seq"]: frame["t"] for frame in busy.frames}
    (changed,) = frames_of_kind(busy.frames, "SessionChanged")
    for line in language["lines"]:
        assert line["t"] == times[line["seq"]]
        assert line["session_id"] == busy.sid
        assert (line["topology"], line["driver_model"]) == ("session", "deterministic")
        length = "normal" if line["seq"] < changed["seq"] else "terse"
        assert (line["setting_length"], line["setting_bundle"]) == (length, "standard")


def test_a_line_of_a_message_has_its_fields_and_its_measures(language: dict[str, Any]) -> None:
    first = language["lines"][0]
    assert list(first) == MESSAGE_FIELDS
    assert (first["turn"], first["slash_source"], first["library"]) == (0, "daemon", "0.2.1")
    assert list(first["values"]) == ["text", "window"]
    text, window = first["values"]["text"], first["values"]["window"]
    assert (len(text), len(window)) == (74, 76)
    assert {measure: text[measure] for measure in ONE_WORD} == ONE_WORD
    sizes = {name: value for name, value in window.items() if name.startswith("window_")}
    assert sizes == {"window_words": 1, "window_texts": 1}


def test_a_line_of_a_relation_has_its_measures(language: dict[str, Any]) -> None:
    assert list(_lines_of(language, "relation")[0]["values"]) == [
        "length_ratio",
        "lexical_echo",
        "phrase_copy_shared",
        "phrase_copy_share",
        "phrase_copy_longest_run",
        "ncd",
        "lsm",
        "window_lsm",
    ]


def test_the_lanes_follow_the_watched_measures_of_each_side(language: dict[str, Any]) -> None:
    lanes = language["lanes"]
    assert list(lanes) == ["user", "model"]
    for stream in ("user", "model"):
        assert list(lanes[stream]) == WATCHED
    messages = _seqs(_lines_of(language, "user"))
    assert lanes["user"]["words"] == {
        "warmup_span": None,
        "warmup_end_seq": None,
        "mean": None,
        "sd": None,
        "points": [
            {"seq": messages[0], "turn": 0, "value": 1.0, "window": 1.0, "deviation": None},
            {"seq": messages[1], "turn": 1, "value": 1.0, "window": 1.0, "deviation": None},
        ],
    }
    replies = _lines_of(language, "model")
    finals = [line for line in replies if line["stop_reason"] == "end_turn"]
    points = lanes["model"]["words"]["points"]
    assert [(point["seq"], point["turn"]) for point in points] == [
        (line["seq"], line["turn"]) for line in finals
    ]
    assert [point["value"] for point in points] == [
        float(line["values"]["text"]["words"]) for line in finals
    ]
```

Below `WATCHED`, new:

```python
MESSAGE_FIELDS = [
    "topology",
    "session_id",
    "driver_model",
    "model_class",
    "workspace_shape",
    "setting_bundle",
    "setting_driver",
    "setting_handoff",
    "setting_length",
    "setting_tone",
    "seq",
    "t",
    "stream",
    "guidance_sha256",
    "library",
    "preprocessing",
    "instrument_sha256",
    "params",
    "minimums",
    "lexicons",
    "compressor",
    "values",
    "partials",
    "turn",
    "slash_source",
]
ONE_WORD = {
    "tokens": 1,
    "words": 1,
    "sentences": 1,
    "paragraphs": 1,
    "ttr": 1.0,
    "sentence_length_mean": 1.0,
    "compression_ratio": 5.0,
    "flesch_reading_ease": 121.22000000000003,
    "flesch_kincaid_grade": -3.3999999999999986,
    "mattr": None,
    "entropy": None,
}
```

Its imports need `from typing import Any` and `import pytest`.

2. **`tests/backend/sessions/test_esc_while_a_long_session_loads.py`**. The function `_status` and the test, both whole. New:

```python
def _open_long_session(base: str, tmp_path: Path) -> str:
    session_file = tmp_path / "long-session.jsonl"
    _session_file(session_file, turns=2500)
    workspace = tmp_path / "ws"
    workspace.mkdir()
    return open_session(
        base,
        workspace,
        make_repository=False,
        continue_from={"tool": "claude_code", "path": str(session_file)},
    )


def _status(session: str) -> str:
    return str(call("GET", session)[1].get("status"))


def _interrupt_while_running(session: str) -> tuple[Any, Any]:
    with ThreadPoolExecutor(max_workers=1) as threads:
        turn = threads.submit(call, "POST", session + "/turn", {"text": "second"}, timeout=240)
        deadline = time.monotonic() + 30
        while _status(session) != "running" and time.monotonic() < deadline:
            time.sleep(0.005)
        interrupt = call("POST", session + "/interrupt?max_wait_ms=60000", {}, timeout=90)
        return interrupt, turn.result(240)


def _frames_of_the_last_turn(record_root: Path) -> list[dict[str, Any]]:
    frames = read_frames(record_root)
    last = max(place for place, frame in enumerate(frames) if frame["kind"] == "UserMessage")
    return frames[last:]


def _assert_the_model_was_cancelled_while_it_loaded(frames: list[dict[str, Any]]) -> None:
    kinds = [frame["kind"] for frame in frames]
    cancelled = frames_of_kind(frames, "substrate.ProducerCancelled")
    assert len(cancelled) == 1, kinds
    model = cancelled[0]["payload"]["producer"]
    assert model["kind"] == "model"
    assert cancelled[0]["payload"]["caller"] == "daemon:interrupt-hard"
    started = next(
        place
        for place, frame in enumerate(frames)
        if frame["kind"] == "substrate.ProducerStarted"
        and frame["payload"]["producer"]["instance"] == model["instance"]
    )
    assert "PromptComposed" not in kinds[started : kinds.index("substrate.ProducerCancelled")]
    assert kinds[-2:] == ["Returned", "substrate.TerminationMatched"], kinds
    assert frames[-2]["payload"]["reason"] == "interrupted"


@pytest.mark.timeout(300)
def test_esc_while_a_long_session_loads(app: server.App, base: str, tmp_path: Path) -> None:
    session_id = _open_long_session(base, tmp_path)
    session = f"{base}/api/session/{session_id}"
    status, answer = call("POST", session + "/turn", {"text": "first"}, timeout=240)
    assert status == 200, answer
    record_root = Path(app.sessions.catalog.get(session_id).record_root)
    assert len(read_frames(record_root)) > 10_000

    (interrupt_status, interrupt), (turn_status, turn) = _interrupt_while_running(session)
    assert (interrupt_status, turn_status) == (200, 200), (interrupt, turn)
    assert interrupt["interrupted"] is True and interrupt["landed"] is True, interrupt
    _assert_the_model_was_cancelled_while_it_loaded(_frames_of_the_last_turn(record_root))
    assert _status(session) == "parked"

    status, answer = call("POST", session + "/turn", {"text": "third"}, timeout=240)
    assert status == 200, answer
    replies = frames_of_kind(read_frames(record_root), "ModelReply")
    assert replies[-1]["payload"]["turn_index"] == 2

    outcome = app.program_stop.end_all_runs()
    assert outcome.ended == 1 and outcome.busy == 0 and outcome.deferred == 0
```

Its imports, the group of the standard library and the one of the tests. New:

```python
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest
import server
from support.file_routes import open_session
from support.record_frames import frames_of_kind, read_frames
from support.serving import call
```

3. The imports left over and the format:

```
uv run --project . ruff check --select F401 --fix --quiet tests/backend/sessions/test_language_answers.py tests/backend/sessions/test_esc_while_a_long_session_loads.py
uv run --project . ruff format tests/backend/sessions/test_language_answers.py tests/backend/sessions/test_esc_while_a_long_session_loads.py
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,PLR0915,F401,F811,F821 tests/backend/sessions/test_language_answers.py tests/backend/sessions/test_esc_while_a_long_session_loads.py` returns 0
- `test "$(git diff HEAD --name-only | wc -l)" -eq 2`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/sessions/test_language_answers.py tests/backend/sessions/test_esc_while_a_long_session_loads.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app. Both tests ask a served app.

## rules

- 14: each function has one step.
- 21: a test that fails names the part of the answer that is wrong.

## done criteria

No test in either file has 50 lines.

## notes

The answer is asked once for the file, as the record of `busy` is made once.

If the turn does not come back within 240 seconds, `turn.result` raises `TimeoutError`, where the test found a living thread. Both fail it, and the limit of 300 seconds on the test stands behind them.

The two halves of a relation's check, its place and its turn, are one comparison now.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Long tests cut into their parts: one concept.
