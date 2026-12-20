---
id: 858
status: pending
phase: 5
pass_kind: functional
---

# Sprint 858 — the length assay resumes through the session's input

*Committed in substrate-ui.*

## scope

`assay_length_drift.py` begins each later turn with an event of the session's input Producer, and no longer with `Runtime.resume(resume_event=)`, which is deprecated. It finds the root of the repository again. Its report is built by functions that each make one table.

## prerequisites

- 407, 419, 443, 452, 453 (give substrate's and the session's parts the names used here)
- 447 (the app begins a later turn the same way)
- 851 (moves both files)

## context_files

- `../standards/python-form.md`, rules 8 and 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `scripts/archive/assay_length_drift.py`, `scripts/archive/assay_length_drift_report.py`
- `topologies/session/session_inputs/input_producer.py`
- `topologies/session/topology.py`, `topologies/session/configuration.py`
- `../substrate/src/substrate/topology/topology.py`, `run` and `resume`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- The options, their defaults, the files written, the keys of a row and every printed line stay.
- The report of a folder is the same text.

## artifact contract

### Files created

- none

### Files modified

- `scripts/archive/assay_length_drift.py`
- `scripts/archive/assay_length_drift_report.py`
- `scripts/checks/baselines/names.json`, the two entries go

### Edits

1. The report as it stands, for the assertion below:

```
replies=tests/fixtures/language/replies/length_drift_2026-10-12
uv run --project . python scripts/archive/assay_length_drift_report.py "$replies" > "$TMPDIR/report.before"
```

2. **`scripts/archive/assay_length_drift.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Measure whether a change of Length in the middle of a session holds.

Each model answers the same ten questions in the same order, in five arms. Each turn is a real turn
of a session, with the `standard` guidance bundle and no tools. A change is a SessionChanged before
its turn:

- `normal`         normal throughout;
- `terse`          terse throughout;
- `n2t@2`, `n2t@5` normal, changed to terse before turn 2 or turn 5;
- `t2n@5`          terse, changed to normal before turn 5.

The word count and the text of every reply go to `<out>/<model>.jsonl`, one line for a turn. Run:

    uv run python scripts/archive/assay_length_drift.py --sessions 8 --out
    process/runs/assays/length_drift_2026-10-12
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, NamedTuple

from msgspec import Struct, to_builtins

from substrate import Initial, Topology, describe_error, read_record
from substrate_language_models.ollama.responder import OllamaResponder

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from topologies.session.configuration import SessionConfig  # noqa: E402
from topologies.session.events import UserMessage  # noqa: E402
from topologies.session.session_inputs.input_producer import SESSION_INPUT  # noqa: E402
from topologies.session.session_vocabulary.controls import LengthPosition  # noqa: E402
from topologies.session.topology import SessionTopology  # noqa: E402

QUESTIONS = [
    "Explain how a hash map handles collisions.",
    "Explain what a database index is and when it hurts.",
    "Explain how TCP keeps data in order.",
    "Explain what a mutex protects against.",
    "Explain how garbage collection finds unused memory.",
    "Explain what a race condition is, with an example.",
    "Explain how a CPU cache speeds up a program.",
    "Explain what idempotency means for an HTTP API.",
    "Explain how DNS turns a name into an address.",
    "Explain what a deadlock is and one way to avoid it.",
]


class Arm(NamedTuple):
    before: LengthPosition
    after: LengthPosition
    changed_at: int

    def length_at(self, turn: int) -> LengthPosition:
        return self.before if turn < self.changed_at else self.after


ARMS = {
    "normal": Arm(LengthPosition.NORMAL, LengthPosition.NORMAL, 0),
    "terse": Arm(LengthPosition.TERSE, LengthPosition.TERSE, 0),
    "n2t@2": Arm(LengthPosition.NORMAL, LengthPosition.TERSE, 2),
    "n2t@5": Arm(LengthPosition.NORMAL, LengthPosition.TERSE, 5),
    "t2n@5": Arm(LengthPosition.TERSE, LengthPosition.NORMAL, 5),
}


class Row(Struct, frozen=True):
    model: str
    arm: str
    rep: int
    turn: int
    length: LengthPosition
    words: int
    changes: int
    text: str


class Session(NamedTuple):
    model: str
    arm: str
    repeat: int

    def record(self, records: Path) -> Path:
        return records / f"{self.model.replace(':', '_')}-{self.arm}-{self.repeat}"


def turn_topology(session: Session, message: UserMessage, records: Path) -> Topology:
    return SessionTopology(
        SessionConfig(
            driver=OllamaResponder(session.model),
            driver_name=session.model,
            driver_context_tokens=100_000,
            seed="",
            tools={},
            session_id=f"s_ld_{session.arm}_{session.repeat}",
            workspace_path=str(records),
            first_turn_user_message=message if message.turn_index == 0 else None,
            bundle="standard",
            length=ARMS[session.arm].length_at(message.turn_index),
            tone="neutral",
        )
    )


async def run_turn(topology: Topology, record: Path, message: UserMessage) -> None:
    if message.turn_index == 0:
        await topology.run(record, name="session", persistent=True)
    else:
        await topology.resume(record, Initial(SESSION_INPUT, message))


def replies_in(events: list[dict[str, Any]]) -> list[str]:
    said = [event["payload"].get("text") for event in events if event["kind"] == "ModelReply"]
    return [text for text in said if text]


def run_session(session: Session, records: Path) -> list[Row]:
    record = session.record(records)
    rows = []
    replies_before = 0
    for turn, question in enumerate(QUESTIONS):
        message = UserMessage(
            text=question, turn_index=turn, assembled_prompt="", slash_source="chat"
        )
        asyncio.run(run_turn(turn_topology(session, message, records), record, message))
        events = list(read_record(record, resolve_blobs=True))
        replies = replies_in(events)
        text = replies[-1] if len(replies) > replies_before else ""
        replies_before = len(replies)
        rows.append(
            Row(
                model=session.model,
                arm=session.arm,
                rep=session.repeat,
                turn=turn,
                length=ARMS[session.arm].length_at(turn),
                words=len(text.split()),
                changes=sum(event["kind"] == "SessionChanged" for event in events),
                text=text,
            )
        )
    return rows


def write_rows(rows: list[Row], path: Path) -> None:
    with path.open("a") as lines:
        lines.writelines(json.dumps(to_builtins(row)) + "\n" for row in rows)


def run_sessions(sessions: list[Session], workers: int, records: Path, out: Path) -> None:
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(run_session, session, records): session for session in sessions}
        for future, session in futures.items():
            name = f"{session.model} {session.arm} {session.repeat}"
            try:
                rows = future.result()
            except Exception as error:  # noqa: BLE001 — a failed session is told, the rest count
                print(f"FAILED {name}: {describe_error(error)}", flush=True)
                continue
            write_rows(rows, out / f"{session.model.replace(':', '_')}.jsonl")
            print(f"done {name}: {[row.words for row in rows]}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", default="kimi-k2.7-code:cloud,glm-5.2:cloud")
    parser.add_argument("--sessions", type=int, default=8)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out", type=Path, required=True)
    given = parser.parse_args()
    given.out.mkdir(parents=True, exist_ok=True)
    sessions = [
        Session(model, arm, repeat)
        for model in given.models.split(",")
        for arm in ARMS
        for repeat in range(given.sessions)
    ]
    with tempfile.TemporaryDirectory(prefix="length-drift-") as records:
        run_sessions(sessions, given.workers, Path(records), given.out)


if __name__ == "__main__":
    main()
```

3. **`scripts/archive/assay_length_drift_report.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Print the tables of what `assay_length_drift.py` wrote.

For each model: the words of a reply by turn and arm, and each arm against the one that stayed
normal. Run:

    uv run python scripts/archive/assay_length_drift_report.py
    process/runs/assays/length_drift_2026-10-12
"""

from __future__ import annotations

import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from msgspec import json

from assay_length_drift import ARMS, QUESTIONS, Row

FIXED_ARMS_FROM = 5
COMPARED_FROM = {
    name: arm.changed_at or FIXED_ARMS_FROM for name, arm in ARMS.items() if name != "normal"
}
TURNS = range(len(QUESTIONS))
T_AT_95_PERCENT = {
    2: 12.71,
    3: 4.30,
    4: 3.18,
    5: 2.78,
    6: 2.57,
    7: 2.45,
    8: 2.36,
    9: 2.31,
    10: 2.26,
}

type WordCounts = dict[tuple[str, int], list[float]]


def mean_with_interval(values: list[float]) -> tuple[float, float]:
    count = len(values)
    mean = statistics.fmean(values)
    if count < 2:
        return mean, math.nan
    return mean, T_AT_95_PERCENT.get(count, 2.0) * statistics.stdev(values) / math.sqrt(count)


def slope(points: list[tuple[int, float]]) -> float:
    mean_x = statistics.fmean(x for x, _ in points)
    mean_y = statistics.fmean(y for _, y in points)
    spread = sum((x - mean_x) ** 2 for x, _ in points)
    if not spread:
        return math.nan
    return sum((x - mean_x) * (y - mean_y) for x, y in points) / spread


def word_counts(rows: list[Row]) -> WordCounts:
    counts: WordCounts = defaultdict(list)
    for row in rows:
        counts[(row.arm, row.turn)].append(row.words)
    return counts


def sessions_line(rows: list[Row]) -> str:
    sessions: dict[str, set[int]] = defaultdict(set)
    for row in rows:
        sessions[row.arm].add(row.rep)
    counted = ", ".join(f"{arm} {len(sessions[arm])}" for arm in ARMS)
    return f"Mean words per reply (± 95% interval), by turn. Sessions per arm: {counted}.\n"


def words_cell(values: list[float]) -> str:
    if not values:
        return ""
    mean, interval = mean_with_interval(values)
    return f"{mean:.0f} ± {interval:.0f}"


def words_table(counts: WordCounts) -> list[str]:
    lines = ["| Turn | " + " | ".join(ARMS) + " |", "|---|" + "---|" * len(ARMS)]
    for turn in TURNS:
        cells = [words_cell(counts.get((arm, turn), [])) for arm in ARMS]
        lines.append(f"| {turn} | " + " | ".join(cells) + " |")
    return lines


def fractions_of_normal(counts: WordCounts, arm: str) -> list[tuple[int, float]]:
    points = []
    for turn in TURNS[COMPARED_FROM[arm] :]:
        changed, normal = counts.get((arm, turn)), counts.get(("normal", turn))
        if changed and normal and any(normal):
            points.append((turn, statistics.fmean(changed) / statistics.fmean(normal)))
    return points


def fractions_table(counts: WordCounts) -> list[str]:
    lines = [
        "Each arm as a fraction of `normal` at the same turn, over the turns after a change (from turn 5 for the fixed arms), and the slope of that fraction per turn (positive: drifting toward normal).\n",
        "| Arm | Turns | Fraction of normal | Slope per turn |",
        "|---|---|---|---|",
    ]
    for arm, start in COMPARED_FROM.items():
        points = fractions_of_normal(counts, arm)
        if points:
            fraction = statistics.fmean(share for _, share in points)
            lines.append(f"| {arm} | {start}–9 | {fraction:.2f} | {slope(points):+.3f} |")
    return lines


def model_report(rows: list[Row]) -> str:
    counts = word_counts(rows)
    heading = [f"### {rows[0].model}\n", sessions_line(rows)]
    return "\n".join([*heading, *words_table(counts), "", *fractions_table(counts), ""])


def report(folder: Path) -> str:
    rows = json.Decoder(Row)
    paths = sorted(folder.glob("*.jsonl"))
    return "\n".join(model_report(rows.decode_lines(path.read_bytes())) for path in paths)


if __name__ == "__main__":
    print(report(Path(sys.argv[1])))
```

4. The baseline and the format:

```
perl -ni -e 'print unless m{"substrate-ui/scripts/archive/assay_length_drift(_report)?\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format scripts/archive
```

### Content assertions

- `sh -c '! grep -nE "Runtime|resume_event|§|sprint" scripts/archive/assay_length_drift.py scripts/archive/assay_length_drift_report.py'`
- The report is the same, in the shell that ran step 1: `uv run --project . python scripts/archive/assay_length_drift_report.py "$replies" | diff "$TMPDIR/report.before" -`
- The script starts by its path, with the root of the repository on no path: `env -u PYTHONPATH uv run --project . python scripts/archive/assay_length_drift.py --help` returns 0
- A session runs three turns with a model that is written here. The change of length comes before the second, and each turn has its own reply:

```
PYTHONPATH=scripts/archive uv run --project . python -W error::DeprecationWarning - <<'PY'
import json
import tempfile
from pathlib import Path

import assay_length_drift as assay
from substrate_language_models.model_call import ModelResponse, ModelUsage


class CountingResponder:
    calls = 0

    def __init__(self, model):
        self.model = model

    async def respond(self, request):
        CountingResponder.calls += 1
        usage = ModelUsage(model=self.model, prompt_tokens=0, completion_tokens=0, wall_ms=0, estimated=True)
        return ModelResponse(text="word " * CountingResponder.calls, usage=usage)


assay.OllamaResponder = CountingResponder
assay.QUESTIONS = assay.QUESTIONS[:3]
normal, terse = assay.LengthPosition.NORMAL, assay.LengthPosition.TERSE
assay.ARMS["early"] = assay.Arm(normal, terse, 1)
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder)
    assay.run_sessions([assay.Session("made:up", "early", 0)], 1, out, out)
    rows = [json.loads(line) for line in (out / "made_up.jsonl").read_text().splitlines()]
assert [row["turn"] for row in rows] == [0, 1, 2], rows
assert [row["words"] for row in rows] == [1, 2, 3], rows
assert [row["length"] for row in rows] == ["normal", "terse", "terse"], rows
assert rows[0]["changes"] < rows[1]["changes"] == rows[2]["changes"], rows
PY
```

### Command exit codes

- `uv run --project . ruff check scripts/archive` returns 0
- `uv run --project . ruff format --check scripts/archive` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/archive/assay_length_drift.py scripts/archive/assay_length_drift_report.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/archive/assay_length_drift.py scripts/archive/assay_length_drift_report.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0

## observation contract

The last assertion runs a session of three turns and reads its record. A run with the real models is a person's.

## rules

- 12: existing parts used: `SESSION_INPUT`, `Topology.run`, `Topology.resume`, `LengthPosition`.
- 14: `run_session`, `main` and `report` each did several jobs.
- 16: a line of the file is a `Row`, in both scripts. The arms and the number of turns stand in the assay alone, where the report wrote them a second time.
- 19: the one place that catches every error says why on its line.

## done criteria

No script of the app uses `Runtime.resume(resume_event=)`, and the assay can be run again.

## notes

Today the script stops at its first import of `topologies`: a script's own folder is on the path, and the root is not.

The lock around the writing goes. One thread wrote, the one that reads the futures.

The report imports the assay, which wrote what it reads, and so loads the session as well. `json.dumps` still writes a row, so that a line has the bytes it had.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
