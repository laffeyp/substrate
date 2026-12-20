---
id: 895
status: pending
phase: 5
pass_kind: functional
---

# Sprint 895 — the vocabulary check fails on an empty folder

*Committed in substrate-ui.*

## scope

`check_vocabulary_parity.ts` fails, naming the path, when a path of `SCAN_PATHS` is gone or gives no source file.

## prerequisites

- 884

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_vocabulary_parity.ts`, as card 884 leaves it

## signal contract

### Emits

- none of the app's tags

### Consumes

- the files under `context_files`

### Invariants

- With every path in place the check prints and returns what it did.
- A vocabulary that cannot be read is still refused first, with exit code 2.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_vocabulary_parity.ts`

### Edits

1. In the opening comment. Old:

```ts
 *   - an emitted tag is not declared, or is retired.
```

New:

```ts
 *   - an emitted tag is not declared, or is retired;
 *   - a folder or file it is set to read is gone or gives no source.
```

Old:

```ts
 * Exit:   0 on parity, 1 on drift, 2 when the vocabulary cannot be read.
```

New:

```ts
 * Exit:   0 on parity, 1 on drift or an empty path, 2 when the vocabulary cannot be read.
```

2. Directly before `function findEmits`, a new function:

```ts
function pathsWithoutSource(): string[] {
  return SCAN_PATHS.filter((path) => sourcesUnder(path).length === 0).map((path) =>
    relative(REPO_ROOT, path),
  );
}
```

3. In `main`. Old:

```ts
  refuseBrokenLock(lock);
  const emits = findEmits();
```

New:

```ts
  refuseBrokenLock(lock);
  const empty = pathsWithoutSource();
  if (empty.length > 0) {
    for (const path of empty) say(`${path} gives no source file to read`);
    return 1;
  }
  const emits = findEmits();
```

4. The format:

```
npx prettier --write --log-level warn scripts/checks/check_vocabulary_parity.ts
```

### Content assertions

- In a copy of what the check reads, it passes whole, and fails by name for a folder that is gone, one that is empty and a file that is gone:

```
bash -c '
set -eu
here=$PWD; tree=$(mktemp -d)
mkdir -p "$tree/scripts/checks"
cp -R src backend topologies command_line server.py package.json tsconfig.json "$tree/"; ln -s "$here/node_modules" "$tree/node_modules"
cp scripts/checks/check_vocabulary_parity.ts "$tree/scripts/checks/"
cd "$tree"
check() { npx tsx scripts/checks/check_vocabulary_parity.ts; }
check
fails() { code=0; check 2> said || code=$?; test "$code" -eq 1; printf "[vm-vocab-parity] %s gives no source file to read\n" "$1" | cmp - said; }
mv src/renderer/views kept; fails src/renderer/views
mkdir src/renderer/views; fails src/renderer/views
rmdir src/renderer/views; mv kept src/renderer/views
mv server.py kept; fails server.py; mv kept server.py
mv command_line kept; fails command_line; mv kept command_line
check
'
```

### Command exit codes

- `npm run --silent signals` returns 0
- `npx tsc -p scripts` returns 0
- `npx eslint scripts/checks/check_vocabulary_parity.ts` returns 0
- `npx prettier --check scripts/checks/check_vocabulary_parity.ts` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_vocabulary_parity.ts` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0

## observation contract

The assertion takes away a folder, empties it, and takes away a module, and reads what the check says.

## rules

- 12: existing part used: `sourcesUnder`. The Python helper `require_files` cannot serve a TypeScript check, so the message has the same words.
- 19: a path that gives nothing is named, and no longer passed over.

## done criteria

The check fails by name for each path of `SCAN_PATHS` that gives nothing.

## notes

The other two files of `scripts/checks/` that are no Python, `smallest_test_set.ts` and `mutate_changed.sh`, start from a list of changed files and judge nothing. An empty list is no empty tree, so they stay as they are.

A folder of generated files alone, `src/renderer/vocabulary`, gives files: the check passes over them only afterwards.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
