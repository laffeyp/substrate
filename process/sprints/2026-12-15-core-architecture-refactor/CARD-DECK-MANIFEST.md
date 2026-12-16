# Card deck manifest — core architecture refactor

Mechanical gate: pass 1 sets every `card` to `full`. Pass 2 runs ids in table order only.

| id | wave | slug | card | prerequisites |
|---|---|---|---|---|
| 530 | E0 | baseline-worktree | partial | — |
| 531 | E1a | place-event-module | partial | 530 |

*Remaining rows appended as cards are composed. This file is the pass-1 completion gate.*