---
id: 884
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 884 — the vocabulary check finds each kind of drift apart

*Committed in substrate-ui.*

## scope

`check_vocabulary_parity.ts` finds each kind of drift between the code and the locked vocabulary in a function of its own, keeps nothing in a variable of the module, and its description tells no history. What it checks, prints and returns stays.

## prerequisites

- 601, 602, 691, 821, 823, 851 (set the folders it scans)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_vocabulary_parity.ts`, as card 851 leaves it
- `eslint-suppressions.json`, the entry of this file

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `SCAN_PATHS` stays, name by name, and so do `SCAN_EXTS`, `SKIP_DIRS`, `GENERATED`, `TYPE_RE`, `BANNED_FIELDS` and the two patterns of an emit call.
- Each message, its order and its stream stay, and the exit codes: 0, 1 for drift, 2 for a vocabulary that cannot be read.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_vocabulary_parity.ts`
- `eslint-suppressions.json`, the entry of this file

### Edits

1. The opening comment, from `/**` to `*/`, whole. New:

```ts
/**
 * Checks that the app's code and its locked signal vocabulary name the same tags.
 *
 * It reads the window, Electron's processes and the server, and fails when:
 *   - an emit call passes a tag as a string and not as Signal.<TAG>;
 *   - a live tag is emitted nowhere and is not listed in
 *     src/renderer/vocabulary/signals/unemitted.json, or is listed there and emitted;
 *   - a field has no type the generator reads, or bears a name that evidence rule E1 bans;
 *   - an emitted tag is not declared, or is retired.
 *
 * Usage:  npx tsx scripts/checks/check_vocabulary_parity.ts
 * Exit:   0 on parity, 1 on drift, 2 when the vocabulary cannot be read.
 */
```

2. The imports and the two types. Old:

```ts
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, relative, dirname } from "node:path";
```

New:

```ts
import { readFileSync, readdirSync, statSync } from "node:fs";
import { dirname, extname, join, relative } from "node:path";
```

`type Tag` and `type Lock`, whole. New:

```ts
type Tag = {
  name: string;
  category: string;
  stratum: string;
  payload: string[];
  optional_payload: string[];
  field_types?: Record<string, string>;
  retired?: boolean;
  replaced_by?: string | null;
};

type Lock = {
  vocabulary_version: string;
  locked: boolean;
  tag_count: number;
  categories: string[];
  strata: string[];
  tags: Tag[];
};

type Emits = { sites: Map<string, string[]>; rawCalls: string[] };
```

3. These two declarations go, each with nothing else that names it: no folder of `SCAN_PATHS` holds the script itself, and the calls with a raw string are returned.

```ts
const SELF = "scripts/checks/check_vocabulary_parity.ts";
```

```ts
const raw: string[] = [];
```

4. From `function fail` to the end of the file, whole. New:

```ts
function say(message: string): void {
  console.error(`[vm-vocab-parity] ${message}`);
}

function refuse(message: string): never {
  say(message);
  process.exit(2);
}

function readText(path: string, failure: string): string {
  try {
    return readFileSync(path, "utf8");
  } catch (error) {
    refuse(`${failure}: ${(error as Error).message}`);
  }
}

function loadLock(): Lock {
  const text = readText(LOCK_PATH, `cannot read lock file at ${LOCK_PATH}`);
  try {
    return JSON.parse(text) as Lock;
  } catch (error) {
    refuse(`lock file is not valid JSON: ${(error as Error).message}`);
  }
}

function loadUnemitted(): Set<string> {
  const failure = `cannot read ${UNEMITTED_PATH}`;
  const text = readText(UNEMITTED_PATH, failure);
  try {
    return new Set((JSON.parse(text) as { tags: string[] }).tags);
  } catch (error) {
    refuse(`${failure}: ${(error as Error).message}`);
  }
}

function tagFaults(tag: Tag, lock: Lock): string[] {
  const faults: [boolean, string][] = [
    [!lock.categories.includes(tag.category), `unknown category ${tag.category}`],
    [!lock.strata.includes(tag.stratum), `unknown stratum ${tag.stratum}`],
    [!Array.isArray(tag.payload), "payload must be an array"],
    [!Array.isArray(tag.optional_payload), "optional_payload must be an array"],
  ];
  return faults.filter(([found]) => found).map(([, fault]) => `${tag.name}: ${fault}`);
}

function lockFaults(lock: Lock): string[] {
  const seen = new Set<string>();
  const faults: string[] = [];
  for (const tag of lock.tags) {
    if (!tag.name || !/^[A-Z][A-Z0-9_]*$/.test(tag.name)) {
      faults.push(`bad tag name: ${JSON.stringify(tag.name)}`);
      continue;
    }
    if (seen.has(tag.name)) faults.push(`duplicate tag: ${tag.name}`);
    seen.add(tag.name);
    faults.push(...tagFaults(tag, lock));
  }
  if (typeof lock.tag_count === "number" && lock.tag_count !== lock.tags.length) {
    faults.push(`tag_count ${lock.tag_count} does not match tags.length ${lock.tags.length}`);
  }
  return faults;
}

function refuseBrokenLock(lock: Lock): void {
  if (!Array.isArray(lock.categories) || lock.categories.length === 0)
    refuse("lock.categories must be a non-empty array");
  if (!Array.isArray(lock.strata) || lock.strata.length === 0)
    refuse("lock.strata must be a non-empty array");
  if (!Array.isArray(lock.tags)) refuse("lock.tags must be an array");
  const faults = lockFaults(lock);
  if (faults.length === 0) return;
  for (const fault of faults) say(`  ${fault}`);
  refuse(`lock file failed structural validation (${faults.length} error(s))`);
}

function sourcesUnder(path: string): string[] {
  const found = statSync(path, { throwIfNoEntry: false });
  if (found === undefined) return [];
  if (!found.isDirectory()) return SCAN_EXTS.has(extname(path)) ? [path] : [];
  return readdirSync(path)
    .filter((entry) => !SKIP_DIRS.has(entry) && !entry.startsWith("."))
    .flatMap((entry) => sourcesUnder(join(path, entry)));
}

function findEmits(): Emits {
  const sites = new Map<string, string[]>();
  const rawCalls: string[] = [];
  for (const file of SCAN_PATHS.flatMap(sourcesUnder)) {
    const path = relative(REPO_ROOT, file);
    if (GENERATED.has(path)) continue;
    const text = readFileSync(file, "utf8");
    for (const tag of new Set([...text.matchAll(NAMED_RE)].map((call) => call[1])))
      sites.set(tag, [...(sites.get(tag) ?? []), path]);
    for (const call of text.matchAll(RAW_RE))
      rawCalls.push(`${path}:${text.slice(0, call.index).split("\n").length}: ${call[0]}`);
  }
  return { sites, rawCalls };
}

function fieldFaults(tag: Tag): string[] {
  const types = tag.field_types ?? {};
  return [...tag.payload, ...tag.optional_payload].flatMap((field) => {
    const faults = BANNED_FIELDS.has(field) ? ["a field name E1 bans"] : [];
    if (!(field in types)) faults.push("no field_types entry");
    else if (!TYPE_RE.test(types[field].replace(/\s*\([^)]*\)/g, "").trim()))
      faults.push(`type "${types[field]}" is not one the generator reads`);
    return faults.map((fault) => `${tag.name}.${field}: ${fault}`);
  });
}

function listFaults(lock: Lock, sites: Map<string, string[]>, listed: Set<string>): string[] {
  const declared = new Set(lock.tags.map((tag) => tag.name));
  return [...listed].flatMap((tag) => {
    const faults = declared.has(tag) ? [] : [`${tag}: in unemitted.json but not declared`];
    const emittedAt = sites.get(tag);
    if (emittedAt !== undefined)
      faults.push(
        `${tag}: emitted at ${emittedAt.join(", ")} but still in unemitted.json; take it off the list`,
      );
    return faults;
  });
}

function neverEmitted(lock: Lock, sites: Map<string, string[]>, listed: Set<string>): string[] {
  const live = lock.tags.filter((tag) => tag.retired !== true).map((tag) => tag.name);
  return live
    .filter((tag) => !sites.has(tag) && !listed.has(tag))
    .map((tag) => `${tag}: declared, never emitted, and not in unemitted.json`);
}

function problemsOf(lock: Lock, emits: Emits, listed: Set<string>): string[] {
  return [
    ...emits.rawCalls.map(
      (call) => `raw tag string at an emit call (name it Signal.<TAG>): ${call}`,
    ),
    ...lock.tags.flatMap(fieldFaults),
    ...listFaults(lock, emits.sites, listed),
    ...neverEmitted(lock, emits.sites, listed),
  ];
}

function reportProblems(lock: Lock, problems: string[]): void {
  say(`DRIFT against vocabulary ${lock.vocabulary_version}: ${problems.length} problem(s):`);
  for (const problem of problems) console.error(`  ${problem}`);
}

function reportSites(heading: string, sites: string[]): void {
  console.error(`  ${heading}`);
  for (const site of sites) console.error(`    at ${site}`);
}

function reportUndeclared(lock: Lock, undeclared: [string, string[]][]): void {
  say(
    `DRIFT: ${undeclared.length} tag(s) emitted in code but not in lock ${lock.vocabulary_version}:`,
  );
  for (const [tag, sites] of undeclared) reportSites(tag, sites);
  say(
    "Add to src/renderer/vocabulary/signals/versions/current.json (via proposal + version bump) or remove the emit.",
  );
}

function reportRetired(lock: Lock, retired: [Tag, string[]][]): void {
  say(
    `DRIFT: ${retired.length} tag(s) emitted but marked retired in lock ${lock.vocabulary_version}:`,
  );
  for (const [tag, sites] of retired) {
    const replacement = tag.replaced_by ? `; replaced_by: ${tag.replaced_by}` : "";
    reportSites(`${tag.name} (retired${replacement})`, sites);
  }
}

function reportParity(lock: Lock, emitted: number, listed: number): void {
  const retired = lock.tags.filter((tag) => tag.retired === true).length;
  const live = lock.tags.length - retired;
  console.log(
    `[vm-vocab-parity] OK — vocabulary ${lock.vocabulary_version} (${lock.tags.length} tags: ${live} live + ${retired} retired, locked=${lock.locked}); ` +
      `code emits ${emitted} distinct live tag(s) across window, main and server, all locked; ${listed} declared tag(s) await emit sites (unemitted.json).`,
  );
}

function main(): number {
  const lock = loadLock();
  refuseBrokenLock(lock);
  const emits = findEmits();
  const listed = loadUnemitted();

  const problems = problemsOf(lock, emits, listed);
  if (problems.length > 0) {
    reportProblems(lock, problems);
    return 1;
  }
  const tags = new Map(lock.tags.map((tag) => [tag.name, tag]));
  const undeclared = [...emits.sites].filter(([name]) => !tags.has(name));
  if (undeclared.length > 0) {
    reportUndeclared(lock, undeclared);
    return 1;
  }
  const retired = lock.tags.filter((tag) => tag.retired === true && emits.sites.has(tag.name));
  if (retired.length > 0) {
    const inCode = [...emits.sites].flatMap(([name, sites]): [Tag, string[]][] =>
      retired.filter((tag) => tag.name === name).map((tag) => [tag, sites]),
    );
    reportRetired(lock, inCode);
    return 1;
  }
  reportParity(lock, emits.sites.size, listed.size);
  return 0;
}

process.exit(main());
```

5. The format, and the suppressions the file no longer needs:

```
npx prettier --write --log-level warn scripts/checks/check_vocabulary_parity.ts
npx eslint scripts/checks/check_vocabulary_parity.ts --prune-suppressions
```

ESLint writes `eslint-suppressions.json` itself and may reach entries of files it was not given; only the entry of this file may change, which the third assertion checks. If another does, `git checkout HEAD -- eslint-suppressions.json` restores the file and the entry is taken out by hand.

### Content assertions

- `sh -c '! grep -nE "[Ss]print|plan item" scripts/checks/check_vocabulary_parity.ts'`
- `sh -c 'test "$(git show HEAD:scripts/checks/check_vocabulary_parity.ts | sed -n "/^const SCAN_PATHS/,/^\];/p")" = "$(sed -n "/^const SCAN_PATHS/,/^\];/p" scripts/checks/check_vocabulary_parity.ts)"'`
- `python3 -c 'import json, subprocess; name = "eslint-suppressions.json"; old = json.loads(subprocess.run(["git", "show", f"HEAD:{name}"], capture_output=True, text=True, check=True).stdout); old.pop("scripts/checks/check_vocabulary_parity.ts"); assert json.load(open(name)) == old'`
- The old check and the new one say the same on both streams, with the same exit code, for the repository and for each fault planted in a copy of what they read:

```
bash -c '
set -eu
here=$PWD; kept=$(mktemp -d); tree=$kept/tree
signals=src/renderer/vocabulary/signals
mkdir -p "$tree/scripts/checks" "$tree/$(dirname "$signals/versions/x")"
cp -R src backend topologies command_line server.py package.json tsconfig.json "$tree/"; ln -s "$here/node_modules" "$tree/node_modules"
git show HEAD:scripts/checks/check_vocabulary_parity.ts > "$tree/scripts/checks/before.ts"
cp scripts/checks/check_vocabulary_parity.ts "$tree/scripts/checks/after.ts"
cd "$tree"; cp "$signals/versions/current.json" "$kept/lock"; cp "$signals/unemitted.json" "$kept/list"; cp server.py "$kept/server"
compare() {
  for name in before after; do (set +e; npx tsx "scripts/checks/$name.ts" 2> "$kept/$name.err" > "$kept/$name.out"; echo "exit $?" >> "$kept/$name.out"); done
  cmp "$kept/before.out" "$kept/after.out"; cmp "$kept/before.err" "$kept/after.err"; grep -q "exit $1" "$kept/after.out"
  cp "$kept/lock" "$signals/versions/current.json"; cp "$kept/list" "$signals/unemitted.json"; cp "$kept/server" server.py
}
lock() { python3 -c "
import json, sys
path = sys.argv[1]; lock = json.load(open(path)); tags = lock[\"tags\"]
exec(sys.argv[2])
json.dump(lock, open(path, \"w\"))" "$signals/versions/current.json" "$1"; }
compare 0
printf "\nemit(\"MADE_UP\")\n" >> server.py; compare 1
printf "\nemit(Signal.MADE_UP)\n" >> server.py; compare 1
lock "tags[0][\"retired\"] = True; tags[0][\"replaced_by\"] = \"OTHER\""; compare 1
lock "tags[0][\"payload\"].append(\"text\"); tags[1][\"field_types\"] = {name: \"thing\" for name in tags[1][\"field_types\"]}"; compare 1
lock "tags.append({**tags[0], \"name\": \"MADE_UP\"}); lock[\"tag_count\"] += 1"; compare 1
printf "{\"tags\": [\"MADE_UP\", \"SESSION_OPEN_REQUESTED\"]}" > "$signals/unemitted.json"; compare 1
lock "tags.append({**tags[0], \"category\": \"none\", \"stratum\": \"none\", \"payload\": 1}); tags[1][\"name\"] = \"low\""; compare 2
lock "lock[\"strata\"] = []"; compare 2
printf "{" > "$signals/versions/current.json"; compare 2
rm "$signals/versions/current.json"; compare 2
printf "{" > "$signals/unemitted.json"; compare 2
rm "$signals/unemitted.json"; compare 2
'
```

### Command exit codes

- `npm run --silent signals` returns 0
- `npx tsc -p scripts` returns 0
- `npx eslint scripts/checks/check_vocabulary_parity.ts` returns 0
- `npx prettier --check scripts/checks/check_vocabulary_parity.ts` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_vocabulary_parity.ts` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `bash -c 'set +e; out=$(uv run --project . python scripts/checks/check_file_size.py); code=$?; set -e; test "$code" -eq 1; test "$out" = "substrate/research/scripts/assay_swebench_confirmatory.py: 517 lines at 100 columns, over 500"'` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0

## observation contract

None; the card changes no behavior. The fourth assertion plants each fault the check knows.

## rules

- 8: the opening text says what the check does.
- 11: `SELF` guarded against a file the check never reads, and goes.
- 14 and 18: each kind of drift is found by a function that returns it; the last functions print.
- 19: a scanned path that is not there is passed over, as before; a file that is there and cannot be read is an error.

## done criteria

The fourth assertion passes for all thirteen cases, and the file has no suppressed finding.

## notes

One difference (named in the deck): a file or folder that exists and cannot be read used to be skipped without a word, and now stops the check with Node's error. git gives no such file.

`cp -R src` in the assertion leaves out nothing the check reads: the built files stand in `web/dist`, which it does not scan.

`unemitted.json` is read after the code is scanned, as before, so a broken lock is reported first.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its entry in a baseline, one concept.
