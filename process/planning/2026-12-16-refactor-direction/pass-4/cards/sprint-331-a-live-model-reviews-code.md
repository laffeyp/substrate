---
id: 331
status: pending
phase: 4
pass_kind: functional
---

# Sprint 331 — the live test of the code review is in its own folder

## scope

`tests/topologies/code_review/test_code_review_real_model.py` is created. It runs the code review on a live model and takes the place of `test_code_review_role_divergence_and_cancel`, the last test of `tests/examples/test_real_model_demos.py` without a new place. That file is removed.

## prerequisites

- 016, 101 (create `require_models` and `recorded`)
- 122, 129, 136, 144, 169, 176, 184, 227, 231, 233, 240 (the new places of the other ten tests)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_real_model_demos.py`
- `src/substrate/topologies/code_review/topology.py`
- `tests/support/ollama_models.py` and `tests/support/recorded_events.py`

## signal contract

### Emits

- no tag of the vocabulary; the test reads a record

### Consumes

- the files under `context_files`

### Invariants

- The test skips where Ollama or the model is absent.

## artifact contract

### Files created

- `tests/topologies/code_review/test_code_review_real_model.py`

### Files modified

- `tests/examples/test_real_model_demos.py`, removed

### Edits

**`tests/topologies/code_review/test_code_review_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that reviewers differ, and that the verdict cancels the slow ones."""

import pytest

from substrate.event.lifecycle import ProducerCancelled
from substrate.models.ollama.responder import OllamaResponder
from substrate.topologies.code_review import DEFAULT_ROLES, code_review_topology
from substrate.topologies.code_review.topology import CritiquePosted, VerdictRendered
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"
CODE = """\
def get_user(name):
    q = "SELECT * FROM users WHERE name = '" + name + "'"
    rows = db.execute(q)
    out = []
    for r in rows:
        for s in rows:
            if r.id == s.id: out.append(r)
    return out"""


@pytest.mark.realmodel
@pytest.mark.timeout(300)
async def test_the_roles_differ_and_the_verdict_cancels_who_is_still_at_work(tmp_path):
    require_models(MODEL)
    review = code_review_topology(
        CODE,
        responders={role: OllamaResponder(MODEL, max_tokens=256) for role in DEFAULT_ROLES},
        judge=OllamaResponder(MODEL, max_tokens=256),
        quorum=3,
        slow_roles=frozenset({"correctness", "clarity"}),
        linger_seconds=8.0,
    )

    await review.run(tmp_path)

    critiques = recorded(tmp_path, CritiquePosted)
    assert len({critique.summary.lower() for critique in critiques}) >= 2
    assert len(recorded(tmp_path, VerdictRendered)) == 1
    assert len(recorded(tmp_path, ProducerCancelled)) >= 1
```

**`tests/examples/test_real_model_demos.py`**: `git rm` the file.

| Old test | New place |
| --- | --- |
| `test_ensemble_real_disagreement_and_cancel` | `ensemble/test_real_model.py`, card 227 |
| `test_code_review_role_divergence_and_cancel` | this card |
| `test_pd_real_decision_on_record` | `prisoners_dilemma/test_real_model.py`, card 129 |
| `test_intel_real_jointcall_on_record` | `intel_asymmetry/test_real_model.py`, card 136 |
| `test_debate_progresses_without_echo` | `debate/test_real_model.py`, card 122 |
| `test_recursion_reaches_depth_bound` | `recursive_decomposition/test_real_model.py`, card 184 |
| `test_pair_coding_route_carries_suggestion` | `pair_coding/test_real_model.py`, card 176 |
| `test_instrument_ablation_delta` | `natural_conversation/test_real_model.py`, card 144 |
| `test_adversarial_pair_real_findings_and_bounded_loop` | `adversarial_pair/test_real_model.py`, card 169 |
| `test_pipeline_cascade_halt_and_resume` | `pipeline/test_pipeline.py`, card 231, and `test_real_model.py`, card 233 |
| `test_codesynth_concurrent_checker_isolation` | `code_synthesis/test_real_model.py`, card 240 |

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/topologies/code_review/test_code_review_real_model.py`
- `sh -c '! test -e tests/examples/test_real_model_demos.py'`
- `sh -c 'for d in $(ls -d examples/*/templates examples/fanout_review examples/tool_loop | sed -E "s#examples/([a-z_]+).*#\1#" | sort -u | grep -v "^conversation$"); do grep -q "realmodel" "tests/examples/$d/test_real_model.py" || exit 1; done'`

### Command exit codes

- `git rm tests/examples/test_real_model_demos.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check tests/topologies/code_review/test_code_review_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topologies/code_review/test_code_review_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/code_review/test_code_review_real_model.py` returns 0, also where the test is skipped

## observation contract

### Input fixtures

- `qwen2.5:7b-instruct` on Ollama, and a function with an injection, a nested loop and poor names. Two reviewers wait eight seconds.

### Expected runtime signals

- At least two different `CritiquePosted`, one `VerdictRendered`, and at least one `substrate.ProducerCancelled`.

## rules

- 10: the test is in the folder of the topology it runs.
- 12: uses `require_models`, in the place of the fourth copy of that check, and `recorded`.
- 21: the claim is read from the record.

## done criteria

`tests/examples/test_real_model_demos.py` is gone, and every example that calls a model has a live test of its own.

## notes

C12: the old file names nine modules that this group removes. `DECK-shared.md`, "Cross-package", lists its `_require` as the copy that goes in this pass.

The third assertion is the half of the gate that asks for a real-model walkthrough: it lists the examples that have prompts, and the two whose prompts are the library's, and asks each for its live test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
