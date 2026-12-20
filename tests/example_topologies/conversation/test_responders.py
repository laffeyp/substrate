# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the stand-ins speak when no model is named, and that a named model speaks for both."""

from example_topologies.conversation.responders import speaker_responders
from substrate_language_models.deterministic_responder import DeterministicResponder

_STAND_INS = (DeterministicResponder(seed=0), DeterministicResponder(seed=1))


def test_the_stand_ins_speak_when_no_model_is_named():
    assert speaker_responders(None, _STAND_INS) == _STAND_INS


def test_a_named_model_speaks_for_both_sides_within_the_length_of_a_turn():
    for responder in speaker_responders("llama3.2:1b", _STAND_INS):
        _, request = responder.chat_request("Open the conversation.")

        assert request["model"] == "llama3.2:1b"
        assert request["options"]["num_predict"] == 1024
