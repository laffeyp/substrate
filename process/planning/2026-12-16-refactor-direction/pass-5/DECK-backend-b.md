# Deck: backend, writer b, cards 626–645

The part of the group is `daemon/drivers/`, `daemon/runs/`, `daemon/sessions/` and `daemon/workspace/` of substrate-ui: 24 files, 3,429 lines. `writer-backend-a` has the rest and cards 601–618. The cards are written against substrate-ui `c8944615` and quote each file at `backend/…` as the earlier cards leave it. Cards 646–650 are unused.

All cards are committed in substrate-ui. They run after 618, in the order of their numbers, and the app works after each.

**What is done and what is not.** Each of the 20 modules has one card, and the four faces share 644. 645 changes three of the modules once more, with `backend/exchange.py`, by the supervisor's ruling on this deck. `workspace/exceptions.py`, which card 423 makes, needs no change. The new code has not been built: ruff and mypy have seen each new module alone, and the tests, `lint-imports` and the dead-code check run on it for the first time at the build.

## Concerns

1. Rules 11 to 21 in every function of the four folders.
2. The ten findings `DECK-session-prompts-and-drivers.md` leaves in `login.py`, `routes.py`, `routes_agent.py` and `routes_turn.py`, and the sign-in kept as a dict of seven keys.
3. Every code of the standard.
4. The four faces, full, because the modules of each folder stand in one layer of `daemon-layers`.
5. Docstrings without history. One module docstring told anything of the past, the note of `routes.py`, and card 501 takes it.
6. The branches for an app without sessions, which card 618 makes unreachable.
7. A route whose refusals no test held gets a test first, on the old code.

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. The codes.** `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 daemon/drivers daemon/runs daemon/sessions daemon/workspace`: 24 findings.

| Where | Findings | Card |
| --- | --- | --- |
| `login.py:58,59`, `drivers/routes.py:36` | `PLC0415` | 626 |
| `listing.py:96,124` | `FBT001` | 627 |
| `read.py:31,70,117,191` | `FBT001`, `PLC0415`, `PLW0603`, `ANN401` | 628 |
| `routes_write.py:127` | `PLC0415` | 633 |
| `lifecycle.py:14` | `PLC0415` | 634 |
| `routes_events.py:18` | `PLC0415` | 636 |
| `routes_turn.py:131,133,146` | 2 `PLC0415`, 2 `ANN401` | 638 |
| `routes_agent.py:90,92` | `PLC0415`, 2 `ANN401` | 639 |
| `routes_open.py:72` | `PLC0415` | 640 |
| `routes_edit.py:85,96` | 2 `N806` | 641 |
| `routes_records.py:32,59` | 2 `PLC0415` | 642 |

**S2. Broad catches.** `git grep -n BLE001 -- daemon/drivers daemon/runs daemon/sessions daemon/workspace`: `login.py:127` (626) and `routes_records.py:41` (642) catch what can be raised. `routes_records.py:189`, `routes_turn.py:169`, `routes_open.py:75,173`, `routes_agent.py:112` and `routes_end.py:42` stay, each with its reason.

**S3. Casts.** `git grep -n 'cast(' -- daemon/drivers daemon/runs daemon/sessions daemon/workspace`: 15 lines, in `git.py` 2, `routes_read.py` 5, `routes_search.py` 5, `routes_turn.py` 2 and `routes_agent.py` 1. None is left (629, 631, 632, 638, 639).

**S4. Complexity over 10.** `scripts/complexity_baseline.json`, 12 entries of these folders: `cli_pty_start` 16 and its `_drain` 11 (626), `workspace_files` 14 and its `walk` 11 (627), `_scan_lines` 17 (628), `session_file_write` 15 (633), `record_events_by_path` 12 and `session_events` 11 (636), `session_turn` 23 (638), `agent_turn` 11 (639), `session_create` 29 (640), `session_patch` 36 (641). All go.

**S5. Abbreviated names.** `scripts/baselines/names.json`, 20 files of these folders. All go, one or two to a card.

**S6. An app without sessions.** `git grep -nE 'sessions is (not )?None' -- daemon`: 21 lines in `sessions/`, 4 in `workspace/` and one in `owners.py`, which is card 618's. The 25 go with their files (631, 633–641).

**S7. What names a file's inside.** `git grep -nE 'from daemon\.(drivers|runs|sessions|workspace)' -- '*.py' '*.ts'`: `handler.py`, `server.py`, 23 test files and three lines of `harness/file_service_parity.ts`. The tests that read a private name or a file's text are named in the cards.

**S8. The frame of a stream.** `git grep -n wfile -- daemon`: nine writes, each with its flush, in `drivers/routes.py` 2, `sessions/routes_events.py` 4 and `workspace/routes_read.py` 3, and the one of `Exchange.send`, which writes a whole answer. The nine go to `Exchange.send_frame` (645).

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `login.py`, `routes.py`, `app_state.py` | a sign-in is a dict of seven keys, read and locked in two modules | 626 |
| `listing.py:45` | a glob is translated by a loop with six branches and its own index | 627 |
| `listing.py:146` | the walk is a function inside a function that writes three names outside it | 627 |
| `listing.py:146` | `workspace_files` answers, and also writes the folders it could not read into a list it is handed | 627 adds `walk_workspace`, 630 and 632 call it, 632 takes the argument away |
| `routes_write.py` | a clause for `BodyTooLargeError`, which a body read without a cap never raises | 633 |
| `read.py:89–96` | the indexes, their lock and their counter are names of the module | 628 |
| `git.py`, `search.py`, `read.py`, `listing.py` | answers are `dict[str, object]`, which each reader casts | 627–632 |
| `search.py:188,199` | a replacement is expanded by one function of eight branches; a match is replaced by a function that writes two names outside it | 630 |
| `routes_write.py:49` | the route of a save checks, reads, encodes, writes and answers in one `try` | 633 |
| `routes_work.py` | one question asked in five places | 635 |
| `routes_edit.py:85–240` | a list of fields and a chain of branches that must agree; a test read the text of both | 641 |
| `routes_topology.py:35–47` | four clauses that differ in a number | 643 |
| the stream of a record, the interrupt's query, the bodies of a turn, a create and a change, the list of assays | no test held the answers, or only a word of them | 636–642 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 626 | a-sign-in-is-a-type | finish | `drivers/login.py`, `drivers/routes.py`; two lines of `app_state.py`, three tests | 501, 601, 611, 617, 618 |
| 627 | the-walk-of-a-workspace-is-a-class | finish | `workspace/listing.py`; one test | 423, 602 |
| 628 | the-line-indexes-have-an-owner | finish | `workspace/read.py`; one test, `vulture_whitelist.py` | 423, 627 |
| 629 | a-diff-and-a-hunk-have-types | finish | `workspace/git.py` | 602, 627 |
| 630 | a-search-and-a-replace-have-types | finish | `workspace/search.py` | 423, 627, 629 |
| 631 | the-read-routes-answer-with-types | finish | `workspace/routes_read.py` | 422, 430, 618, 627–629 |
| 632 | the-search-routes-answer-with-types | finish | `workspace/routes_search.py`; three places of `workspace/listing.py` | 422, 423, 430, 627, 630, 631 |
| 633 | a-save-is-checked-written-and-answered | finish | `workspace/routes_write.py` | 419, 422, 423, 429, 430, 609, 618, 628, 631 |
| 634 | the-configuration-is-read-and-then-checked | finish | `sessions/lifecycle.py`, `sessions/language.py` | 415, 419, 426, 616, 618, 633 |
| 635 | a-known-session-is-asked-for-in-one-place | finish | `sessions/routes_catalog.py`, `sessions/routes_work.py` | 419, 572, 580, 618, 634 |
| 636 | an-event-stream-asks-what-is-unseen | finish | `sessions/routes_events.py`; a new test | 419, 618, 635 |
| 637 | an-interrupt-is-read-from-its-query | finish | `sessions/routes_end.py`; a test more | 415, 459, 566, 617, 618, 636 |
| 638 | a-turn-is-asked-for-with-a-type | finish | `sessions/routes_turn.py`; a new test, two lines of another | 415, 419, 425, 429, 447, 462, 501, 601, 617, 618, 637 |
| 639 | the-agent-route-finds-or-makes-its-session | finish | `sessions/routes_agent.py`; a test more | 419, 425, 428, 429, 447, 569, 617, 618, 638 |
| 640 | a-new-session-is-asked-for-with-a-type | finish | `sessions/routes_open.py`; a new test | 419, 428, 569, 570, 573, 617, 618, 639 |
| 641 | the-fields-of-a-session-are-a-table-of-edits | finish | `sessions/routes_edit.py`; a new test, another whole | 419, 427, 428, 569, 570, 601, 617, 618, 640 |
| 642 | the-record-routes-read-then-answer | finish | `runs/routes_records.py`; a new test | 419, 445, 618, 641 |
| 643 | each-refusal-of-a-run-has-its-code | finish | `runs/routes_topology.py` | 425, 604, 607, 642 |
| 644 | the-four-folders-state-their-public-names | finish | four `__init__.py` | 603, 626–643 |
| 645 | the-frame-of-a-stream-has-one-writer | finish | `exchange.py`, one method; its callers in `drivers/routes.py`, `workspace/routes_read.py` and `sessions/routes_events.py`; a new test | 609, 618, 626, 631, 636, 644 |

Changed by more than one card, in the order of the numbers: `names.json` (626–643); `complexity_baseline.json` (626–628, 633, 636, 638–641); `WORKING_AGREEMENT.md` (626–628, 634, 641, 642, 645); `listing.py` (627, 632); `drivers/routes.py` (626, 645); `routes_read.py` (631, 645); `routes_events.py` (636, 645). `exchange.py` is card 609's, and 645 adds a method to it.

A test asserts what it asserted, with these exceptions (C12). `test_daemon_descriptor_bound.py`, `test_server_security_boundary_110.py` and the fixture of `test_pty_routes_characterization.py` read the dict of a sign-in; they ask the `SignIn` (626). `test_file_lines_469.py` read a counter of the module (628). `test_session_patch_fields_parity_162.py` read the text of two lists that are gone; it asks the route for each field (641). `test_observation_tool.py` plants its change in the line as it is written now (638).

## What differs

- **An app without sessions** can no longer be made (618), so its 503, its 404 and its empty lists go from these files.
- **A drain of a sign-in** ended in silence at any error. It does so at `OSError` and `ValueError`, the two a descriptor can raise, and any other is printed (626).
- **A watch whose workspace went** between the question and the first look was reported as an `UnboundLocalError`. It is the `FileNotFoundError` itself (631).
- **An assay's cells file** is passed over at `OSError` and `ValueError`, which are what reading JSON from a file raises, and not at every exception (642).
- **The ids of a new session** are minted once and not twice (640).
- **The function a fault names.** `SERVER_FAULTED.where` is the deepest function of the app a fault passed through. Where a card moves a step of a route into a function, a fault in that step names the new function. The functions that refuse stay, so `API_REFUSED.cause` names the one it names today (all cards).
- Nothing else: routes, answers, status codes, headers, texts, tags, limits and the order of the checks are as today.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| The type of a sign-in | `SignIn`, `SignInOutput`, `SignIns` in `login.py`; `App.sign_ins` | the brief gives the dict to this group and the module is its home; the names say what `login.py` says it does |
| Types for the answers of the workspace | `TypedDict`, written as calls | `ReportFile` of `substrate_assays` is the precedent; the gate `file_service_parity.ts` gives the answers to `json.dumps`, which takes no Struct; vulture 2.16 reports the fields of the class form as unused, and one answer has a key `from` |
| A refusal in a route | a check raises `ValueError` with today's text, and the route answers. In 641, where a write can fail with a `ValueError` that is no refusal, a change gives its refusal back as text, as `cache_layout_refusal` does | `API_REFUSED.cause` holds the name of the function that answers, and six tests read it; the form lists the app's errors and names none for this |
| `_LineIndex` | a Struct, where it was a `@dataclass` | the file is rewritten whole, and direction 27 admits no new one |
| The names of private functions and of the new tests | chosen by the cards | a name inside a part is left to the writer |

## Cross-package

- **`writer-backend-a`**: 626 changes two lines and the imports of `app_state.py`, as 618 leaves them. `load_daemon_config` keeps its dict, which 616 and 618 read. Its note that the branches for `sessions is None` are for these cards is carried out.
- **`app-tests-daemon`** has six new tests to place: `test_stream_frames.py`, `test_event_stream_routes.py`, `test_turn_refusals.py`, `test_create_refusals.py`, `test_patch_refusals.py`, `test_record_routes.py`. Several tests carry `# type: ignore` for answers that have a type now.
- **`electron-hosts`**: comments of `electron/service_host/` name `_git_out`, `_git_bytes`, `_diff_base`, `_scratch_index`, `search_regex` and `body_buffers`. All keep their names.

## To report

1. **A sign-in whose program is not installed leaves two descriptors open.** The terminal is opened before the program is started, and nothing closes it when the start fails. It is so today, and 626 does not change it.
2. **A live stream of a sign-in stops at 512 KiB.** The stream counts by the length of a buffer that stops growing, so output past that is not sent until the command ends. It is so today, and 626 keeps it. A login prints far less.
3. **A fault in reading the tail of a record, just before a turn, keeps the turn's place in the queue until the server stops.** The read stands between the taking of the place and the `try` that gives it back. It is so today, and 638 keeps it.

## How it was read, and the probes

Read whole with Read: the standard and its template, the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md`, five decks, the kit's documents, `WORKING_AGREEMENT.md` of substrate-ui, and the modules of the four folders. The modules were read a second time before the cards were written, from the stored output of `cat`. With `cat` alone: the four `__init__.py`, `exchange.py`, `app_state.py`, `text_forms.py`, `waits.py`, `trace.py`, `handler.py`, `server.py`, and most of the tests the cards change or run. K4 asks for Read; `cat` gave the same text, and the form is named here. In part: `test_server_session_interrupt.py` and `test_server_agent_compat.py`, to which a test is added at the end, and `test_observation_tool.py`, at the lines quoted. Of the cards of other writers: whole, 601, 602, 406, 415, 416, 419, 422, 423, 425–430, 445, 450, 462, 501, 503, 563, 570, 572, 575 and 580; in their edits, 447, 566, 568, 569, 603, 604, 609, 610, 611, 617 and 618; by search, 605–608, 612–616.

After the cards were written, the standard, the runbook, the directions, the plan, the checklist, `FORM-substrate-ui.md`, both backend decks and each of the 20 cards were read again whole with Read, and the cards held against the rules and C1 to C13. 626, 627, 629–633, 636 and 638–642 were corrected by hand. The modules of today were not read again for this; their text stood from the second reading.

After the review (`reviewer-08`, findings 4, 5 and 6), 628, 638 and 641 were corrected by hand to what today's code does. 628 cuts a long line of UTF-8 by today's reckoning, and its comparison ends pieces on the bytes of the report. 638 refuses an `OSError` of the attachments alone, and an error of the socket is a fault. In 641 a `ValueError` is a refusal only from the bundle, the guidance, the controls and the driver's settings. 638 and 641 each have a test of the fault. Every later card was searched for the changed functions and the two tests: 945 moves the two test files by name, 995 takes `_whole_characters` out of a test, 1113 takes the modules into its tree, and none quotes the text that changed.

Probes, in the scratch folder `backend-b/`:

- Small typed files went through vulture and mypy: the two forms of `TypedDict`, a table of exception classes in an `except`, and the narrowing of a checked value.
- Typed copies of the new pure functions were compared with the functions of today on random input, and gave the same: the globs (300,000), the replacement and the lines of a search (200,000), the pass that indexes a file (700 files), the last whole character of a piece (200,000). 627, 628 and 630 hold such a comparison of the real code.
- Three scripts read the cards and wrote none. One gave each new file to ruff on standard input, for the codes, the format, the complexity and the abbreviated names. One gave the 21 new modules, each alone, to mypy, with the modules that do not exist yet passed over; it found one name, which card 445 makes. One looked up each old block in the tree: all stand there once but the imports of `app_state.py`, which 618 writes.
- The new tests were run from the scratch folder on the code of today, with an app that has its sessions as 618 gives it: 80 passed. So did the tests that 637 and 639 add, 3 and 4.
- After the review the tests of 638 and 641 were run so again, with the two new ones: 18 and 34 passed. A typed copy of 628's reckoning for UTF-8 was compared with today's on 500,000 random pieces, broken ones among them, and gave the same.
- The four tests of 645 were run so too, and passed. The copy that ran differs from the card in three things, because today's code has no type for a driver and no name for the 15 seconds: it gives the driver as a dict, does not shorten the wait for a ping, and waits 45 seconds for an answer. The old blocks of 645 were looked up in the files cards 626, 631 and 636 give, and in `exchange.py`.

No card was applied to any copy of the tree. Neither repository was changed but for the cards and this deck.
