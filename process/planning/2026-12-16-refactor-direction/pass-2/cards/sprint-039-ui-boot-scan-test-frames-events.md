---
id: 039
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 039 — substrate-ui's boot-scan test frames Events

## scope

In `../substrate-ui`, `tests/orchestration/registry/test_boot_scan_restart.py` gives `frame` an `Event`, not a dict, and imports `frame` from `substrate.record.framing`, where it is defined.

## prerequisites

- 031 (makes `frame` take an Event alone), and every substrate card of this pass that the deck orders before this one
- 038 (the commit before this one in that worktree)

## where this card runs

This card changes one file in `../substrate-ui` and is built and committed in that worktree, on its branch `pass2`, after the substrate cards. From the root of the substrate worktree:

```sh
cd ../substrate-ui
git branch --show-current
git status --short
bash scripts/install-local-substrate.sh
```

The second command prints `pass2` and the third prints nothing; otherwise stop. Every command below runs in `../substrate-ui`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1 and gate 6
- `WORKING_AGREEMENT.md`, "Build and verification commands"
- `tests/orchestration/registry/test_boot_scan_restart.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The record the tests write holds the same bytes. No assertion changes, and no file outside `tests/` changes.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/tests/orchestration/registry/test_boot_scan_restart.py`

### Edits

**`tests/orchestration/registry/test_boot_scan_restart.py`**, lines 30–31. Old:

```python
from substrate import Decision, RUN_STARTED, Runtime, TERMINATION_MATCHED
from support.ci_session import calculator_ci_session
```

New:

```python
from substrate import Decision, Event, RUN_STARTED, Runtime, TERMINATION_MATCHED
from substrate.record.framing import frame
from support.ci_session import calculator_ci_session
```

**`tests/orchestration/registry/test_boot_scan_restart.py`**, lines 105–122 before the edit above. Old:

```python
def _parked_record_bytes() -> bytes:
    from substrate.testing_support.assertions import frame as frame_envelope

    def frame(seq: int, kind: str, payload: dict) -> bytes:
        return frame_envelope(
            {
                "kind": kind,
                "payload": payload,
                "producer": None,
                "schema": kind + "@1",
                "seq": seq,
                "t": 0.0,
            }
        )

    return frame(0, RUN_STARTED, {}) + frame(
        1, TERMINATION_MATCHED, {"decision": Decision.PAUSE_AWAIT_INPUT.value}
    )
```

New:

```python
def _event(seq: int, kind: str, payload: dict) -> Event:
    return Event(seq=seq, kind=kind, schema=f"{kind}@1", producer=None, t=0.0, payload=payload)


def _parked_record_bytes() -> bytes:
    pause = {"decision": Decision.PAUSE_AWAIT_INPUT.value}
    return frame(_event(0, RUN_STARTED, {})) + frame(_event(1, TERMINATION_MATCHED, pause))
```

### Content assertions

- `sh -c '! git grep -n "assertions import frame" -- "*.py" ":(exclude)process" ":(exclude)_deprecated"'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/registry/test_boot_scan_restart.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/registry/test_boot_scan_restart.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry/test_boot_scan_restart.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/registry/test_boot_scan_restart.py
git commit -m "pass 2, card 039: the boot-scan test frames Events"
```

## observation contract

None; the card changes no behavior.

## rules

- 12: the test uses the library's `frame` from the module that defines it.
- 14: one function builds the event and one the record's bytes.
- 16: the test builds the real type, `Event(…)`.

## done criteria

The test passes on the new substrate and gives `frame` an Event.

## notes

The file's other hand-written line, in `test_a_complete_frame_with_a_bad_crc_is_interrupted`, is bytes with a wrong checksum on purpose and stays. The payloads are not whole lifecycle payloads; `scan_record_status` reads the kind and the decision from the frames as dicts, and `frame` does not look inside a payload.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
