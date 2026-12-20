---
id: 905
status: pending
phase: 5
pass_kind: functional
---

# Sprint 905 — the observation tool plays, then reports

*Committed in substrate-ui.*

## scope

`observe.py`'s `main`, which did five things, names them: the list, the shared store, the play of each checkout, the report of one, the report of two. Its options, output and exit codes stay.

## prerequisites

- 904 (`Played`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments", and "Observe a checkout, or compare two" under "Build and verification commands"
- `harness/observation/observe.py`
- `harness/observation/scene_report.py`, as card 904 leaves it
- `tests/test_observation_tool.py`, `tests/test_store_compatibility.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The arguments, `--help`, the lines on both streams, the files `--out` writes and the exit codes stay.
- `play_all`, `default_python`, `arguments`, `main` and `play_shared_store` keep their names in this module: two tests use them.
- Two checkouts play at the same time, and the scenes of each in `--jobs` threads.

## artifact contract

### Files created

- none

### Files modified

- `harness/observation/observe.py`

### Edits

1. The import of `differences`. Old:

```python
from scene_report import differences  # noqa: E402
```

New:

```python
from scene_report import Played, differences  # noqa: E402
```

Below the imports, before `def play`:

```python
SHARED_STORE = "shared_store"
Recording = dict[str, Played]
```

2. The heads of `play` and `play_all`. Old:

```python
def play(name: str, scene_function: SceneFunction, checkout: Path, python: str) -> dict[str, Any]:
```

New:

```python
def play(name: str, scene_function: SceneFunction, checkout: Path, python: str) -> Played:
```

Old:

```python
def play_all(checkout: Path, names: list[str], python: str, jobs: int) -> dict[str, Any]:
```

New:

```python
def play_all(checkout: Path, names: list[str], python: str, jobs: int) -> Recording:
```

3. In `arguments`, the name `"shared_store"` in its three places. Old:

```python
        "--scene", action="append", choices=sorted([*SCENES, "shared_store"]), dest="scenes"
```

New:

```python
        "--scene", action="append", choices=sorted([*SCENES, SHARED_STORE]), dest="scenes"
```

Old:

```python
    if "shared_store" in (chosen.scenes or []) and (
        not chosen.compare or chosen.scenes != ["shared_store"] or chosen.checkouts
    ):
```

New:

```python
    if SHARED_STORE in (chosen.scenes or []) and (
        not chosen.compare or chosen.scenes != [SHARED_STORE] or chosen.checkouts
    ):
```

4. `main`, whole. New:

```python
def hand_over_one_store(main_checkout: Path, branch: Path, chosen: argparse.Namespace) -> int:
    played = play_shared_store(
        main_checkout,
        branch,
        chosen.python or default_python(main_checkout),
        chosen.python or default_python(branch),
    )
    if chosen.out:
        write_recording({SHARED_STORE: played}, chosen.out)
    print(played["failed"] or "main read every session and the full two-run record")
    return 1 if played["failed"] else 0


def play_checkouts(
    checkouts: list[Path], names: list[str], chosen: argparse.Namespace
) -> list[Recording]:
    with ThreadPoolExecutor(max_workers=len(checkouts)) as pool:
        futures = [
            pool.submit(
                play_all, checkout, names, chosen.python or default_python(checkout), chosen.jobs
            )
            for checkout in checkouts
        ]
        return [future.result() for future in futures]


def keep_recording(checkout: Path, recording: Recording, folder: Path | None) -> None:
    slowest = max(played["seconds"] for played in recording.values())
    print(f"{checkout}: {len(recording)} scenes, slowest {slowest}s", file=sys.stderr)
    if folder:
        write_recording(recording, folder)


def report_failed(recording: Recording) -> int:
    failed = [name for name, played in recording.items() if played["failed"]]
    print("failed: " + ", ".join(failed) if failed else "every scene played")
    return 1 if failed else 0


def report_differences(first: Recording, second: Recording) -> int:
    lines = differences(first, second)
    print("\n".join(lines) if lines else "no step differs")
    return 1 if lines else 0


def main() -> int:
    chosen = arguments()
    if chosen.list:
        print("\n".join([*SCENES, SHARED_STORE]))
        return 0
    checkouts = [path.resolve() for path in (chosen.compare or chosen.checkouts or [OWN_CHECKOUT])]
    if chosen.scenes == [SHARED_STORE]:
        return hand_over_one_store(*checkouts, chosen)
    recordings = play_checkouts(checkouts, chosen.scenes or list(SCENES), chosen)
    sides = ["A", "B"] if chosen.compare else [""]
    for checkout, recording, side in zip(checkouts, recordings, sides, strict=True):
        keep_recording(checkout, recording, chosen.out / side if chosen.out else None)
    if chosen.compare:
        return report_differences(*recordings)
    return report_failed(recordings[0])
```

5. The format:

```
uv run --project . ruff format harness/observation/observe.py
```

### Content assertions

- The help, the list and the refusals are as before. The old script stands as `observe.py` in a copy of its folder, because argparse indents the usage by the length of the program's name. The command takes the copy away again:

```
bash -c '
set -eu
said=$(mktemp -d)
cp -R harness/observation harness/observation_before
trap "rm -r harness/observation_before" EXIT
git show HEAD:harness/observation/observe.py > harness/observation_before/observe.py
for arguments in "--help" "--list" "--scene shared_store" "--scene nothing" "--scene shared_store --scene pair --compare . ."; do
  for folder in observation_before observation; do
    (set +e; uv run --project . python harness/$folder/observe.py $arguments; echo "exit $?") > "$said/$folder" 2>&1
  done
  cmp "$said/observation_before" "$said/observation"
done
'
```

### Command exit codes

- `uv run --project . ruff check harness/observation` returns 0
- `uv run --project . ruff format --check harness/observation` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select C901,N999,D100,D400,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N806,PLW0603,E722,S110,B904,SIM115 harness/observation/observe.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/observation/observe.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/test_observation_tool.py tests/test_store_compatibility.py -q -p no:cacheprovider` returns 0
- `uv run --project . python harness/observation/observe.py --compare . . --scene session_life --scene refusals` returns 0

## observation contract

The last command plays two scenes against two daemons of this checkout and finds no difference. `test_observation_tool.py` does the same against a copy with a planted change and gets exit 1, and reads the recordings `--out` writes to `A` and `B`. `test_store_compatibility.py` asks for the hand-over, its order and its exit code.

## rules

- 14: each report is a function that prints and gives the exit code; `main` reads as the choice between them.
- 16: the name of the scene played alone stands once.
- 19: the catch of every error in `play` is the edge of one scene, and its line says why.

## done criteria

`main` names its steps, and the comparison of the help, the list and the refusals passes.

## notes

`E402` is left out of the isolated command, because the imports below `sys.path` carry their `noqa`, as in the other programs that set the path.

Two unused imports may be left: `Any` stays, because `write_recording` takes the recording of the shared store, whose keys are its launches.

When `app-tests-daemon` moves `tests/_quit_daemon.py`, its card changes the folder in `sys.path` here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
