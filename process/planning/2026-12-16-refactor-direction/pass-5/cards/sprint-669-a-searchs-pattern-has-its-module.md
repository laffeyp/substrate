---
id: 669
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 669 — a search's pattern has its module

## scope

In substrate-ui, `compileQuery`, which makes a search's regular expression, and `spansOf`, which finds its matches in a text, move from `electron/service_host/search.ts` to the new `electron/service_host/search_pattern.ts`, with the type `Compiled` and the helpers they alone use. `search.ts` is then under 500 lines and leaves the size baseline. It exports the two functions again for `harness/file_service_parity.ts`, until card 678.

## prerequisites

- 667 (creates `search_arguments.ts`)
- 668 (changes `search.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/service_host/search.ts`
- `electron/service_host/py_regex.ts`
- `harness/file_service_parity.ts`, lines 4180–4225, which compile and match 10,000 generated patterns

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The 61 moved lines are the same, byte for byte.
- `search_pattern.ts` touches nothing outside: it takes a query and a text and returns values.
- `electron/service_host/search.ts` has 500 lines or fewer.

## artifact contract

### Files created

- `electron/service_host/search_pattern.ts`
- `scripts/baselines/entries/electron-hosts-669.json`

### Files modified

- `electron/service_host/search.ts`

### Edits

Line numbers are those of the file at `d2914853`.

**`electron/service_host/search_pattern.ts`**, new. It opens with:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The regular expression of a search, compiled from what was asked, and its matches in a text.
//
// `py_regex.ts` reads the pattern as Python's `re` does. What is refused here as `Unsupported`, and
// left to the daemon, is a text with a character the two engines read differently, and a match of
// nothing.

import { Unsupported } from "./daemon_forms";
import {
  BOUNDARY,
  DOTTED_DOTLESS,
  WORD_VERSIONS_DIFFER,
  isWordCharacter,
  literalPattern,
  translatePattern,
} from "./py_regex";
import type { SearchArgs } from "./search_arguments";
```

Then one empty line, and lines 200–260 of `search.ts`, unchanged: from `const LONE_SURROGATE =` to the `}` that closes `export function spansOf`.

```
git show d2914853:electron/service_host/search.ts | sed -n '200,260p'
```

**`electron/service_host/search.ts`**, three edits.

1. Lines 200–261 go: the same declarations and the empty line after them. `MAX_NAMES` (85) and `interface Hit` (299) then stand one empty line apart.
2. Lines 65–72, the import of `./py_regex`, go:

```ts
import {
  BOUNDARY,
  DOTTED_DOTLESS,
  WORD_VERSIONS_DIFFER,
  isWordCharacter,
  literalPattern,
  translatePattern,
} from "./py_regex";
```

3. The end of the imports, as card 668 left it. Old:

```ts
import type { SearchJob, SearchReport, SearchSuccess } from "./search_job";
import { Pacer, pyLines, readText, under } from "./search_text";

export type { SearchJob, SearchReport };
```

New:

```ts
import type { SearchJob, SearchReport, SearchSuccess } from "./search_job";
import { compileQuery, spansOf, type Compiled } from "./search_pattern";
import { Pacer, pyLines, readText, under } from "./search_text";

export { compileQuery, spansOf };
export type { SearchJob, SearchReport };
```

**`scripts/baselines/entries/electron-hosts-669.json`**, new. `search.ts` is about 464 lines:

```json
{
  "file_size": {
    "substrate-ui/electron/service_host/search.ts": null
  }
}
```

Run `npx prettier --write` on the two TypeScript files, and `git add` the new files before the checks.

### Content assertions

- `bash -c 'diff <(git show d2914853:electron/service_host/search.ts | sed -n "200,260p") <(sed -n "/^const LONE_SURROGATE/,\$p" electron/service_host/search_pattern.ts)'`
- `sh -c '! grep -nE "function (wordWrapped|textGuard|compileQuery|spansOf)\(|interface Compiled|py_regex\"" electron/service_host/search.ts'`
- `sh -c 'test "$(wc -l < electron/service_host/search.ts)" -lt 500'`

### Command exit codes

- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/service_host/search_pattern.ts electron/service_host/search.ts` returns 0
- `npx prettier --check electron/service_host/search_pattern.ts electron/service_host/search.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `UV_PROJECT_ENVIRONMENT=/tmp/python314-app uv sync --locked --project ../substrate --python 3.14.4 --extra examples --extra openai-compat` returns 0
- `UV_PYTHON=3.14.4 UV_NO_SYNC=1 UV_PROJECT_ENVIRONMENT=/tmp/python314-app FILE_PARITY_ONLY=search npx tsx harness/run_gates.ts --names file_service_parity` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: how a query matches is one decision, and the search and the replace see `compileQuery` and `Compiled`.
- 18: no file, no clock and no signal is read here.

## done criteria

`compileQuery` and `spansOf` are declared once, in `search_pattern.ts`; `search.ts` is under 500 lines; every generated pattern matches as Python's does.

## notes

The pattern does not join `py_regex.ts`, which is 426 lines and has another job: it reads Python's syntax and knows nothing of a search's options.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.
