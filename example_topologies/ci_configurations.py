# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The examples' configurations by name: `substrate run --topology-module <this file>:debate`."""

from __future__ import annotations

from collections.abc import Callable

from example_topologies.adversarial_pair import ci_configuration as _adversarial_pair
from example_topologies.debate import ci_configuration as _debate
from example_topologies.game_of_life import ci_configuration as _game_of_life
from example_topologies.intel_asymmetry import ci_configuration as _intel_asymmetry
from example_topologies.natural_conversation import ci_configuration as _natural_conversation
from example_topologies.pair_coding import ci_configuration as _pair_coding
from example_topologies.prisoners_dilemma import ci_configuration as _prisoners_dilemma
from example_topologies.recursive_decomposition import ci_configuration as _recursive_decomposition
from substrate import Topology

CI_CONFIGURATIONS: dict[str, Callable[[], Topology]] = {
    "adversarial_pair": _adversarial_pair.ci_mode_topology,
    "debate": _debate.ci_mode_topology,
    "game_of_life": _game_of_life.ci_mode_topology,
    "game_of_life_glider": _game_of_life.glider_topology,
    "intel_asymmetry": _intel_asymmetry.ci_mode_topology,
    "natural_conversation": _natural_conversation.ci_mode_topology,
    "natural_conversation_bare": _natural_conversation.bare_topology,
    "pair_coding": _pair_coding.ci_mode_topology,
    "pair_coding_given_code": _pair_coding.given_code_topology,
    "prisoners_dilemma": _prisoners_dilemma.ci_mode_topology,
    "recursive_decomposition": _recursive_decomposition.ci_mode_topology,
}


def __getattr__(name: str) -> Topology:
    if name not in CI_CONFIGURATIONS:
        raise AttributeError(name)
    return CI_CONFIGURATIONS[name]()
