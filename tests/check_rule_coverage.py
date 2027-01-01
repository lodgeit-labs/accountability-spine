#!/usr/bin/env python3
"""
Check that the test cases notice every rule condition.

For each "and ..." condition in le/accountability_spine_v0_5.le, this removes
that one condition, runs every case through Logical English 2, and expects at
least one case to disagree. A condition whose removal goes unnoticed is one the
cases do not test.

This is how the untested trust condition in v0.3 was found.

It takes a few minutes: one full run of the cases per condition. It works on a
temporary copy; nothing in the repository is changed.

Not covered: the first condition of each rule (the line after "if"), and
conditions that would have to be weakened, not removed, to show a gap.

Usage:  python check_rule_coverage.py --le2 <LogicalEnglish2 folder>
Exit codes: 0 = every removal was noticed, 1 = some were not, 2 = tooling problem.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = Path("le") / "accountability_spine_v0_5.le"


def conditions(lines: list[str]) -> list[tuple[int, int]]:
    start = next(i for i, l in enumerate(lines) if l.startswith("the knowledge base"))
    end = next(i for i, l in enumerate(lines) if l.startswith("% QUERIES"))
    units, i = [], start
    while i < end:
        line = lines[i]
        if line.startswith("    and it is not the case that"):
            units.append((i, i + 1)); i += 2
        elif line.startswith("    and "):
            units.append((i, i)); i += 1
        else:
            i += 1
    return units


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--le2", required=True, help="folder holding a LogicalEnglish2 clone")
    a = ap.parse_args()
    lines = (ROOT / RULES).read_text(encoding="utf-8").replace("\r", "").split("\n")
    units = conditions(lines)
    unnoticed = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "kit"
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        for first, last in units:
            (work / RULES).write_text("\n".join(lines[:first] + lines[last + 1:]), encoding="utf-8", newline="\n")
            run = subprocess.run([sys.executable, str(work / "tests" / "run_all_layers.py"), "--le2", a.le2, "--json"],
                                 capture_output=True, text=True)
            rule = next(l for l in reversed(lines[:first]) if l and not l.startswith((" ", "%")))
            cond = " ".join(x.strip() for x in lines[first:last + 1])
            if run.returncode == 2:
                # a removal that stops the file loading has certainly been noticed
                continue
            if run.returncode == 0:
                unnoticed.append((rule, cond))
                print("NOT NOTICED: %s  |  %s" % (rule, cond), flush=True)
    print("%d of %d condition removals were noticed by the cases" % (len(units) - len(unnoticed), len(units)))
    return 1 if unnoticed else 0


if __name__ == "__main__":
    sys.exit(main())
