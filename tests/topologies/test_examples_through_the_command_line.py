# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations


def test_pair_coding_bundled_key() -> None:
    """The chunked-writer demo registers as `pair_coding_chunked`, leaving the bare
    `pair_coding` name for the session application composite."""
    from substrate import topologies as bundled

    assert "pair_coding" not in bundled.names()
    assert "pair_coding_chunked" in bundled.names()
    assert bundled.record_path("pair_coding_chunked").exists()
