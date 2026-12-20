---
id: 502
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 502 — a model's class is one of four

*Committed in substrate-ui.*

## scope

`model_drivers/model_class.py` holds the four classes as the members of `ModelClass`, and `classify` takes the size Ollama reports and nothing else: a driver's class needs no question. `guidance_level.py` reads the members.

## prerequisites

- 501 (changes `ollama_probe.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/model_drivers/model_class.py`
- `topologies/session/model_drivers/ollama_probe.py`, as card 501 leaves it
- `topologies/session/prompt_assembly/guidance_bundles/guidance_level.py`
- `tests/orchestration/drivers/test_model_classes.py`, `tests/orchestration/bundles/test_guidance_levels.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four words, the two limits and the default level of each class stay. A `StrEnum` member is written to a record as its word.
- `deterministic` still has the class `""`, and `guidance_level` gives the high level for it.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/model_drivers/model_class.py`
- `topologies/session/prompt_assembly/guidance_bundles/guidance_level.py`
- `topologies/session/model_drivers/ollama_probe.py`, one method and its import
- `tests/orchestration/drivers/test_model_classes.py`, `tests/orchestration/bundles/test_guidance_levels.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/model_drivers/model_class.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A model's class, which says how much of a harness the model brings.

A driver's program brings its own. An Ollama model brings none, and is large, medium or small by its
number of parameters; one whose size Ollama does not report is large. A small model has a small
window, and reads the `-small` variant of a role prompt and of a skill.
"""

from __future__ import annotations

import re
from enum import StrEnum


class ModelClass(StrEnum):
    HARNESS_AGENT = "harness_agent"
    LARGE = "large"
    MEDIUM = "medium"
    SMALL = "small"


SMALL_BELOW_PARAMETERS = 14_000_000_000
MEDIUM_BELOW_PARAMETERS = 70_000_000_000

_SUFFIX = {"": 1, "K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}
_SIZE = re.compile(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*([KMBT]?)\s*$", re.IGNORECASE)


def parameter_count(reported: object) -> int | None:
    if isinstance(reported, (int, float)):
        return int(reported)
    size = _SIZE.match(str(reported or ""))
    if size is None:
        return None
    return int(float(size.group(1)) * _SUFFIX[size.group(2).upper()])


def classify(reported_size: object) -> ModelClass:
    count = parameter_count(reported_size)
    if count is None or count >= MEDIUM_BELOW_PARAMETERS:
        return ModelClass.LARGE
    return ModelClass.SMALL if count < SMALL_BELOW_PARAMETERS else ModelClass.MEDIUM


def class_variant(name: str, model_class: str) -> str:
    return f"{name}-small" if model_class == ModelClass.SMALL else name


__all__ = [
    "MEDIUM_BELOW_PARAMETERS",
    "SMALL_BELOW_PARAMETERS",
    "ModelClass",
    "class_variant",
    "classify",
    "parameter_count",
]
```

2. **`topologies/session/prompt_assembly/guidance_bundles/guidance_level.py`**, lines 3–18. Old:

```python
"""Guidance levels (session vocabulary § R; sprints K278, K288) and each model class's default.

The four guidance levels are four bundles: `harness` (Substrate's loop rules only), `standard-low`,
`standard-medium` and `standard` (high). A harness agent and a large model default to the high
level, a medium model to the medium level, a small model to the low level. The operator can choose
any level for any model; the class gives only the default.
"""

from __future__ import annotations

from enum import StrEnum

from topologies.session.model_drivers.model_class import HARNESS_AGENT
from topologies.session.model_drivers.model_class import LARGE
from topologies.session.model_drivers.model_class import MEDIUM
from topologies.session.model_drivers.model_class import SMALL
```

New:

```python
"""The levels of guidance a session can have, the bundle of each, and the level each class of model
starts from; a person can choose any level for any model."""

from __future__ import annotations

from enum import StrEnum

from topologies.session.model_drivers.model_class import ModelClass
```

Lines 34–39. Old:

```python
_CLASS_LEVELS: dict[str, GuidanceLevel] = {
    HARNESS_AGENT: GuidanceLevel.HIGH,
    LARGE: GuidanceLevel.HIGH,
    MEDIUM: GuidanceLevel.MEDIUM,
    SMALL: GuidanceLevel.LOW,
}
```

New:

```python
_CLASS_LEVELS: dict[str, GuidanceLevel] = {
    ModelClass.HARNESS_AGENT: GuidanceLevel.HIGH,
    ModelClass.LARGE: GuidanceLevel.HIGH,
    ModelClass.MEDIUM: GuidanceLevel.MEDIUM,
    ModelClass.SMALL: GuidanceLevel.LOW,
}
```

3. **`topologies/session/model_drivers/ollama_probe.py`**, line 16. Old:

```python
from topologies.session.model_drivers.model_class import classify
```

New:

```python
from topologies.session.model_drivers.model_class import ModelClass, classify
```

Lines 80–88. Old:

```python
    def model_class(self, name: str) -> str:
        if name in KNOWN_CLI_ADAPTERS:
            return classify(is_cli=True)
        if name == "deterministic":
            return ""
        answer = self.answer(name)
        if answer is None:
            return classify(is_cli=False)
        return classify(is_cli=False, parameter_size=answer.parameter_size)
```

New:

```python
    def model_class(self, name: str) -> str:
        if name in KNOWN_CLI_ADAPTERS:
            return ModelClass.HARNESS_AGENT
        if name == "deterministic":
            return ""
        answer = self.answer(name)
        return classify(answer.parameter_size if answer is not None else None)
```

4. **`tests/orchestration/drivers/test_model_classes.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A model's class: how a reported size is read, where the classes part, and who reads `-small`."""

from __future__ import annotations

import pytest

from topologies.session.model_drivers.model_class import ModelClass
from topologies.session.model_drivers.model_class import class_variant
from topologies.session.model_drivers.model_class import classify
from topologies.session.model_drivers.model_class import parameter_count
from topologies.session.model_drivers.ollama_probe import OllamaProbe


@pytest.mark.parametrize(
    ("reported", "count"),
    [
        ("8.0B", 8_000_000_000),
        ("1042000000000", 1_042_000_000_000),
        ("494.03M", 494_030_000),
        ("", None),
        (None, None),
    ],
)
def test_a_size_is_read_in_both_forms_ollama_reports(
    reported: str | None, count: int | None
) -> None:
    assert parameter_count(reported) == count


@pytest.mark.parametrize(
    ("reported", "model_class"),
    [
        ("8.0B", ModelClass.SMALL),
        ("13.9B", ModelClass.SMALL),
        ("14B", ModelClass.MEDIUM),
        ("32.8B", ModelClass.MEDIUM),
        ("70B", ModelClass.LARGE),
        ("1042000000000", ModelClass.LARGE),
        (None, ModelClass.LARGE),
    ],
)
def test_an_ollama_model_is_classed_by_its_size(
    reported: str | None, model_class: ModelClass
) -> None:
    assert classify(reported) is model_class


def test_a_driver_brings_its_own_harness() -> None:
    assert OllamaProbe().model_class("claude") == ModelClass.HARNESS_AGENT


def test_a_small_model_alone_reads_the_small_variant() -> None:
    variants = {model_class: class_variant("default", model_class) for model_class in ModelClass}

    assert variants.pop(ModelClass.SMALL) == "default-small"
    assert set(variants.values()) == {"default"}
```

5. **`tests/orchestration/bundles/test_guidance_levels.py`**. Old:

```python
from topologies.session.model_drivers.model_class import HARNESS_AGENT
from topologies.session.model_drivers.model_class import LARGE
from topologies.session.model_drivers.model_class import MEDIUM
from topologies.session.model_drivers.model_class import SMALL
```

New:

```python
from topologies.session.model_drivers.model_class import ModelClass
```

Old:

```python
    assert [guidance_level(c) for c in (HARNESS_AGENT, LARGE, MEDIUM, SMALL)] == [
```

New:

```python
    assert [guidance_level(model_class) for model_class in ModelClass] == [
```

Old:

```python
    small = resolve_skill("dellm", None, SMALL)
    full = resolve_skill("dellm", None, LARGE)
```

New:

```python
    small = resolve_skill("dellm", None, ModelClass.SMALL)
    full = resolve_skill("dellm", None, ModelClass.LARGE)
```

6. **`WORKING_AGREEMENT.md`**, the row of a model's class. Old:

```
| A model's class: `classify`, `class_variant`, `parameter_count`, the four class names and the two size limits |
```

New:

```
| A model's class: `ModelClass`, `classify`, `class_variant`, `parameter_count` and the two size limits |
```

### Content assertions

- `sh -c '! git grep -nE "is_cli" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -nE "K[0-9]{3}|§|sprint" topologies/session/model_drivers/model_class.py topologies/session/prompt_assembly/guidance_bundles/guidance_level.py'`
- `git diff --exit-code -- web/vocabulary`

### Command exit codes

- `uv run --project . ruff check topologies tests/orchestration` returns 0
- `uv run --project . ruff format --check topologies tests/orchestration` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,PT011 topologies/session/model_drivers/model_class.py topologies/session/prompt_assembly/guidance_bundles/guidance_level.py tests/orchestration/drivers/test_model_classes.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/model_drivers/model_class.py topologies/session/prompt_assembly/guidance_bundles/guidance_level.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/drivers tests/orchestration/bundles tests/orchestration/skills tests/test_model_class_278_daemon.py tests/test_server_session_patch_guidance_161.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: `is_cli` switched `classify` between two jobs, and one of them answered without looking at anything.
- 16: the four classes are an `Enum`.
- 21: each test asks one thing.

## done criteria

A class is a member of `ModelClass`, and `classify` reads a size.

## notes

Each assertion of the three old tests stands in the four new ones; that of a driver's class goes through `OllamaProbe`, which decides it.

`model_class` stays a `str` where it is handed on. `deterministic` has none, and records hold that as `""`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One type, its two readers and their tests, one concept.
