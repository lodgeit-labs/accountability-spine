#!/usr/bin/env python3
"""
Chain timing test (v0.7): 12 links through the mirror in under 2 seconds.

Builds one case with 13 reports in a chain (report_r1 is the root; report_r2
rests on report_r1 with a locked result, and so on to report_r13), each with
one material claim and complete evidence. Runs tests/mirror_v0_7.pl and checks
that every report is assessed and the whole run takes under 2 seconds.

Usage:  python check_chain_timing.py
Exit codes: 0 = under the limit and answers agree, 1 = too slow or wrong,
            2 = tooling problem.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIRROR = HERE / "mirror_v0_7.pl"
LINKS = 12          # number of locked rests-on links in the chain
LIMIT_SECONDS = 2.0


def q(v: str) -> str:
    return "'" + v.replace("'", "\\'") + "'"


def build_facts() -> list[list[str]]:
    facts: list[list[str]] = []
    for p in ("alice", "bob", "carol"):
        facts.append(["person", p])
    for a in ("prep_agent", "ingestor"):
        facts.append(["agent", a])
    n_reports = LINKS + 1
    for i in range(1, n_reports + 1):
        r = "report_r%d" % i
        c = "claim_c%d" % i
        e = "evidence_e%d" % i
        facts.append(["under_assessment", r])
        facts.append(["contains", r, c])
        facts.append(["material", c])
        facts.append(["prepared", "prep_agent", c])
        facts.append(["responsible", "alice", c])
        facts.append(["arrival_level", c, "1"])
        facts.append(["reading_level", c, "2"])
        facts.append(["linked", e, c])
        facts.append(["valid", e])
        facts.append(["source", e, "xero"])
        facts.append(["timestamp", e, "2026-12-04T09:00:00Z"])
        facts.append(["generated_by", e, "ingestor"])
        facts.append(["judged_by", "bob", c])
        facts.append(["checked_by", "carol", c])
        facts.append(["authorised_to_check", "carol", c])
        facts.append(["signed_off", "alice", r])
        facts.append(["assurance_completed", r])
        if i > 1:
            facts.append(["rests_on_locked", r, "report_r%d" % (i - 1),
                          "accountable", "second_check", "yes", "lock_%03d" % i])
    for res in ("second_check", "single_hand", "unchecked_judgements"):
        facts.append(["practice_accepts", res])
    facts.append(["checking_setting_set_by", "alice"])
    return facts


def pl_facts(facts: list[list[str]]) -> str:
    out = []
    for f in facts:
        args = ",".join(a if a.isdigit() else q(a) for a in f[1:])
        out.append("%s(%s)" % (f[0], args))
    return ", ".join(out)


def main() -> int:
    swipl = shutil.which("swipl")
    if not swipl:
        print("swipl not found on PATH", file=sys.stderr)
        return 2
    facts = build_facts()
    case_file = "case('chain_of_%d_links', [%s]).\n" % (LINKS, pl_facts(facts))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "chain.pl"
        path.write_text(case_file, encoding="utf-8")
        goal = "run('%s')" % path.as_posix()
        # warm the Prolog process once so interpreter start-up is not counted
        subprocess.run([swipl, "-q", "-l", str(MIRROR), "-g", "true", "-t", "halt"],
                       capture_output=True, text=True)
        t0 = time.perf_counter()
        done = subprocess.run([swipl, "-q", "-l", str(MIRROR), "-g", goal, "-t", "halt"],
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
        elapsed = time.perf_counter() - t0
    if done.returncode != 0 or "ANS\t" not in done.stdout:
        print("mirror failed\nSTDOUT:\n%s\nSTDERR:\n%s" % (done.stdout[-2000:], done.stderr[-2000:]), file=sys.stderr)
        return 2
    if done.stderr.strip():
        print("mirror printed warnings or errors:\n" + done.stderr[-2000:], file=sys.stderr)
        return 2
    # every report must come out accountable and trustworthy
    reported = [ln for ln in done.stdout.splitlines() if ln.startswith("ANS\t")]
    want = ["report_r%d" % i for i in range(1, LINKS + 2)]
    eff = next((ln for ln in reported if ln.split("\t")[2] == "check_accountability_effective"), "")
    trust = next((ln for ln in reported if ln.split("\t")[2] == "check_trustworthy"), "")
    ok = all(("[%s,accountable]" % r) in eff for r in want) and all(("[%s]" % r) in trust for r in want)
    print("chain of %d links: %.3f s (limit %.1f s) - %s" % (LINKS, elapsed, LIMIT_SECONDS, "ok" if ok else "WRONG ANSWERS"))
    return 0 if ok and elapsed < LIMIT_SECONDS else 1


if __name__ == "__main__":
    sys.exit(main())
