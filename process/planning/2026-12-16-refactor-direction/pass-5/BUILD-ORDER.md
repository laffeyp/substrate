# The order in which pass 5 is built

*A builder takes the cards of one line, in the order the line gives. A line starts when the lines it waits for are merged into `pass5`. Each card says which repository it is committed in; the column says where most of a line goes.*

Every prerequisite of every card was read against this order: none names a card built later.

## 1. Beside each other, at the start

The three lines of the app need nothing of substrate and are committed on a worktree whose substrate stands before card 014, because the app's commit hook reads substrate's files by path.

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| A | 651–681 | substrate-ui | — |
| B | 731–763 | substrate-ui | — |
| C | 781–799 | substrate-ui | — |
| D | 001–029, 061–085, 111–115, 1124, 1125, 117–133, 1126, 1127, 135–136 | substrate | — |

A, B and C are merged one after another. They share `eslint-suppressions.json`, `WORKING_AGREEMENT.md`, `scripts/dead_code_baseline.json` and `harness/shakeout/close_and_cancel.ts`, in other lines of each file; after each merge the two baselines are made again by their own commands and compared with the sum of both sides.

Card 116 is superseded under E5 by 1124 and 1125, which run between 115 and 117. Card 134 is superseded by 1126 and 1127, which run between 133 and 135. The reviews and preservation corrections are recorded in `DECK-recut-116.md` and `DECK-recut-134.md`.

## 2. The session's tool events, and the example topologies

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| E | 137, 381–394 | substrate-ui | A, B, C, D |
| F | 161–179, 1141, 1142, 181–185, then 186 | substrate; 186 in substrate-ui | E |

From 161 to 186 the app's hook refuses every commit in substrate-ui, so no line of the app runs beside F.

Card 180 is superseded under E5 by 1141 and 1142. They add the destination model-step tests before removing their old locations. `DECK-recut-180.md` holds the independent review and preservation record.

## 3. Substrate's other trees, beside the app's imports

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| G | 221–226, 1146–1148, 228–237, 1152–1154, 239–250, 261–290 | substrate | F |
| H | 301–324, 331–338, 1151, 339–349 | substrate | F |
| I | 350, then 325 | substrate and substrate-ui; substrate-ui | G, H |
| J | 1143, 1144, 1145, 402–420 | substrate-ui | F |

G and H share `pyproject.toml` alone, in other lines: 250 and 289, 324 and 349. I changes the app's two baselines; it is merged before or after J, not within it.

Card 401 is superseded under E5 by 1143–1145, independently reviewed in `DECK-recut-401.md`. J uses a fixed sibling substrate snapshot, with its development tools installed, for the whole line.

Card 227 is superseded under E5 by 1146–1148, independently reviewed in `DECK-recut-227.md`. They run between 226 and 228, with every numbered formatting action before its checks.

Card 238 is superseded under E5 by 1152–1154, independently reviewed in `DECK-recut-238.md`. They run between 237 and 239. Every numbered formatting action runs before checks. Cards forbid extracting source from Markdown fences.

Card 1151 repairs the unowned follower found during 339's broader checks. It runs between 338 and 339, with review and preservation evidence in `DECK-record-follower.md`. Card 339 remains active.

## 4. The app, one line

Each group quotes files as the group before it leaves them.

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| K | 421–440, 441–470, 501–519, 551–583 | substrate-ui | I, J |
| L | 601–619, 626–645 | substrate-ui | K |
| M | 691–696, 821–825 | substrate-ui; 824 in substrate | L |
| N | 851–866, 876–887, 889–895, 900 | substrate-ui; 853 in substrate | M |
| O | 901–907, 921–937, 920, 938–940 | substrate-ui | N |
| P | 941–955, 956, 957 | substrate-ui; 956 in substrate | O |
| Q | 1003, 961–975, 986–1002, 1004, 1005, 1011–1017, 1006, 1018 | substrate-ui | P |

## 5. The closing

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| R | 1081–1084, 1090, 1088, 1089, 1085–1087 | substrate | Q |
| S | 1111–1120, 1121, 1122, 1123 | substrate-ui; 1121, 1122 and the form's tree of 1113 in substrate | R |

## What holds for every line

- After a merge that changes substrate, `bash scripts/install-local-substrate.sh` (after 851, `scripts/release/install-local-substrate.sh`) installs it in the app's worktree.
- After each merge the linter, the type check, the import contracts, the structure test and the tests of what changed run on the merged code.
- A card whose program names the files it changes stops when the list does not fit. When a correction during the build changes what a program finds, the list of the later card follows in the same correction: 901 and 920, 1088 and 1122 above all.
- A line long enough to fill one builder's context is taken by several builders, one after another, each from where the last one committed.

## At the close, beside G1

`scripts/compare_offers.py` tells of a public name, a command, an option, a parameter, a route, a tool, an application, an event, a field or a default that is gone (cards 1089 and 1123). It does not read what follows. The supervisor compares each of these kinds by search, between `main` of substrate-ui and the last commit of the pass, and puts both lists and every difference into `CLOSE.md`:

- the keys the server reads from a query and from a body, and the fields of its answers;
- the environment variables that any part of either repository reads;
- the keys of `config.toml`;
- the slash commands of the terminal and of the window, with their other names, the commands of the app's menu and keys, and the native channels between its processes;
- the scripts of `package.json`, and the arguments and options of every script;
- the projections of a record;
- the fixed words of the session outside `events.py`;
- the keys of a manifest, and the files of the guidance bundles.

A difference that neither a comment nor the plan names is a fault, and is mended before the pass closes (G1a).
