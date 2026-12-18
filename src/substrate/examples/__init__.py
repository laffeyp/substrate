# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Lists the example modules and subpackages, each of which is imported by its own name."""

# NOTE: This is poorly organized.... I'm not aware of a reason to have the entry points outside of
# the files that they represent. Everything should be within its own file, clearly organized with
# the entry point according to standard Python. This seems like it's probably not that....
#
# The next best point of leverage is probably to make each of these topologies real. To contrast,
# that does not mean making the session topology from substrate ui. We need to figure out how to get
# each one of these runnable basically on the command line as just generally good examples and also
# interesting things, right? You can say adversarial pair, do this, do that. You can have a
# conversation on a topic, you could do a debate, you could play the game of life, you could do
# intel-symmetry, right? We need to figure out what are these natural conversation ones, right?
# Paracoding, prisoner's dilemma. All these should be really nice, well-contained examples of real
# topologies. Right now I think they're much more like toys. They should be real research objects
# with a command line interface.
#
# Then once we have explored this, it will be easy to make the. Transition to add some of them to be
# heavyweight topologies that run inside substrate UI, right, with full support there, and it will
# be easier to make all those other ones like swarm or all these other topologies that substrate UI
# is supposed to have. I think maybe they're jumping the gun. I think we needed to go back to this
# core substrate example set and really make these like real as like research objects. They
# definitely wanted the command line. And this is so that someone could pull substrate down and see
# exactly what it is, right? Assuming that eventually substrate UI could go completely private,
# right? That's what we really need to think about. The question is, is it easier to do once we
# figure out how it should actually be refactored, or should we just get going and forget about the
# refactor right now?

__all__ = [
    "adversarial_pair",
    "best_of_n_verified",
    "ci_configurations",
    "code_evolution",
    "conversation",
    "debate",
    "fanout_review",
    "game_of_life",
    "intel_asymmetry",
    "natural_conversation",
    "pair_coding",
    "prisoners_dilemma",
    "recursive_decomposition",
    "research_sweep",
    "spec_references",
    "tool_loop",
]
