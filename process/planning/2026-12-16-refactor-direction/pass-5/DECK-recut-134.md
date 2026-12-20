# Recut of card 134: testing-and-commands

The authorized E5 recut replaces corrected 134 with 1126 and 1127, one existing test file each. Source was read from `/private/tmp/claude-501/s/501545528651/scratchpad/build/p5/d/substrate`, branch `pass5-d`, clean at `0eab1695` after 133. Planning comes from the main pass5 checkout. Neither card was applied to any tree.

## Concerns from the plan

Pass 5 applies rules 11–21 to tests, especially rule 21: check public behavior and replace only the outside world. The command, its output, its exit codes and its shell/PATH behavior remain. The form places these tests under `tests/substrate_command_line/`; 113 already moved them there. Corrected 134 supplies the test design. E5 requires its two files to become separate cards after two build stops.

## Inventory and searches

Commands ran from the D source root unless a different root is named.

- `git rev-parse --short HEAD` printed `0eab1695`; `git status --short` printed nothing.
- `git log --oneline --follow -- tests/substrate_command_line/test_main_module.py` and the same command for `test_install.py` identified 113 (`cef2af24`) as the only pass-5 change to either file. Earlier history places the module test under pass-1 cards 253 and 449, and the install file under pass-4 card 053. These are the baseline, not unbuilt prerequisites.
- From the workspace root, `rg -l 'test_install.py|test_main_module.py' worktrees/pass5/substrate/process/planning/2026-12-16-refactor-direction/pass-5/cards/*.md` named 113, 130, 134 and 1081. Card 130 only cites the module test's level-1 coverage; it changes neither file. Card 1081 is downstream old-path removal. Card 113 was read whole, as were corrected 134, 130 and downstream 137.
- `rg -n 'asyncio_mode|\[project.scripts\]|substrate =|testpaths' pyproject.toml` printed lines 65–66 (console script `substrate_command_line:main`), 101 (`asyncio_mode = "auto"`) and 105 (test paths).

Reading both complete source files found these instances:

| File, baseline lines | Instance | Card |
| --- | --- | --- |
| `test_install.py`: 3, 5, 22 | Docstring, sysconfig import and insertion before the first existing test | 1126 |
| `test_install.py`: 13–19 | Existing temporary-home fixture reused unchanged | 1126 |
| `test_install.py`: 22–58 | Three existing tests and all their assertions retained unchanged | 1126 |
| `test_main_module.py`: 36–47 | Real subprocess replay test, return code, output and 120-second timeout | 1127 |
| `test_main_module.py`: 50–84 | Combined install test split into three public-interface tests | 1126 adds coverage; 1127 removes the combined test |
| `test_main_module.py`: 53, 55, 62 | Two local imports and the private function monkeypatch | 1127 |

## C11a: the absence check

Corrected 134's substring check also matched the new test name. The replacement uses the supported PCRE identifier-boundary approach, with no change to the test name:

```
sh -c '! git grep -nP "(?<![A-Za-z0-9_])_installed_script(?![A-Za-z0-9_])" -- tests'
```

On the original source this exited 1 and printed:

```
tests/substrate_command_line/test_main_module.py:62:    monkeypatch.setattr("substrate_command_line.install._installed_script", lambda: script)
```

Thus the assertion fails while the private reference remains. Its negative lookbehind refuses the identifier character preceding the substring inside the longer test name. The assertion belongs only to 1127; 1126 deliberately retains the original reference.

A hand-typed stdin probe used `printf "%s\n" "def test_the_command_is_linked_to_the_installed_script(home):" | git grep --no-index -nP "(?<![A-Za-z0-9_])_installed_script(?![A-Za-z0-9_])" -- -`; it returned 1 with no output. No file was written and no card text came from the probe. C11a relies on the real-source result above.

## Cards and order

| Card | Slug | Kind | File | Prerequisites |
| --- | --- | --- | --- | --- |
| 1126 | install-is-tested-through-the-installed-command | finish | `tests/substrate_command_line/test_install.py` | 113, 133 |
| 1127 | the-module-command-is-tested-with-a-real-record | finish | `tests/substrate_command_line/test_main_module.py` | 113, 1126 |

Each file has one finish card. The first commit adds coverage without removing any test; the second removes the combined test only after its replacements exist. After 1127 the pair has seven tests: six install tests and one module-command test, compared with the original five. The increase comes from splitting one combined test into three.

## Assertion coverage

| Original assertion or bound | Retained coverage |
| --- | --- |
| Module subprocess really invokes `sys.executable -m substrate replay` | 1127's `test_python_m_substrate_runs_a_verb` |
| Subprocess timeout 120 seconds | Same explicit `timeout=120` |
| Replay return code 0 and `replay successful` output | Both assertions in 1127 |
| Successful install, symlink type and resolved target | 1126's `test_the_command_is_linked_to_the_installed_script`, using the installed script |
| Both first and second install return codes 0 | Separate `first.exit_code` and `result.exit_code` assertions in `test_a_second_install_changes_nothing` |
| One marker in each of `.zshrc` and `.zprofile` after two installs | Same two-profile loop in that test |
| New-terminal message after second install | Assertion on the second result's stdout |
| Existing-PATH install succeeds and says ready | `test_a_folder_that_is_on_path_needs_no_line_in_a_profile` |
| Existing-PATH case uses zsh and leaves `.zshrc` absent | Explicit zsh environment and absence assertion in the same test |
| File collision exits 1, gives the refusal text, preserves the file | Original `test_a_file_in_the_way_is_left_as_it_is` unchanged |
| Older link is replaced, exit 0, target differs, linked message | Original `test_a_link_to_an_older_script_is_replaced` unchanged |
| Existing profile without newline retains editor line and gains a separate PATH line, exit 0 | Original `test_the_line_for_path_starts_on_a_line_of_its_own` unchanged |

The second-install test also retains corrected 134's unchanged-link assertion. No default, output, shell choice or check becomes stricter or looser than corrected 134. The only removed test is the documented split, with every assertion retained.

## Cross-package

No file outside the two tests changes. The existing fixture, Click's `CliRunner`, `substrate_command_line.main`, pathlib and sysconfig supply the install tests. The module test uses the stable core `Producer`, `Initial` and `Topology.run`, plus msgspec's event Struct and standard-library subprocess. These imported homes are fixed by the forms and are not moved by this recut. No substrate-ui source changes. Card 137 remains responsible for its app baselines.

The search `rg -n 'testing-and-commands' worktrees/pass5/substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-*.md` identified the four named decks and closing-a lines 26–28, plus research-swebench line 231. The closing entries assign old-path removal to 1081 and prose updates to 1085 and 1087. The research occurrence is its reading record. None adds work to these two cards.

## References updated by the supervisor after review

1. Replace `133 → 134 → 135` with `133 → 1126 → 1127 → 135` in BUILD-ORDER, all in substrate. Mark 134 superseded and never execute it.
2. In the testing-and-commands deck replace 134's execution row with these two rows. Assign install-file coverage to 1126 and module-file coverage to 1127; redirect the private-mocking finding to 1127 and the split-test record to the pair.
3. Card 137's prerequisite range `117–136` must become `117–133, 1126, 1127, 135–136`; retain all its other prerequisites and its 116 supersession. Cards 135 and 136 do not name 134 as a prerequisite; their source edits need no change.
4. Update the runbook's active count from 630 to 631 (one superseded card replaced by two), preserving the existing 116 replacement record. Record this recut beside it.

## Independent review

The review on 2026-12-20 found no coverage loss and passed 1126. Its one finding was that 1127 called blocking `subprocess.run` inside an async test. The supervisor corrected 1127 to retain the original synchronous test pattern: `asyncio.run` creates the record, then the subprocess runs outside that event loop. The command, 120-second timeout and assertions stay. Transcript checks confirmed the standard was read first in full, both changed source files were read whole, card edits were hand-written and no context compaction occurred. The builder's execution is the next check; the review is not repeated.

## C review and limits

C1–C13 were checked against the originals: one file per card; exact source edits; no new path; prerequisites create all imported names; scoped lint, isolated-rule lint, format and tests use `uv run --locked --extra dev --python 3.12`; each finish card also runs the structure test. The pair carries every original 134 command category and covers both files. The absence check is in the second card alone and was proved to fail on the original source. Both cards retain normal builder commit hooks. No full suite, conformance run or record regeneration was added.

Read in full: standard first; runbook, directions, plan, checklist, both forms, standard template, CHUNKS, the kit except its historical folder, all four named decks, cards 113/130/134/137 and pass-4 CLOSE. The kit's PNG fixture was read as bytes. Both actual test sources were read separately in full; install.py, the command package face, module entry, test fixtures and commit hook were read whole. Immediate core interfaces were read at `topology.py:35–130` and `producer.py:30–85`; pytest configuration and script entry were read at their cited lines. Truncated form and ADDENDUMS outputs were recovered with bounded reads. No context compaction occurred.

The writer made no source edits, applied cards, commits, BLACKBOARD entries or app operations. It ran inventory and the baseline absence assertion, not the new tests; the builder runs the written checks. The supervisor corrected the review finding and updated the references listed above in the commit that records the recut. No plan gap or additional design change was introduced.
