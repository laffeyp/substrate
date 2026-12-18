# Build order, pass 2

The 76 cards in the order they are built. A builder takes a stage, or a stretch of one, and builds it in the order written here. `readers` is built beside `events` in its own worktree, from the same commit, and merged before the closing stage. The substrate-ui cards are committed in the substrate-ui worktree, on its own `pass2`.

| Stage | Cards, in order | Count | Waits for |
| --- | --- | --- | --- |
| events | 001-029, 035, 030-034, 036, 037, 040 | 38 | nothing |
| readers | 051-064 | 14 | nothing |
| context | 091-102, 110, 103, 104 | 15 | events |
| closing | 105-108 | 4 | context, and readers merged |
| substrate-ui | 038, 041, 042, 039, 109 | 5 | closing |
