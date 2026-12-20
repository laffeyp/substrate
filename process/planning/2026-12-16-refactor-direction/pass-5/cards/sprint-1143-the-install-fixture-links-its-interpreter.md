---
id: 1143
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1143 — the install fixture links its interpreter

*Committed in substrate-ui. First replacement for superseded 401.*

## scope

The disposable installation fixture links its interpreter so managed macOS Python can find its relative shared library. Only the `venv.create` call changes.

## prerequisites

- 186; substrate-ui starts at `acc90ce1`, with sibling substrate at `c20af353`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, Comments and Build and verification commands
- `tests/test_installed_substrate_boundary.py`
- `scripts/install-local-substrate.sh`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- Every verifier assertion, timeout, stamp field and fixture package stays.
- The fixture has its own environment; only its interpreter is linked.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_installed_substrate_boundary.py`

### Edits

From the app root, first refresh the installed sibling, as corrected 401 requires:

```sh
bash scripts/install-local-substrate.sh
```

In the fixture, line 185 at `acc90ce1`, old:

```python
    venv.create(venv_root, with_pip=False)
```

New:

```python
    venv.create(venv_root, with_pip=False, symlinks=True)
```

Before checks:

```sh
uv run --project . ruff format tests/test_installed_substrate_boundary.py
```

### Content assertions

- `grep -Fq 'venv.create(venv_root, with_pip=False, symlinks=True)' tests/test_installed_substrate_boundary.py` returns 0.

### Command exit codes

Every command returns 0:

```sh
uv run --project . ruff check tests/test_installed_substrate_boundary.py
uv run --project . ruff format --check tests/test_installed_substrate_boundary.py
uv run --project . python ../substrate/scripts/strip_comments.py --check tests/test_installed_substrate_boundary.py
uv run --project . python scripts/check_names.py
uv run --project . mypy server.py daemon topologies launch command_line
uv run --project . lint-imports
uv run --project . python -m pytest tests/test_installed_substrate_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider
git add tests/test_installed_substrate_boundary.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1143: the install fixture links its interpreter"
```

The normal hook is mandatory. On any failure stop under E4; never bypass it.

## observation contract

The existing fixture runs the verifier, checks provenance and both stamps, and rejects stale package content. The installed-boundary test still runs a topology and session under `-I -S -B`.

## done criteria

The fixture interpreter starts and all existing checks pass through the normal hook.

## notes

This is the interpreter correction already in corrected 401 at planning commit `c1b4263c`. It uses the standard library's existing `venv.create` option (rule 12). No function, class, test behavior or package list is redesigned. The old installer reads missing fixture `examples` folders as two empty maps, which compare equal. Card 1144 next changes only the installer.

The supervisor prepared the sibling's development tools with `uv sync --locked --extra dev --python 3.12`. Missing ruff caused the second stop in 401; that preparation changes no tracked source and is not a hook exemption.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context covers the changed file and its verifier.
- [x] Emits introduces no tag.
- [x] Assertions and commands require exit 0.
- [x] Observation preserves the existing tests.
- [x] One file, one interpreter option.
