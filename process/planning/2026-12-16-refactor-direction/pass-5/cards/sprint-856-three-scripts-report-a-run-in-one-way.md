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

from substrate import RunStatus, Topology, read_record

type EventLine = Callable[[dict[str, Any]], str]


def record_folder(given: str | None, name: str) -> Path:
    return Path(given) if given else Path(tempfile.mkdtemp()) / name


async def run_and_report(
    topology: Topology, record: Path, line_of_kind: Mapping[str, EventLine]
) -> int:
    result = await topology.run(record)
    print(f"status: {result.status}")
    for event in read_record(record):
        line_of = line_of_kind.get(event["kind"])
        if line_of is not None:
            print(line_of(event.get("payload", {})))
    print(f"\nfull replayable record: {record}")
    print("view it: uv run --project . python server.py --port 8799  →  http://127.0.0.1:8799/")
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
from typing import Any

from example_topologies.best_of_n_verified import BestOfNVerified, verify_by_model
from example_topologies.prompts import prompt_environment
from substrate_language_models.ollama.responder import OllamaResponder

from utils import record_folder, run_and_report


def candidate_line(candidate: dict[str, Any]) -> str:
    response = str(candidate["response"])[:110]
    return f"  → candidate r{candidate['round']}/{candidate['slot']}: {response}"


def verdict_line(verdict: dict[str, Any]) -> str:
    mark = "PASS" if verdict["passed"] else "FAIL"
    summary = str(verdict["summary"])[:90]
    return f"  ⚖ verdict  r{verdict['round']}/{verdict['slot']}: {mark} — {summary}"


def solved_line(solved: dict[str, Any]) -> str:
    return f"  ✓ selected r{solved['round']}/{solved['slot']}"


def exhausted_line(exhausted: dict[str, Any]) -> str:
    return f"  ✗ exhausted after {exhausted['rounds']} round(s) — nothing passed"


EVENT_LINES = {
    "Candidate": candidate_line,
    "Verdict": verdict_line,
    "Solved": solved_line,
    "Exhausted": exhausted_line,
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
    record = record_folder(given.record, "best_of_n_verified")
    return asyncio.run(run_and_report(topology, record, EVENT_LINES))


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
from typing import Any

from example_topologies.code_review import DEFAULT_ROLES
from example_topologies.fanout_review import FanoutReview, ReviewSubject
from example_topologies.fanout_review.command_line import changed_files
from substrate_language_models.ollama.responder import OllamaResponder

from utils import record_folder, run_and_report

SHOWN_OF_A_DIFF = 400


def critique_line(critique: dict[str, Any]) -> str:
    return f"  → {critique['role']} (sev {critique['severity']}): {critique['summary'][:120]}"


def verdict_line(verdict: dict[str, Any]) -> str:
    cited = list(verdict["cited_roles"])
    return (
        f"  ✓ verdict: {verdict['decision']}  (cited {cited}, {verdict['n_critiques']} critiques)"
    )


def cancelled_line(cancelled: dict[str, Any]) -> str:
    return f"  ✕ cancelled: {(cancelled.get('producer') or {}).get('kind')}"


EVENT_LINES = {
    "CritiquePosted": critique_line,
    "VerdictRendered": verdict_line,
    "substrate.ProducerCancelled": cancelled_line,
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
    record = record_folder(given.record, "fanout_review")
    return asyncio.run(run_and_report(topology, record, EVENT_LINES))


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
from typing import Any

from example_topologies.prompts import prompt_environment
from example_topologies.research_sweep import ResearchSweep
from example_topologies.research_sweep.command_line import read_document
from substrate_language_models.ollama.responder import OllamaResponder

from utils import record_folder, run_and_report


def finding_line(finding: dict[str, Any]) -> str:
    return f"  → {finding['source']}: {str(finding['note'])[:110]}"


def gaps_line(gaps: dict[str, Any]) -> str:
    return f"  ? gaps: {str(gaps['note'])[:150]}"


def synthesis_line(synthesis: dict[str, Any]) -> str:
    return f"\n  ✓ synthesis:\n{synthesis['text']}"


EVENT_LINES = {"Finding": finding_line, "Gaps": gaps_line, "Synthesis": synthesis_line}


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
    record = record_folder(given.record, "research_sweep")
    return asyncio.run(run_and_report(topology, record, EVENT_LINES))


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
from utils import record_folder, run_and_report


class Finding(Struct, frozen=True):
    note: str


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

    lines = {"Finding": lambda finding: f"  → {finding['note']}"}
    code = asyncio.run(run_and_report(topology, record, lines))

    assert code == 0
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

    assert asyncio.run(run_and_report(topology, tmp_path / "failed.record", {})) == 1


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

candidate = {"round": 1, "slot": 2, "response": "x" * 200}
assert best.EVENT_LINES["Candidate"](candidate) == f"  → candidate r1/2: {'x' * 110}"
verdict = {"round": 1, "slot": 2, "passed": False, "summary": "wrong"}
assert best.EVENT_LINES["Verdict"](verdict) == "  ⚖ verdict  r1/2: FAIL — wrong"
assert best.EVENT_LINES["Solved"]({"round": 1, "slot": 2}) == "  ✓ selected r1/2"
assert best.EVENT_LINES["Exhausted"]({"rounds": 2}) == "  ✗ exhausted after 2 round(s) — nothing passed"
critique = {"role": "security", "severity": 3, "summary": "open"}
assert fanout.EVENT_LINES["CritiquePosted"](critique) == "  → security (sev 3): open"
rendered = {"decision": "revise", "cited_roles": ("security",), "n_critiques": 3}
assert fanout.EVENT_LINES["VerdictRendered"](rendered) == "  ✓ verdict: revise  (cited ['security'], 3 critiques)"
assert fanout.EVENT_LINES["substrate.ProducerCancelled"]({"producer": {"kind": "critic"}}) == "  ✕ cancelled: critic"
assert sweep.EVENT_LINES["Finding"]({"source": "a.md", "note": "n"}) == "  → a.md: n"
assert sweep.EVENT_LINES["Gaps"]({"note": "n"}) == "  ? gaps: n"
assert sweep.EVENT_LINES["Synthesis"]({"text": "t"}) == "\n  ✓ synthesis:\nt"
PY
```

### Command exit codes

- `uv run --project . ruff check scripts/development tests/scripts` returns 0
- `uv run --project . ruff format --check scripts/development tests/scripts` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 scripts/development tests/scripts/test_run_report.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/development tests/scripts` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/scripts/test_run_report.py -q -p no:cacheprovider` returns 0

## observation contract

The new test runs a topology to its end and one whose Producer fails, and reads what is printed. Each `--help` imports everything its script uses. A run with a real model is a person's: the scripts call Ollama, and no check of the pass does.

## rules

- 7 and 12: three scripts called the same lines, so the lines stand in the `utils.py` of their folder.
- 13: which line an event gets is a table of functions, where it was a chain of tests.
- 14: the options, the line of each event and the run are apart.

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
