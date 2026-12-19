---
id: 340
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 340 — substrate-ui's last `Subscription` goes

## scope

In `../substrate-ui`, the failing View of `test_one_shot_runs_report.py` is declared with `on` and `fold`, and `vulture_whitelist.py` loses the line for `subscription`, an attribute nothing sets any more.

## prerequisites

- 338, 339 (the other uses)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, where `git status --short` prints nothing before it begins. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/orchestration/applications/test_one_shot_runs_report.py`
- `vulture_whitelist.py`
- `scripts/check_dead_code.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The test checks what it did: a run whose View raises is reported as failed, with the View's error.
- `scripts/dead_code_baseline.json` does not change.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/tests/orchestration/applications/test_one_shot_runs_report.py`
- `../substrate-ui/vulture_whitelist.py`

### Edits

**`tests/orchestration/applications/test_one_shot_runs_report.py`**, line 16. Old:

```python
from substrate import Initial, Producer, RunStatus, Subscription, Topology, View, ViewName
```

New:

```python
from substrate import Initial, Producer, RunStatus, Topology, View, ViewName
```

**`tests/orchestration/applications/test_one_shot_runs_report.py`**, lines 350–358. Old:

```python
class _BrokenView:
    deterministic = True
    subscription = Subscription(kinds=frozenset({"_Number"}))

    def update(self, event: Any) -> None:
        raise ValueError("the view broke")

    def value(self) -> None:
        return None
```

New:

```python
def _break(_state: None, _event: Any) -> None:
    raise ValueError("the view broke")


_BROKEN_VIEW = View(ViewName("broken"), lambda: None, lambda state: state, on=_Number, fold=_break)
```

**`tests/orchestration/applications/test_one_shot_runs_report.py`**, line 367. Old:

```python
        views=(View(ViewName("broken"), _BrokenView, lambda raw: raw),),
```

New:

```python
        views=(_BROKEN_VIEW,),
```

**`vulture_whitelist.py`**, lines 33–37. Old:

```python
_.deterministic

_.subscription

_.request_queue_size
```

New:

```python
_.deterministic

_.request_queue_size
```

### Content assertions

- `sh -c '! grep -niw subscription vulture_whitelist.py tests/orchestration/applications/test_one_shot_runs_report.py'`
- `sh -c '! git grep -nw Subscription -- "*.py" ":(exclude)process" ":(exclude)_deprecated"'`

### Command exit codes

- `uv run --project . ruff check vulture_whitelist.py tests/orchestration/applications/test_one_shot_runs_report.py` returns 0
- `uv run --project . ruff format --check vulture_whitelist.py tests/orchestration/applications/test_one_shot_runs_report.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/applications/test_one_shot_runs_report.py tests/test_check_dead_code.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add vulture_whitelist.py tests/orchestration/applications/test_one_shot_runs_report.py
git commit -m "pass 3, card 340: no View of substrate-ui holds a Subscription"
```

## observation contract

None beyond the test, which runs the Topology in the background and reads its report.

## rules

- 11: a whitelist line for a name nobody uses is deleted.
- 15: what has no state is a function, not a class.

## done criteria

No Python file of substrate-ui names `Subscription`, so substrate can drop it.

## notes

Card 250 wrote the line of `vulture_whitelist.py` for `BoomView` and the session's projections; cards 338 and 339 took `subscription` from both.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
