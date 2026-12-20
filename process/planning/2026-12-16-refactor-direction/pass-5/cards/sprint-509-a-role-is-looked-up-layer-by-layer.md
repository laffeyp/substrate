---
id: 509
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 509 — a role is looked up layer by layer, and an index is cut in one place

*Committed in substrate-ui.*

## scope

`prompt_assembly/roles.py` asks its layers in one loop. In `prompt_assembly/fragments.py` the memory index is cut to its limits by a function of its own. Both modules import at their top, and their docstrings tell no history.

## prerequisites

- 408 (changes the imports of `fragments.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/roles.py`, `fragments.py`
- `tests/orchestration/prompts/test_role_prompt_resolver.py`, `test_prompt_fragment_role.py`, `test_memory.py`, `test_prompt_fragment_bundle.py`, `test_session_open_fragments.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The order of the layers stays, the first that has the role answers, and each refusal keeps its text.
- Every fragment keeps its text, its precedence and its provenance.
- `resolve_chain` stays a name of `fragments.py`, because two tests replace it there.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/roles.py`
- `topologies/session/prompt_assembly/fragments.py`

### Edits

1. **`topologies/session/prompt_assembly/roles.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Finds the prompt of a role, in the repository, in the user's folder, then among the shipped ones.

A layer holds a role as `<role>.md`, or as a folder `<role>/` whose `*.md` files are joined in the
order of their names. A layer that holds both is refused, because neither is the one that is meant.
"""

from __future__ import annotations

from importlib.resources import files
from pathlib import Path

from substrate import RegistrationError, substrate_home
from topologies.session.prompt_assembly.resource_names import check_path_component


def shipped_prompts_dir() -> Path:
    return Path(str(files("topologies.session.prompt_assembly").joinpath("role_prompts")))


def _layers(repo_root: Path | None) -> list[Path]:
    layers = [substrate_home() / "prompts", shipped_prompts_dir()]
    if repo_root is not None:
        layers.insert(0, repo_root / ".substrate" / "prompts")
    return layers


def _joined_files(folder: Path) -> str:
    return "\n\n".join(
        path.read_text(encoding="utf-8").rstrip("\n") for path in sorted(folder.glob("*.md"))
    )


def _resolve_at_layer(base: Path, role: str) -> tuple[str, Path] | None:
    file_path = base / f"{role}.md"
    folder_path = base / role
    has_file = file_path.is_file()
    has_folder = folder_path.is_dir()
    if has_file and has_folder:
        raise RegistrationError(
            f"role {role!r}: both {file_path} and {folder_path}/ exist at the same "
            f"layer; pick one (rename or remove) — the resolver refuses to guess."
        )
    if has_file:
        return file_path.read_text(encoding="utf-8"), file_path
    if has_folder:
        return _joined_files(folder_path), folder_path
    return None


def resolve_role_prompt_with_source(
    role: str, *, repo_root: Path | None = None
) -> tuple[str, Path]:
    check_path_component("role", role)
    for layer in _layers(repo_root):
        found = _resolve_at_layer(layer, role)
        if found is not None:
            return found
    raise RegistrationError(
        f"no role prompt found for --role {role!r}. Looked in: "
        f"<repo>/.substrate/prompts/, ~/.substrate/prompts/, "
        f"{shipped_prompts_dir()}/. Ship a {role}.md at one of these layers."
    )


def resolve_role_prompt(role: str, *, repo_root: Path | None = None) -> str:
    text, _source = resolve_role_prompt_with_source(role, repo_root=repo_root)
    return text


__all__ = ["resolve_role_prompt", "resolve_role_prompt_with_source", "shipped_prompts_dir"]
```

2. **`topologies/session/prompt_assembly/fragments.py`**, lines 3–16. Old:

```python
"""The session-open prompt sources (K263): each source's fragments and its precedence.

`role` (precedence 0), `bundle_style` (3) and `bundle_methodology` (5), each one fragment per
non-empty link of the bundle's `extends` chain, ancestor first (session vocabulary § P.2), the
Length, Tone and Handoff controls (3), `baseline` (4), `memory` (8), `per_turn` (10), `tools_suite`
(20, the tool list) and `parent_context` (30, a slice of the parent's record).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from topologies.session.prompt_assembly.guidance_bundles.bundles import Bundle
```

New:

```python
"""What each source of a session's opening prompt writes: its fragments, with their precedence.

The sources are the role, the style and the methodology of the guidance bundle, one fragment for
each link of its `extends` chain, the Length, Tone and Handoff controls, the environment baseline,
the memory, the line beside each message, the tool list, and a slice of the parent's record.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from substrate import substrate_home
from topologies.session.prompt_assembly.guidance_bundles.bundles import Bundle
```

Lines 142–179, `memory_dirs` and `memory_fragments`. New:

```python
def memory_dirs(repo_root: Path | None) -> list[tuple[str, Path]]:
    dirs = [("operator", substrate_home() / "memory")]
    if repo_root is not None:
        dirs.append(("repo", repo_root / ".substrate" / "memory"))
    return dirs


def _within_limits(lines: list[str]) -> list[str]:
    kept: list[str] = []
    size = 0
    for line in lines[:MEMORY_INDEX_MAX_LINES]:
        size += len(line.encode("utf-8")) + 1
        if size > MEMORY_INDEX_MAX_BYTES:
            break
        kept.append(line)
    return kept


def _memory_fragment(scope: str, index: Path) -> PromptFragment:
    lines = index.read_text(encoding="utf-8", errors="replace").splitlines()
    kept = _within_limits(lines)
    label = "the user's memory" if scope == "operator" else "the project's memory"
    return PromptFragment(
        source=PromptSource.MEMORY,
        text=f"Contents of {index} (the index of {label}; its notes sit beside it):\n\n"
        + "\n".join(kept),
        precedence=MEMORY_PRECEDENCE,
        provenance={"path": str(index), "lines": len(kept), "truncated": len(kept) < len(lines)},
    )


def memory_fragments(repo_root: Path | None) -> list[PromptFragment]:
    indexes = [(scope, folder / "MEMORY.md") for scope, folder in memory_dirs(repo_root)]
    return [_memory_fragment(scope, index) for scope, index in indexes if index.is_file()]
```

### Content assertions

- `sh -c '! grep -nE "K[0-9]{3}|§|^ +from |orchestration/" topologies/session/prompt_assembly/roles.py topologies/session/prompt_assembly/fragments.py'`
- `git diff --exit-code -- tests/orchestration/fixtures topologies/session/prompt_assembly/role_prompts`

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/prompt_assembly/roles.py topologies/session/prompt_assembly/fragments.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/roles.py topologies/session/prompt_assembly/fragments.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/prompts tests/test_server_session_role.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_fragment_source_failure.py` pins the fragments of a whole session.

## rules

- 12: one loop over the layers, where three blocks said the same.
- 14: cutting an index and describing it are two functions.

## done criteria

A layer is one entry of a list, and the limits of the memory index are applied in one function.

## notes

The old docstring of `roles.py` placed the shipped prompts in a folder that has gone. `shipped_prompts_dir` says where they are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
