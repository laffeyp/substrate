---
id: 856
status: pending
phase: 5
pass_kind: functional
---

# Sprint 856 — three scripts report a run in one way

*Committed in substrate-ui.*

## scope

`run_best_of_n_verified.py`, `run_fanout_review.py` and `run_research_sweep.py` share the place of a record and the report of a run, which each held for itself. Both stand in `scripts/development/utils.py`. Each script keeps its options and what it prints.

## prerequisites

- 164, 171, 172 (the faces of `best_of_n` and `code_review` name their events)
- 407, 411 (leave the imports of the three scripts)
- 851 (moves them)

## context_files

- `../standards/python-form.md`, rules 7 and 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `scripts/development/run_best_of_n_verified.py`, `run_fanout_review.py`, `run_research_sweep.py`
- `backend/applications/README.md`, which gives their commands

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- Every option keeps its name, its default and its help. The help text of each script is the same.
- Every printed line, the place of a record that is not given, and the exit codes stay: 0 for a run that finalised, 1 for any other, and 1 for a sweep with no document.

## artifact contract

### Files created

- `scripts/development/utils.py`
- `tests/scripts/test_run_report.py`

### Files modified

- `scripts/development/run_best_of_n_verified.py`, `run_fanout_review.py`, `run_research_sweep.py`
- `scripts/checks/baselines/names.json`, three entries go

### Edits

1. The help of the three as it stands, for the assertion below:

```
helps() { for script in best_of_n_verified fanout_review research_sweep; do uv run --project . python "scripts/development/run_$script.py" --help; done; }
helps > "$TMPDIR/helps.before"
```

2. **`scripts/development/utils.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Where a script that runs a topology puts its record, and how it reports the run."""

from __future__ import annotations

import tempfile
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from msgspec import Struct, convert

from substrate import RunResult, RunStatus, read_record
from substrate.event import recorded_kind

type EventLines = Mapping[type[Struct], Callable[[Any], str]]


def record_folder(given: str | None, name: str) -> Path:
    return Path(given) if given else Path(tempfile.mkdtemp()) / name


def print_report(result: RunResult, event_lines: EventLines) -> None:
    print(f"status: {result.status}")
    event_types = {recorded_kind(event_type): event_type for event_type in event_lines}
    for event in read_record(result.record_root):
        event_type = event_types.get(event["kind"])
        if event_type is not None:
            print(event_lines[event_type](convert(event["payload"], event_type)))
    print(f"\nfull replayable record: {result.record_root}")
    print("view it: uv run --project . python server.py --port 8799  →  http://127.0.0.1:8799/")


def exit_code(result: RunResult) -> int:
    return 0 if result.status == RunStatus.FINALISED else 1
```

3. **`scripts/development/run_best_of_n_verified.py`**, the whole file. New:

```python
#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Run best_of_n_verified with real local models."""

from __future__ import annotations

import argparse
import asyncio

from example_topologies.best_of_n import Candidate, Exhausted, Solved, Verdict
from example_topologies.best_of_n_verified import BestOfNVerified, verify_by_model
from example_topologies.prompts import prompt_environment
from substrate_language_models.ollama.responder import OllamaResponder

from utils import EventLines, exit_code, print_report, record_folder


def candidate_line(candidate: Candidate) -> str:
    return f"  → candidate r{candidate.round}/{candidate.slot}: {candidate.response[:110]}"


def verdict_line(verdict: Verdict) -> str:
    mark = "PASS" if verdict.passed else "FAIL"
    return f"  ⚖ verdict  r{verdict.round}/{verdict.slot}: {mark} — {verdict.summary[:90]}"


def solved_line(solved: Solved) -> str:
    return f"  ✓ selected r{solved.round}/{solved.slot}"


def exhausted_line(exhausted: Exhausted) -> str:
    return f"  ✗ exhausted after {exhausted.rounds} round(s) — nothing passed"


EVENT_LINES: EventLines = {
    Candidate: candidate_line,
    Verdict: verdict_line,
    Solved: solved_line,
    Exhausted: exhausted_line,
}


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(
        description="generate N candidates, verify each with an independent judge, select the survivor"
    )
    command.add_argument("--task", required=True, help="the task to solve")
    command.add_argument(
        "--model", default="kimi-k2.6:cloud", help="the drafter model (generates candidates)"
    )
    command.add_argument(
        "--verifier-model",
        default=None,
        help="the independent judge model (default: same as --model)",
    )
    command.add_argument("--n", type=int, default=3, help="candidates per round (default: 3)")
    command.add_argument(
        "--max-rounds", type=int, default=2, help="correction rounds before giving up (default: 2)"
    )
    command.add_argument("--record", default=None, help="record root (default: a temp dir)")
    return command


def main() -> int:
    given = parser().parse_args()
    verifier_model = given.verifier_model or given.model
    print(
        f"task={given.task!r}\ndrafter={given.model}  verifier={verifier_model}  "
        f"n={given.n}  max_rounds={given.max_rounds}\n"
    )
    prompts = prompt_environment("example_topologies.best_of_n_verified")
    topology = BestOfNVerified(
        given.task,
        drafter=OllamaResponder(given.model),
        verify=verify_by_model(OllamaResponder(verifier_model), prompts),
        prompts=prompts,
        n=given.n,
        max_rounds=given.max_rounds,
        deterministic=False,
    )
    result = asyncio.run(topology.run(record_folder(given.record, "best_of_n_verified")))
    print_report(result, EVENT_LINES)
    return exit_code(result)


if __name__ == "__main__":
    raise SystemExit(main())
```

4. **`scripts/development/run_fanout_review.py`**, the whole file. New:

```python
#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Run fanout_review against a real repo with real local models."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from example_topologies.code_review import DEFAULT_ROLES, CritiquePosted, VerdictRendered
from example_topologies.fanout_review import FanoutReview, ReviewSubject
from example_topologies.fanout_review.command_line import changed_files
from substrate import ProducerCancelled
from substrate_language_models.ollama.responder import OllamaResponder

from utils import EventLines, exit_code, print_report, record_folder

SHOWN_OF_A_DIFF = 400


def critique_line(critique: CritiquePosted) -> str:
    return f"  → {critique.role} (sev {critique.severity}): {critique.summary[:120]}"


def verdict_line(verdict: VerdictRendered) -> str:
    cited = list(verdict.cited_roles)
    return f"  ✓ verdict: {verdict.decision}  (cited {cited}, {verdict.n_critiques} critiques)"


def cancelled_line(cancelled: ProducerCancelled) -> str:
    return f"  ✕ cancelled: {cancelled.producer.kind}"


EVENT_LINES: EventLines = {
    CritiquePosted: critique_line,
    VerdictRendered: verdict_line,
    ProducerCancelled: cancelled_line,
}


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(
        description="review the changed files of a git diff with an N-role panel"
    )
    command.add_argument("--repo", required=True, help="path to a git repo to review")
    command.add_argument(
        "--ref", default="HEAD~1", help="diff against this ref (default: HEAD~1 — the last commit)"
    )
    command.add_argument(
        "--model", default="kimi-k2.6:cloud", help="an Ollama model for every reviewer + the judge"
    )
    command.add_argument(
        "--roles", nargs="*", help=f"reviewer roles (default: {list(DEFAULT_ROLES)})"
    )
    command.add_argument(
        "--quorum", type=int, default=3, help="fire the judge at this many critiques (default: 3)"
    )
    command.add_argument("--record", default=None, help="record root (default: a temp dir)")
    return command


def main() -> int:
    given = parser().parse_args()
    roles = tuple(given.roles) if given.roles else DEFAULT_ROLES
    quorum = min(given.quorum, len(roles))
    changes = changed_files(Path(given.repo).expanduser(), given.ref)
    print(
        f"repo={given.repo}  ref={given.ref}  roles={list(roles)}  quorum={quorum}  "
        f"model={given.model}"
    )
    more = " …" if len(changes) > SHOWN_OF_A_DIFF else ""
    print(f"diff: {len(changes)} chars\n{changes[:SHOWN_OF_A_DIFF]}{more}\n")
    topology = FanoutReview(
        ReviewSubject.of(given.ref, changes),
        reviewers={role: OllamaResponder(given.model) for role in roles},
        judge=OllamaResponder(given.model),
        roles=roles,
        quorum=quorum,
        deterministic=False,
    )
    result = asyncio.run(topology.run(record_folder(given.record, "fanout_review")))
    print_report(result, EVENT_LINES)
    return exit_code(result)


if __name__ == "__main__":
    raise SystemExit(main())
```

5. **`scripts/development/run_research_sweep.py`**, the whole file. New:

```python
#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Run research_sweep over a real document set with real local models."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from example_topologies.prompts import prompt_environment
from example_topologies.research_sweep import Finding, Gaps, ResearchSweep, Synthesis
from example_topologies.research_sweep.command_line import read_document
from substrate_language_models.ollama.responder import OllamaResponder

from utils import EventLines, exit_code, print_report, record_folder


def finding_line(finding: Finding) -> str:
    return f"  → {finding.source}: {finding.note[:110]}"


def gaps_line(gaps: Gaps) -> str:
    return f"  ? gaps: {gaps.note[:150]}"


def synthesis_line(synthesis: Synthesis) -> str:
    return f"\n  ✓ synthesis:\n{synthesis.text}"


EVENT_LINES: EventLines = {Finding: finding_line, Gaps: gaps_line, Synthesis: synthesis_line}


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(
        description="fan readers over a document set, critique gaps, synthesize"
    )
    command.add_argument("--question", required=True, help="the research question")
    command.add_argument("--dir", default=None, help="a folder of documents to sweep")
    command.add_argument("--glob", default="*.md", help="glob within --dir (default: *.md)")
    command.add_argument("--paths", nargs="*", help="explicit document paths (instead of --dir)")
    command.add_argument(
        "--model", default="kimi-k2.6:cloud", help="the model for reader/critic/synthesizer"
    )
    command.add_argument("--record", default=None, help="record root (default: a temp dir)")
    return command


def document_paths(folder: str | None, pattern: str, paths: list[str] | None) -> list[str]:
    if folder:
        return sorted(str(path) for path in Path(folder).glob(pattern))
    return list(paths or [])


def main() -> int:
    given = parser().parse_args()
    paths = document_paths(given.dir, given.glob, given.paths)
    if not paths:
        print("no documents (use --dir <folder> [--glob '*.md'] or --paths a.md b.md)")
        return 1
    documents = [read_document(Path(path).expanduser()) for path in paths]
    sources = [document.source for document in documents]
    print(f"question={given.question!r}\ndocuments={sources}  model={given.model}\n")
    model = OllamaResponder(given.model)
    topology = ResearchSweep(
        given.question,
        documents,
        reader=model,
        critic=model,
        synthesizer=model,
        prompts=prompt_environment("example_topologies.research_sweep"),
        deterministic=False,
    )
    result = asyncio.run(topology.run(record_folder(given.record, "research_sweep")))
    print_report(result, EVENT_LINES)
    return exit_code(result)


if __name__ == "__main__":
    raise SystemExit(main())
```

6. **`tests/scripts/test_run_report.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a script that runs a topology reports the run, and where it puts the record."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from msgspec import Struct

from substrate import Initial, Producer, Topology, quiescence, threshold_count
from utils import exit_code, print_report, record_folder


class Finding(Struct, frozen=True):
    note: str


def _finding_line(finding: Finding) -> str:
    return f"  → {finding.note}"


async def _find(_input: None) -> AsyncIterator[Finding]:
    yield Finding(note="the cause")


async def _fail(_input: None) -> AsyncIterator[Finding]:
    yield Finding(note="the cause")
    raise RuntimeError("no model")


def test_a_run_is_reported_by_the_events_that_have_a_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    find = Producer(_find, (Finding,))
    topology = Topology(producers=(find,), initial=(Initial(find, None),), termination=quiescence())
    record = tmp_path / "found.record"
    result = asyncio.run(topology.run(record))

    print_report(result, {Finding: _finding_line})

    assert exit_code(result) == 0
    assert capsys.readouterr().out.splitlines() == [
        "status: finalised",
        "  → the cause",
        "",
        f"full replayable record: {record}",
        "view it: uv run --project . python server.py --port 8799  →  http://127.0.0.1:8799/",
    ]


def test_a_run_that_does_not_finalise_exits_1(tmp_path: Path) -> None:
    fail = Producer(_fail, (Finding,))
    topology = Topology(
        producers=(fail,),
        initial=(Initial(fail, None),),
        termination=threshold_count("Finding", 2),
    )

    result = asyncio.run(topology.run(tmp_path / "failed.record"))

    assert exit_code(result) == 1


def test_a_record_with_no_place_given_gets_a_folder_of_its_own() -> None:
    first, second = record_folder(None, "sweep"), record_folder(None, "sweep")

    assert first.name == second.name == "sweep"
    assert first != second and first.parent.is_dir()


def test_a_record_stands_where_it_is_asked_for(tmp_path: Path) -> None:
    assert record_folder(str(tmp_path / "kept"), "sweep") == tmp_path / "kept"
```

7. The baseline of the names, and the new files known to git:

```
perl -ni -e 'print unless m{"substrate-ui/scripts/development/run_(best_of_n_verified|fanout_review|research_sweep)\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format scripts/development tests/scripts
git add -A scripts/development tests/scripts
```

### Content assertions

- The help of each script is what it was, in the shell that ran step 1: `helps | diff "$TMPDIR/helps.before" -`
- A sweep with no document says so and exits 1: `sh -c 'uv run --project . python scripts/development/run_research_sweep.py --question why > "$TMPDIR/sweep.out"; test $? -eq 1 && grep -qx "no documents (use --dir <folder> \[--glob .\*\.md.\] or --paths a.md b.md)" "$TMPDIR/sweep.out"'`
- The line of each kind of event reads as it did:

```
PYTHONPATH=scripts/development uv run --project . python - <<'PY'
import run_best_of_n_verified as best
import run_fanout_review as fanout
import run_research_sweep as sweep
from msgspec import convert
from substrate.event import recorded_kind

expected = {
    best: {
        "Candidate": ({"round": 1, "slot": 2, "response": "x" * 200}, f"  → candidate r1/2: {'x' * 110}"),
        "Verdict": (
            {"round": 1, "slot": 2, "passed": False, "returncode": 1, "summary": "wrong"},
            "  ⚖ verdict  r1/2: FAIL — wrong",
        ),
        "Solved": ({"round": 1, "slot": 2}, "  ✓ selected r1/2"),
        "Exhausted": ({"rounds": 2}, "  ✗ exhausted after 2 round(s) — nothing passed"),
    },
    fanout: {
        "CritiquePosted": ({"role": "security", "severity": 3, "summary": "open"}, "  → security (sev 3): open"),
        "VerdictRendered": (
            {"decision": "revise", "cited_roles": ["security"], "n_critiques": 3},
            "  ✓ verdict: revise  (cited ['security'], 3 critiques)",
        ),
        "substrate.ProducerCancelled": ({"producer": {"kind": "critic", "instance": "i"}}, "  ✕ cancelled: critic"),
    },
    sweep: {
        "Finding": ({"index": 0, "source": "a.md", "note": "n"}, "  → a.md: n"),
        "Gaps": ({"note": "n"}, "  ? gaps: n"),
        "Synthesis": ({"text": "t"}, "\n  ✓ synthesis:\nt"),
    },
}
for script, kinds in expected.items():
    lines = {recorded_kind(event): (event, line) for event, line in script.EVENT_LINES.items()}
    assert lines.keys() == kinds.keys(), script
    for kind, (payload, text) in kinds.items():
        event, line = lines[kind]
        assert line(convert(payload, event)) == text, kind
PY
```

### Command exit codes

- `uv run --project . ruff check scripts/development tests/scripts` returns 0
- `uv run --project . ruff format --check scripts/development tests/scripts` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/development tests/scripts/test_run_report.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/development/*.py tests/scripts/test_run_report.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/scripts/test_run_report.py -q -p no:cacheprovider` returns 0

## observation contract

The new test runs a topology to its end and one whose Producer fails, and reads what is printed. Each `--help` imports everything its script uses. A run with a real model is a person's: the scripts call Ollama, and no check of the pass does.

## rules

- 7 and 12: three scripts called the same lines, so the lines stand in the `utils.py` of their folder.
- 12: existing parts used: the event types of the three example topologies and of substrate, `recorded_kind`, msgspec's `convert`.
- 13: which line an event gets is a table of functions, where it was a chain of tests.
- 14: the options, the line of each event, the run and its report are apart.
- 16: an event is read into its type before its line is written.

## done criteria

A change to how a run is reported is made once, and each script prints what it printed.

## notes

The line that put the root of the repository on the path goes with its `noqa` marks: the three import nothing from there since card 411.

A folder for a record is now made after the first lines are printed, and after the changes or documents are read, so a script that stops there leaves no empty folder in the temporary directory.

`tests/scripts/` is the folder the form gives the tests of the scripts. This is its first file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] What three scripts share, taken out of them: one concept.
