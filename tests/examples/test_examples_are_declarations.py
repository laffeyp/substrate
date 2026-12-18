# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that there are eleven CI configurations and that each one builds a Topology."""

from __future__ import annotations

from substrate.examples.ci_configurations import CI_CONFIGURATIONS
from substrate import Topology
from substrate.topologies.code_review.ci_configuration import ci_configuration


def test_ci_configuration_set_is_the_eleven() -> None:
    configurations = {**CI_CONFIGURATIONS, "code_review": ci_configuration}
    assert len(configurations) == 11
    for key, factory in configurations.items():
        topo = factory()
        assert isinstance(topo, Topology), f"{key}: {type(topo)} is not a declaration"
