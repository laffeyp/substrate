# Core architecture refactor — sprint queue index

2026-12-15. Status rollup for translation work. Authoritative order for place: `process/planning/2026-12-14-core-architecture-refactor/PLACE-QUEUE-2026-12-15.md`. Method: `GUIDE-2026-12-15-implementation-translation.md`.

| Pass | Description | Cards required | Cards full on disk | `src/` |
|---|---|---|---|---|
| 1 | Compose entire deck (SDD, no scripts) | See `CARD-DECK-MANIFEST.md` | in progress | **Forbidden** |
| 2 | Execute deck in id order | same | all `full` | worktree only |

**Rule:** Pass 2 forbidden until manifest column `card` is `full` for every row.

## Waves

| Wave | Kind | Backlog size | Next id |
|---|---|---|---|
| E0 | observe | 1 | 530 |
| E1 | place | ~45 (see PLACE-QUEUE) | 531 |
| E2 | retarget | 116 REFERENCE-UPDATES rows | TBD |
| E3 | behave | 29 OPERATION-MOVES + API gaps | TBD |
| E4 | shim/export removal | TBD | TBD |
| E5 | integration gates | TBD | TBD |

## Files on disk

| File | status |
|---|---|
| `sprint-530-baseline-worktree.md` | pending |
| `sprint-531-place-event-module.md` | pending |

No builder dispatch until Phase B gate: E0 card ready and 531 matches PLACE-QUEUE row 531.