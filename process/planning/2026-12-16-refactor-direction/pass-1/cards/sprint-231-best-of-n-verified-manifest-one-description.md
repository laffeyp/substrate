# Sprint 231 — the best_of_n_verified manifest opens with one description and holds no other comment

```yaml
---
id: 231
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring (the TOML file's description). Written against substrate `fbddbee4`. No card before this one changes the file.

## scope

In `src/substrate/examples/manifests/best_of_n_verified.manifest.toml`, replace the four-line header comment (which cites `best_of_n_verified.py:116`, a line that is no longer the function, and spec section §7.2) with one comment line saying what the file is, and remove the four-line comment above `drafter_model` (which cites §7.6 line 1038). The property to check: the file has exactly one comment line, line 1, and parses to the same TOML data as before.

## prerequisites

- none. Deck order: after 230.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/manifests/best_of_n_verified.manifest.toml` (22 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No key or value changes: the parsed TOML is equal before and after.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/manifests/best_of_n_verified.manifest.toml`

### Steps

1. Before the change, run `python3 -c "import tomllib,json;print(json.dumps(tomllib.load(open('src/substrate/examples/manifests/best_of_n_verified.manifest.toml','rb')),sort_keys=True))" > /tmp/bonv-before.json`.

2. Replace lines 1–4.

   Old:

```toml
# Application manifest — best_of_n_verified.
# Wraps best_of_n_verified_topology (best_of_n_verified.py:116). Generates
# N candidate answers, verifies each, retries up to `max_rounds` if all
# fail. Composes the `best_of_n_correction` primitive per §7.2.
```

   New:

```toml
# The best_of_n_verified application: its inputs, their defaults and its output.
```

3. Remove the four comment lines that were lines 14–17 (after step 2 they are lines 11–14), between `max_rounds = {type = "integer", default = 2}` and `drafter_model = {type = "string", default = "kimi-k2.6:cloud"}`.

   Old:

```toml
# Two roles-to-models bindings per §7.6 line 1038. `verify_model` may
# alternatively point at a deterministic Check function name (the
# topology's `verify: Check | Responder` union); the wire input is
# always a string — the daemon's resolver decides which shape to build.
```

   New: nothing; `drafter_model = …` follows `max_rounds = …` directly.

   The file becomes 15 lines:

```toml
# The best_of_n_verified application: its inputs, their defaults and its output.

name = "best_of_n_verified"
description = "Best-of-N generation with verification and retry loop."
runs = "one-shot"

[inputs]
task = {type = "string"}
n = {type = "integer", default = 3}
max_rounds = {type = "integer", default = 2}
drafter_model = {type = "string", default = "kimi-k2.6:cloud"}
verify_model = {type = "string", default = "claude"}

[output]
kind = "verified-answer"
```

### Content assertions

- `test "$(grep -c '^#' src/substrate/examples/manifests/best_of_n_verified.manifest.toml)" = 1` returns 0.
- `sed -n 1p src/substrate/examples/manifests/best_of_n_verified.manifest.toml` prints `# The best_of_n_verified application: its inputs, their defaults and its output.`
- `sh -c "! grep -qE '§|\.py:[0-9]' src/substrate/examples/manifests/best_of_n_verified.manifest.toml"` returns 0.
- `test "$(wc -l < src/substrate/examples/manifests/best_of_n_verified.manifest.toml | tr -d ' ')" = 15` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `sh -c "python3 -c \"import tomllib,json;print(json.dumps(tomllib.load(open('src/substrate/examples/manifests/best_of_n_verified.manifest.toml','rb')),sort_keys=True))\" | diff /tmp/bonv-before.json -"`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_installed_public_examples.py -q`

The card changes no Python file, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The `diff` prints nothing: the data is unchanged. The pytest command reports `1 passed`; its probe parses this manifest and checks its `name`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The manifest opens with one comment saying what it is, holds no other comment, parses to the same data, and every command above returns 0.

## notes

- `process/WORKING_AGREEMENT.md:11`: "A file may open with one description of what it is. There is no other comment in it." Deck Settled 3 (this deck) records why a TOML manifest's header comment is treated as its description, and why its other comments go in the same card.
- The old header's `best_of_n_verified.py:116` is stale: line 116 of `src/substrate/examples/best_of_n_verified.py` at `fbddbee4` is a `raise ValueError(...)`.
- substrate-ui's `launch/catalog.py` reads the manifests with `tomllib`, which drops comments; the data it reads is unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
