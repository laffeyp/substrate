# Build order, pass 4

*Corrected during the build, after the shared cards: the groups need less of each other than the first order said. Every prerequisite the cards name was checked against this one.*

The stages are built from the first to the last. Within a chain the cards are built one at a time, in the order given. The chains of one stage share no file and need nothing of each other, so they are built side by side, each in its own worktree (E2). A stage begins when the chains it needs are merged.

| Stage | Group | Chains, each in order | Count | Needs |
| --- | --- | --- | --- | --- |
| 1 | shared | 001–018 | 18 | none |
| 2 | conversations, references | 101, 221 | 2 | 1 |
| 2 | command line | 041–055 | 15 | 1 |
| 3 | conversations | 102–115, 145, 116–144 | 44 | 101 |
| 3 | loops | 161–184; 185–204 | 44 | 101 |
| 3 | references | 222–240; 241–259, 263 | 39 | 101, 221 |
| 3 | no model | 281–300 | 20 | 101 |
| 4 | references | 260, 261 | 2 | 3 |
| 5 | closing | 321–358 | 38 | 2, 3, 4 |
| 6 | references | 262 | 1 | 5 |
| 7 | closing | 359–364 | 6 | 6 |

That is 229 cards.

Cards 005, 362 and 363 are committed in the substrate-ui worktree, on its branch `pass4`. All others are committed in substrate. From the first removal of an old example, in stage 5, until card 362, the hook of substrate-ui refuses a commit, because its baselines name files that are gone. No card commits there in between.

Cards 004 and 005 need the network, for two new packages. Card 012 needs it if `hatchling` is not in uv's cache.

The live tests need Ollama with `qwen2.5:7b-instruct` and `llama3.2:1b`. Without them they are skipped, and a skipped test has not shown that its card is right. They have time limits, so chains that run side by side take turns at them.
