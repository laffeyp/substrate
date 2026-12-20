---
id: 436
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 436 — the bundle wizard names its steps

*Committed in substrate-ui.*

## scope

In `command_line/bundle.py` the wizard reads its template, asks for each slot, renders, and writes the files, each in a function of its own. One function finds a bundle or ends the command. The imports stand at the top.

## prerequisites

- 405, 427 (change what the module imports)
- 435 (the two tests of the verb no longer replace the private function this card renames)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/bundle.py`
- `topologies/session/prompt_assembly/guidance_bundles/template.py`
- `tests/orchestration/bundles/test_wizard_templates.py`
- `tests/orchestration/command_line/test_bundle_verbs.py`, `test_bundle_wizard.py`, as card 435 leaves them

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each subverb keeps its help, its options, its printed texts and its exit codes.
- The folder and its `corpus/` are made before the template is looked for, so an unknown template leaves both, as today.
- A section the template names and the bundle has no file for is left out; a section with no line gives an empty file.

## artifact contract

### Files created

- none

### Files modified

- `command_line/bundle.py`
- `tests/orchestration/bundles/test_wizard_templates.py`

### Edits

**`command_line/bundle.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `bundle` verb and its subverbs."""

from __future__ import annotations

import os
import subprocess
from importlib.resources import files
from pathlib import Path
from typing import Any

import click

from command_line.console import EXIT_CONFIG, console
from substrate import substrate_home
from topologies.session.prompt_assembly.guidance_bundles.template import (
    parse_template_header,
    render,
)

_BUNDLE_TEMPLATE_TOML = """# bundle.toml — see the tech spec for slot semantics.

name = "{name}"
description = ""
schema_version = 1
extends = []

[tools]
enabled = []
"""

_BUNDLE_SLOTS = ("methodology.md", "style.md", "per-turn.md")
_BUNDLE_FILES = ("bundle.toml", *_BUNDLE_SLOTS)


def _bundles_root() -> Path:
    return substrate_home() / "bundles"


def _existing_bundle(name: str) -> Path:
    folder = _bundles_root() / name
    if not folder.exists():
        console.print(f"[bundle] no bundle named {name!r} at {folder}")
        raise SystemExit(EXIT_CONFIG)
    return folder


@click.group(
    "bundle",
    help="Bundle scaffolding subverbs: `create`, `ls`, `show`, `edit`.\n\n"
    "Piece H ships `bundles.py` with the real loader; these "
    "subverbs are CLI-side filesystem operations only. `create` writes a "
    "valid directory skeleton the piece-H loader will accept.",
)
def bundle_group() -> None:
    pass


@bundle_group.command(
    "create",
    help="Scaffold `~/.substrate/bundles/<name>/`.\n\n"
    "Bare: writes empty slot files (methodology.md, style.md, "
    "per-turn.md) + bundle.toml + corpus/. "
    "--wizard[=<template>]: walks the named template's slots via "
    "click.prompt, interpolates the answers, writes the rendered "
    "bundle.toml + prose files.",
)
@click.argument("name")
@click.option(
    "--wizard",
    "template",
    default=None,
    is_flag=False,
    flag_value="default",
    help="Fill the bundle by walking a template. Bare --wizard uses `default`; "
    "--wizard=<name> picks a specific shipped template.",
)
def bundle_create(name: str, template: str | None) -> None:
    folder = _bundles_root() / name
    if folder.exists():
        console.print(f"[bundle] {folder} already exists")
        raise SystemExit(EXIT_CONFIG)
    (folder / "corpus").mkdir(parents=True)
    if template is None:
        _write_empty_bundle(folder, name)
        console.print(f"[bundle] scaffolded {folder}")
        return
    slots, body = _read_template(template)
    answers = {"name": name} | {str(slot["name"]): _ask(slot) for slot in slots}
    _write_rendered_bundle(folder, render(body, answers))
    console.print(f"[bundle] wizard wrote {folder} from template {template!r}")


def _write_empty_bundle(folder: Path, name: str) -> None:
    for slot in _BUNDLE_SLOTS:
        (folder / slot).write_text("", encoding="utf-8")
    (folder / "bundle.toml").write_text(_BUNDLE_TEMPLATE_TOML.format(name=name), encoding="utf-8")


def _read_template(template: str) -> tuple[list[dict[str, Any]], str]:
    path = files("topologies.session.prompt_assembly.guidance_bundles").joinpath(
        "templates", f"{template}.tmpl.md"
    )
    if not path.is_file():
        console.print(f"[bundle] no template at {path}")
        raise SystemExit(EXIT_CONFIG)
    header, body = parse_template_header(path.read_text(encoding="utf-8"))
    return header["slots"], body


def _ask(slot: dict[str, Any]) -> str | bool:
    question = str(slot.get("prompt", slot["name"]))
    kind = slot.get("kind")
    if kind == "bool":
        return click.confirm(question, default=False)
    if kind == "pick":
        return _ask_for_choice(question, list(slot.get("choices") or []))
    return str(click.prompt(question, default="", show_default=False))


def _ask_for_choice(question: str, choices: list[str]) -> str:
    if not choices:
        return str(click.prompt(question, type=str, default=""))
    return str(click.prompt(question, type=click.Choice(choices), default=choices[0]))


def _write_rendered_bundle(folder: Path, rendered: str) -> None:
    for filename, lines in _sections(rendered).items():
        text = "".join(lines).strip("\n") + "\n" if lines else ""
        (folder / filename).write_text(text, encoding="utf-8")


def _sections(rendered: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {filename: [] for filename in _BUNDLE_FILES}
    current: list[str] | None = None
    for line in rendered.splitlines(keepends=True):
        heading = line.strip()
        if heading.startswith("== ") and heading.endswith(" =="):
            current = sections.get(heading[3:-3].strip())
        elif current is not None:
            current.append(line)
    return sections


@bundle_group.command("ls", help="List directories under `~/.substrate/bundles/`.")
def bundle_ls() -> None:
    root = _bundles_root()
    if not root.exists():
        return
    for entry in sorted(root.iterdir()):
        if entry.is_dir():
            click.echo(entry.name)


@bundle_group.command("show", help="Print bundle.toml + methodology + corpus tree for a bundle.")
@click.argument("name")
def bundle_show(name: str) -> None:
    folder = _existing_bundle(name)
    click.echo(f"# {folder}")
    click.echo()
    for filename in _BUNDLE_FILES:
        path = folder / filename
        if path.is_file():
            click.echo(f"── {filename} ──")
            click.echo(path.read_text(encoding="utf-8").rstrip())
            click.echo()
    corpus = folder / "corpus"
    if corpus.is_dir():
        click.echo("── corpus ──")
        for path in sorted(corpus.rglob("*")):
            if path.is_file():
                click.echo(f"  {path.relative_to(folder)}")


@bundle_group.command("edit", help="Open the bundle dir in $EDITOR.")
@click.argument("name")
def bundle_edit(name: str) -> None:
    folder = _existing_bundle(name)
    subprocess.run([os.environ.get("EDITOR", "vi"), str(folder)], check=False)
```

**`tests/orchestration/bundles/test_wizard_templates.py`**, line 16. Old:

```python
from topologies.session.prompt_assembly.guidance_bundles.template import parse_template_header
```

New:

```python
from topologies.session.prompt_assembly.guidance_bundles.bundles import load_bundle
from topologies.session.prompt_assembly.guidance_bundles.template import parse_template_header
```

Lines 85–88. Old:

```python
    from topologies.session.prompt_assembly.guidance_bundles.bundles import load_bundle

    monkeypatch.setattr("command_line.bundle._bundles_root_cli", lambda: tmp_path)
    bundle_name = f"{template_name}-wizard-test"
```

New:

```python
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path))
    bundle_name = f"{template_name}-wizard-test"
```

Line 96. Old:

```python
    bundle = load_bundle(bundle_name, bundles_root=tmp_path)
```

New:

```python
    bundle = load_bundle(bundle_name, bundles_root=tmp_path / "bundles")
```

### Content assertions

- `sh -c '! git grep -n "_bundles_root_cli" -- "*.py"'`
- An unknown template still leaves the folder it made, and a second `create` refuses it:

```
uv run --project . python -c '
import os, tempfile
from pathlib import Path
home = Path(tempfile.mkdtemp())
os.environ["SUBSTRATE_HOME"] = str(home)
from click.testing import CliRunner
from command_line.__main__ import main
run = lambda *words: CliRunner().invoke(main, ["bundle", *words]).exit_code
assert run("create", "x", "--wizard=none") == 64
assert (home / "bundles/x/corpus").is_dir()
assert run("create", "x") == 64
assert run("edit", "missing") == 64
'
```

### Command exit codes

- `uv run --project . ruff check command_line tests/orchestration/bundles` returns 0
- `uv run --project . ruff format --check command_line tests/orchestration/bundles` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 command_line/bundle.py tests/orchestration/bundles/test_wizard_templates.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/bundle.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line/test_bundle_verbs.py tests/orchestration/command_line/test_bundle_wizard.py tests/orchestration/bundles tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_wizard_templates.py` answers the wizard for five shipped templates and loads each bundle back; `test_bundle_wizard.py` does it for the sixth and for an empty one.

## rules

- 11: `_write_rendered_bundle` held a table that mapped four names to themselves; the names are one tuple.
- 12: `show` and `edit` refuse a missing bundle in the same words, in one place.
- 14: `bundle_create` names the steps, and each step does one.

## done criteria

No function of `bundle.py` both asks and writes, and none imports inside its body.

## notes

The four entries of `scripts/dead_code_baseline.json` are of the four subverbs, which keep their names.

The slots stay dicts: `parse_template_header` gives them so, and `session-prompts-and-drivers` has that module.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
