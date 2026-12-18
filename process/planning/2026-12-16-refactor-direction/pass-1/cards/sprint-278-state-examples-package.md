# Sprint 278 — `substrate/examples/__init__.py` states the package's parts

```yaml
---
id: 278
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (package statement). Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/__init__.py`.

## scope

`src/substrate/examples/__init__.py` holds the license header and NOTE comment 18 and nothing else (28 lines, no import, no `__all__`, no docstring), so by direction 6 it is empty. Give it a one-line docstring and a statement of the package's parts: the twelve example topology functions, imported under `TYPE_CHECKING`, listed in `__all__`, and resolved on first use by a module `__getattr__` (PEP 562), so that importing one example does not import the others. The property to check: the file has an `import` and an `__all__` of twelve names, each name is the same object as the function in its own module, and importing `substrate.examples` imports no example module.

## prerequisites

- 269–277 (deck order; none of them changes this file, and none is needed for it to work)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/__init__.py` (28 lines)
- `src/substrate/runtime/__init__.py` (68 lines), the precedent for the `TYPE_CHECKING` + `__all__` + `__getattr__` form (DECK-chunk-1 Settled 7)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 (license header) and lines 5–28 (NOTE comment 18, every line beginning `#`) are not changed and stay together (DECK-chunk-1 Settled 1; plan, "The NOTE comments … stay in their files"). Pass 4 carries the NOTE out.
- No example module changes. `from substrate.examples import ci_configurations` and every `substrate.examples.<module>` import keep working.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/__init__.py`

### Steps

1. Replace line 3, which is empty, with the docstring. Line 4 stays empty.

   Old (line 3):

```python

```

   New (line 3):

```python
"""The example topologies, each a function that returns a Topology."""
```

2. After line 28 (`# refactor right now?`), the last line of the file, append these lines, so the file ends with `    return value` and a newline:

```python

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .adversarial_pair import adversarial_pair_topology as adversarial_pair_topology
    from .best_of_n_verified import best_of_n_verified_topology as best_of_n_verified_topology
    from .code_evolution import code_evolution_topology as code_evolution_topology
    from .debate import debate_topology as debate_topology
    from .fanout_review import fanout_review_topology as fanout_review_topology
    from .game_of_life import game_of_life_topology as game_of_life_topology
    from .intel_asymmetry import intel_asymmetry_topology as intel_asymmetry_topology
    from .natural_conversation import (
        natural_conversation_topology as natural_conversation_topology,
    )
    from .pair_coding import pair_coding_topology as pair_coding_topology
    from .prisoners_dilemma import prisoners_dilemma_topology as prisoners_dilemma_topology
    from .recursive_decomposition import (
        recursive_decomposition_topology as recursive_decomposition_topology,
    )
    from .research_sweep import research_sweep_topology as research_sweep_topology

__all__ = [
    "adversarial_pair_topology",
    "best_of_n_verified_topology",
    "code_evolution_topology",
    "debate_topology",
    "fanout_review_topology",
    "game_of_life_topology",
    "intel_asymmetry_topology",
    "natural_conversation_topology",
    "pair_coding_topology",
    "prisoners_dilemma_topology",
    "recursive_decomposition_topology",
    "research_sweep_topology",
]


def __getattr__(name: str) -> Any:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value: Any
    if name == "adversarial_pair_topology":
        from . import adversarial_pair

        value = adversarial_pair.adversarial_pair_topology
    elif name == "best_of_n_verified_topology":
        from . import best_of_n_verified

        value = best_of_n_verified.best_of_n_verified_topology
    elif name == "code_evolution_topology":
        from . import code_evolution

        value = code_evolution.code_evolution_topology
    elif name == "debate_topology":
        from . import debate

        value = debate.debate_topology
    elif name == "fanout_review_topology":
        from . import fanout_review

        value = fanout_review.fanout_review_topology
    elif name == "game_of_life_topology":
        from . import game_of_life

        value = game_of_life.game_of_life_topology
    elif name == "intel_asymmetry_topology":
        from . import intel_asymmetry

        value = intel_asymmetry.intel_asymmetry_topology
    elif name == "natural_conversation_topology":
        from . import natural_conversation

        value = natural_conversation.natural_conversation_topology
    elif name == "pair_coding_topology":
        from . import pair_coding

        value = pair_coding.pair_coding_topology
    elif name == "prisoners_dilemma_topology":
        from . import prisoners_dilemma

        value = prisoners_dilemma.prisoners_dilemma_topology
    elif name == "recursive_decomposition_topology":
        from . import recursive_decomposition

        value = recursive_decomposition.recursive_decomposition_topology
    else:
        from . import research_sweep

        value = research_sweep.research_sweep_topology
    globals()[name] = value
    return value
```

   The file becomes 119 lines. There is no `importlib` import: `scripts/check_string_loads.sh`, run by the pre-commit hook and CI, bans `import_module` outside `src/substrate/cli/`, so each name is resolved by one `from . import <module>`, as `runtime/__init__.py` does. Each name's module is the name without `_topology`; every one of the twelve modules defines its function at module level (`git grep -n '^def .*_topology(' -- src/substrate/examples/*.py` lists exactly these twelve).

### Content assertions

- `sed -n 3p src/substrate/examples/__init__.py` prints `"""The example topologies, each a function that returns a Topology."""`.
- `sed -n 5p src/substrate/examples/__init__.py` prints `# NOTE: This is poorly organized.... I'm not aware of a reason to have the entry points outside of`.
- `sed -n 28p src/substrate/examples/__init__.py` prints `# refactor right now?`.
- `test "$(wc -l < src/substrate/examples/__init__.py | tr -d ' ')" = 119` returns 0.
- `grep -q '^from typing import TYPE_CHECKING, Any$' src/substrate/examples/__init__.py` returns 0, and `grep -q '^__all__ = \[' src/substrate/examples/__init__.py` returns 0.
- `test "$(grep -c '^        from \. import ' src/substrate/examples/__init__.py)" = 12` returns 0.
- `sh -c "! grep -q importlib src/substrate/examples/__init__.py"` returns 0.
- `scripts/check_string_loads.sh` returns 0 after `git add src/substrate/examples/__init__.py` (it reads the index).
- `uv run --locked --extra dev --python 3.12 python -c "import importlib, substrate.examples as e; assert len(e.__all__) == 12; assert all(getattr(e, n) is getattr(importlib.import_module('substrate.examples.' + n.removesuffix('_topology')), n) for n in e.__all__)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, substrate.examples; assert not [m for m in sys.modules if m.startswith('substrate.examples.')]"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.examples as e; from substrate.examples import ci_configurations; assert callable(ci_configurations.record_path); assert not hasattr(e, 'missing_topology')"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_golden_master.py tests/agents/tool_loop/test_tool_loop_declared.py tests/test_installed_public_examples.py -q`

## observation contract

- The three tests are the repository's importers of the package itself (`git grep -nE 'import substrate\.examples$|from substrate\.examples import' -- '*.py'`); `tests/test_installed_public_examples.py` builds the wheel and imports `substrate.examples` from it.
- substrate-ui reads the package as resources (`command_line/bundle.py:93`, `launch/catalog.py:140`, `files("substrate.examples")`) and imports three example modules by their own paths (`launch/builders.py:12-14`, `scripts/run_*.py`, `tests/orchestration/applications/application_ci_topologies.py`); none of those paths changes.
- No record changes by design. `lint-imports` runs at chunk close (checklist G): the new imports are inside `substrate.examples`, which no contract forbids to itself.

## done criteria

`substrate/examples/__init__.py` holds a docstring, an `import` and an `__all__` naming the twelve example topologies, keeps NOTE 18 in place, and every command above returns 0.

## notes

- Why lazily: importing one example today runs only that example's imports. An eager `from .code_evolution import ...` would make `import substrate.examples.debate` also import the Ollama adapter, `topologies.coding_flow` and `topologies.code_review` through `code_evolution` and `fanout_review`. Behavior is unchanged only if the package resolves its names on first use (PEP 562), as `runtime/__init__.py` does (DECK-chunk-1 Settled 7).
- Why these twelve: each example module's public entry is its `*_topology` function; `ci_configurations` is a support module named by its own path. The subpackages `conversation/`, `spec_references/` and `tool_loop/` are carded by the other examples writer and are not named here.
- The form was probed on a two-module package typed in the scratch folder (ruff check, ruff format --check, mypy --strict, and `from pkg import <submodule>` through the `__getattr__`); all passed. No repository file was changed by the probe.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 1 file, one concept.
