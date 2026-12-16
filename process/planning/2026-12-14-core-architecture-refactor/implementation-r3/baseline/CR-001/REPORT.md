# CR-001 baseline

Closed 2026-12-14. Supervisor evidence. No production source writes.

| Fact | Value |
|---|---|
| Substrate HEAD | `3e5e040c98ab60fda03cfb104e7338713cf87bfe` (`main`, unchanged) |
| Worktree | `worktrees/core-architecture-refactor-r3/substrate` |
| Branch | `core-architecture-refactor-r3` |
| Planning copy | 245 files, byte-identical with the active planning folder at copy time |
| Inventory | pass: 62 core sources, 342 source symbols, 153 target files, 341 declared target symbols |
| Python | 3.12.13, `uv sync --locked --extra dev` |
| import-linter | exit 0; 8 kept, 0 broken; 206 files, 1195 dependencies |
| pytest | exit 0; `408 passed in 12.90s`; `tests/kernel tests/record tests/topology` |

A first `uv run --locked` without the dev extra used CPython 3.13.13. `lint-imports` was missing (exit 2). Pytest exited 4 because `substrate` was not importable in that environment. Those logs are `import-baseline-no-dev-extra.txt` and `pytest-baseline-no-dev-extra.txt`. The passing logs are `import-baseline.txt` and `pytest-baseline.txt`.

Core source hashes: `core-source-sha256.txt`. Test-tree hashes: `core-test-sha256.txt`. Checkout status: `substrate-status-short.txt`, `parent-status-short.txt`.
