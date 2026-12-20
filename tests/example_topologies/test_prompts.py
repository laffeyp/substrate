# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a prompt renders from its package's templates, unescaped and with nothing missing."""

import pytest
from jinja2 import UndefinedError

from example_topologies.prompts import prompt_environment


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
