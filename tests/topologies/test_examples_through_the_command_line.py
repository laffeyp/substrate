# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations


def test_pair_coding_bundled_key() -> None:
    from substrate import topologies as bundled

    assert "pair_coding" not in bundled.names()
    assert "pair_coding_chunked" in bundled.names()
    assert bundled.record_path("pair_coding_chunked").exists()
