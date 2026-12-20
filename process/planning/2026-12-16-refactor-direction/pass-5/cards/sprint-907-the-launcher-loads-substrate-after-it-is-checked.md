---
id: 907
status: pending
phase: 5
pass_kind: functional
---

# Sprint 907 — the launcher loads substrate after it is checked

*Committed in substrate-ui.*

## scope

`shared_store_launch.py` loads `substrate` by name, in a function of its own, after the check of where it would come from. `main` names its steps. What it refuses, writes and runs stays.

## prerequisites

- 900

## context_files

- `../standards/python-form.md`, rules 9 and 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/observation/shared_store_launch.py`
- `tests/test_store_compatibility.py`, from `make_paired_checkout` on

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The order stays: the source is found, the server's folder goes on the path, the installed package is checked before any line of it runs, it is loaded, the stand-in `claude` is checked, `sources.json` is written, the server runs.
- The messages of the refusals, the five keys of `sources.json` and the exit codes stay.

## artifact contract

### Files created

- none

### Files modified

- `harness/observation/shared_store_launch.py`

### Edits

1. Its imports. Old:

```python
from importlib import metadata, util
```

New:

```python
from importlib import import_module, metadata, util
```

2. `main`, whole, with two functions before it. New:

```python
def load_from(expected: Path) -> None:
    loaded = Path(str(import_module("substrate").__file__)).resolve()
    if loaded != expected:
        raise ImportError(f"loaded {loaded}, expected {expected}")


def write_sources(server: Path, library: Path, module: Path, source: Path) -> None:
    sources = {
        "module": str(module),
        "ui_commit": revision(server.parent),
        "substrate_source": str(source),
        "substrate_commit": revision(library),
        "editable": False,
    }
    Path("sources.json").write_text(json.dumps(sources))


def main() -> None:
    sys.argv.pop(0)
    server = Path(sys.argv[0]).resolve()
    library = (server.parent.parent / "substrate").resolve()
    source = (library / "src" / "substrate").resolve(strict=True)
    sys.path.insert(0, str(server.parent))
    module = installed_origin(source)
    load_from(module)
    if shutil.which("claude") != str(Path.cwd() / "bin" / "claude"):
        raise RuntimeError("expected only the scratch claude stand-in")
    write_sources(server, library, module, source)
    runpy.run_path(str(server), run_name="__main__")
```

### Content assertions

- `sh -c '! grep -nE "^ +(import|from) " harness/observation/shared_store_launch.py'`

### Command exit codes

- `uv run --project . ruff check harness/observation/shared_store_launch.py` returns 0
- `uv run --project . ruff format --check harness/observation/shared_store_launch.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 harness/observation/shared_store_launch.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/observation/shared_store_launch.py` returns 0
- `uv run --project . python -m pytest tests/test_store_compatibility.py -q -p no:cacheprovider` returns 0

## observation contract

`test_launcher_uses_paired_wheels_and_rejects_source_injection` starts the launcher as a process with three made-up installs. It reads `sources.json`, and meets each refusal: a package that does not match its source, an editable one, and one that stands beside the server, whose code must not run.

## rules

- 9: a module whose origin is checked first cannot be imported at the top. It is loaded by name, after the check.
- 14: `main` names its steps.

## done criteria

The file breaks no code of the standard, and the test of the launcher passes.

## notes

The launcher runs under the Python of the checkout it starts, isolated, so it uses the standard library alone.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
