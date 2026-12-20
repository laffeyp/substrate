---
id: 511
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 511 — a skill is asked for by its name

*Committed in substrate-ui.*

## scope

In `prompt_assembly/model_skills/skills.py` the body of the `skill_fragment` Producer names the type of its input and reads the skill's name from it. A small model is known by its `ModelClass`. The module imports at its top, and its docstring names the folders that exist.

## prerequisites

- 408 (changes the imports of the module)
- 502 (`ModelClass`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/model_skills/skills.py`
- `topologies/session/model_drivers/model_class.py`, as card 502 leaves it
- `topologies/session/triggers/factories.py`, the two Triggers that start `skill_fragment`
- `tests/orchestration/skills/test_dellm.py`, `test_skill_arguments.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The order of the layers, the tool's text and each refusal stay.
- The body is `_skill_fragment` inside `skill_fragment_producer_factory`; the record names it.
- `_shipped_skills_dir` stays a name of the module: a test replaces it.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/model_skills/skills.py`
- `WORKING_AGREEMENT.md`, one path

### Edits

1. **`topologies/session/prompt_assembly/model_skills/skills.py`**, its docstring, lines 3–18. Old:

```python
"""Skills: guides a model loads only when asked (session vocabulary § P.6).

A skill is a `SKILL.md` file with a `name` and `description` in its frontmatter. It resolves
through the same layers as roles, most specific first:

  1. `<repo>/.substrate/skills/<name>/SKILL.md`
  2. `~/.substrate/skills/<name>/SKILL.md`
  3. `orchestration/shipped_skills/<name>/SKILL.md` (shipped)

A small model's class reads `<name>-small` first when a layer has it (K278).

Two ways to ask, the two Claude Code has: the operator types `/dellm` (the daemon writes
`SkillRequested`, and `skill_fragment` writes the body as a `skill` fragment that stays for the
session), or the model calls the `skill` tool (the body comes back as a ToolResult and stays in
history).
"""
```

New:

```python
"""Skills: guides that a model reads only when one is asked for.

A skill is `<name>/SKILL.md`, with a `name` and a `description` at its head. It is looked up in the
repository's `.substrate/skills/`, in `~/.substrate/skills/`, then in `shipped/` beside this module,
and a small model reads `<name>-small` where a layer has it. A person asks with `/<name>`, and the
`skill_fragment` Producer writes the guide into the prompt for the rest of the session; a model asks
with the `skill` tool, and reads the guide as its result.
"""
```

Lines 22–35, as card 408 leaves them. Old:

```python
from collections.abc import AsyncIterator, Callable
from importlib.resources import files
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate import describe_error
from topologies.session.prompt_assembly.resource_names import check_path_component
```

New:

```python
from collections.abc import AsyncIterator, Callable, Mapping
from importlib.resources import files
from pathlib import Path

from msgspec import Struct

from substrate import describe_error, substrate_home
from topologies.session.model_drivers.model_class import ModelClass
from topologies.session.prompt_assembly.resource_names import check_path_component
```

Lines 51–61. Old:

```python
def _user_skills_dir() -> Path:
    from substrate import substrate_home

    return substrate_home() / "skills"


def skill_layers(repo_root: Path | None) -> list[Path]:
    layers = [_user_skills_dir(), _shipped_skills_dir()]
```

New:

```python
def skill_layers(repo_root: Path | None) -> list[Path]:
    layers = [substrate_home() / "skills", _shipped_skills_dir()]
```

Line 68. Old:

```python
    names = [f"{name}-small", name] if model_class == "small" else [name]
```

New:

```python
    names = [f"{name}-small", name] if model_class == ModelClass.SMALL else [name]
```

Lines 123–153, `skill_fragment_producer_factory`. New:

```python
type SkillEvent = PromptFragment | SessionWarning
type SkillBody = Callable[[Mapping[str, str]], AsyncIterator[SkillEvent]]


def skill_fragment_producer_factory(
    *, session_id: str, repo_root: Path | None, model_class: str = ""
) -> Callable[[], SkillBody]:
    def skill_event(name: str) -> SkillEvent:
        try:
            found = resolve_skill(name, repo_root, model_class)
        except ValueError as error:
            return _not_loaded(session_id, describe_error(error))
        if found is None:
            return _not_loaded(session_id, f"no skill named {name!r}")
        body, path = found
        return PromptFragment(
            source=PromptSource.SKILL,
            text=body,
            precedence=SKILL_PRECEDENCE,
            provenance={"name": name, "resolved_from": str(path), "model_class": model_class},
        )

    async def _skill_fragment(asked: Mapping[str, str]) -> AsyncIterator[SkillEvent]:
        yield skill_event(str(asked["name"]))

    return lambda: _skill_fragment


def _not_loaded(session_id: str, reason: str) -> SessionWarning:
    return SessionWarning(
        session_id=session_id,
        kind=SessionWarningKind.FRAGMENT_SOURCE_FAILED,
        seed_tokens=0,
        driver_context_tokens=0,
        source_name=str(PromptSource.SKILL),
        detail=reason,
    )
```

2. **`WORKING_AGREEMENT.md`**, the row of the skills. Old:

```
`topologies/session/shipped_skills/<name>/SKILL.md` |
```

New:

```
`topologies/session/prompt_assembly/model_skills/shipped/<name>/SKILL.md` |
```

### Content assertions

- `sh -c '! grep -nE "K[0-9]{3}|§|shipped_skills|hasattr|^ +from " topologies/session/prompt_assembly/model_skills/skills.py'`
- `git diff --exit-code -- tests/orchestration/fixtures topologies/session/prompt_assembly/model_skills/shipped`

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/prompt_assembly/model_skills/skills.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/model_skills/skills.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/skills tests/orchestration/bundles/test_guidance_levels.py tests/orchestration/prompts/test_fragment_source_failure.py tests/orchestration/session/test_session_exit_no_model_call.py tests/test_dellm_slash_122.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_dellm_slash_122.py` types the skill in a served session.

## rules

- 14: finding a skill and saying that there is none are two functions, and the body yields what they give.
- 16: the input is what the two Triggers build, and a class is compared with the member that names it.

## done criteria

The module breaks none of the codes named.

## notes

Both Triggers start the Producer only when the message names a skill, so `name` is always there.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
