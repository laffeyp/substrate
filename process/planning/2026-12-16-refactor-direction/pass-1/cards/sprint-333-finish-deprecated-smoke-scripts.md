# Sprint 333 — finish the two scripts in `scripts/_deprecated/`

---
id: 333
status: pending
phase: 1
pass_kind: architecture
---

## scope

`scripts/_deprecated/docker_runner_smoke.py` and `scripts/_deprecated/regression_seam_smoke.py` each open with one sentence saying what the script does, with its usage below and no review number.

## prerequisites

- none

## context_files

- `scripts/_deprecated/docker_runner_smoke.py`
- `scripts/_deprecated/regression_seam_smoke.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No line below either docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/_deprecated/docker_runner_smoke.py`
- `scripts/_deprecated/regression_seam_smoke.py`

### Edits

`scripts/_deprecated/docker_runner_smoke.py`, lines 3–5, old:

```python
"""Verify DockerTestRunner against the LIVE flask-4045 image: pull it, apply the gold patch, run
flask's own blueprint tests in the container, confirm they run and pass (regression holds). Real,
slow."""
```

New:

```python
"""Runs the flask blueprint tests in the live flask-4045 image with the gold patch applied.

Usage, from the repository root, with Docker running:
    PYTHONPATH=. uv run --extra swebench python scripts/_deprecated/docker_runner_smoke.py

It takes no arguments and exits 2 when the image cannot be pulled.
"""
```

`scripts/_deprecated/regression_seam_smoke.py`, lines 3–13, old:

```python
"""NET #2 (review #69): smoke the REAL regression SEAM end to end on the live flask-4045 image — the
seam the gold-fed solve sidestepped with _PassRunner. This drives the ACTUAL firewall-clean
regression command (proximity picker -> build_regression_command, reusing swebench's own install +
test_cmd) through the real DockerTestRunner, with the gold patch applied, and confirms the picked
UNRELATED tests pass (regression holds) — proving the command + container before the signal is ever
trusted to drive selection.

Also runs the per-instance firewall assertion and prints exclude_delta (the harness-assist
disclosure). Real, slow, env-gated (Docker + the cached image). Run on the Architect's box, never in
CI.
"""
```

New:

```python
"""Checks that the flask-4045 gold patch breaks no regression test that passes without it.

Usage, from the repository root, with Docker running:
    PYTHONPATH=. uv run --extra swebench python scripts/_deprecated/regression_seam_smoke.py

It takes no arguments. It exits 0 when no test regresses, 3 when one does, and 2 when the firewall
check or the listing of the repository's tests fails.
"""
```

### Content assertions

- `grep -qxF '"""Runs the flask blueprint tests in the live flask-4045 image with the gold patch applied.' scripts/_deprecated/docker_runner_smoke.py` returns 0
- `grep -qxF '    PYTHONPATH=. uv run --extra swebench python scripts/_deprecated/docker_runner_smoke.py' scripts/_deprecated/docker_runner_smoke.py` returns 0
- `grep -qxF '"""Checks that the flask-4045 gold patch breaks no regression test that passes without it.' scripts/_deprecated/regression_seam_smoke.py` returns 0
- `grep -qxF '    PYTHONPATH=. uv run --extra swebench python scripts/_deprecated/regression_seam_smoke.py' scripts/_deprecated/regression_seam_smoke.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/_deprecated/docker_runner_smoke.py scripts/_deprecated/regression_seam_smoke.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/_deprecated/docker_runner_smoke.py scripts/_deprecated/regression_seam_smoke.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts/_deprecated/docker_runner_smoke.py scripts/_deprecated/regression_seam_smoke.py` returns 0
- `uv run --locked --extra dev --python 3.12 python -m py_compile scripts/_deprecated/docker_runner_smoke.py scripts/_deprecated/regression_seam_smoke.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both scripts open with their sentence and compile.

## notes

No test covers either script: both need Docker, the flask-4045 image and the `datasets` package, which the `swebench` extra in `pyproject.toml` installs. Both import `research`, which is not in the installed package, so the command puts the repository root on the path with `PYTHONPATH=.`. `scripts/_deprecated/README.md` says the bodies are preserved verbatim; this card changes only the docstrings.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
