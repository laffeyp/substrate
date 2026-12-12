# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Prove a record regeneration moved only the allowed field.

Building blocks B9 moved the emitted-signal stamp `RunStarted.config.vocab_version` from 0.4 to
0.8. After `scripts/gen_topology_records.py` rewrites the committed `ci_mode` records, this script
compares each working-tree record with its form at `--base` (default `HEAD`, read through
`git show`) and fails unless the only difference is that stamp:

  * both records have the same frame count, and every frame the same `seq`, `kind`, `schema`
    and producer kind;
  * at seq 0 the `topology` and `baseline` are equal, the payload has the same keys (so no
    `previous_run_id` on a first run), and `config` is equal except `vocab_version`, which reads
    `0.4` in the base record and `0.8` in the new one;
  * `all_divergences` (run_id, instance ULIDs, `t` and error reprs excluded, as the golden
    master excludes them) reports exactly one difference, at seq 0, in the `config` field.

A fresh run mints a new run_id, new instance ULIDs and new `t` values, so the byte-level frame
text and CRCs cannot be equal; the comparator above is the equivalence the golden master uses.

Usage: `.venv/bin/python scripts/diff_regenerated_records.py [--base REV]`. Exit 0 when every
record differs only by the stamp; 1 otherwise.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from substrate.kernel.log.record_reader import read_record
from substrate.record_views.divergence import all_divergences
from substrate.kernel.kinds import RUN_STARTED
from substrate import topologies as bundled

REPO = Path(__file__).resolve().parent.parent
OLD_STAMP = "0.4"
NEW_STAMP = "0.8"


def _base_copy(record: Path, base: str, into: Path) -> Path:
    """The record's files as committed at `base`, written under `into`."""
    rel = record.relative_to(REPO)
    listing = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", base, "--", str(rel)],
        cwd=REPO,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    if not listing:
        raise SystemExit(f"{rel}: not present at {base}")
    for name in listing:
        data = subprocess.run(
            ["git", "show", f"{base}:{name}"], cwd=REPO, check=True, capture_output=True
        ).stdout
        target = into / Path(name).relative_to(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return into


def _check(
    name: str, old: list[dict[str, Any]], new: list[dict[str, Any]], old_root: Path, new_root: Path
) -> list[str]:
    problems: list[str] = []
    if len(old) != len(new):
        return [f"frame count {len(old)} -> {len(new)}"]
    for a, b in zip(old, new, strict=True):
        for key in ("seq", "kind", "schema"):
            if a.get(key) != b.get(key):
                problems.append(f"seq {a.get('seq')}: {key} {a.get(key)!r} -> {b.get(key)!r}")
        pa, pb = a.get("producer"), b.get("producer")
        if (pa or {}).get("kind") != (pb or {}).get("kind"):
            problems.append(f"seq {a.get('seq')}: producer kind moved")
    pa, pb = old[0]["payload"], new[0]["payload"]
    if old[0]["kind"] != RUN_STARTED:
        problems.append("seq 0 is not RunStarted")
        return problems
    for key in ("topology", "baseline"):
        if pa.get(key) != pb.get(key):
            problems.append(f"seq 0 {key} differs")
    config_a, config_b = dict(pa["config"]), dict(pb["config"])
    stamps = (config_a.pop("vocab_version", None), config_b.pop("vocab_version", None))
    if stamps != (OLD_STAMP, NEW_STAMP):
        problems.append(f"vocab_version {stamps[0]!r} -> {stamps[1]!r}")
    if config_a != config_b:
        problems.append("config differs beyond vocab_version")
    if set(pa) != set(pb):
        problems.append(f"seq 0 payload keys {sorted(pa)} -> {sorted(pb)}")
    diffs = all_divergences(new_root, old_root, {})
    if [(d.seq, d.field.split(".")[0]) for d in diffs] != [(0, "config")]:
        problems.append("comparator: " + repr([(d.seq, d.field) for d in diffs]))
    return problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="HEAD")
    base = parser.parse_args().base
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name in sorted([*bundled.names(), "daily", "session"]):
            new_root = bundled.record_path(name)
            old_root = _base_copy(new_root, base, Path(tmp) / name)
            old = list(read_record(old_root))
            new = list(read_record(new_root))
            problems = _check(name, old, new, old_root, new_root)
            print(
                f"{'FAIL' if problems else 'ok  '} {name}: {len(new)} frames"
                + "".join(f"\n      {p}" for p in problems)
            )
            failed += bool(problems)
    total = len(bundled.names()) + 2
    print(f"{total - failed} of {total} records differ only by the vocab_version stamp")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
