# Public package and source-path migration

The distribution remains `substrate-kernel`; Python imports use `substrate`. This organization
preserves the topology representation and Runtime while giving each concept a visible owner.
It does not publish a release or introduce a second runtime.

## Consumer imports

Use the documented root exports for core shapes and operations:

```python
from substrate import Bus, Ctx, Initial, Predicate, Producer, Runtime, Topology
from substrate import Trigger, View, read_record, replay
```

Model adapters live in `substrate_language_models`, tools in `substrate_tools`, and the example
topologies in `example_topologies`. The [topology guide](../adding-a-topology.md) and
[tool-loop guide](../tool-loop/tool-loop-agent.md) show the corresponding concrete imports.
Do not infer a callable from a same-named child module. For example,
`from substrate import replay` imports the operation; `substrate.record.replay` is its
implementation module.

| Former source owner | Current owner |
|---|---|
| `kernel/envelope.py` | `event/event.py` |
| `kernel/bus.py` | `bus/bus.py` |
| Typed context inside the trigger module | `trigger/context.py` |
| Typed predicate alias inside the trigger module | `Predicate`, a class, in `predicate/predicate.py` |
| Producer definition and embedding | `producer/` |
| `producer/failure.py` | `producer/error_to_event.py`, and `on_failure` from `substrate` |
| View definition and root view helpers | `view/` |
| Typed topology and root join helpers | `topology/` |
| Runtime execution/supervision | `topology/runtime.py`, with each part's own share in its package; `runtime/` holds deprecated paths |
| Kernel log, replay and root record projection helpers | `record/` |
| Root termination policies/recipes | `termination/` |
| `agents` model responders; `substrate.models` | `substrate_language_models` |
| `agents/tools`; `substrate.tools` | `substrate_tools` |
| `substrate.cli` | `substrate_command_line` |
| `substrate.testing_support` and `substrate.conformance` | `substrate_testing` and `substrate_testing.conformance`; the calculator is `substrate_tools.calculator` |
| `substrate.evaluation.assay_format` | `substrate_assays.assay_format` |
| `substrate.installation.home` | `substrate_home` from `substrate` |
| `substrate.topologies`: best of N, the code review, the coding flow, the tool loop | `example_topologies`, where `BestOfN`, `CodeReview`, `CodingFlow` and `ToolLoop` are classes in place of the four functions |
| `tool_runner` of the tool loop | `ToolRunner` from `substrate_tools` |
| The examples in `src/substrate/examples/` | The top-level `example_topologies/`, a package of its own in the same distribution |
| `substrate.examples.best_of_n_verified`, `fanout_review` and `research_sweep` | `example_topologies.best_of_n_verified`, `example_topologies.fanout_review` and `example_topologies.research_sweep`; their manifests and templates are in Substrate UI |
| Library language-analysis feature | Substrate UI `topologies/session/language/analysis/` |

The table summarizes ownership, not a compatibility alias scheme. Removed source paths are
not vendored or kept as an alternative package. Root exports such as the lifecycle-kind tuple
retain the existing objects; relocating support code does not change the locked vocabulary.

## Local development

Keep sibling `substrate/` and `substrate-ui/` checkouts. Each has its own environment. Both
development environments and the bundled interpreter use Python 3.14.4; the library's declared
minimum Python requirement remains in `pyproject.toml`.

In the library:

```sh
uv sync --locked --extra dev --python 3.14.4
uv run --locked pytest tests research/tests -m 'not realmodel and not swebench_harness'
```

In the UI:

```sh
bash scripts/release/install-local-substrate.sh
uv run --project . python -m command_line --help
```

The UI lock selects the sibling library as a non-editable local dependency. Refresh explicitly
after library edits. The refresh command verifies the selected source, interpreter prefix,
distribution metadata, installed origin and package-content digest. A version string alone
does not prove that the installed package contains the current source. Do not add sibling
`src/` to `PYTHONPATH` or borrow the library's environment to make an import work.

Packaging builds a local library wheel and installs the frozen UI runtime dependency closure.
It checks the bundled interpreter and actual imports. Development packaging and a signed
verification build are not publication or notarized-release evidence.

## Preserved behavior

Event kinds, producer/trigger identities, record formats and the append cycle remain the
contracts. Existing saved records and fixture data are preserved. New records correctly name
the moved physical prompt source in provenance; that path change is visible in raw comparison
captures rather than hidden by a new normalization rule. The executable language tests moved
to the UI, with their historical reply inputs retained byte-for-byte.
