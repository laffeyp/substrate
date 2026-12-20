---
id: 902
status: pending
phase: 5
pass_kind: functional
---

# Sprint 902 — the gate index is put together from its parts

*Committed in substrate-ui.*

## scope

`harness/gate_index.ts`, 1,419 lines, keeps its path and puts the index together from seven lists, which stand in `harness/gate_index/` beside the type of an entry. The 230 entries stay as they are and in their order, and the check of the index reads the entries where they are.

## prerequisites

- 601, 691, 821, 851 (leave the index and what reads it)
- 883, 894 (the check of the index and its test)
- 901 (changes `smallest_test_set.ts` and the registry)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app", the paragraph on long files
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/gate_index.ts`, `harness/run_gates.ts`, `harness/run_flows.ts`
- `scripts/checks/check_gate_index.py`, `tests/scripts/test_check_gate_index.py`, as card 894 leaves them

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `gateIndex` holds the same entries with the same fields in the same order, which is the order a set runs in. `knownFailing` stays.
- `harness/gate_index.ts` is imported by `run_gates.ts`, `run_flows.ts`, `smallest_test_set.ts` and the runbook's command, by the same path and name.
- `check_gate_index.py` finds what it finds today, prints the same lines and returns the same codes.

## artifact contract

### Files created

- `harness/gate_index/`: `gate_entry.ts`, `session_gates.ts`, `window_gates.ts`, `editor_gates.ts`, `load_gates.ts`, `service_checks.ts`, `flows.ts`, `gates_by_name.ts`

### Files modified

- `harness/gate_index.ts`
- `harness/run_gates.ts`, one import
- `scripts/checks/check_gate_index.py`, `tests/scripts/test_check_gate_index.py`
- `WORKING_AGREEMENT.md`, a new row

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The index as it is, for the comparison at the end:

```
set -eu
kept=$(mktemp -d)
npx tsx -e 'import { gateIndex, knownFailing } from "./harness/gate_index"; console.log(JSON.stringify([gateIndex, knownFailing], null, 1));' > "$kept/before"
git show HEAD:harness/gate_index.ts > "$kept/gate_index.ts"
```

2. `list` copies the entries from one name to another, both among them, into a module of its own:

```
D=harness/gate_index
mkdir "$D"
list() {
  perl -0777 -e '
    my ($index, $module, $list, $first, $last, $says) = @ARGV;
    open my $in, "<", $index or die $!; my $text = <$in>; close $in;
    my ($entries) = $text =~ /^export const gateIndex: GateEntry\[\] = \[\n(.*?)^\];$/ms or die "no index\n";
    my @entries = split /^(?=  \{$)/m, $entries;
    my ($from) = grep { $entries[$_] =~ /^    name: "\Q$first\E",$/m } 0 .. $#entries;
    my ($to) = grep { $entries[$_] =~ /^    name: "\Q$last\E",$/m } 0 .. $#entries;
    die "$first or $last is not in the index\n" if !defined $from || !defined $to || $to < $from;
    open my $out, ">", $module or die $!;
    print $out "// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0\n// Copyright (C) 2026 Peter Laffey\n";
    print $out "$says\n\nimport type { GateEntry } from \"./gate_entry\";\n\n";
    print $out "export const $list: GateEntry[] = [\n", @entries[$from .. $to], "];\n";
    close $out;
  ' "$kept/gate_index.ts" "$@"
}
list "$D/session_gates.ts" sessionGates hidden_window choose_folder_starts_session \
'// The gates of a session in the window: opened, resumed, named, split into panes, its controls and the
// places it starts from.'
list "$D/window_gates.ts" windowGates trace_files escape_interrupts_queued \
'// The gates of what the window records and draws: the trace and its signals, the lenses, the pages, the
// keys, the dialogs, and what its content policy lets through.'
list "$D/editor_gates.ts" editorGates editor_dots_repositories editor_view \
'// The gates of the editor view and of the text the transcript shows: tool output, code blocks, reveal.'
list "$D/load_gates.ts" loadGates stream_resume_daemon topologies_live \
'// The gates of streams, hosts and requests under load, and the two that drive a live model.'
list "$D/service_checks.ts" serviceChecks connection_baselines search_worker_pool \
'// The checks that run without the app window, and the measurements beside them.'
list "$D/flows.ts" flows cold_boot electron_deeplink \
'// The flows a shakeout run walks.'
list "$D/gates_by_name.ts" gatesByName attachments_by_reference_live menu_commands_agree \
'// The gates, checks and measurements a person starts by name. Two stand in a set as well.'
```

3. **`harness/gate_index/gate_entry.ts`**, new:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// An entry of the gate index: what a gate is called, the file that runs it, and the sets it runs
// in.

export type GateKind = "gate" | "flow" | "measurement" | "node";

export interface GateEntry {
  name: string;
  path: string;
  kind: GateKind;
  sets: string[];
  env?: Record<string, string>;
  args?: string[];
  drives?: string[];
  desktop?: boolean;
}
```

4. **`harness/gate_index.ts`**, whole. New:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// harness/gate_index.ts: every gate, flow and measurement, and the sets they run in. A set runs in
// the order of this list.

import { editorGates } from "./gate_index/editor_gates";
import { flows } from "./gate_index/flows";
import type { GateEntry } from "./gate_index/gate_entry";
import { gatesByName } from "./gate_index/gates_by_name";
import { loadGates } from "./gate_index/load_gates";
import { serviceChecks } from "./gate_index/service_checks";
import { sessionGates } from "./gate_index/session_gates";
import { windowGates } from "./gate_index/window_gates";

export const gateIndex: GateEntry[] = [
  ...sessionGates,
  ...windowGates,
  ...editorGates,
  ...loadGates,
  ...serviceChecks,
  ...flows,
  ...gatesByName,
];

export const knownFailing: { gate: string; expiry: string }[] = [];
```

5. **`harness/run_gates.ts`**. Old:

```ts
import { gateIndex, knownFailing, type GateEntry } from "./gate_index";
```

New:

```ts
import { gateIndex, knownFailing } from "./gate_index";
import type { GateEntry } from "./gate_index/gate_entry";
```

6. **`scripts/checks/check_gate_index.py`**. Old:

```python
INDEX = "harness/gate_index.ts"
```

New:

```python
INDEX = "harness/gate_index.ts"
INDEX_PARTS = "harness/gate_index/"
```

Before `def files_without_an_entry`:

```python
def indexed_paths(files: list[str]) -> list[str]:
    modules = [INDEX, *(path for path in files if path.startswith(INDEX_PARTS))]
    return [path for module in modules for path in ENTRY_PATH.findall(Path(module).read_text())]
```

In `main`. Old:

```python
    entries = ENTRY_PATH.findall(Path(INDEX).read_text())
```

New:

```python
    entries = indexed_paths(files)
```

7. **`tests/scripts/test_check_gate_index.py`**, before `test_a_harness_with_no_typescript_fails_by_its_name`:

```python
def test_an_entry_in_a_part_of_the_index_counts(
    repository: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_tracked(
        repository,
        {
            "package.json": '{"scripts": {}}',
            "harness/gate_index.ts": "export const gateIndex = [...sessionGates];\n",
            "harness/gate_index/session_gates.ts": INDEX,
            "harness/shakeout/listed.ts": GATE,
        },
    )
    assert check_gate_index.main() == 0
    assert capsys.readouterr().out == (
        "1 entries, 0 files without an entry, 0 entries without a file\n"
    )
```

8. **`WORKING_AGREEMENT.md`**, in the registry, below the row of the parity gate that card 901 writes:

```
| The gate index: every gate, flow and measurement, its file and its sets | `harness/gate_index.ts`, and the lists it is put together from in `harness/gate_index/`, with `gate_entry.ts`, the type | A new gate is added to the list of its kind. A set runs in the order of the index. `scripts/checks/check_gate_index.py` reads the entries of every list. |
```

9. The format as the commit hook gives it, the opening texts wrapped at 100 columns among it, and the files known to git:

```
uv run --project ../substrate python ../substrate/scripts/wrap_comments.py harness/gate_index.ts harness/gate_index/*.ts harness/run_gates.ts
npx prettier --write --log-level warn harness/gate_index.ts harness/gate_index/*.ts harness/run_gates.ts
uv run --project . ruff format scripts/checks/check_gate_index.py tests/scripts/test_check_gate_index.py
git add harness/gate_index
```

### Content assertions

- In the same shell, the index is the one it was, entry for entry:

```
npx tsx -e 'import { gateIndex, knownFailing } from "./harness/gate_index"; console.log(JSON.stringify([gateIndex, knownFailing], null, 1));' > "$kept/after"
test -s "$kept/before"
cmp "$kept/before" "$kept/after"
```

- The runner reads the new index: `sh -c 'test "$(npx tsx harness/run_gates.ts --set flows --list | wc -l)" -eq 10'`
- The check counts as many entries as it did: `sh -c 'test "$(uv run --project . python scripts/checks/check_gate_index.py | cut -d" " -f1)" -eq "$(git show HEAD:harness/gate_index.ts | grep -cE "^ +path: \"")"'`
- An entry taken out of a list is missed. The command puts the list back:

```
sh -c 'cp harness/gate_index/window_gates.ts "$TMPDIR/window_gates.kept"; perl -0pi -e "s/  \{\n    name: \"page_signals\".*?\n  \},\n//s" harness/gate_index/window_gates.ts; uv run --project . python scripts/checks/check_gate_index.py > "$TMPDIR/said"; code=$?; cp "$TMPDIR/window_gates.kept" harness/gate_index/window_gates.ts; test "$code" -eq 1 && grep -qx "no entry: harness/shakeout/page_signals.ts" "$TMPDIR/said"'
```

- No file is over 500 lines: `sh -c 'for file in harness/gate_index.ts harness/gate_index/*.ts; do test "$(wc -l < "$file")" -le 500 || exit 1; done'`

### Command exit codes

- `npx tsc -p harness --noEmit` returns 0
- `npx tsc -p scripts --noEmit` returns 0
- `npx eslint harness/gate_index.ts harness/gate_index harness/run_gates.ts` returns 0
- `npx prettier --check --log-level warn harness/gate_index.ts harness/gate_index harness/run_gates.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/gate_index.ts harness/gate_index/*.ts scripts/checks/check_gate_index.py tests/scripts/test_check_gate_index.py` returns 0
- `uv run --project . ruff check scripts/checks/check_gate_index.py tests/scripts/test_check_gate_index.py` returns 0
- `uv run --project . ruff format --check scripts/checks/check_gate_index.py tests/scripts/test_check_gate_index.py` returns 0
- `uv run --project . python scripts/checks/check_gate_index.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_file_size.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/scripts/test_check_gate_index.py -q -p no:cacheprovider` returns 0

## observation contract

The comparison of the whole index before and after is the observation: what a run of a set does follows from it alone.

## rules

- 11: what an entry is stands in one module, and a list is found by its kind.
- 13: the parts are lists, joined by the index; nothing looks an entry up by its list.
- 21: the new test asks what the check says of an entry in a list.

## done criteria

The index before and after is equal byte for byte as JSON, and the check reads every list.

## notes

The lists are cut where the index changes its subject and keep its order, because `run_gates.ts` runs a set in that order. `long_session_open`, `tools_index` and `run_flows` stand in the last list for that reason.

`source_files.py` passes over the name `gate_index.ts` in the checks of size and names, and `tests/test_check_baseline_gates.py` asks for it. Both stay: the lists have other names, so those checks read them.

`drives` and the type of a kind are as they were; no entry sets `drives`.

If `npx tsc -p scripts` is no command of this checkout, `npm run --silent typecheck` covers `smallest_test_set.ts` as it does today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file cut, with the check that reads it: one concept.
