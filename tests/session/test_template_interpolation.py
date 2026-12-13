# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 232 — Mad Lib wizard: the interpolator, tested in isolation."""

from __future__ import annotations

import pytest

from substrate.session.templates.interpolate import (
    TemplateError,
    parse_template_header,
    render,
)


def test_interpolator_substitutes_slots() -> None:
    result = render("hello {{name}}, kind={{kind}}", {"name": "world", "kind": "prose"})
    assert result == "hello world, kind=prose"


def test_interpolator_missing_slot_renders_empty() -> None:
    result = render("hello {{missing}}", {})
    assert result == "hello "


def test_interpolator_if_conditional_included_when_truthy() -> None:
    result = render("prefix{% if flag %}INCLUDED{% endif %}suffix", {"flag": "yes"})
    assert result == "prefixINCLUDEDsuffix"


def test_interpolator_if_conditional_omitted_when_falsy() -> None:
    result = render("prefix{% if flag %}INCLUDED{% endif %}suffix", {"flag": False})
    assert result == "prefixsuffix"


def test_interpolator_nested_if_raises() -> None:
    template = "{% if a %}{% if b %}nested{% endif %}{% endif %}"
    with pytest.raises(TemplateError, match="nested"):
        render(template, {"a": True, "b": True})


def test_parse_template_header_pulls_slot_declarations() -> None:
    source = (
        "---\n"
        "slots:\n"
        "  - name: role\n"
        "    kind: text_line\n"
        '    prompt: "One line role"\n'
        "  - name: flag\n"
        "    kind: bool\n"
        '    prompt: "yes/no?"\n'
        "---\n"
        "body body body\n"
    )
    header, body = parse_template_header(source)
    assert body == "body body body\n"
    assert len(header["slots"]) == 2
    names = {slot["name"] for slot in header["slots"]}
    assert names == {"role", "flag"}


def test_parse_template_header_missing_raises() -> None:
    with pytest.raises(TemplateError, match="header"):
        parse_template_header("no header here")
