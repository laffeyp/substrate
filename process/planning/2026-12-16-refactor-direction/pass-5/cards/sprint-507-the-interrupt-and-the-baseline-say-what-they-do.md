---
id: 507
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 507 — the interrupt fragment and the baseline say what they do

*Committed in substrate-ui.*

## scope

The docstrings of `prompt_assembly/interrupt_fragment.py` and `prompt_assembly/baseline.py` describe the event and the baseline as `session-forms` leaves them, with no history. The body of the interrupt fragment names the type of its input, and the facts of a git repository are gathered in one function.

## prerequisites

- 446 (the session passes no `Topology.baseline`)
- 448 (an `InterruptRequested` comes from `SESSION_INPUT`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/interrupt_fragment.py`, `baseline.py`
- `topologies/session/triggers/factories.py`, `interrupt_fragment_trigger`
- `tests/orchestration/prompts/test_prompt_fragment_interrupt.py`, `test_environment_baseline.py`, `test_defect_model_named_by_command.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The directive and the rendered baseline are the same, byte for byte.
- The keys of a baseline keep their order, which a record holds.
- The body is `_interrupt` inside `interrupt_fragment_producer_factory`; the record names it.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/interrupt_fragment.py`
- `topologies/session/prompt_assembly/baseline.py`
- `scripts/baselines/names.json`, one line

### Edits

1. **`topologies/session/prompt_assembly/interrupt_fragment.py`**, lines 3–26. Old:

```python
"""interrupt fragment source — Phase 8 item 7.

Fires on an `InterruptRequested` envelope the daemon injects onto the
session's live record via `Runtime.inject_event` when the user presses
Shift+ESC (soft interrupt) during a tool. Yields one
`PromptFragment(source="interrupt", text=<directive>, precedence=95,
provenance={tier, source_of_interrupt})`.

Precedence 95 lets the interrupt directive land late in the composed
prompt, close to the model's action. Turn-scoped: the FragmentCohort
clears the entry on the next `PromptComposed`, so the interrupt fires
exactly once and does not bleed across subsequent turns.

The model producer builds each step's prompt from the cohort (K261), so the next step after
the interrupt carries the directive beside the tool result.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import Any

from topologies.session.events import PromptFragment
from topologies.session.session_vocabulary.prompt_sources import PromptSource
```

New:

```python
"""The `interrupt_fragment` Producer, which tells the model that the user asked it to stop.

An `InterruptRequested` from the session's input starts it, and it writes the directive as one
prompt fragment. The fragment's precedence puts it late in the prompt, close to what the model does
next, and it stands in the next prompt alone.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping

from topologies.session.events import PromptFragment
from topologies.session.session_vocabulary.prompt_sources import PromptSource
```

Lines 37–49. Old:

```python
def interrupt_fragment_producer_factory() -> Callable[[], Any]:

    async def _interrupt(inp: Any) -> AsyncIterator[PromptFragment]:
        tier = str(inp.get("tier", "")) if hasattr(inp, "get") else ""
        source = str(inp.get("source", "")) if hasattr(inp, "get") else ""
        yield PromptFragment(
            source=PromptSource.INTERRUPT,
            text=_DIRECTIVE,
            precedence=_PRECEDENCE,
            provenance={"tier": tier, "source": source},
        )

    return lambda: _interrupt
```

New:

```python
type InterruptBody = Callable[[Mapping[str, str]], AsyncIterator[PromptFragment]]


def interrupt_fragment_producer_factory() -> Callable[[], InterruptBody]:
    async def _interrupt(asked: Mapping[str, str]) -> AsyncIterator[PromptFragment]:
        yield PromptFragment(
            source=PromptSource.INTERRUPT,
            text=_DIRECTIVE,
            precedence=_PRECEDENCE,
            provenance={"tier": str(asked["tier"]), "source": str(asked["source"])},
        )

    return lambda: _interrupt
```

2. **`topologies/session/prompt_assembly/baseline.py`**, lines 3–23. Old:

```python
"""The session's environment baseline (session vocabulary § P.2).

`session_baseline` reads the facts a model needs about where it runs: the workspace, the git
repository it sits in, the platform, the driver, the date, and the project's own context file.
It reads git, the clock and the file system, so the daemon calls it, not the topology; the
topology records the dict it is given (`RunStarted.baseline`, `SessionStarted.baseline`) and
writes `render_baseline`'s text as the `baseline` fragment on the system channel.

Product spec §7 and tech spec §1.6.5 designed this baseline; it was not built until K273.
"""

from __future__ import annotations

import datetime as _dt
import platform as _platform
import socket
import subprocess
from pathlib import Path
from typing import Any
```

New:

```python
"""The environment a session starts in, and the text that tells a model of it.

`session_baseline` reads the facts: the workspace, its git repository, the platform, the driver, the
date, and the project's own context file. It reads git, the clock and the file system, so it is
called where a session is opened and not by the topology, which is given the facts: it records them
on `SessionStarted` and writes `render_baseline`'s text as the `baseline` fragment.
"""

from __future__ import annotations

import platform
import socket
import subprocess
from datetime import date
from pathlib import Path
from typing import Any
```

Lines 61–97, `session_baseline`. New:

```python
def _repository_facts(workspace: Path, root: str) -> dict[str, str]:
    diff = _git(workspace, "diff", "HEAD")
    facts = {
        "repo_root": root,
        "branch": _git(workspace, "rev-parse", "--abbrev-ref", "HEAD"),
        "commit": _git(workspace, "rev-parse", "HEAD"),
        "readme_head": _read_capped(Path(root) / "README.md", README_HEAD_BYTES),
        "git_diff": _capped(diff, GIT_DIFF_BYTES) if diff else None,
    }
    return {key: fact for key, fact in facts.items() if fact}


def session_baseline(
    workspace: Path | str,
    driver_name: str,
    driver_command: tuple[str, ...] = (),
    *,
    today: date | None = None,
) -> dict[str, Any]:
    folder = Path(workspace)
    root = _git(folder, "rev-parse", "--show-toplevel")
    around = (
        _repository_facts(folder, root)
        if root
        else {"cwd": str(folder), "hostname": socket.gethostname()}
    )
    context = _read_capped(Path(root or folder) / ".substrate" / "context.md", CONTEXT_FILE_BYTES)
    return {
        "workspace": str(folder),
        **around,
        "platform": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "driver": driver_name,
        "model_id": model_from_command(driver_command) or driver_name,
        "date": (today or date.today()).isoformat(),
        **({"project_context": context} if context else {}),
    }
```

3. **`scripts/baselines/names.json`**. The line goes:

```json
  "substrate-ui/topologies/session/prompt_assembly/baseline.py": 2,
```

### Content assertions

- `sh -c '! grep -nE "inject_event|RunStarted|§|K[0-9]{3}|Phase|hasattr" topologies/session/prompt_assembly/interrupt_fragment.py topologies/session/prompt_assembly/baseline.py'`
- `git diff --exit-code -- tests/orchestration/fixtures`
- The baseline of this repository is the one the last commit gives. This runs before the commit:

```
git show HEAD:topologies/session/prompt_assembly/baseline.py > "$TMPDIR/baseline_before.py"
uv run --project . python - "$TMPDIR/baseline_before.py" <<'PY'
import runpy
import sys
import tempfile

from topologies.session.prompt_assembly.baseline import render_baseline, session_baseline

before = runpy.run_path(sys.argv[1])
for folder in (".", tempfile.mkdtemp()):
    old = before["session_baseline"](folder, "codex", ("codex", "-m", "gpt-5"))
    new = session_baseline(folder, "codex", ("codex", "-m", "gpt-5"))
    assert list(old.items()) == list(new.items()), folder
    assert before["render_baseline"](old) == render_baseline(new)
PY
```

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/prompt_assembly/interrupt_fragment.py topologies/session/prompt_assembly/baseline.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/interrupt_fragment.py topologies/session/prompt_assembly/baseline.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/prompts/test_prompt_fragment_interrupt.py tests/orchestration/prompts/test_environment_baseline.py tests/orchestration/prompts/test_defect_model_named_by_command.py tests/orchestration/session/test_interrupt_end_to_end.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_interrupt_end_to_end.py` pins the events of an interrupted session.

## rules

- 8: a docstring says what the module does, and not when it was built.
- 14: the facts of a repository are one function's, and `session_baseline` puts the facts in their order.
- 16: the interrupt's input is what its Trigger builds.

## done criteria

Neither docstring names `inject_event` or `RunStarted`.

## notes

`interrupt_fragment_trigger` always sets `tier` and `source`, and so does the topology of `test_prompt_fragment_interrupt.py`.

The date is the one line of the comparison that the clock decides. At midnight the command is run again.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
