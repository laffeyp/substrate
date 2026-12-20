# Deck: electron-hosts, cards 651–681

The group is the two host processes of the app, 11 files in substrate-ui: `electron/window_host/` and `electron/service_host/`. Every card is committed in substrate-ui and quotes it at `d2914853`, or as an earlier card of the group leaves it. Cards 682–690 are unused.

No other group's card changes a file of this group. The group `electron-main` moves the two folders afterwards.

## The concern of the pass

From the plan, pass 5: "Files over 500 lines, split by feature and responsibility", and its gate, "No source file is over 500 lines." From the form: the long files "are cut by what each piece does (*Extract Class*, *Extract Function*)".

Four of the eleven are over the line:

```
$ wc -l electron/window_host/*.ts electron/service_host/*.ts          (substrate-ui, d2914853)
    1110 electron/window_host/main.ts
     662 electron/window_host/requests.ts
     218 electron/service_host/daemon_forms.ts
    1198 electron/service_host/files.ts
     432 electron/service_host/git.ts
     500 electron/service_host/listing.ts
      59 electron/service_host/main.ts
     426 electron/service_host/py_regex.ts
      29 electron/service_host/search_worker.ts
     895 electron/service_host/search.ts
     442 electron/service_host/write.ts
```

`scripts/baselines/file_size.json` holds the same four, and no other file of the group.

## Inventory: the pieces of the four files

Found by reading each file whole. A search gives only the names:

```
$ grep -nE "^(export )?(async )?(function|class|interface|type|const|let) " <file>
```

| # | Piece | Where, at `d2914853` | Card |
| --- | --- | --- | --- |
| 1 | the event-stream parser | `requests.ts` 139–197 | 651 |
| 2 | one request's deadline and cancel | `requests.ts` 55–67, 80–83, 199–251 | 652 |
| 3 | a lane of requests | `requests.ts` 253–260, 273–332 | 653 |
| 4 | the port a host speaks over | `window_host/main.ts` 182–188 | 654 |
| 5 | the link to the service host | `window_host/main.ts` 342–424 | 655 |
| 6 | the tables of moved routes | `window_host/main.ts` 203–340 | 656 |
| 7 | what a caller needs of the daemon | `window_host/main.ts` 197 | 657 |
| 8 | the routed daemon | `window_host/main.ts` 426–679 | 658 |
| 9 | the page's messages | `window_host/main.ts` 685–704, 723–745, 1001–1091 | 659 |
| 10 | a page's link | `window_host/main.ts` 199–201, 709–716, 747–753, 786–999 | 660 |
| 11 | a workspace's snapshot | `files.ts` 111, 143–217 | 661 |
| 12 | the watches | `files.ts` 112–114, 137–141, 219–223, 706–830, and the parts of `FileService` at 911–947, 959–976, 1169–1197 | 662 |
| 13 | the reads of a file | `files.ts` 228, 263–376 | 663 |
| 14 | the lines of a file | `files.ts` 229–234, 378–704 | 664 |
| 15 | a search job | `search.ts` 74–81, 683–691 | 665 |
| 16 | the pool of Workers | `search.ts` 713–895 | 666 |
| 17 | what a search asks for | `search.ts` 88–198 | 667 |
| 18 | the text a search runs over | `search.ts` 86, 262–297 | 668 |
| 19 | a search's pattern | `search.ts` 200–260 | 669 |
| 20 | the replace | `search.ts` 486–681 | 670 |

What stays: in `window_host/main.ts`, the entry; in `requests.ts`, `DaemonRequests` and its types; in `files.ts`, `FileService`, its dispatch and its link; in `search.ts`, the search and `runSearchJob`.

## Who imports the moved names

```
$ git grep -nE 'from "[./]*/?(electron/)?(window_host|service_host)/|from "\./(files|search|requests|main)"' -- electron harness web
```

In the group: `files.ts` and `search_worker.ts` (card 671), and `write.ts`, whose `DaemonRequests` stays. Outside it: fourteen files of `harness/`. Nine take a name that moves (cards 672–676). Five take only names that stay: `daemon_requests_rig.ts`, `window_host_connection_reuse.ts`, `library/daemon_relay.ts`, `library/hung_route_relay.spec.ts` and `measurements/pool_table.ts`. Nothing under `electron/main/` or `web/` imports a host.

## The cards

| Card | Slug | Kind | Files | Needs |
| --- | --- | --- | --- | --- |
| 651 | the-event-stream-parser-has-its-module | move | `sse_parser.ts`, `requests.ts` | — |
| 652 | a-requests-deadline-and-cancel-have-their-module | move | `operation.ts`, `requests.ts` | 651 |
| 653 | a-lane-of-requests-has-its-module | move | `lane.ts`, `requests.ts` | 652 |
| 654 | the-port-a-host-speaks-over-has-its-module | move | `host_port.ts`, `window_host/main.ts` | — |
| 655 | the-link-to-the-service-host-has-its-module | move | `service_link.ts`, `window_host/main.ts` | 654 |
| 656 | the-moved-routes-have-their-module | move | `moved_routes.ts`, `window_host/main.ts` | 655 |
| 657 | what-a-caller-needs-of-the-daemon-stands-beside-it | move | `requests.ts`, `window_host/main.ts` | 653, 656 |
| 658 | the-routed-daemon-has-its-module | move | `routed_daemon.ts`, `window_host/main.ts` | 651, 652, 655–657 |
| 659 | the-pages-messages-have-their-module | move | `page_messages.ts`, `window_host/main.ts` | 658 |
| 660 | a-pages-link-has-its-module | move | `page_link.ts`, `window_host/main.ts`; the planted fault's path in `close_and_cancel.ts` | 652, 659 |
| 661 | a-workspaces-snapshot-has-its-module | move | `snapshot.ts`, `files.ts` | — |
| 662 | the-watches-have-their-module | move, by *Extract Class* | `watch.ts`, `files.ts` | 661 |
| 663 | the-reads-of-a-file-have-their-module | move | `read.ts`, `files.ts` | 662 |
| 664 | the-lines-of-a-file-have-their-module | move | `lines.ts`, `files.ts` | 663 |
| 665 | a-search-job-has-its-module | move | `search_job.ts`, `search.ts` | — |
| 666 | the-pool-of-search-workers-has-its-module | move | `search_worker_pool.ts`, `search.ts` | 665 |
| 667 | what-a-search-asks-for-has-its-module | move | `search_arguments.ts`, `search.ts` | 666 |
| 668 | the-text-a-search-runs-over-has-its-module | move | `search_text.ts`, `search.ts` | 667 |
| 669 | a-searchs-pattern-has-its-module | move | `search_pattern.ts`, `search.ts` | 667, 668 |
| 670 | the-replace-has-its-module | move | `replace.ts`, `search.ts` | 665, 667–669 |
| 671 | the-service-host-takes-the-search-from-its-modules | retarget | `files.ts`, `search_worker.ts`; one export of `search.ts` | 664–666, 670 |
| 672 | the-search-gates-import-the-new-modules | retarget | `harness/search_worker_pool.ts`, `harness/service_host_thread.ts`; one export of `search.ts` | 654, 665, 666, 671 |
| 673 | the-parity-and-stall-gates-import-the-new-modules | retarget | `harness/file_service_parity.ts`, `harness/search_worker_stall.ts`; one export of `files.ts` | 651, 652, 654–658, 662, 666, 669, 671, 672 |
| 674 | the-deadline-gate-imports-the-new-modules | retarget | `harness/request_deadlines.ts`, `harness/request_deadlines_port_scenes.ts` | 654, 657, 660, 672 |
| 675 | the-lane-and-request-gates-import-the-new-modules | retarget | `harness/pool_lanes.ts`, `harness/window_host_requests.ts`; one export of `requests.ts` | 652, 657, 660, 673, 674 |
| 676 | the-parser-gate-imports-the-parsers-module | retarget | `harness/window_host_parsing_and_paths.ts` | 651, 673 |
| 677 | the-window-hosts-old-paths-close | finish | `window_host/main.ts`, `requests.ts` | 660, 672–676 |
| 678 | the-service-hosts-old-paths-close | finish | `files.ts`, `search.ts` | 671–673 |
| 679 | the-home-registry-names-the-hosts-modules | docstring | `WORKING_AGREEMENT.md` | 677, 678 |
| 680 | the-daemons-forms-say-who-takes-them | docstring | `daemon_forms.ts` | 670 |
| 681 | the-pages-transport-names-the-link-it-speaks-to | docstring | `web/transport/pane_port_client.ts`, `web/transport/window_link.ts` | 660 |

Three chains need nothing of each other and can be built side by side: 651–660, 661–664 and 665–670. All three edit `eslint-suppressions.json`, each its own entries. From 671 on the cards run in order.

## Every file of the group

| File | Cards | Lines after, about |
| --- | --- | --- |
| `electron/window_host/main.ts` | 654–660, 677 | 100 |
| `electron/window_host/requests.ts` | 651–653, 657, 675, 677 | 445 |
| `electron/service_host/files.ts` | 661–664, 671, 673, 678 | 360 |
| `electron/service_host/search.ts` | 665–672, 678 | 245 |
| `electron/service_host/search_worker.ts` | 671 | 30 |
| `electron/service_host/daemon_forms.ts` | 680 | 211 |
| `electron/service_host/git.ts`, `listing.ts`, `main.ts`, `py_regex.ts`, `write.ts` | none: each has 500 lines or fewer, imports no moved name, and names no moved piece in its opening text | as today |

The longest new module is `lines.ts`, about 360 lines.

## The names, and the ground of each

The form leaves the names to the writer of the cards. Each is taken from a name the code has already.

| Module | Ground |
| --- | --- |
| `window_host/sse_parser.ts` | class `SseParser` |
| `window_host/operation.ts` | class `Operation` |
| `window_host/lane.ts` | class `Lane` |
| `window_host/host_port.ts` | interface `HostPort` |
| `window_host/service_link.ts` | class `ServiceLink` |
| `window_host/moved_routes.ts` | `MovedRoute`, `MOVED_STREAMS`, `MOVED_REQUESTS` |
| `window_host/routed_daemon.ts` | function `routedDaemon` |
| `window_host/page_messages.ts` | `FetchMessage`, `EventsMessage`; "the page" is the word of the file's own text for the other end |
| `window_host/page_link.ts` | `serveLink`, `paneLinks`, `windowLink`, `linkStoppers`; "page" sets it apart from `service_link.ts` |
| `service_host/snapshot.ts` | type `Snapshot` |
| `service_host/watch.ts` | the route `watch`, as `write.ts` and `listing.ts` are named; `Watcher`, `WatchFn` |
| `service_host/read.ts` | "the read group", as the file calls it; the daemon's `daemon/workspace/read.py` |
| `service_host/lines.ts` | the route `lines`; `readLines`, `LineIndex`, `LineIndexes` |
| `service_host/search_job.ts` | interface `SearchJob` |
| `service_host/search_worker_pool.ts` | the gate `search_worker_pool`; `WORKING_AGREEMENT.md` calls `SearchWorkers` "the pool". `search_workers.ts` would differ from the entry `search_worker.ts` by one letter |
| `service_host/search_arguments.ts` | `SearchArgs`, `ReplaceArgs`, with the word spelled out, which the names check asks of a new name |
| `service_host/search_text.ts` | `readText`, `textFor` |
| `service_host/search_pattern.ts` | `translatePattern` and `literalPattern`, which it calls |
| `service_host/replace.ts` | the route `replace` |

New names inside modules: class `Watchers`, beside `Watcher` as `LineIndexes` stands beside `LineIndex`; `WatchReport`, `FileReadReport`, `LinesReadReport` and their `…Success`, after `ListingReport` and `ListingSuccess`; `WatchStats`, which was `FileServiceStats`; `noteOpened`, `noteClosed`, `noteWalk`, after `noteQueued` and `noteSockets` of `Lane`; `tellUnheard`, after `tellMain` and the message `held_unheard`.

## Gaps filled

1. **An old path stays until its importers move.** The brief asks that a new module's card take the piece out of the old one. It does: each piece is declared once at every commit. Where the harness imports a name, the old file passes it on until cards 671–676 move the importers. The hook `dead-code` runs at every commit and refuses an `export … from` that nothing imports, so each such line goes in the card that moves its last importer: 671 (`SearchRunner`), 672 (the pool's names), 673 (`PING_FRAME`, `WatchFn`) and 675 (`DeadlineExceeded`). It is one line in a third file, and no concept of its own. The hook passes over a name its own file uses, and over all that `window_host/main.ts` exports, which `knip.jsonc` names as an entry; 677 and 678 take those lines out. Ground: the checklist's kinds `move`, `retarget` and `remove` (B3); `scripts/check_dead_code.py`.
2. **Lines move unchanged.** A card names the range at `d2914853` and the command that prints it, and an assertion compares the new file with it. Only 660 and 662 change a body. Ground: Fowler's *Move Function*; plan, "The code inside the files": no line a move carries is made worse, and it is not judged.
3. **`Watchers` is extracted.** `Watcher` wrote four fields of `FileService` and called its `endSubscriber`, so it cannot leave `files.ts` alone without a circular import. The class that takes those fields goes with it. Ground: *Extract Class*; rule 15.
4. **`serveLink` hands back what it cancelled** and no longer posts to main itself. Otherwise `page_link.ts` would need the port to main, which the entry holds. Ground: rule 18.
5. **`search_job.ts` holds types alone.** The pool and the replace need them, and neither can import `search.ts`. Ground: the import-cycle check, which counts type imports.
6. **The baselines follow the code.** Short names and complexity findings that move take their counts in `eslint-suppressions.json` with them. Sizes, abbreviated names and the list of product modules the harness may import change through `scripts/baselines/entries/electron-hosts-NNN.json`, the folder made for cards that run side by side. Ground: `scripts/check_dead_code.py`, "a card that moves a finding carries its entry to the new path in the same change"; `scripts/baselines/entries.py`.
7. **The opening texts.** A new module opens with what it is and the facts a reader needs, with no sprint numbers. The history that stood above the four long files goes with the cut. Ground: `WORKING_AGREEMENT.md`, "Comments"; rule 8.

## Cross-package

Files outside the group that a card changes:

| File | Card | Whose |
| --- | --- | --- |
| `harness/shakeout/close_and_cancel.ts`: the compiled file its planted fault edits | 660 | harness |
| `harness/search_worker_pool.ts`, `service_host_thread.ts`, `file_service_parity.ts`, `search_worker_stall.ts`, `request_deadlines.ts`, `request_deadlines_port_scenes.ts`, `pool_lanes.ts`, `window_host_requests.ts`, `window_host_parsing_and_paths.ts`: imports | 672–676 | harness |
| `web/transport/pane_port_client.ts`, `window_link.ts`: one comment line each | 681 | window-move |
| `WORKING_AGREEMENT.md` | 679 | closing |
| `eslint-suppressions.json` | 653, 655, 658–661, 670 | closing |
| `scripts/baselines/entries/electron-hosts-*.json`, new | 651–653, 655, 656, 658, 659, 661–664, 666–669, 672–674 | app-scripts, which folds them with `scripts/fold_entries.py` |

Lines of the group that import what another group may move: `../signals.gen` in every module that reports a tag (electron-main moves it to `src/shared/`), and the imports between the two hosts, `write.ts` of `../window_host/requests`, and `moved_routes.ts` and `routed_daemon.ts` of `../service_host/files`. The two folders move together, so these stay true.

For `electron-main`:

- the paths in `knip.jsonc` (`electron/*_host/main.ts`, `electron/service_host/search_worker.ts`), `electron/tsconfig.json`, `.dependency-cruiser.cjs`, `eslint-suppressions.json` and `harness/library/product_imports.json` name the modules as these cards leave them;
- `search_worker_pool.ts` finds `search_worker.js` by its own folder, so the two stay side by side.

For the vocabulary: the `emit_site` texts of version 0.87 name `electron/service_host/files.ts` and `search.ts` for tags now built in `watch.ts`, `read.ts`, `lines.ts` and `replace.ts`. Every one still passes through `files.ts`. The vocabulary is locked and no check reads the field, so no card changes it. The version that records the move of `electron/` to `src/` can carry both.

## Two faults found, both mended since

1. **The `names` hook** failed on a file of substrate, `examples/fanout_review/topology.py`. On 2026-12-20 `check_names.py` exits 0.
2. **The parity gate** failed as the runbook gives it, because `harness/flows/test_server.ts` started the server in substrate's environment, which lacks `jinja2`. Since `c8944615` it starts it in the app's own. On 2026-12-20 the runbook's form exits 0 with 3,037 checks in 87 seconds. The cards keep the form they have, which makes the environment for the gate's comparisons with Python first and uses it without a sync (`UV_NO_SYNC=1`); it exits 0 too.

## Commands tried on `d2914853`

Each exits 0 today: `npm run --silent typecheck`, `npx tsc -p electron --noEmit`, `npx tsc -p harness --noEmit`, `npx eslint` and `npx prettier --check` on both folders, `npm run --silent cycles`, `check_file_size.py`, `check_private_imports.py`, `check_gate_index.py`, `check_dead_code.py`, `npm run --silent signals`, `service_write_mode.spec.ts`, and the gates `window_host_parsing_and_paths`, `window_host_requests`, `window_host_connection_reuse`, `pool_lanes`, `request_deadlines`, `search_worker_pool` and `search_worker_stall`, the longest in 10 seconds.

No card was applied to any copy of the tree, and no probe file was typed. The line counts a card gives for a file after it are worked out, and the size entries leave room on both sides.

## Found and left

- `LinkPort` in `files.ts` and `HostPort` in `host_port.ts` have the same five members. Each is one process's own type, and they change apart.
- `NO_DEADLINE_MS` in `page_link.ts` and `HELD_FROM_DEADLINE_MS` in `requests.ts` hold one number, and `pool_lanes` checks that they agree.
- `agentState` in `requests.ts` counts free sockets with a loop like `socketsHeld`'s in `lane.ts`.
- Two functions are over the complexity limit and held as before: `fetchMessage` (20) and the message handler of `serveLink` (23).
