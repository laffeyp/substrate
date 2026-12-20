# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how a tool reads a whole number, a yes or no, a path and a required argument."""

from pathlib import Path

import pytest
from msgspec import UNSET

from substrate_tools.utils import as_boolean, positive_integer, require_argument, resolve_path


def test_a_number_that_is_not_given_is_the_default():
    assert positive_integer(None, "limit", 20) == 20


@pytest.mark.parametrize(("value", "number"), [(3, 3), ("5", 5), (2.9, 2), (True, 1)])
def test_a_number_is_read_from_what_the_model_sent(value, number):
    assert positive_integer(value, "limit", 20) == number


@pytest.mark.parametrize("value", [0, -1, "0"])
def test_a_number_below_one_is_refused_by_its_name(value):
    with pytest.raises(ValueError, match=r"^limit must be >= 1 \(got -?\d\); omit it for 20$"):
        positive_integer(value, "limit", 20)


@pytest.mark.parametrize("value", ["x", "", [1], {"limit": 1}])
def test_a_value_that_is_no_number_is_refused_by_its_name(value):
    with pytest.raises(ValueError, match=r"^limit must be a whole number >= 1 \(got "):
        positive_integer(value, "limit", 20)


@pytest.mark.parametrize("value", [True, 1, "true", "True", "yes", "1"])
def test_a_yes_is_true(value):
    assert as_boolean(value) is True


@pytest.mark.parametrize("value", [False, 0, None, "", "false", "False", "0", " NO ", "off"])
def test_a_no_is_false_in_any_spelling(value):
    assert as_boolean(value) is False


@pytest.mark.parametrize(
    ("given", "resolved"), [("a", "/work/a"), ("/b", "/b"), (None, "/work/None")]
)
def test_a_relative_path_is_under_the_root(given, resolved):
    assert resolve_path(Path("/work"), given) == Path(resolved)


def test_a_required_argument_that_was_left_out_is_refused():
    with pytest.raises(ValueError, match=r"^run: missing required argument 'name'$"):
        require_argument(UNSET, "name", "run")


def test_a_required_argument_may_be_null():
    assert require_argument(None, "name", "run") is None
