---
id: 679
status: pending
phase: 5
pass_kind: docs
---

# Sprint 679 — the home registry names the hosts' modules

## scope

In substrate-ui, `WORKING_AGREEMENT.md` names the file that now holds each moved piece of the two hosts, in its home registry and its bridge mappings. Nothing else in it changes.

## prerequisites

- 677, 678 (leave every piece in its last place)

## context_files

- `../sdd-kit-3/AGENTS.md`, hard rule 7
- `WORKING_AGREEMENT.md`, lines 79–86 and 109, and the mappings of `fs.watch`, the file reads, search and replace, and `worker_threads`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- Only the phrases below change. Each occurs once in the file.

## artifact contract

### Files created

- none

### Files modified

- `WORKING_AGREEMENT.md`

### Edits

Each item gives the old phrase, then the new one. A space just inside the marks that enclose a phrase is not part of it.

The window host's row:

1. ``(`main.ts` entry on `process.parentPort`, `requests.ts`, `derive.ts`, `folds.ts`)``
   becomes ``(`main.ts` entry on `process.parentPort`, `page_link.ts`, `page_messages.ts`, `routed_daemon.ts`, `moved_routes.ts`, `service_link.ts`, `host_port.ts`, `requests.ts`, `lane.ts`, `operation.ts`, `sse_parser.ts`, `derive.ts`, `folds.ts`)``
2. ``` `main.ts` and `requests.ts` exist; `main.ts` holds `MOVED_STREAMS` ```
   becomes ``` every file but `derive.ts` and `folds.ts` exists; `page_link.ts` answers a port of the page, with the checks of `page_messages.ts`; `requests.ts` holds the connection to the daemon, over `lane.ts`, `operation.ts` and `sse_parser.ts`; `moved_routes.ts` holds `MOVED_STREAMS` ```
3. ``the two tables of the routes the service host answers, `routedDaemon`, which sends``
   becomes ``the two tables of the routes the service host answers; `routed_daemon.ts` holds `routedDaemon`, which sends``
4. ``and `ServiceLink`, its end of``
   becomes ``and `service_link.ts` holds `ServiceLink`, its end of``

The service host's row:

5. ``(`main.ts` the entry, `files.ts`, `listing.ts`, `git.ts`, `search.ts`, `py_regex.ts`, `search_worker.ts`, `write.ts`, `daemon_forms.ts`; planned``
   becomes ``(`main.ts` the entry, `files.ts`, `watch.ts`, `snapshot.ts`, `read.ts`, `lines.ts`, `listing.ts`, `git.ts`, `search.ts`, `replace.ts`, `search_job.ts`, `search_arguments.ts`, `search_pattern.ts`, `search_text.ts`, `py_regex.ts`, `search_worker_pool.ts`, `search_worker.ts`, `write.ts`, `daemon_forms.ts`; planned``
6. ``` `files.ts` (sprints 712, 713 and 714) is the file service: the watch (one recursive ```
   becomes ``` `files.ts` (sprints 712, 713 and 714) is the file service: the watch in `watch.ts` and `snapshot.ts` (one recursive ```
7. ``the read group (`/file`, `/lines` and `/bytes` with``
   becomes ``the read group in `read.ts` and `lines.ts` (`/file`, `/lines` and `/bytes` with``
8. ``(`search.ts` `SearchWorkers`; entry `search_worker.ts`;``
   becomes ``(`search_worker_pool.ts` `SearchWorkers`; entry `search_worker.ts`;``

The search group's row:

9. ``` `electron/service_host/search.ts` (the groups) and `electron/service_host/py_regex.ts` (the pattern) ```
   becomes ``` `electron/service_host/search.ts` (the search), `replace.ts` (the replace), `search_arguments.ts` (what was asked), `search_pattern.ts` and `py_regex.ts` (the pattern), `search_text.ts` (the text), `search_job.ts` (the job) and `search_worker_pool.ts` (the pool) ```
10. ``Sprint 716. `search.ts`: pure functions of``
    becomes ``Sprint 716. `search.ts` and `replace.ts`: pure functions of``
11. ``Sprint 718: `search.ts` also holds `SearchJob` ``
    becomes ``Sprint 718: `search_job.ts` holds `SearchJob` ``
12. ``` `SearchWorkers` (the pool that runs each job in a Worker and ends it on a cancel) and `searchWorkers` ```
    becomes ``` `search_worker_pool.ts` `SearchWorkers` (the pool that runs each job in a Worker and ends it on a cancel) and `searchWorkers` ```

The Worker entry's row:

13. ``` `search_worker.js` beside `search.js` where compiled ```
    becomes ``` `search_worker.js` beside `search_worker_pool.js` where compiled ```

The pool measurements' row:

14. ``` `electron/window_host/requests.ts` (the lanes and the numbers) ```
    becomes ``` `electron/window_host/lane.ts` (the lanes) and `electron/window_host/requests.ts` (the numbers) ```

The bridge mappings:

15. ``comparing snapshots (`electron/service_host/files.ts`)``
    becomes ``comparing snapshots (`electron/service_host/watch.ts` and `snapshot.ts`)``
16. ``The service host's reads (`electron/service_host/files.ts`) take these.``
    becomes ``The service host's reads (`electron/service_host/read.ts` and `lines.ts`) take these.``
17. ``` `electron/service_host/py_regex.ts` and `search.ts` take these. ```
    becomes ``` `electron/service_host/py_regex.ts`, `search_pattern.ts`, `search_arguments.ts` and `replace.ts` take these. ```
18. ``` `electron/service_host/search.ts` and `search_worker.ts` take these. ```
    becomes ``` `electron/service_host/search_worker_pool.ts` and `search_worker.ts` take these. ```

### Content assertions

- `sh -c '! grep -nF "main.ts\` and \`requests.ts\` exist" WORKING_AGREEMENT.md'`
- `grep -cF "search_worker_pool.ts" WORKING_AGREEMENT.md`
- `sh -c 'for f in electron/window_host/*.ts electron/service_host/*.ts; do grep -qF "\`$(basename "$f")\`" WORKING_AGREEMENT.md || { echo "$f"; exit 1; }; done'`
- `sh -c 'test "$(git diff HEAD --numstat -- WORKING_AGREEMENT.md | cut -f1)" = "$(git diff HEAD --numstat -- WORKING_AGREEMENT.md | cut -f2)"'`, run before the commit: no line is added or lost

### Command exit codes

- `uv run --project . python scripts/check_server_refs.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- The kit's hard rule 7: the registry names which file owns which type.

## done criteria

The registry names every file of the two folders, and each moved piece by its own.

## notes

The hand-author log, the dated measurements and the archived editions are records, and keep the paths they were written with.

Card electron-main moves the two folders, and rewrites `electron/` in these lines with the rest.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
