# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import enum
import hashlib
import json
from pathlib import Path
from typing import Any, TypedDict

CODING_ASSAY_KIND = "coding"
SWEBENCH_ASSAY_KIND = "swebench"


class CellSource(enum.StrEnum):
    """Sprint 199 (canonical-home move from `assay/cells.py`, SDD vocabulary-as-contract):
    the closed lexicon naming HOW a cell landed on disk. Str-subclass so the wire form on
    cells.jsonl stays `"run"` / `"salvage"` / `"error"` — reader compatibility with every
    existing row is exact. Pre-Sprint-199 the enum lived in `cells.py` and the new
    `run_suite_with_salvage` loop would have retyped the same string literals — the SDD
    Gap 6 shape (2026-08-09 conformance review) recurring under a different filename.
    Moved here because `CellOutcome.source` is its primary consumer; `cells.py` re-exports
    for existing readers of `from .cells import CellSource`.

    - RUN — the topology built + ran, oracle graded; usage/timing measured.
    - SALVAGE — a prior run's record was regraded without new model calls; usage null.
    - ERROR — the cell raised before/around the grade; classifier wrote a typed reason on
      the row. Usage null."""

    RUN = "run"
    SALVAGE = "salvage"
    ERROR = "error"


class Verdict(enum.StrEnum):
    """The three-state grade outcome for one inner run (H-1 ratified 2026-08-10; see
    `docs/DESIGN-2026-08-10-swebench-confirmatory-revert-v3.md` and `process/BLACKBOARD.md`
    ## Decisions 2026-08-10). `PASS` and `FAIL` are the ordinary outcomes — the graded run
    produced a definitive verdict. `NO_VERDICT` is the honest third state — the graded run
    completed with no reliable answer (harness timeout, container crash, docker error, harness
    exception). Names `PASS/FAIL` (not `RESOLVED/NOT_RESOLVED`) because `Result` is the general
    assay contract; the enum reads correctly for every oracle class, not only SWE-bench.

    Silence at any grader layer becomes a typed `NO_VERDICT` at the oracle, so the runner and
    the report can count what happened. The old shape rolled harness silence into `passed=False`;
    the 2026-08-10 postmortem records the cost of that shape (517 silent fails on Verified pass
    1). This enum closes the gap at the vocabulary layer."""

    PASS = "pass"  # noqa: S105 — a verdict word, not a credential
    FAIL = "fail"
    NO_VERDICT = "no_verdict"


# H-3 (ratified 2026-08-10): the closed set of `reason` strings shared by the oracle and the
# runner. Every `NO_VERDICT` verdict carries exactly one of these strings; every runner-side
# cell-level error uses the same lexicon. `pass`/`fail` verdicts carry the empty string.
# One vocabulary, one translation table (design v3 §"The oracle contract"). Verified callers
# import the named constants, not the raw literals — the closed set is checked at the writer
# boundary.
REASON_TIMED_OUT = "timed_out"
REASON_CONTAINER_CRASHED = "container_crashed"
REASON_DOCKER_ERROR = "docker_error"
REASON_HARNESS_ERROR = "harness_error"
REASON_GIT_ERROR = "git_error"
REASON_FIREWALL_VIOLATION = "firewall_violation"
# Design DESIGN-2026-08-11-responder-rate-limit.md §"Closed-set additions":
# a provider (Ollama Cloud tier, OpenAI RPM, Anthropic TPM, ...) rate-limited the
# request. Different from `harness_error` (a harness exception) and from
# `timed_out` (wall-clock exceeded); a rate-limit is a "capacity denied at the
# provider's gate" state. The 2026-08-10 N=300 Lite v2 run had 3337 rows that
# should have carried this reason but landed as no_verdict/harness_error.
REASON_RATE_LIMITED = "rate_limited"


def classify_reason_string(message: str) -> str:
    """Sprint 200a (roadmap v2 S9 close): classify a stringified exception (typically
    `repr(exc).lower()` from a `substrate.ProducerFailed.error` payload or from the
    runner's classifier fallback) into a `_HARNESS_REASONS` value.

    One source of truth for the classifier's string-repr fallback: both the runner's
    `_classify_cell_error` (which classifies Python exceptions the cell raised) and the
    log-projection oracle (which classifies error strings on record events) route their
    string checks through this helper. Prevents drift where the runner grew a new
    substring match and the oracle stayed on the old set.

    Match order matches the runner's fallback: docker/container → docker_error;
    git → git_error; rate-limit-ish → rate_limited; anything else → harness_error.
    The substring matches are known imprecise (a subprocess.CalledProcessError whose
    stderr mentions "docker" for a git error would mis-classify) — the fix is more typed
    raise-sites at the producer boundary, not a smarter regex.
    """
    m = message.lower()
    if "docker" in m or "container" in m:
        return REASON_DOCKER_ERROR
    if "git" in m:
        return REASON_GIT_ERROR
    if "rate" in m and "limit" in m:
        return REASON_RATE_LIMITED
    if "timeout" in m or "timed out" in m:
        return REASON_TIMED_OUT
    return REASON_HARNESS_ERROR


def read_meta(cells_path: Path) -> dict[str, Any]:
    """The provenance sidecar (config fingerprint, models, margin, pass_k, trials) — `{}` for a
    pre-provenance run; the report still reconstructs from defaults (arm structure is in the
    rows)."""
    meta = cells_path.with_suffix(".meta.json")
    return json.loads(meta.read_text()) if meta.exists() else {}


def read_rows(cells_path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in cells_path.read_text().splitlines() if line.strip()]


REPORT_FILE_NAME = "report.json"


class ReportFile(TypedDict):
    """The shape of the report file the research writes beside a cells file: `meta` is the
    provenance sidecar with its `_provenance` verdict added, `report` is the assay Report as
    JSON builtins (the field names of `research.assay.report.Report`, which the package cannot
    import). The daemon serves these two keys, plus the assay's name, from `/api/assay/<name>`."""

    meta: dict[str, Any]
    report: dict[str, Any]


def report_path(cells_path: Path) -> Path:
    """Where a cells file's report lives. One assay to a directory (`<assay>/cells.jsonl`)
    gives `<assay>/report.json`. A directory of several cells files (`<name>.jsonl`, the
    daemon's results directory) gives `<name>.report.json`, because one `report.json` there
    would serve every assay the last report written."""
    if cells_path.stem == "cells":
        return cells_path.with_name(REPORT_FILE_NAME)
    return cells_path.with_suffix(".report.json")


def write_report(cells_path: Path, report: ReportFile) -> Path:
    """Write the report file beside the cells file; returns its path."""
    path = report_path(cells_path)
    path.write_text(json.dumps(report, indent=2))
    return path


def read_report(cells_path: Path) -> ReportFile | None:
    """The report the research wrote beside this cells file, or `None` when there is none."""
    path = report_path(cells_path)
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    return ReportFile(meta=data["meta"], report=data["report"])


def read_cases_sidecar(cells_path: Path) -> list[dict[str, Any]]:
    """The `.cases.json` sidecar the SWE-bench confirmatory runner writes alongside the JSONL
    (gap #7 at research/scripts/assay_swebench_confirmatory.py:177). One entry per prepared Case,
    carrying `case_id`, `instance_id`, `repo`, `base_commit`, `image`, `regression_files`,
    `exclude`, `passed_at_base`. Missing sidecar returns `[]` — `suite_from_meta` then reconstructs
    the case set from the observed cell rows, which is enough for the paired-comparison report even
    without the runner primitives (those are needed only for a re-run, not for scoring)."""
    sidecar = cells_path.with_suffix(".cases.json")
    if not sidecar.exists():
        return []
    data = json.loads(sidecar.read_text())
    if not isinstance(data, list):
        raise ValueError(
            f"{sidecar} malformed: expected a JSON array of case descriptors, got {type(data).__name__}"
        )
    return data


def provenance_status(meta: dict[str, Any], rows: list[dict[str, Any]]) -> str:
    """Is the recorded config trustworthy — or was the (editable) meta sidecar tampered post-hoc to
    manufacture a verdict (the cargo-cult via a loosened margin)?

      - verified: the meta's config_fp matches BOTH a recompute of its own config fields (so the
        margin/ models were not edited) AND the fingerprint stamped on the cells at run time (the
        tamper-evident anchor in the append-only cell log).
      - tampered: a config_fp is present but does NOT match the recompute or the cells — the sidecar
        was changed after the run.
      - unverified: no fingerprint to check (a pre-provenance run); the verdict stands but is
        unanchored."""
    stored = meta.get("config_fp")
    cell_fps = {str(r.get("config_fp")) for r in rows if r.get("config_fp")}
    if not stored and not cell_fps:
        return "unverified"
    config = {k: v for k, v in meta.items() if k not in ("config_fp", "run_id", "_provenance")}
    recomputed = (
        hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:12]
        if config
        else None
    )
    if stored and recomputed is not None and stored != recomputed:
        return "tampered"  # the meta's margin/models were edited but its fingerprint was not
    if stored and cell_fps and cell_fps != {str(stored)}:
        return "tampered"  # the meta disagrees with the per-cell stamps
    if stored and recomputed == stored:
        return "verified"
    return "unverified"
