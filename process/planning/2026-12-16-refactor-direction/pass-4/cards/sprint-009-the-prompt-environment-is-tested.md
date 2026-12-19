---
id: 009
status: pending
phase: 4
pass_kind: observation
---

# Sprint 009 — the environment of the prompts is tested

## scope

`tests/examples/test_prompts.py` is created. It checks the text that `prompt_environment` renders: whole, not escaped, without the line of a tag, with a template of a second package, and refused when a value is missing.

## prerequisites

- 008 (creates `examples/prompts.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/prompts.py`, as card 008 creates it

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- The test makes its own packages in `tmp_path`, each under a name no other test uses, because Python keeps an imported package for the whole session.

## artifact contract

### Files created

- `tests/examples/test_prompts.py`

### Files modified

- none

### Edits

**`tests/examples/test_prompts.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a prompt renders from its package's templates, unescaped and with nothing missing."""

import pytest
from jinja2 import UndefinedError

from examples.prompts import prompt_environment


@pytest.fixture
def make_package(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(tmp_path)

    def make(name, **templates):
        folder = tmp_path / name / "templates"
        folder.mkdir(parents=True)
        (tmp_path / name / "__init__.py").touch()
        for template, text in templates.items():
            (folder / f"{template}.j2").write_text(text)
        return name

    return make


def test_a_prompt_is_the_text_of_its_file_without_the_last_newline(make_package):
    prompts = prompt_environment(make_package("plain_essay", open="Write about {{ topic }}.\n"))

    assert prompts.get_template("open.j2").render(topic="tides") == "Write about tides."


def test_a_prompt_is_not_escaped(make_package):
    prompts = prompt_environment(make_package("code_essay", open="Review {{ code }}"))

    assert prompts.get_template("open.j2").render(code="a < b & c") == "Review a < b & c"


def test_a_line_that_holds_only_a_tag_leaves_no_line(make_package):
    text = "Write.\n{% if note %}\nMind this: {{ note }}\n{% endif %}\nSign it.\n"
    template = prompt_environment(make_package("tagged_essay", open=text)).get_template("open.j2")

    assert template.render(note="be brief") == "Write.\nMind this: be brief\nSign it."
    assert template.render(note="") == "Write.\nSign it."


def test_a_prompt_includes_a_template_of_a_second_package(make_package):
    own = make_package("own_essay", open="Write.\n{% include 'rules.j2' %}\n")
    shared = make_package("shared_essay", rules="Be brief.\n")

    assert prompt_environment(own, shared).get_template("open.j2").render() == "Write.\nBe brief."


def test_a_value_the_caller_leaves_out_is_refused(make_package):
    prompts = prompt_environment(make_package("unfinished_essay", open="Write about {{ topic }}."))

    with pytest.raises(UndefinedError, match="topic"):
        prompts.get_template("open.j2").render()
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/test_prompts.py)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_prompts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_prompts.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_prompts.py` returns 0

## observation contract

### Input fixtures

- Packages written into `tmp_path`, each with a `templates/` folder.

### Expected output

- The five texts the tests name, and an `UndefinedError` that names `topic`.

## rules

- 10: the test of a module at the top of `examples/` is at the top of `tests/examples/`.
- 21: each test reads what a caller reads, the rendered text.

## done criteria

The five tests pass.

## notes

`monkeypatch.syspath_prepend` also clears Python's import caches, so a package written after the call is found.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
