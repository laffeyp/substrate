# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the old names of the three renamed model errors still catch them."""

import pytest

from substrate_language_models.exceptions import (
    ContextLengthUnknown,
    ContextLengthUnknownError,
    IntrospectionUnavailable,
    IntrospectionUnavailableError,
    ProviderRateLimited,
    ProviderRateLimitedError,
)


@pytest.mark.parametrize(
    ("old", "error"),
    [
        (IntrospectionUnavailable, IntrospectionUnavailableError("no server")),
        (ContextLengthUnknown, ContextLengthUnknownError("no context length")),
        (ProviderRateLimited, ProviderRateLimitedError("ollama:m", 3, "HTTP 429")),
    ],
)
def test_an_old_name_still_catches_the_renamed_error(old, error):
    with pytest.raises(old) as caught:
        raise error

    assert caught.value is error
