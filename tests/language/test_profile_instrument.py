# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel sprint 309: the instrument digest and the watched measures belong to the profile."""

from __future__ import annotations

from substrate.language import drift, profile
from substrate.language.profile import Params


def test_the_instrument_digest_moves_with_a_parameter_and_only_then() -> None:
    a = profile("One text.").instrument_sha256
    assert a == profile("A different text, longer.").instrument_sha256
    assert a != profile("One text.", Params(mattr_window=50)).instrument_sha256
    assert len(a) == 64


def test_the_watched_measures_are_profile_measures() -> None:
    names = set(profile("Some text here.").measures)
    assert drift.WATCHED and set(drift.WATCHED) <= names
