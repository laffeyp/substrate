# Sprint 466 — the home registry names the packages around the library

---
id: 466
status: pending
phase: 1
pass_kind: docs
---

## scope

In `process/WORKING_AGREEMENT.md`, "Canonical home registry", every row for `models/`, `tools/`, `topologies/`, `testing_support/`, `evaluation/`, `installation/` and `examples/` takes the home it has in the final tree. The checkable property: the rows name no path under `substrate/agents/` except the two that card 467 changes or leaves, and every new home exists.

## prerequisites

- 460 (the final tree), 465 (changes the same file first, and archives the prior version)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/WORKING_AGREEMENT.md`, "Canonical home registry"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors of the pass-5 packages"

## signal contract

### Emits

- none — documentation

### Consumes

- the context files

### Invariants

- only home cells change, and the words of a note that give a module's old place
- sprint numbers and history in the notes stay

## artifact contract

### Files created

- none

### Files modified

- `process/WORKING_AGREEMENT.md`

### Edits

Line numbers are the file before card 465, which changes no line number.

**1.** Replace every occurrence of each old path, in this order. "Times" is how often it occurs.

| Old | New | Lines | Times |
| --- | --- | --- | --- |
| `substrate/agents/patterns/` | `substrate/topologies/` | 81, 83–86, 176 | 9 |
| `substrate/agents/tool_loop/` | `substrate/topologies/tool_loop/` | 163–166 | 4 |
| `substrate/agents/testing/` | `substrate/testing_support/` | 110, 111, 114, 143–146, 167 | 9 |
| `substrate/agents/tools/` | `substrate/tools/` | 141, 142, 147–152, 206 | 9 |
| `substrate/agents/command_line/` | `substrate/models/command_line/` | 161, 162 | 2 |
| `substrate/agents/ollama/` | `substrate/models/ollama/` | 158–160, 207 | 4 |
| `substrate/agents/model_call.py` | `substrate/models/model_call.py` | 134 | 1 |
| `substrate/agents/token_count.py` | `substrate/models/token_count.py` | 135 | 1 |
| `substrate/agents/tokenizers/` | `substrate/models/tokenizers/` | 135 | 1 |
| `substrate/agents/model_capabilities.py` | `substrate/models/model_capabilities.py` | 154, 207 | 2 |
| `substrate/agents/deterministic_responder.py` | `substrate/models/deterministic_responder.py` | 155 | 1 |
| `substrate/agents/ensemble_responder.py` | `substrate/models/ensemble_responder.py` | 156 | 1 |
| `substrate/agents/rate_limit.py` | `substrate/models/rate_limit.py` | 157, 205 | 2 |
| `substrate.agents.testing` | `substrate.testing_support` | 143 | 1 |
| `substrate/testing.py` | `substrate/testing_support/assertions.py` | 77 | 1 |
| `substrate/assay_format.py` | `substrate/evaluation/assay_format.py` | 96 | 1 |
| `substrate/home.py` | `substrate/installation/home.py` | 118 | 1 |

**2.** The text below occurs once each, as step 1 leaves the file.

Line 83, old:

```text
| `substrate/topologies/best_of_n/__init__.py` |
```

New:

```text
| `substrate/topologies/best_of_n/topology.py` |
```

Line 84, old:

```text
| `substrate/topologies/code_review/__init__.py`;
```

New:

```text
| `substrate/topologies/code_review/topology.py`;
```

Line 85, old:

```text
| `substrate/topologies/coding_flow/__init__.py` |
```

New:

```text
| `substrate/topologies/coding_flow/topology.py` |
```

Line 134, old:

```text
| `substrate/models/model_call.py` |
```

New:

```text
| `substrate/models/model_call.py`; `ProviderStatusError` in `substrate/models/exceptions.py` |
```

Line 141, old:

```text
| `substrate/tools/tool.py` |
```

New:

```text
| `substrate/tools/tool.py`; `ToolCancelled` in `substrate/tools/exceptions.py`; `positive_integer`, `require_argument`, `as_boolean` and `resolve_path` in `substrate/tools/utils.py` |
```

Line 154, old:

```text
| `substrate/models/model_capabilities.py` |
```

New:

```text
| `substrate/models/model_capabilities.py`; the two errors in `substrate/models/exceptions.py` |
```

Line 157, old:

```text
`ProviderRateLimited` | `substrate/models/rate_limit.py` |
```

New:

```text
`ProviderRateLimited` | `substrate/models/rate_limit.py`; `ProviderRateLimited` in `substrate/models/exceptions.py` |
```

Line 162, old:

```text
| `substrate/models/command_line/stream_parsers.py` |
```

New:

```text
| `substrate/models/command_line/stream_parsers.py`; `HarnessStreamError` in `substrate/models/command_line/exceptions.py` |
```

Line 207, old:

```text
`substrate/src/substrate/models/model_capabilities.py` (the errors)
```

New:

```text
`substrate/src/substrate/models/exceptions.py` (the errors)
```

Line 202, old:

```text
reserved namespace enforced at `topology.py:194`
```

New:

```text
reserved namespace enforced in `substrate/topology/definition.py`
```

Line 168, old:

```text
| `examples/conversation/engine.py` (`examples/conversation/__init__.py` is the package) |
```

New:

```text
| `substrate/examples/conversation/engine.py` (`substrate/examples/conversation/__init__.py` is the package) |
```

Line 169, old:

```text
| `examples/conversation/instruments/{common_ground,grader,repair,scoring}.py` |
```

New:

```text
| `substrate/examples/conversation/instruments/{common_ground,grader,repair,scoring}.py`; `ScoringError` in `exceptions.py` beside them |
```

Line 170, old:

```text
run as `python -m examples.conversation.score ROOT`) | `examples/conversation/score.py` |
```

New:

```text
run as `python -m substrate.examples.conversation.score ROOT`) | `substrate/examples/conversation/score.py` |
```

Line 171, old:

```text
| `examples/{debate,intel_asymmetry,prisoners_dilemma,natural_conversation}.py` |
```

New:

```text
| `substrate/examples/{debate,intel_asymmetry,prisoners_dilemma,natural_conversation}.py` |
```

Line 172, old:

```text
| `examples/{adversarial_pair,code_evolution,game_of_life,pair_coding,recursive_decomposition}.py` |
```

New:

```text
| `substrate/examples/{adversarial_pair,code_evolution,game_of_life,pair_coding,recursive_decomposition}.py` |
```

Line 173, old:

```text
| `examples/spec_references/{ensemble,pipeline,codesynth,walkthrough}.py` |
```

New:

```text
| `substrate/examples/spec_references/{ensemble,pipeline,codesynth,walkthrough}.py` |
```

Line 174, old:

```text
| `examples/ci_configurations.py` |
```

New:

```text
| `substrate/examples/ci_configurations.py` |
```

Line 174, old:

```text
--topology-module examples/ci_configurations.py:<name>
```

New:

```text
--topology-module src/substrate/examples/ci_configurations.py:<name>
```

Line 175, old:

```text
| `examples/<name>/records/ci_mode.record/` for
```

New:

```text
| `substrate/examples/<name>/records/ci_mode.record/` for
```

Line 178, old:

```text
| `examples/README.md` |
```

New:

```text
| `substrate/examples/README.md` |
```

### Content assertions

Each returns 0.

- `sh -c 'test "$(grep -c "substrate/agents/" process/WORKING_AGREEMENT.md)" = 2'`
- `sh -c '! grep -nE "\| \`examples/(conversation|ci_configurations|spec_references|README|\{|<)" process/WORKING_AGREEMENT.md'`
- `sh -c 'for p in topologies/best_of_n/topology topologies/best_of_n/contracts topologies/code_review/topology topologies/code_review/ci_configuration topologies/coding_flow/topology topologies/coding_flow/gate topologies/coding_flow/task topologies/tool_loop/events topologies/tool_loop/model_step topologies/tool_loop/tool_runner topologies/tool_loop/topology testing_support/assertions testing_support/calculator testing_support/exception_repr_sites testing_support/harness_stream_replay testing_support/responders testing_support/time_budget testing_support/tool_argument_tables testing_support/tool_arguments tools/background_tasks tools/exceptions tools/file_tools tools/image_tools tools/record_tools tools/shell_tool tools/suite tools/tool tools/tool_arguments tools/utils tools/web_tools models/exceptions models/model_call models/token_count models/model_capabilities models/deterministic_responder models/ensemble_responder models/rate_limit models/command_line/exceptions models/command_line/responder models/command_line/stream_parsers models/ollama/connection models/ollama/introspection models/ollama/responder evaluation/assay_format installation/home examples/ci_configurations examples/conversation/engine examples/conversation/score examples/conversation/instruments/exceptions; do test -f src/substrate/$p.py || exit 1; done'`

### Command exit codes

- `git diff --check` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

Each of these rows names the module that holds its types.

## notes

The two lines that still hold `substrate/agents/` are 110, a tests row that card 467 changes, and 281, a rule for SWE-bench producers outside the registry. Notes that say a module "moved to `agents/patterns/` in E5" are history and stay.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
