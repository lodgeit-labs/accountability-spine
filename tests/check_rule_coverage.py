#!/usr/bin/env python3
"""
Check that the test cases notice every rule condition.

For each "and ..." condition in le/accountability_spine_v0_7.le, this removes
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
import concurrent.futures
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = Path("le") / "accountability_spine_v0_7.le"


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


TIMEOUT_SECONDS = 180


def check_one(args):
    index, first, last, le2, text = args
    lines = text.split("\n")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "kit"
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        (work / RULES).write_text("\n".join(lines[:first] + lines[last + 1:]), encoding="utf-8", newline="\n")
        # start a NEW process group so a timeout can stop the swipl children too
        proc = subprocess.Popen([sys.executable, str(work / "tests" / "run_all_layers.py"), "--le2", le2, "--no-data-mirror", "--json"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        try:
            proc.communicate(timeout=TIMEOUT_SECONDS)
            rc = proc.returncode
        except subprocess.TimeoutExpired:
            # removing the condition made the engine too slow to finish: that removal is noticed
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            rc = 3
    return index, rc, first, last


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--le2", required=True, help="folder holding a LogicalEnglish2 clone")
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 1))
    a = ap.parse_args()
    text = (ROOT / RULES).read_text(encoding="utf-8").replace("\r", "")
    lines = text.split("\n")
    units = conditions(lines)
    unnoticed = []
    timeouts = []
    errors = []
    jobs = [(i, first, last, a.le2, text) for i, (first, last) in enumerate(units)]
    done = 0
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.jobs) as ex:
        for index, rc, first, last in ex.map(check_one, jobs):
            done += 1
            rule = next(l for l in reversed(lines[:first]) if l and not l.startswith((" ", "%")))
            cond = " ".join(x.strip() for x in lines[first:last + 1])
            if rc == 2:
                errors.append((rule, cond))
                print("TOOLING ERROR on removal: %s  |  %s" % (rule, cond), flush=True)
            elif rc == 3:
                # a timed-out removal is NOT counted as noticed; it is reported separately
                timeouts.append((rule, cond))
                print("TIMEOUT (not noticed): %s  |  %s" % (rule, cond), flush=True)
            elif rc == 0:
                unnoticed.append((rule, cond))
                print("NOT NOTICED: %s  |  %s" % (rule, cond), flush=True)
            if done % 10 == 0:
                print("progress: %d of %d removals finished" % (done, len(units)), flush=True)
    print("%d of %d condition removals were noticed by the cases; %d unnoticed; %d timed out; %d tooling errors"
          % (len(units) - len(unnoticed) - len(timeouts) - len(errors), len(units), len(unnoticed), len(timeouts), len(errors)))
    return 1 if (unnoticed or timeouts or errors) else 0


if __name__ == "__main__":
    sys.exit(main())
