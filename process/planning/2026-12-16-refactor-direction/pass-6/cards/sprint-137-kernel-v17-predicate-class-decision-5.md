---
id: 137
status: pending
phase: 6
pass_kind: docs
---

# Sprint 137 — kernel v17 Predicate class, decision 5

## scope

`docs/specs/kernel_spec/v17.md` decision 5 and §5 Predicate describe the `Predicate` class (`predicate/predicate.py`), not bare host-language callables as the public form.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `src/substrate/predicate/predicate.py`
- `src/substrate/trigger/trigger.py`, `when` default
- `docs/specs/kernel_spec/v17.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- files under `context_files`

### Invariants

- Only `docs/specs/kernel_spec/v17.md` changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/kernel_spec/v17.md`

### Edits

1. **§5 Predicate** opening paragraph (lines 370–376). Old:

```markdown
### 5. Predicate

A cheap deterministic gate over Views and events, expressed as a
host-language callable. Predicates run on every relevant bus append,
so they must be O(1) or near it. Expensive semantic checks are
Producers that emit typed events; Predicates gate on those events.
```

New:

```markdown
### 5. Predicate

A cheap deterministic gate over Views and events, expressed as a
`Predicate` object: a frozen wrapper around one callable `rule(context) -> bool`
that may combine with `&`, `|`, and `~`. Triggers default `when` to
`always`, a `Predicate` that is constantly true. Predicates run on every
relevant bus append, so they must be O(1) or near it. Expensive semantic
checks are Producers that emit typed events; Predicates gate on those events.
A bare callable remains accepted where a Trigger still allows it, but the
declared form is `Predicate`.
```

2. **Decisions made, item 5** (lines 1011–1013). Old:

```markdown
5. **Predicate language.** Host-language callables. O(1) or near-O(1)
   budget enforced by the runtime; violations are recorded as
   `PredicateQuarantined` events on the log.
```

New:

```markdown
5. **Predicate language.** The `Predicate` class wrapping a callable rule
   (O(1) or near-O(1) work per call). Budget enforcement is unchanged;
   violations are recorded as `PredicateQuarantined` events on the log.
```

### Content assertions

- `git grep -n 'Host-language callable' docs/specs/kernel_spec/v17.md` exits 1
- `git grep -n 'Predicate class wrapping' docs/specs/kernel_spec/v17.md` exits 0
- `git grep -n 'frozen wrapper around one callable' docs/specs/kernel_spec/v17.md` exits 0

### Command exit codes

- none (Markdown only)

## observation contract

- omitted

## done criteria

Kernel decision 5 and §5 match `substrate.Predicate` and pass-6 removal of the callable-only alias from specs.

## notes

Uses `predicate.predicate.Predicate`, `trigger.trigger.always` (rule 12).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context includes `predicate.py` and `trigger.py`.
- [x] Signal contract: none — behavior-preserving.
- [x] Gradable assertions.
- [x] One file, one concept.