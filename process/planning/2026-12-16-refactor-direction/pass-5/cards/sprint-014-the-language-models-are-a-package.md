---
id: 014
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 014 — the language models are a package of their own

## scope

`src/substrate/models/` becomes `src/substrate_language_models/`, with its folders and modules unchanged, and `tests/models/` becomes `tests/substrate_language_models/`. Every import in this repository and every setting that names the folder follow in the same commit. The module paths substrate-ui imports stay as re-exports.

## prerequisites

- 007 (changes `docs/api.md`)
- 011, 012 (the gates read the new package, and the structure test compares it with its tree)
- 013 (changes `pyproject.toml`, and adds the contract this card extends)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "The packages that leave"
- `pyproject.toml`, as card 013 leaves it
- `src/substrate/models/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No module of the package changes but its face, which loses the comment.
- Every name a module of `substrate.models` defines, in the nine modules substrate-ui imports, is still found at its old path and is the same object.
- The tokenizer is in the wheel.

## artifact contract

### Files created

- `src/substrate_language_models/`, by `git mv`, with `tokenizers/`
- `src/substrate_language_models/py.typed`, empty (PEP 561)
- `tests/substrate_language_models/`, by `git mv`
- the old path: twelve files under `src/substrate/models/`, step 5

### Files modified

- `pyproject.toml`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, two lines of the target tree (checklist F4)
- every file that imports `substrate.models`, by the commands of step 2

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv src/substrate/models src/substrate_language_models
git mv tests/models tests/substrate_language_models
touch src/substrate_language_models/py.typed
```

2. The imports, the relative imports of `src/substrate/topologies/`, and the one path in a document:

```
git grep -lz 'substrate\.models' -- ':(exclude)process' ':(exclude)pyproject.toml' |
  xargs -0 perl -pi -e 's/\bsubstrate\.models\b/substrate_language_models/g'
git grep -lz '^from \.\.\.models\.' -- src/substrate/topologies |
  xargs -0 perl -pi -e 's/^from \.\.\.models\./from substrate_language_models./'
perl -pi -e 's#src/substrate/models/#src/substrate_language_models/#g' docs/research/topology-research-directions.md
```

3. **`src/substrate_language_models/__init__.py`**, lines 3–11. Old:

```python
"""Adapters for calling language models: Ollama, command-line programs, and stand-in Responders."""

# NOTE: in here, what is the above comment? we are in /models - Because I'm unclear what this does..
# It's confusingly named. Models are normally like data models, right, or object models of
# something, right? This is actually for interfacing with large language models. Right? And
# specifically, I think they need to be named by like, one is a llama, and then one is everything
# else. Right? It's not clear how it's organized in here or named.

from .deterministic_responder import DeterministicResponder
```

New:

```python
"""Adapters for calling language models: Ollama, command-line programs, and stand-in Responders."""

from .deterministic_responder import DeterministicResponder
```

4. **`FORM-substrate.md`**, in "The target tree". Old:

```
  models/
    exceptions.py
    command_line/exceptions.py
    ollama/exceptions.py
```

New:

```
  models/
    exceptions.py
```

5. The old path. Each file is new and begins with these two lines, which are not repeated below:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

**`src/substrate/models/__init__.py`**:

```python
"""The old path of `substrate_language_models`, kept for the modules that still import it."""

__all__ = [
    "command_line",
    "deterministic_responder",
    "exceptions",
    "model_call",
    "model_capabilities",
    "ollama",
    "token_count",
]
```

**`src/substrate/models/deterministic_responder.py`**:

```python
"""The old path of `substrate_language_models.deterministic_responder`."""

from substrate_language_models.deterministic_responder import DeterministicResponder

__all__ = ["DeterministicResponder"]
```

**`src/substrate/models/exceptions.py`**:

```python
"""The old path of `substrate_language_models.exceptions`."""

from substrate_language_models.exceptions import (
    ContextLengthUnknown,
    ContextLengthUnknownError,
    IntrospectionUnavailable,
    IntrospectionUnavailableError,
    ProviderRateLimited,
    ProviderRateLimitedError,
    ProviderStatusError,
)

__all__ = [
    "ContextLengthUnknown",
    "ContextLengthUnknownError",
    "IntrospectionUnavailable",
    "IntrospectionUnavailableError",
    "ProviderRateLimited",
    "ProviderRateLimitedError",
    "ProviderStatusError",
]
```

**`src/substrate/models/model_call.py`**:

```python
"""The old path of `substrate_language_models.model_call`."""

from substrate_language_models.model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    ProviderStatusError,
    Responder,
    joined_prompt,
    parse_retry_after,
)

__all__ = [
    "ModelRequest",
    "ModelResponse",
    "ModelUsage",
    "ProviderStatusError",
    "Responder",
    "joined_prompt",
    "parse_retry_after",
]
```

**`src/substrate/models/model_capabilities.py`**:

```python
"""The old path of `substrate_language_models.model_capabilities`."""

from substrate_language_models.model_capabilities import (
    CommandMetadata,
    ContextLengthUnknown,
    IntrospectionUnavailable,
    ModelIntrospection,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)

__all__ = [
    "CommandMetadata",
    "ContextLengthUnknown",
    "IntrospectionUnavailable",
    "ModelIntrospection",
    "StreamingResponder",
    "ToolCallingResponder",
    "VisionCapable",
]
```

**`src/substrate/models/token_count.py`**:

```python
"""The old path of `substrate_language_models.token_count`."""

from substrate_language_models.token_count import CLAUDE_FACTOR, TOKENIZER_NAME, count_tokens

__all__ = ["CLAUDE_FACTOR", "TOKENIZER_NAME", "count_tokens"]
```

**`src/substrate/models/command_line/__init__.py`**:

```python
"""The old path of `substrate_language_models.command_line`."""

__all__ = ["responder", "stream_parsers"]
```

**`src/substrate/models/command_line/responder.py`**:

```python
"""The old path of `substrate_language_models.command_line.responder`."""

from substrate_language_models.command_line.responder import CommandLineResponder

__all__ = ["CommandLineResponder"]
```

**`src/substrate/models/command_line/stream_parsers.py`**:

```python
"""The old path of `substrate_language_models.command_line.stream_parsers`."""

from substrate_language_models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    STREAM_FORMATS,
    ClaudeStreamParser,
    CodexJsonParser,
    CursorStreamParser,
    HarnessStreamError,
    StreamItem,
    StreamReply,
    StreamText,
    StreamThinking,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)

__all__ = [
    "CLAUDE_STREAM_JSON",
    "CODEX_JSON",
    "CURSOR_STREAM_JSON",
    "STREAM_FORMATS",
    "ClaudeStreamParser",
    "CodexJsonParser",
    "CursorStreamParser",
    "HarnessStreamError",
    "StreamItem",
    "StreamReply",
    "StreamText",
    "StreamThinking",
    "StreamToolCall",
    "StreamToolResult",
    "StreamUsage",
    "parser_for",
]
```

**`src/substrate/models/ollama/__init__.py`**:

```python
"""The old path of `substrate_language_models.ollama`."""

__all__ = ["connection", "responder"]
```

**`src/substrate/models/ollama/connection.py`**:

```python
"""The old path of `substrate_language_models.ollama.connection`."""

from substrate_language_models.ollama.connection import (
    is_ollama_cloud_model,
    ollama_base_url,
    post_chat,
    show_model,
    stream_chat,
)

__all__ = [
    "is_ollama_cloud_model",
    "ollama_base_url",
    "post_chat",
    "show_model",
    "stream_chat",
]
```

**`src/substrate/models/ollama/responder.py`**:

```python
"""The old path of `substrate_language_models.ollama.responder`."""

from substrate_language_models.ollama.responder import (
    OllamaResponder,
    ToolStreamEvent,
    ollama_think_field,
)

__all__ = ["OllamaResponder", "ToolStreamEvent", "ollama_think_field"]
```

6. **`pyproject.toml`**, quoted as card 013 leaves it.

The wheel. Old:

```toml
packages = ["src/substrate", "src/substrate_assays", "examples"]
```

New:

```toml
packages = ["src/substrate", "src/substrate_assays", "src/substrate_language_models", "examples"]
```

The source distribution. Old:

```toml
  "src/substrate_assays",
  "/examples",
```

New:

```toml
  "src/substrate_assays",
  "src/substrate_language_models",
  "/examples",
```

The ignores. Old:

```toml
"src/substrate/models/**" = ["ANN401", "SLF001", "FBT001"]
```

New:

```toml
"src/substrate_language_models/**" = ["ANN401", "FBT001"]
```

Old:

```toml
"src/substrate/models/ollama/connection.py" = ["PLC0415"]
```

New:

```toml
"src/substrate_language_models/ollama/connection.py" = ["PLC0415"]
```

mypy. Old:

```toml
files = ["src/substrate", "src/substrate_assays", "examples"]
```

New:

```toml
files = ["src/substrate", "src/substrate_assays", "src/substrate_language_models", "examples"]
```

The import contracts, their packages. Old:

```toml
root_packages = ["substrate", "substrate_assays", "examples"]
```

New:

```toml
root_packages = ["substrate", "substrate_assays", "substrate_language_models", "examples"]
```

"production code imports no test support", the end of its `source_modules`. Old:

```
"substrate_assays", "substrate.conformance", "substrate.models", "substrate.tools",
```

New:

```
"substrate_assays", "substrate.conformance", "substrate_language_models", "substrate.tools",
```

"adapters import no product topology, examples or CLI". Old:

```toml
source_modules = ["substrate.models", "substrate.tools"]
```

New:

```toml
source_modules = ["substrate_language_models", "substrate.tools"]
```

"public package does not import the examples, private UI or research". Old:

```toml
source_modules = ["substrate", "substrate_assays"]
```

New:

```toml
source_modules = ["substrate", "substrate_assays", "substrate_language_models"]
```

The contract of the packages beside the core. Old:

```toml
  "substrate_assays",
  "substrate",
]
ignore_imports = [
  "substrate.evaluation.* -> substrate_assays.*",
]
```

New:

```toml
  "substrate_assays | substrate_language_models",
  "substrate",
]
ignore_imports = [
  "substrate.evaluation.* -> substrate_assays.*",
  "substrate.models.** -> substrate_language_models.**",
  "substrate.testing_support.* -> substrate_language_models.**",
  "substrate.tools.* -> substrate_language_models.**",
  "substrate.topologies.** -> substrate_language_models.**",
]
```

`"substrate.models"` stays in the `forbidden_modules` of the second and the third contract as long as the old path stands.

7. The format, because the longer name changes where a line breaks:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- The package is compared with its tree in the form, `tokenizers/` left out as data, and passes:

```
uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py -k "beside_the_core and substrate_language_models"
```

- `sh -c '! git grep -nE "substrate\.models|^from \.\.\.models\." -- "*.py" "*.md" ":(exclude)process"'`
- `test -f src/substrate_language_models/tokenizers/claude-tokenizer.json`
- `sh -c 'test ! -e src/substrate/models/tokenizers && test ! -e tests/models'`
- The old paths give the objects of the new ones:

```
uv run --locked --extra dev --python 3.12 python -c '
from importlib import import_module
for path in ("deterministic_responder", "exceptions", "model_call", "model_capabilities", "token_count",
             "command_line.responder", "command_line.stream_parsers",
             "ollama.connection", "ollama.responder"):
    old, new = import_module(f"substrate.models.{path}"), import_module(f"substrate_language_models.{path}")
    assert all(getattr(old, name) is getattr(new, name) for name in old.__all__), path
'
```

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" tests/substrate_language_models tests/examples tests/topologies tests/tools tests/topology/test_typed_topology.py tests/test_structure.py tests/test_guides_import.py tests/test_installed_public_examples.py research/tests` returns 0

## observation contract

`tests/test_installed_public_examples.py` builds the wheel, installs it in an empty environment and counts tokens with `substrate_language_models.token_count`, so it shows that the package and its tokenizer are installed.

## rules

- 5: the old faces list their modules and import none.
- 9: the new package stands above the core and beside `substrate_assays`.
- 10: the folder of its tests bears its name.

## done criteria

The package holds exactly the files of its tree in the form. Every module is defined once, there, and only `src/substrate/models/` stands at the old path.

## notes

A folder that moves whole moves in one card (`CHUNKS.md`). Comment 20 asked for the name; the form gives it, and the comment goes. The commit hook keeps a comment that begins with `NOTE:`, so step 3 takes it out by hand.

The nine old modules are those that `git grep` finds imported in substrate-ui at `d2914853`. Nothing there imports `rate_limit`, `ensemble_responder`, `command_line/exceptions.py`, `ollama/introspection.py`, `ollama/exceptions.py` or a name from one of the three faces, so they have no old path.

Of the four ignored imports beside the old paths, the cards that move `testing_support/`, `tools/` and `topologies/` take theirs out. A line that matches no import fails the contract, so none can be forgotten. `SLF001` is not carried to the new ignore, because nothing in the package breaks it. Card 020 takes the ignore out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moves whole, one concept.
