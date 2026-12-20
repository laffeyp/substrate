---
id: 883
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 883 — the gate index and the server's names are checked in named steps

*Committed in substrate-ui.*

## scope

`check_gate_index.py` and `check_server_refs.py` find their problems in functions with types that return them, and `main` prints them. `check_server_refs.py` says `backend` where the folder has that name. What both find, print and return stays.

## prerequisites

- 601, 821, 851, 876

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_gate_index.py`
- `scripts/checks/check_server_refs.py`, as cards 601, 821 and 851 leave it
- `tests/test_check_server_refs.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both checks read the same files, print the same lines in the same order and return the same codes. `check_server_refs.py` still takes a root as its one optional argument.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_gate_index.py`
- `scripts/checks/check_server_refs.py`
- `scripts/checks/baselines/names.json`, one line

### Edits

1. **`scripts/checks/check_gate_index.py`**, from `tracked_files` to the end of `main`, whole. New:

```python
def tracked_files() -> list[str]:
    listing = subprocess.run(
        ["git", "ls-files", "harness"], capture_output=True, text=True, check=True
    )
    return listing.stdout.splitlines()


def script_paths() -> set[str]:
    scripts = json.loads(Path("package.json").read_text())["scripts"]
    return {path for command in scripts.values() for path in SCRIPT_PATH.findall(command)}


def needs_an_entry(path: str, run_by_script: set[str]) -> bool:
    if not path.endswith(".ts") or path in MACHINERY or SKIPPED_PARTS & set(Path(path).parts):
        return False
    if path in run_by_script:
        return True
    return bool(DIRECT.match(path)) and bool(MAIN.search(Path(path).read_text(errors="replace")))


def files_without_an_entry(files: list[str], indexed: set[str]) -> list[str]:
    run_by_script = script_paths()
    return [path for path in files if path not in indexed and needs_an_entry(path, run_by_script)]


def main() -> int:
    files = tracked_files()
    entries = ENTRY_PATH.findall(Path(INDEX).read_text())
    unlisted = files_without_an_entry(files, set(entries))
    missing = sorted(set(entries) - set(files))
    for path in unlisted:
        print(f"no entry: {path}")
    for path in missing:
        print(f"no file: {path}")
    print(
        f"{len(entries)} entries, {len(unlisted)} files without an entry, "
        f"{len(missing)} entries without a file"
    )
    return 1 if unlisted or missing else 0
```

2. **`scripts/checks/check_server_refs.py`**, the name of its pattern. The word of the line `SERVER_REF = re.compile(` changes:

```python
NAME_BESIDE_SERVER = re.compile(
```

The function `target_names`, its last line. Old:

```python
    return {t.id for t in targets if isinstance(t, ast.Name)}
```

New:

```python
    return {target.id for target in targets if isinstance(target, ast.Name)}
```

From `tracked` to the end of `main`, whole. New:

```python
def tracked(root: Path) -> list[str]:
    listing = subprocess.run(
        ["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=True
    )
    return [
        path
        for path in listing.stdout.splitlines()
        if path.endswith(SUFFIXES) and not skipped(path)
    ]


def names_moved_to_the_backend(root: Path, paths: list[str]) -> set[str]:
    modules = [path for path in paths if path.startswith("backend/") and path.endswith(".py")]
    backend = {name for path in modules for name in defined_names(read(root, path))}
    server = defined_names(read(root, "server.py")) if (root / "server.py").exists() else set()
    return backend - server


def names_beside_server(line: str) -> list[str]:
    return [match.group(1).split(".")[-1] for match in NAME_BESIDE_SERVER.finditer(line)]


def findings(root: Path) -> list[str]:
    paths = tracked(root)
    moved = names_moved_to_the_backend(root, paths)
    return [
        f"{path}:{number}: {name}"
        for path in paths
        for number, line in enumerate(read(root, path).splitlines(), 1)
        for name in names_beside_server(line)
        if name in moved
    ]


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    found = findings(root)
    for line in found:
        print(line)
    return 1 if found else 0
```

3. **`scripts/checks/baselines/names.json`**. `REF` was the file's one abbreviation, so its line goes:

```json
  "substrate-ui/scripts/checks/check_server_refs.py": 1,
```

4. The format:

```
uv run --project . ruff format scripts/checks/check_gate_index.py scripts/checks/check_server_refs.py
```

### Content assertions

- `sh -c '! grep -nw "daemon" scripts/checks/check_server_refs.py'`
- The old checks and the new ones agree, on the repository and with faults planted in a copy of what each reads:

```
bash -c '
set -eu
here=$PWD; kept=$(mktemp -d); tree=$(mktemp -d)
for name in check_gate_index check_server_refs; do git show "HEAD:scripts/checks/$name.py" > "$kept/$name.py"; done
compare() {
  (set +e; uv run --project "$here" python "$kept/$1.py"; echo "exit $?") > "$kept/old" 2>&1
  (set +e; uv run --project "$here" python "$here/scripts/checks/$1.py"; echo "exit $?") > "$kept/new" 2>&1
  cmp "$kept/old" "$kept/new"; grep -q "exit $2" "$kept/new"
}
compare check_gate_index 0; compare check_server_refs 0
cd "$tree"; git init -q; mkdir -p harness/shakeout harness/library backend
printf "{\"scripts\": {\"gate\": \"npx tsx harness/shakeout/run.ts\"}}" > package.json
printf "  [\n    path: \"harness/shakeout/listed.ts\",\n    path: \"harness/shakeout/gone.ts\",\n  ]\n" > harness/gate_index.ts
for file in shakeout/listed shakeout/unlisted library/skipped run_gates; do printf "async function main(): Promise<void> {}\n" > "harness/$file.ts"; done
printf "export {};\n" > harness/shakeout/run.ts; printf "export {};\n" > harness/shakeout/no_gate.ts
printf "def main(): ...\n" > server.py
printf "LIMIT = 1\nclass Exchange:\n    size: int = 0\n    def send(self): ...\n" > backend/exchange.py
printf "server.py main\nthe reply of server.py \`Exchange.send\`, then server.py (LIMIT)\nserver.py size\n" > notes.md
git add -A
compare check_gate_index 1; grep -q "no entry: harness/shakeout/unlisted.ts" "$kept/new"; grep -q "no file: harness/shakeout/gone.ts" "$kept/new"
compare check_server_refs 1; test "$(wc -l < "$kept/new")" -eq 3
'
```

### Command exit codes

- `uv run --project . ruff check scripts/checks` returns 0
- `uv run --project . ruff format --check scripts/checks` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_gate_index.py scripts/checks/check_server_refs.py` returns 0
- `uv run --project . python scripts/checks/check_gate_index.py` returns 0
- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_check_server_refs.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: the names that moved, the names a line holds and the findings are three questions, each with its function.
- 16: each function of the gate index says what it takes and gives.
- 17: the folder has one name everywhere.

## done criteria

The second assertion passes: each old check and its new form agree on the repository and on the planted faults.

## notes

A tracked file of `harness/` whose name holds a line break is read alike by both forms, because git quotes it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
