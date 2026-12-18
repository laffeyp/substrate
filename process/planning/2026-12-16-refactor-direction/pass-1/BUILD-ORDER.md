# Build order, pass 1, run 2

The 341 cards in the order they are built, on the branch `pass1-run2`. A builder takes a stage, or a stretch of one, and builds it in the order written here, not in number order. Each stage starts when the one before it is done. The last stage is committed in `../substrate-ui`, on its own `pass1-run2`.

| Stage | Cards, in order | Count |
| --- | --- | --- |
| core | 001–033, 221, 034–048, 250 | 50 |
| record and runtime | 078, 062–064, 061, 065–077 | 18 |
| cli and tools | 101–121 | 21 |
| models and topologies | 171–196 | 26 |
| examples | 141–165 | 25 |
| kernel, library and topology tests | 211–220, 222–249 | 38 |
| record tests | 251–274 | 24 |
| agents tests | 291–318, 275 | 29 |
| example tests and scripts | 331–354 | 24 |
| research | 366–391, 394, 411–435, 393 | 53 |
| closing substrate | 441–469 | 29 |
| closing substrate-ui | 470–473 | 4 |

Checked against the prerequisites of every card: no card comes before one it waits for.
