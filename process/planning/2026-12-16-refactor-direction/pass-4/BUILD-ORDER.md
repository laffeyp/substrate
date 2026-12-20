# Build order, pass 4

The stages are built from the first to the last. Within a chain the cards are built one at a time, in the order given. The chains of one stage share no file and need nothing of each other, so they may be built side by side, each in its own worktree (E2). A stage begins when every chain of the stage before it is merged.

| Stage | Group | Chains, each in order | Count |
| --- | --- | --- | --- |
| 1 | shared | 001–018 | 18 |
| 2 | command line | 041–044 | 4 |
| 3 | command line | 045; 046; 047; 048; 049; 050; 051; 052; 053 | 9 |
| 4 | command line | 054, 055 | 2 |
| 5 | conversations | 101–115, 145 | 16 |
| 6 | conversations | 116–122; 123–129; 130–136; 138–144 | 28 |
| 6 | loops | 161–169; 170–176; 177–184; 185–204 | 44 |
| 6 | references | 221, then 222–227; 228–233; 234–240; 241–247; 248–252; 253–259 | 39 |
| 6 | references | 263 | 1 |
| 6 | no model | 281–288; 289–293; 294–300 | 20 |
| 7 | conversations | 137 | 1 |
| 7 | references | 260, 261 | 2 |
| 8 | closing | 321–358 | 38 |
| 9 | references | 262 | 1 |
| 10 | closing | 359–364 | 6 |

That is 229 cards.

Cards 005, 362 and 363 are committed in the substrate-ui worktree, on its branch `pass4`. All others are committed in substrate. From the first removal of an old example, in stage 8, until card 362, the hook of substrate-ui refuses a commit, because its baselines name files that are gone. No card commits there in between.

Cards 004 and 005 need the network, for two new packages. Card 012 needs it if `hatchling` is not in uv's cache.

The live tests need Ollama with `qwen2.5:7b-instruct` and `llama3.2:1b`. Without them they are skipped, and a skipped test has not shown that its card is right.
