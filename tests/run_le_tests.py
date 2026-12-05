#!/usr/bin/env python3
"""
Run the Accountability Spine rules in a Logical English engine and check every
answer against the expected results.

Works with either engine. The kind is detected from the folder you point at:

  Logical English 2 (primary)   https://github.com/LogicalContractsOrg/LogicalEnglish2
  original Logical English      https://github.com/LogicalContracts/LogicalEnglish

What it does
------------
1. Reads le/accountability_spine_v0_3.le (rules, 10 scenarios, 4 queries).
2. Builds a temporary copy with 10 extra scenarios, one per counterfactual in
   accountability_counterfactual_seeds_v0_1.json (the happy path with facts
   retracted or asserted).
3. Loads that file in the engine and asks all 4 queries of all 20 scenarios.
4. Compares every answer with mirror_expected_results.json, the results of the
   independent SWI-Prolog version of the rules.

Notes on the comparison
-----------------------
* Names. The .le file writes constants as words ("report r1"); the mirror
  writes report_r1. A space and an underscore in a constant are treated as the
  same.
* Wording. The seeds file says "is superseded"; the v0.3 rules say "has been
  superseded" (the old wording is also a built-in template in LE2). The runner
  rewrites that one phrase when it builds the counterfactual scenarios.
* Fourth query. The mirror report records three result sets (accountable,
  trustworthy, failure witnesses). The expected answer for "which report fails
  accountability" is derived from the third: the reports that have at least
  one failure witness. Every claim in these fixtures is material, so that is
  the same set the rule defines.
* Unknowns (LE2 only). An answer that depends on an unknown counts as a
  mismatch.

Usage
-----
python run_le_tests.py --engine <path to an engine clone> [--json] [--keep]

Exit codes: 0 = all 20 match, 1 = mismatch, 2 = tooling problem.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LE_FILE = HERE.parent / "le" / "accountability_spine_v0_3.le"
SEEDS = HERE / "accountability_counterfactual_seeds_v0_1.json"
MIRROR = HERE / "mirror_expected_results.json"
BASE = "tc1_happy_path"
ISO_TS = "'2026-12-04T09:00:00Z'"
LE_TS = "timestamp_20261204_090000_z"
QUERIES = ["check_accountable", "check_trustworthy", "check_failure_reasons", "check_failed_reports"]
# Words of each query's template. In an LE2 answer, the other items are the arguments.
TEMPLATE_WORDS = {
    "check_accountable": {"is", "an", "accountable", "report"},
    "check_trustworthy": {"is", "trustworthy"},
    "check_failure_reasons": {"fails", "accountability", "on", "with", "reason"},
    "check_failed_reports": {"fails", "accountability"},
}


def read_json(path: Path):
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-16"):
        try:
            return json.loads(raw.decode(enc))
        except (UnicodeError, json.JSONDecodeError):
            continue
    raise RuntimeError(f"cannot parse {path}")


def le_fact(text: str) -> str:
    """Seed fact -> the wording used in the v0.3 scenarios."""
    text = text.strip().replace(ISO_TS, LE_TS).replace("_", " ")
    return re.sub(r" is superseded\.$", " has been superseded.", text)


def scenario_names(src: str) -> list[str]:
    return re.findall(r"^scenario (\w+) is:", src, re.M)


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


def parse_classic(term: str, query: str) -> list[list[str]]:
    # [pred('report r1','claim c1',reason), ...]
    return [[norm(a) for a in args.split(",")] for args in re.findall(r"\w+\(([^()]*)\)", term)]


def parse_le2(term: str, query: str) -> list[list[str]]:
    # [['report r1',fails,accountability,...]-[unknowns], ...]
    rows = []
    for answer, unknowns in re.findall(r"\[([^\[\]]*)\]-\[(.*?)\](?=,\[|\]$)", term):
        if unknowns.strip():
            raise RuntimeError(f"{query}: answer depends on unknowns: {unknowns}")
        items = [norm(x) for x in answer.split(",")]
        rows.append([x for x in items if x not in TEMPLATE_WORDS[query]])
    return rows


def detect_engine(engine: Path) -> str:
    if (engine / "le_kbs.pl").exists():
        return "le2"
    if (engine / "le_cli.pl").exists():
        return "classic"
    raise RuntimeError(f"{engine} is neither a LogicalEnglish2 nor a LogicalEnglish clone")


def engine_commit(engine: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(engine), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def run_engine(kind: str, engine: Path, le_path: Path, scenarios: list[str]) -> dict:
    swipl = shutil.which("swipl")
    if not swipl:
        raise RuntimeError("swipl not found on PATH")
    env = dict(os.environ)
    if kind == "le2":
        goal = "run('%s',[%s],[%s])" % (le_path.as_posix(), ",".join(scenarios), ",".join(QUERIES))
        cmd = [swipl, "-q", "-p", "le2=" + engine.as_posix(), "-l", str(HERE / "harness_le2.pl"),
               "-g", goal, "-t", "halt"]
        if os.name != "nt":
            # LE2's sources are UTF-8; SWI-Prolog needs a UTF-8 locale to read them.
            env["LANG"] = env["LC_ALL"] = "C.UTF-8"
        parse = parse_le2
    else:
        goal = "run('%s')" % le_path.as_posix()
        cmd = [swipl, "-q", "-l", str(HERE / "harness_classic.pl"), "-g", goal, "-t", "halt"]
        parse = parse_classic
    done = subprocess.run(cmd, cwd=engine, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env)
    text = done.stdout + "\n" + done.stderr
    if "LOAD OK" not in text:
        raise RuntimeError("LE file did not load\nSTDOUT:\n%s\nSTDERR:\n%s" % (done.stdout, done.stderr))
    out: dict = {}
    for line in text.splitlines():
        if line.startswith("ANS\t"):
            _, sc, q, term = line.split("\t", 3)
            if term.startswith("error(") or term == "QUERY_FAILED":
                raise RuntimeError(f"query error in {sc}/{q}: {term}")
            out.setdefault(sc, {})[q] = parse(term, q)
    warnings = sorted({ln.strip() for ln in text.splitlines() if ln.startswith("Warning: LE ")})
    return {"answers": out, "warnings": warnings}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True, help="folder holding a LogicalEnglish2 or LogicalEnglish clone")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--keep", action="store_true", help="keep the generated 20-scenario .le file next to this script")
    a = ap.parse_args()
    try:
        engine = Path(a.engine).resolve()
        kind = detect_engine(engine)
        mirror = read_json(MIRROR)
        # the original engine needs Unix line endings
        src = LE_FILE.read_text(encoding="utf-8").replace("\r", "")
        test_src = build_test_file(src, read_json(SEEDS))
        with tempfile.TemporaryDirectory() as tmp:
            target = (HERE if a.keep else Path(tmp)) / "accountability_spine_v0_3_with_counterfactuals.le"
            target.write_text(test_src, encoding="utf-8", newline="\n")
            run = run_engine(kind, engine, target, scenario_names(test_src))
    except (RuntimeError, OSError) as e:
        print(f"TOOLING ERROR: {e}", file=sys.stderr)
        return 2

    native = run["answers"]
    checks = []
    for c in mirror["checks"]:
        exp = c["result"]
        got = native.get(c["id"])
        if got is None or any(q not in got for q in QUERIES):
            checks.append({"id": c["id"], "kind": c["kind"], "match": False, "note": "scenario or query missing from LE run"})
            continue
        le = {"accountable": sorted(x[0] for x in got["check_accountable"]),
              "trustworthy": sorted(x[0] for x in got["check_trustworthy"]),
              "failures": sorted(got["check_failure_reasons"]),
              "failed_reports": sorted(x[0] for x in got["check_failed_reports"])}
        want = {"accountable": sorted(exp["accountable"]), "trustworthy": sorted(exp["trustworthy"]),
                "failures": sorted(exp["failures"]),
                "failed_reports": sorted({f[0] for f in exp["failures"]})}
        checks.append({"id": c["id"], "kind": c["kind"], "match": le == want, "le": le, "expected": want})
    ok = bool(checks) and all(c["match"] for c in checks)
    report = {"status": "matched" if ok else "mismatch", "engine": kind, "engine_commit": engine_commit(engine),
              "le_file": LE_FILE.name, "matched": sum(c["match"] for c in checks), "total": len(checks),
              "engine_warnings": run["warnings"], "checks": checks}
    if a.json:
        print(json.dumps(report, indent=2))
    else:
        for c in checks:
            print(("MATCH    " if c["match"] else "MISMATCH ") + c["id"])
        for w in run["warnings"]:
            print(w)
        print(f"{report['matched']} of {report['total']} match the expected results ({kind} engine)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
