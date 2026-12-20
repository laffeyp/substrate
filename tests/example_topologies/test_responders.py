# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the model an example names is asked with the settings the example gives."""

from example_topologies.responders import model_responder


def test_the_named_model_is_asked_with_the_examples_settings():
    responder = model_responder(
        "llama3.2:1b", system="Answer in one word.", temperature=0.9, max_tokens=64, seed=4
    )

    _, request = responder.chat_request("Capital of France?")

    assert request["model"] == "llama3.2:1b"
    assert request["messages"] == [
        {"role": "system", "content": "Answer in one word."},
        {"role": "user", "content": "Capital of France?"},
    ]
    settings = request["options"]
    assert (settings["temperature"], settings["num_predict"], settings["seed"]) == (0.9, 64, 4)


def test_a_model_named_alone_is_asked_without_a_system_prompt_or_a_seed():
    _, request = model_responder("llama3.2:1b").chat_request("Capital of France?")

    assert request["messages"] == [{"role": "user", "content": "Capital of France?"}]
    assert request["options"]["temperature"] == 0.0
    assert "seed" not in request["options"]
