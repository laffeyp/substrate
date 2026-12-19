# DIRECTIONS: every direction the Architect gave on 2026-12-16, in one place

*2026-12-16. On this day the Architect corrected the course of the work many times, in conversation. Each correction moved the work away from a default the model would otherwise have produced. This document collects all of them, in the Architect's words, each with the default it overrode. Any session on this refactor (card writing, review, supervision) reads it in full before anything else. It then starts from where the day ended, not from where it began. Where a later direction refines an earlier one, both stand, and the later governs.*

## What the work is

1. **The comments are the requirements.** "Every single comment is now the truth. It has nothing to do with what the API already is." "Nobody gives a fuck what already exists. That's the whole reason we need to refactor it." "Something is in all four specs doesn't mean it's required." "It's actually what I say … not what you say."
   *Overrode:* citing the existing code and specs as reasons a thing should stay.
2. **Research carries out the direction; it does not revise it.** "The thing that I'm trying to do here is do research on all of these 32 things that I said … not get my ideas changed."
   *Overrode:* answering the comments' questions with independent design choices.
3. **The parts are the only parts.** "It's not the plain parts, it's the only parts … those are the only parts, that is the thing itself." The parts are Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy and the run record. Topology is their arrangement and holds every one of them, the Bus included.
   *Overrode:* treating the parts as building blocks beside other concepts.
4. **The comments name patterns.** "It's not just these are instances; these are patterns that don't make sense that are all across this code base. So we need to find all these patterns and get the plan to fix them."
   *Overrode:* answering each comment as a single point.
5. **The fixes are established practice.** "Nothing here is novel … These are all normal types of refactoring, or frankly things that just don't work like the standards say they should."
   *Overrode:* treating the refactor as open design.
6. **No empty files.** "There can't be any empty files in the fucking code base. That's crazy … Literally not software engineering." An `__init__.py` holding only a header or a docstring counts as empty.
   *Overrode:* "In the simplest case, `__init__.py` can just be an empty file."
7. **The comments are ordinary comments.** They were committed in place (substrate `bdce0725`, substrate-ui `fda646d2`). "Comments in code aren't immutable" (2026-12-17): a card moves or removes them like any other line.

## How the refactor runs

8. **substrate first, substrate-ui last, working throughout.** "We make the best possible version of Substrate, then all boundaries adapt to fit that. It'd be nice to keep the whole thing working throughout the refactor."
9. **General to specific.** "Go from more general to specific … code organization first, up to Python standards … then fix the specific parts and the concepts … then truly factor the actual substrate concepts."
10. **Organize everything.** "It'll be confusing if things need to be changed or removed and they don't look like all the other code."
    *Overrode:* skipping the modules that a later pass deletes.
11. **Whole passes, never half-done.** "We're changing the entire state one pass at a time on different things. We're not just doing stuff half-done in one pass."
12. **Whole-structure refactors fail when done in one go.** Refactoring the entire structure at once has not been done successfully by any model. Later refactors go bottom-up, one folder at a time (`process/planning/2026-12-14-core-architecture-refactor/NOTE-2026-12-16-attempt-closed-bottom-up-next.md`).

## How the cards are made

13. **Pass by pass, by a repeatable written process.** "All of it up front is too much … You need a repeating process to turn each pass into sprint cards, and that needs to be written down and repeatable."
14. **A checklist that a person works through.** "This is a checklist that somebody does … it's not a script." "There's no way a deterministic script could do any of this … In order to put the text in the sprint cards, the text must already be written … It'd be a category error to even attempt to do that or to mention a script."
15. **A review limited to correctness.** "The reviewer is not allowed to change anything or change the direction or return us to averageness. It's simply: are all the references in here correct? And was any example of each of these problems in each pass missed?"
16. **Who does what.** A second supervisor, on a model of equal or higher capability, writes the cards for a pass; the reviewing supervisor reviews them.
17. **Nothing starts without approval.** "Not 'then you dispatch,' 'then you stop.' Nothing starts without my approval."
18. **The card writer reads the whole kit.** "It needs the full SDD kit." The card writer reads all of `sdd-kit-3/`, except `_prior-2026-10-29/`.

18a. **No helper agents.** "They cannot spin up helper agents. You cannot guarantee what those agents know." A card-writing supervisor starts no agent of any kind. *Overrode:* splitting a pass among subagents the supervisor started itself.
18b. **A wrong process gives a wrong result.** "If the process is done incorrectly, the final result will be incorrect. We cannot do this again." A deck built with scripts, cut-short reading or lowered checks is deleted, not repaired. *Overrode:* keeping and patching a deck made the wrong way.

## Settled by the Architect

19. **sdd-kit-3 is the working kit.** "sdd kit 3 is still main for now. k2 was an experiment."
20. **No open questions.** "There should be no open questions." A choice inside a pass is settled on the grounds of sdd-kit-3, substrate's direction and named best practice, and is recorded in the deck. The Architect decides only what those grounds cannot.
21. **A topology is a named class built from composed parts** (comment 31). `class SessionTopology(Topology)` takes typed parameters and holds every part. A consumer subclasses only the topology; every part is an instance of a class substrate ships. `TopologyBuilder` is removed. The Architect: "Yes, this makes sense."

## The process itself

22. **What the process is.** An autoregressive model is a fixed, stateless function from a context to a distribution over the next text. Each call's output becomes part of the next call's context, so the work traces a path through that space, one snapshot per call.
23. **What the result is.** The result is the Architect's words wherever they speak, and elsewhere the default at the point the path has reached.
24. **What these directions are for.** Today's corrections were the inputs that moved that point. Read first, this document puts a new session at the point those corrections reached.

## The layout

26. **The root holds the parts, as packages, and nothing else.** "Substrate's root should show Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy and the run record … AND NOTHING ELSE." "Piling BS at root is failure." Every part is a package. The form follows `standards/python-form.md` as applied in `FORM-substrate.md`: the library's errors in one `exceptions.py`, shared helpers in `utils.py`, no catch-all such as `names.py` or `limits.py`. The layout is the established one, looked up, not invented: "its not something to find out … hundreds of books, millions of engineers … have already defined and solved all these problems." (2026-12-17)
   *Overrode:* one file per part, and root modules named for kinds of code (pass-1 cards 001–006, 049, 125–128).

## Annotations, and the tests that close a pass (2026-12-19)

27. **No annotation writes code out of sight.** "We can't have these annotations … We need the real code in there … It's just hiding everything. It makes people think that this is the constructor." "The code doesn't say what it is anymore. And that's simply not appropriate." A class shows its own `__init__`. Passes 4 to 6 write no new `@dataclass`. The ones that stand come out after all the passes: "the data class refactor could just be a separate thing after the fact."
    *Overrode:* `@dataclass` as standard Python.
28. **A pass closes on every test, the app's own included.** "If you're trying to ensure that Substrate UI keeps working, you need to run all the Substrate UI tests." They run once, on the finished code, after every known fault is mended: "Why are you running all the tests without fixing everything?"
    *Overrode:* closing pass 3 on the Python suites alone, with the app's tests listed as not run.
29. **A failing test is taken as right until the code is shown right.** "We found a bug that needs to be fixed, not a test that needs to be fixed." "It's usually the test that's right and the code that's wrong." Who or what caused a fault does not matter; it is mended in the pass that finds it.
    *Overrode:* reporting a failure as older than the pass and leaving it.

## Software engineering best practice

25. **Software engineering best practice governs the work, unless a direction says otherwise.** A change is checked by what it touches: the tests that cover it, lint and type-check on the files it changes. The full suite, the project-wide gates and the slow checks run at integration points, once per chunk and once per pass, not on every change (the commit build and later stages of continuous integration). Work is not repeated to check itself: execution, card by card with its own checks, is the test of a card. A mechanical change that tools make whole is not inflated into many hand-made pieces. Every engineering choice (layout, placement, naming, checks, process) is a lookup of the established answer, never reasoned out from the directions; where the established answer exists, inventing another is the failure. A wrong target is corrected at its source, never compensated for with added process.
   *Overrode:* every card running every project-wide check and regenerating every run record; a "dry run" that carried out the whole deck to check it.
