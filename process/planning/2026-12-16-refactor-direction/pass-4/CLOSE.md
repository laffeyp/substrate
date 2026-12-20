# Pass 4: closed

*2026-12-19. Branch `pass4` in substrate and in substrate-ui, cut from the end of pass 3. Nothing is pushed or merged to `main`.*

## Built

229 cards, one commit each: 226 in substrate, 3 in substrate-ui (005, 362, 363). Every file on the list in `CHUNKS.md` is carded and built, or its deck says why it needs no change.

One stop, at card 337: the supervisor had sent it out before card 336, which it needs. The card was right, and was built after 336. No card was changed during the build.

What changed, in terms of the plan:

- The examples left the library for `examples/`, at the root of the repository. There are 18: the 16 there were, each a named class in the forms of pass 3, and two new ones without a model, `word_count` and `k_means`.
- Each runs as `python -m examples.<name>` with its own flags. `--model` names an Ollama model; without it, stand-ins answer. The prompts are Jinja2 templates beside the example.
- Each command of `substrate` has its module, and what several of them call is in `cli/utils.py`.
- `producer/failure.py` is `producer/error_to_event.py`; the old path stays until pass 6.
- Two faults were mended. One invalid Unicode character in an event no longer ends a run (card 017). The old fan-out review no longer skips a new file with a space in its name, nor stops at a file that is not UTF-8 (card 263).

Of `src/substrate/examples/` there remain `best_of_n_verified.py`, `fanout_review.py`, `research_sweep.py`, `manifests/` and `templates/`, which substrate-ui uses until pass 5.

## The checks, run on the finished code (substrate `5a83769c`; substrate-ui `74978484`)

Later commits in substrate change planning documents only.

| Check | Exit | Result |
| --- | --- | --- |
| `ruff check .`, `ruff format --check .` | 0 | 655 files |
| `mypy` | 0 | 275 source files |
| `lint-imports` | 0 | 10 contracts kept |
| `scripts/strip_comments.py --check`, `tests/test_structure.py` | 0 | |
| `scripts/diff_regenerated_records.py` | 0 | 20 of 20 topologies match |
| `substrate conformance`, the speed check included | 0 | 16 passed, 1 deferred by the spec |
| substrate: `pytest tests research/tests` | 0 | 2,309 passed, 8 skipped (opt-in) |
| substrate-ui: `pytest tests` | 0 | 2,350 passed, 11 skipped (opt-in; 10 of them run below) |
| substrate-ui: build, web unit tests, the harness's own tests | 0 | 483 web tests; 16 of the harness, 1 skipped |
| substrate-ui: live tests | 0 | 22 passed |
| the app's gates without a window, `file_service_parity` among them | 0 | 26 passed |
| the app's gates in its windows | 1 | 172 passed; `editor_follow` failed, see below |
| `editor_follow`, three times more | 0 | passed each time |
| the built and signed app: smoke, quit and restart | 0 | |
| the built app: 35 conversations and flows | 1 | 34 clean; `cli_discovery` fails because `cursor-agent` is not logged in on this machine |
| on the visible desktop: `new_window`, `two_installs` | 0 | both passed |

`editor_follow` asks a live model for an edit. The record of the failed run shows the whole instruction reaching the model, which ran `sleep 3` and then answered "done" without calling `edit_file`. The same tool had worked twice in the turn before. The app did what the record says, and nothing was changed for it.

Tests collected in substrate: 1,866 before, 2,317 after. The examples gained tests of their flags, their records and their live models, the commands gained tests of their own, and the structure test reads the examples' folders.

Speed: 62,116 appends a second, in the conformance check. Pass 3 gave 62,823, by a probe of its own.

## The plan's gate

- Every example runs with `python -m` and its own flags, and has a committed record. Each of the 15 that call a model has a test with a live model, which fails when `--model` does nothing.
- No example uses a deprecated form: the two searches in `DECK-closing.md` find nothing.
- `ANN401`, `SLF001` and `FBT001` are on for the examples and the command line and find nothing.

## Not run

- Any test through `cursor-agent`, until it is logged in.
- The SWE-bench tests in `research/`, which need Docker and do not test the app or the library.

## Left for later passes

- Pass 5, first: the example topologies stand in three folders, and the tool loop holds code of the tools and of the session. The plan says what becomes of each.
- The record of the tool loop does not name the model that answered, because the library's loop records no `ModelUsage`.
- Pass 5: the copies of the check for an Ollama model that `DECK-shared.md` lists under "Cross-package".
- Pass 5: the text of comment 29 goes with the file it stands in.
