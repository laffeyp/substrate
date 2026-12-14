# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The CI configuration of each example whose record is committed: zero-argument factories with
deterministic stand-in Producers, no network.

`CI_CONFIGURATIONS` maps an example's name to its factory; `record_path` names the committed
record beside the example. `scripts/gen_topology_records.py` regenerates every record from here.
A module attribute named like an example builds that configuration on access, so
`substrate run --topology-module examples/ci_configurations.py:debate` runs it.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from substrate.examples.adversarial_pair import adversarial_pair_topology
from substrate.examples.debate import debate_topology
from substrate.examples.game_of_life import game_of_life_topology, glider
from substrate.examples.intel_asymmetry import intel_asymmetry_topology
from substrate.examples.natural_conversation import natural_conversation_topology
from substrate.examples.pair_coding import pair_coding_topology
from substrate.examples.prisoners_dilemma import prisoners_dilemma_topology
from substrate.examples.recursive_decomposition import recursive_decomposition_topology
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.definition import Topology


def pair_coding_chunked() -> Topology:
    return pair_coding_topology(
        "write solve()",
        driver_model=DeterministicResponder(seed=1),
        navigator_model=DeterministicResponder(seed=2),
        chunks=["def solve(x):\n", "    y = x + 1\n", "    return y\n"],
    )


def recursive_decomposition_with_depth_two() -> Topology:
    return recursive_decomposition_topology(
        "build a feature", solver_model=DeterministicResponder(seed=3), max_depth=2, fanout=2
    )


def natural_conversation_with_instruments() -> Topology:
    return natural_conversation_topology(instruments=True)


def natural_conversation_without_instruments() -> Topology:
    return natural_conversation_topology(instruments=False)


def game_of_life_with_glider() -> Topology:
    return game_of_life_topology(initial=glider(), generations=4)


CI_CONFIGURATIONS: dict[str, Callable[[], Topology]] = {
    "adversarial_pair": adversarial_pair_topology,
    "debate": debate_topology,
    "game_of_life": game_of_life_topology,
    "game_of_life_glider": game_of_life_with_glider,
    "intel_asymmetry": intel_asymmetry_topology,
    "natural_conversation": natural_conversation_with_instruments,
    "natural_conversation_bare": natural_conversation_without_instruments,
    "pair_coding": pair_coding_chunked,
    "prisoners_dilemma": prisoners_dilemma_topology,
    "recursive_decomposition": recursive_decomposition_with_depth_two,
}


def record_path(name: str) -> Path:
    return Path(__file__).resolve().parent / name / "records" / "ci_mode.record"


def __getattr__(name: str) -> Any:
    if name in CI_CONFIGURATIONS:
        return CI_CONFIGURATIONS[name]()
    raise AttributeError(name)
