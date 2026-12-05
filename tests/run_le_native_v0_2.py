#!/usr/bin/env python3
"""
LE-native equivalence check for the Accountability Spine v0.2.

What it does
------------
1. Reads accountability_spine_v0_2.le (rules, 10 scenarios, 3 queries).
2. Builds a temporary copy with 10 extra scenarios, one per counterfactual in
   accountability_counterfactual_seeds_v0_1.json (the happy path with facts
   retracted/asserted).
3. Loads that file in the public LogicalEnglish engine (SWI-Prolog) and asks all
   3 queries of all 20 scenarios.
4. Compares every answer with the SWI-Prolog mirror results in
   mirror_expected_results.json.

Unlike run_accountability_counterfactuals.py, this DOES parse and execute the
Logical English source itself.

Naming note: in the .le file constants are written as words ("report r1",
"claim c1"); the mirror writes report_r1, claim_c1. The comparison treats a
space and an underscore in a constant as the same.

Usage
-----
python run_le_native_v0_2.py --engine <path to LogicalEnglish clone> [--json]

Exit codes: 0 = all 20 match, 1 = mismatch, 2 = tooling problem.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LE_FILE = HERE.parent / "le" / "accountability_spine_v0_2.le"
SEEDS = HERE / "accountability_counterfactual_seeds_v0_1.json"
HARNESS = HERE / "harness.pl"
BASE = "tc1_happy_path"
ISO_TS = "'2026-12-04T09:00:00Z'"
LE_TS = "timestamp_20261204_090000_z"


def read_json(path: Path):
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-16"):
        try:
            return json.loads(raw.decode(enc))
        except (UnicodeError, json.JSONDecodeError):
            continue
    raise RuntimeError(f"cannot parse {path}")


def le_fact(text: str) -> str:
    """Seed fact -> the wording used in the v0.2 scenarios."""
    return text.strip().replace(ISO_TS, LE_TS).replace("_", " ")


def scenario_facts(src: str, name: str) -> list[str]:
    m = re.search(rf"^scenario {re.escape(name)} is:\n((?:    .*\n)+)", src, re.M)
    if not m:
        raise RuntimeError(f"scenario {name} not found")
    return [ln.strip() for ln in m.group(1).splitlines()]


def build_test_file(src: str, seeds: dict) -> str:
    base = scenario_facts(src, BASE)
    blocks = []
    for mut in seeds["counterfactual_mutations"]:
        facts = list(base)
        for f in mut["retract_facts"]:
            f = le_fact(f)
            if f not in facts:
                raise RuntimeError(f"{mut['mutation_id']}: fact to retract not in base: {f}")
            facts.remove(f)
        facts += [le_fact(f) for f in mut["assert_facts"]]
        blocks.append(f"scenario {mut['mutation_id']} is:\n" + "".join(f"    {f}\n" for f in facts))
    marker = "query check_accountable is:"
    if marker not in src:
        raise RuntimeError("query section not found")
    return src.replace(marker, "\n".join(blocks) + "\n" + marker, 1)


def norm(atom: str) -> str:
    return atom.strip().strip("'").replace(" ", "_")


def parse_answers(term: str) -> list[list[str]]:
    return [[norm(a) for a in args.split(",")] for args in re.findall(r"\w+\(([^()]*)\)", term)]


def run_engine(engine: Path, le_path: Path) -> dict:
    swipl = shutil.which("swipl")
    if not swipl:
        raise RuntimeError("swipl not found on PATH")
    if not (engine / "le_cli.pl").exists():
        raise RuntimeError(f"{engine} is not a LogicalEnglish clone (le_cli.pl missing)")
    goal = "run('%s')" % le_path.as_posix()
    done = subprocess.run([swipl, "-q", "-l", str(HARNESS), "-g", goal, "-t", "halt"],
                          cwd=engine, capture_output=True, text=True, encoding="utf-8")
    if "LOAD OK" not in done.stdout:
        raise RuntimeError("LE file did not load\nSTDOUT:\n%s\nSTDERR:\n%s" % (done.stdout, done.stderr))
    out: dict = {}
    for line in done.stdout.splitlines():
        if line.startswith("ANS\t"):
            _, sc, q, term = line.split("\t", 3)
            if term.startswith("error(") or term == "QUERY_FAILED":
                raise RuntimeError(f"query error in {sc}/{q}: {term}")
            out.setdefault(sc, {})[q] = parse_answers(term)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True, help="folder holding the LogicalEnglish clone")
    ap.add_argument("--mirror", default=None, help="mirror report (default mirror_expected_results.json)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--keep", action="store_true", help="keep the generated 20-scenario .le file next to this script")
    a = ap.parse_args()
    try:
        mirror_path = Path(a.mirror) if a.mirror else next(
            p for p in (HERE / "mirror_expected_results.json", HERE / "RUN_REPORT.json") if p.exists())
        mirror = read_json(mirror_path)
        # the engine needs Unix line endings
        src = LE_FILE.read_text(encoding="utf-8").replace("\r", "")
        test_src = build_test_file(src, read_json(SEEDS))
        with tempfile.TemporaryDirectory() as tmp:
            target = (HERE if a.keep else Path(tmp)) / "accountability_spine_v0_2_with_counterfactuals.le"
            target.write_text(test_src, encoding="utf-8", newline="\n")
            native = run_engine(Path(a.engine).resolve(), target)
    except (RuntimeError, StopIteration, OSError) as e:
        print(f"TOOLING ERROR: {e}", file=sys.stderr)
        return 2

    checks = []
    for c in mirror["checks"]:
        exp = c["result"]
        got = native.get(c["id"])
        if got is None:
            checks.append({"id": c["id"], "kind": c["kind"], "match": False, "note": "scenario missing from LE run"})
            continue
        le = {"accountable": sorted(x[0] for x in got.get("check_accountable", [])),
              "trustworthy": sorted(x[0] for x in got.get("check_trustworthy", [])),
              "failures": sorted(got.get("check_failure_reasons", []))}
        want = {"accountable": sorted(exp["accountable"]), "trustworthy": sorted(exp["trustworthy"]),
                "failures": sorted(exp["failures"])}
        checks.append({"id": c["id"], "kind": c["kind"], "match": le == want, "le_native": le, "mirror": want})
    ok = bool(checks) and all(c["match"] for c in checks)
    report = {"status": "matched" if ok else "mismatch", "mirror_report": mirror_path.name,
              "matched": sum(c["match"] for c in checks), "total": len(checks), "checks": checks}
    if a.json:
        print(json.dumps(report, indent=2))
    else:
        for c in checks:
            print(("MATCH    " if c["match"] else "MISMATCH ") + c["id"])
        print(f"{report['matched']} of {report['total']} match the mirror ({mirror_path.name})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
