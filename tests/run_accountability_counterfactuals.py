#!/usr/bin/env python3
"""
Experimental Accountability Spine counterfactual runner.

Purpose
-------
Generate a temporary SWI-Prolog program for the accountability_spine_v0_1
rules and run base/counterfactual checks against the scenario seed facts.

This runner deliberately avoids depending on a Logical English compiler. It is a
SWI-Prolog mirror smoke test of the intended rule semantics, not proof that the
Logical English source parses or behaves identically. Fable's LE-native run remains
the authority for LE syntax and compiler behavior.

Usage
-----
python run_accountability_counterfactuals.py
python run_accountability_counterfactuals.py --keep-prolog
python run_accountability_counterfactuals.py --json

Exit codes
----------
0 = all checks passed
1 = one or more accountability checks failed
2 = tooling/configuration error, such as missing swipl
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parent
SEEDS_PATH = ROOT / "accountability_counterfactual_seeds_v0_1.json"

# Canonical happy-path facts mirrored from accountability_spine_v0_1.le.
BASE_FACT_TEXTS = [
    "report_r1 contains claim_c1.",
    "claim_c1 is material.",
    "alice prepared claim_c1.",
    "alice is responsible for claim_c1.",
    "evidence_e1 is linked to claim_c1.",
    "evidence_e1 is valid.",
    "evidence_e1 has source xero_gl_export_batch_44.",
    "evidence_e1 has timestamp '2026-12-04T09:00:00Z'.",
    "evidence_e1 has system or actor clawdog_ingestor_v1.",
    "bob reviewed claim_c1.",
    "bob is authorized to review claim_c1.",
    "report_r1 has completed required assurance procedures.",
]

SCENARIOS: Dict[str, Sequence[str]] = {
    "tc1_happy_path": BASE_FACT_TEXTS,
    "tc2_missing_evidence": [
        "report_r1 contains claim_c1.",
        "claim_c1 is material.",
        "alice prepared claim_c1.",
        "alice is responsible for claim_c1.",
        "bob reviewed claim_c1.",
        "bob is authorized to review claim_c1.",
    ],
    "tc3_missing_provenance": [
        "report_r1 contains claim_c1.",
        "claim_c1 is material.",
        "alice prepared claim_c1.",
        "alice is responsible for claim_c1.",
        "evidence_e1 is linked to claim_c1.",
        "evidence_e1 is valid.",
        "bob reviewed claim_c1.",
        "bob is authorized to review claim_c1.",
    ],
    "tc4_unauthorized_reviewer": [
        "report_r1 contains claim_c1.",
        "claim_c1 is material.",
        "alice prepared claim_c1.",
        "alice is responsible for claim_c1.",
        "evidence_e1 is linked to claim_c1.",
        "evidence_e1 is valid.",
        "evidence_e1 has source xero_gl_export_batch_44.",
        "evidence_e1 has timestamp '2026-12-04T09:00:00Z'.",
        "evidence_e1 has system or actor clawdog_ingestor_v1.",
        "bob reviewed claim_c1.",
    ],
    "tc5_unresolved_exception": [
        "report_r1 contains claim_c1.",
        "claim_c1 is material.",
        "alice prepared claim_c1.",
        "alice is responsible for claim_c1.",
        "evidence_e1 is linked to claim_c1.",
        "evidence_e1 is valid.",
        "evidence_e1 has source xero_gl_export_batch_44.",
        "evidence_e1 has timestamp '2026-12-04T09:00:00Z'.",
        "evidence_e1 has system or actor clawdog_ingestor_v1.",
        "bob reviewed claim_c1.",
        "bob is authorized to review claim_c1.",
        "claim_c1 has unresolved exception variance_over_threshold_01.",
    ],
    "tc6_self_review_prohibited": [
        "report_r1 contains claim_c1.",
        "claim_c1 is material.",
        "alice prepared claim_c1.",
        "alice is responsible for claim_c1.",
        "evidence_e1 is linked to claim_c1.",
        "evidence_e1 is valid.",
        "evidence_e1 has source xero_gl_export_batch_44.",
        "evidence_e1 has timestamp '2026-12-04T09:00:00Z'.",
        "evidence_e1 has system or actor clawdog_ingestor_v1.",
        "alice reviewed claim_c1.",
        "alice is authorized to review claim_c1.",
    ],
    "tc7_empty_report_anti_vacuity": [
        "alice is authorized to review claim_c1.",
    ],
    "tc8_missing_responsible_actor": [
        "report_r1 contains claim_c1.",
        "claim_c1 is material.",
        "alice prepared claim_c1.",
        "evidence_e1 is linked to claim_c1.",
        "evidence_e1 is valid.",
        "evidence_e1 has source xero_gl_export_batch_44.",
        "evidence_e1 has timestamp '2026-12-04T09:00:00Z'.",
        "evidence_e1 has system or actor clawdog_ingestor_v1.",
        "bob reviewed claim_c1.",
        "bob is authorized to review claim_c1.",
    ],
    "tc9_missing_review": [
        "report_r1 contains claim_c1.",
        "claim_c1 is material.",
        "alice prepared claim_c1.",
        "alice is responsible for claim_c1.",
        "evidence_e1 is linked to claim_c1.",
        "evidence_e1 is valid.",
        "evidence_e1 has source xero_gl_export_batch_44.",
        "evidence_e1 has timestamp '2026-12-04T09:00:00Z'.",
        "evidence_e1 has system or actor clawdog_ingestor_v1.",
    ],
    "tc10_reviewer_conflict_of_interest": [
        "report_r1 contains claim_c1.",
        "claim_c1 is material.",
        "alice prepared claim_c1.",
        "alice is responsible for claim_c1.",
        "evidence_e1 is linked to claim_c1.",
        "evidence_e1 is valid.",
        "evidence_e1 has source xero_gl_export_batch_44.",
        "evidence_e1 has timestamp '2026-12-04T09:00:00Z'.",
        "evidence_e1 has system or actor clawdog_ingestor_v1.",
        "bob reviewed claim_c1.",
        "bob is authorized to review claim_c1.",
        "bob has a conflict of interest on claim_c1.",
    ],
}

BASE_SCENARIO_EXPECTATIONS = {
    "tc1_happy_path": {
        "accountable": True,
        "trustworthy": True,
        "failures": [],
    },
    "tc2_missing_evidence": {
        "accountable": False,
        "trustworthy": False,
        "failures": [("report_r1", "claim_c1", "missing_supporting_evidence")],
    },
    "tc3_missing_provenance": {
        "accountable": False,
        "trustworthy": False,
        "failures": [("report_r1", "claim_c1", "missing_traceable_provenance")],
    },
    "tc4_unauthorized_reviewer": {
        "accountable": False,
        "trustworthy": False,
        "failures": [("report_r1", "claim_c1", "unauthorized_reviewer")],
    },
    "tc5_unresolved_exception": {
        "accountable": False,
        "trustworthy": False,
        "failures": [("report_r1", "claim_c1", "unresolved_exception")],
    },
    "tc6_self_review_prohibited": {
        "accountable": False,
        "trustworthy": False,
        "failures": [("report_r1", "claim_c1", "self_review_prohibited")],
    },
    "tc7_empty_report_anti_vacuity": {
        "accountable": False,
        "trustworthy": False,
        "failures": [],
    },
    "tc8_missing_responsible_actor": {
        "accountable": False,
        "trustworthy": False,
        "failures": [("report_r1", "claim_c1", "missing_responsible_actor")],
    },
    "tc9_missing_review": {
        "accountable": False,
        "trustworthy": False,
        "failures": [("report_r1", "claim_c1", "missing_review")],
    },
    "tc10_reviewer_conflict_of_interest": {
        "accountable": False,
        "trustworthy": False,
        "failures": [("report_r1", "claim_c1", "reviewer_conflict_of_interest")],
    },
}

PREDICATE_MAP = {
    "contains": "contains",
    "is material": "material",
    "prepared": "prepared",
    "is responsible for": "responsible_for",
    "is linked to": "linked_to",
    "is valid": "valid_evidence",
    "is superseded": "superseded",
    "has source": "has_source",
    "has timestamp": "has_timestamp",
    "has system or actor": "has_system_or_actor",
    "reviewed": "reviewed",
    "is authorized to review": "authorized_to_review",
    "has conflict of interest on": "conflict_of_interest",
    "has unresolved exception": "unresolved_exception",
    "has completed required assurance procedures": "completed_assurance",
}

PROLOG_RULES = r"""
:- use_module(library(http/json)).

:- discontiguous contains/2.
:- discontiguous material/1.
:- discontiguous prepared/2.
:- discontiguous responsible_for/2.
:- discontiguous linked_to/2.
:- discontiguous valid_evidence/1.
:- discontiguous superseded/1.
:- discontiguous has_source/2.
:- discontiguous has_timestamp/2.
:- discontiguous has_system_or_actor/2.
:- discontiguous reviewed/2.
:- discontiguous authorized_to_review/2.
:- discontiguous conflict_of_interest/2.
:- discontiguous unresolved_exception/2.
:- discontiguous completed_assurance/1.

traceable_provenance(Evidence) :-
    has_source(Evidence, _Source),
    has_timestamp(Evidence, _Timestamp),
    has_system_or_actor(Evidence, _ActorOrSystem).

valid_support(Evidence, Claim) :-
    linked_to(Evidence, Claim),
    valid_evidence(Evidence),
    \+ superseded(Evidence).

traceable_support(Evidence, Claim) :-
    valid_support(Evidence, Claim),
    traceable_provenance(Evidence).

has_responsible_actor(Claim) :-
    responsible_for(_Actor, Claim).

has_valid_supporting_evidence(Claim) :-
    valid_support(_Evidence, Claim).

has_traceable_supporting_evidence(Claim) :-
    traceable_support(_Evidence, Claim).

may_review(Actor, Claim) :-
    authorized_to_review(Actor, Claim),
    \+ prepared(Actor, Claim),
    \+ conflict_of_interest(Actor, Claim).

has_recorded_review(Claim) :-
    reviewed(_Actor, Claim).

has_valid_independent_review(Claim) :-
    reviewed(Actor, Claim),
    may_review(Actor, Claim).

has_unresolved_exception(Claim) :-
    unresolved_exception(Claim, _Exception).

claim_accountable(Claim) :-
    contains(_Report, Claim),
    has_responsible_actor(Claim),
    has_traceable_supporting_evidence(Claim),
    has_valid_independent_review(Claim),
    \+ has_unresolved_exception(Claim).

claim_failure(Claim, missing_responsible_actor) :-
    contains(_Report, Claim),
    material(Claim),
    \+ has_responsible_actor(Claim).

claim_failure(Claim, missing_supporting_evidence) :-
    contains(_Report, Claim),
    material(Claim),
    \+ has_valid_supporting_evidence(Claim).

claim_failure(Claim, missing_traceable_provenance) :-
    contains(_Report, Claim),
    material(Claim),
    has_valid_supporting_evidence(Claim),
    \+ has_traceable_supporting_evidence(Claim).

claim_failure(Claim, missing_review) :-
    contains(_Report, Claim),
    material(Claim),
    \+ has_recorded_review(Claim).

claim_failure(Claim, unauthorized_reviewer) :-
    contains(_Report, Claim),
    material(Claim),
    reviewed(Actor, Claim),
    \+ authorized_to_review(Actor, Claim),
    \+ has_valid_independent_review(Claim).

claim_failure(Claim, self_review_prohibited) :-
    contains(_Report, Claim),
    material(Claim),
    reviewed(Actor, Claim),
    prepared(Actor, Claim),
    \+ has_valid_independent_review(Claim).

claim_failure(Claim, reviewer_conflict_of_interest) :-
    contains(_Report, Claim),
    material(Claim),
    reviewed(Actor, Claim),
    conflict_of_interest(Actor, Claim),
    \+ has_valid_independent_review(Claim).

claim_failure(Claim, unresolved_exception) :-
    contains(_Report, Claim),
    material(Claim),
    has_unresolved_exception(Claim).

report_has_material_claim(Report) :-
    contains(Report, Claim),
    material(Claim).

report_has_unaccountable_material_claim(Report) :-
    contains(Report, Claim),
    material(Claim),
    \+ claim_accountable(Claim).

report_accountable(Report) :-
    report_has_material_claim(Report),
    \+ report_has_unaccountable_material_claim(Report).

report_failure(Report, Claim, Reason) :-
    contains(Report, Claim),
    claim_failure(Claim, Reason).

report_fails_accountability(Report) :-
    report_has_unaccountable_material_claim(Report).

report_has_unresolved_material_exception(Report) :-
    contains(Report, Claim),
    material(Claim),
    has_unresolved_exception(Claim).

report_trustworthy(Report) :-
    report_accountable(Report),
    completed_assurance(Report),
    \+ report_has_unresolved_material_exception(Report).

collect_results(JSON) :-
    findall(R, report_accountable(R), Accountable0), sort(Accountable0, Accountable),
    findall(RT, report_trustworthy(RT), Trustworthy0), sort(Trustworthy0, Trustworthy),
    findall([R,C,Reason], report_failure(R,C,Reason), Failures0), sort(Failures0, Failures),
    atom_json_dict(JSON, _{accountable:Accountable, trustworthy:Trustworthy, failures:Failures}, []).

main :-
    collect_results(JSON),
    writeln(JSON),
    halt(0).
"""


def atom(text: str) -> str:
    text = text.strip()
    if text.startswith("'") and text.endswith("'"):
        return text
    if not text:
        raise ValueError("empty atom")
    # Expected atoms are lowercase identifiers or quoted ISO strings.
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")
    if all(c in allowed for c in text) and not text[0].isdigit():
        return text
    return repr(text)


def fact_to_prolog(fact: str) -> str:
    f = fact.strip()
    if f.endswith("."):
        f = f[:-1]

    if " contains " in f:
        a, b = f.split(" contains ", 1)
        return f"contains({atom(a)}, {atom(b)})."
    if f.endswith(" is material"):
        a = f[: -len(" is material")]
        return f"material({atom(a)})."
    if " prepared " in f:
        a, b = f.split(" prepared ", 1)
        return f"prepared({atom(a)}, {atom(b)})."
    if " is responsible for " in f:
        a, b = f.split(" is responsible for ", 1)
        return f"responsible_for({atom(a)}, {atom(b)})."
    if " is linked to " in f:
        a, b = f.split(" is linked to ", 1)
        return f"linked_to({atom(a)}, {atom(b)})."
    if f.endswith(" is valid"):
        a = f[: -len(" is valid")]
        return f"valid_evidence({atom(a)})."
    if f.endswith(" is superseded"):
        a = f[: -len(" is superseded")]
        return f"superseded({atom(a)})."
    if " has source " in f:
        a, b = f.split(" has source ", 1)
        return f"has_source({atom(a)}, {atom(b)})."
    if " has timestamp " in f:
        a, b = f.split(" has timestamp ", 1)
        return f"has_timestamp({atom(a)}, {atom(b)})."
    if " has system or actor " in f:
        a, b = f.split(" has system or actor ", 1)
        return f"has_system_or_actor({atom(a)}, {atom(b)})."
    if " reviewed " in f:
        a, b = f.split(" reviewed ", 1)
        return f"reviewed({atom(a)}, {atom(b)})."
    if " is authorized to review " in f:
        a, b = f.split(" is authorized to review ", 1)
        return f"authorized_to_review({atom(a)}, {atom(b)})."
    if " has a conflict of interest on " in f:
        a, b = f.split(" has a conflict of interest on ", 1)
        return f"conflict_of_interest({atom(a)}, {atom(b)})."
    if " has conflict of interest on " in f:
        a, b = f.split(" has conflict of interest on ", 1)
        return f"conflict_of_interest({atom(a)}, {atom(b)})."
    if " has unresolved exception " in f:
        a, b = f.split(" has unresolved exception ", 1)
        return f"unresolved_exception({atom(a)}, {atom(b)})."
    if f.endswith(" has completed required assurance procedures"):
        a = f[: -len(" has completed required assurance procedures")]
        return f"completed_assurance({atom(a)})."
    raise ValueError(f"Unsupported fact syntax: {fact}")


def mutate_facts(base: Sequence[str], retracts: Sequence[str], asserts: Sequence[str]) -> List[str]:
    facts = list(base)
    for retract in retracts:
        try:
            facts.remove(retract)
        except ValueError as exc:
            raise ValueError(f"cannot retract missing fact: {retract}") from exc
    for assertion in asserts:
        if assertion not in facts:
            facts.append(assertion)
    return facts


def write_prolog_file(facts: Sequence[str], path: Path) -> None:
    prolog_facts = [fact_to_prolog(fact) for fact in facts]
    content = "% Generated by run_accountability_counterfactuals.py\n\n" + "\n".join(prolog_facts) + "\n\n" + PROLOG_RULES
    path.write_text(content, encoding="utf-8")


def run_swipl(facts: Sequence[str], keep_path: Optional[Path] = None) -> Dict[str, object]:
    swipl = shutil.which("swipl")
    if not swipl:
        raise RuntimeError("swipl not found on PATH")

    if keep_path:
        prolog_path = keep_path
        write_prolog_file(facts, prolog_path)
        completed = subprocess.run([swipl, "-q", "-f", str(prolog_path), "-g", "main"], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    else:
        with tempfile.TemporaryDirectory(prefix="accountability-spine-") as td:
            prolog_path = Path(td) / "accountability_spine_generated.pl"
            write_prolog_file(facts, prolog_path)
            completed = subprocess.run([swipl, "-q", "-f", str(prolog_path), "-g", "main"], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    if completed.returncode != 0:
        raise RuntimeError(f"swipl exited {completed.returncode}\nSTDOUT:\n{completed.stdout}\nSTDERR:\n{completed.stderr}")
    return json.loads(completed.stdout.strip())


def expected_failure_tuple(expected: Optional[Dict[str, str]]) -> Optional[List[str]]:
    if expected is None:
        return None
    return [expected["report"], expected["claim"], expected["reason"]]


def result_has_failure(result: Dict[str, object], failure: List[str]) -> bool:
    return failure in result.get("failures", [])


def check_bool_report(result: Dict[str, object], key: str, report: str, expected: bool) -> bool:
    present = report in result.get(key, [])
    return present is expected


def run_checks(keep_prolog: bool = False) -> Tuple[bool, List[Dict[str, object]]]:
    seeds = json.loads(SEEDS_PATH.read_text(encoding="utf-8"))
    report: List[Dict[str, object]] = []
    ok = True

    keep_dir = ROOT / "generated-prolog" if keep_prolog else None
    if keep_dir:
        keep_dir.mkdir(exist_ok=True)

    for scenario_name, facts in SCENARIOS.items():
        keep_path = keep_dir / f"{scenario_name}.pl" if keep_dir else None
        result = run_swipl(facts, keep_path)
        exp = BASE_SCENARIO_EXPECTATIONS[scenario_name]
        checks = [
            check_bool_report(result, "accountable", "report_r1", exp["accountable"]),
            check_bool_report(result, "trustworthy", "report_r1", exp["trustworthy"]),
        ]
        expected_failures = [list(x) for x in exp["failures"]]
        checks.append(sorted(result.get("failures", [])) == sorted(expected_failures))
        passed = all(checks)
        ok = ok and passed
        report.append({"kind": "scenario", "id": scenario_name, "passed": passed, "result": result, "expected": exp})

    base = list(SCENARIOS[seeds["base_scenario"]])
    for mutation in seeds["counterfactual_mutations"]:
        facts = mutate_facts(base, mutation.get("retract_facts", []), mutation.get("assert_facts", []))
        keep_path = keep_dir / f"{mutation['mutation_id']}.pl" if keep_dir else None
        result = run_swipl(facts, keep_path)
        accountable_ok = check_bool_report(result, "accountable", "report_r1", mutation["expected_accountable"])
        expected_failure = expected_failure_tuple(mutation.get("expected_failure"))
        if expected_failure is None:
            failure_ok = True
        else:
            failure_ok = result_has_failure(result, expected_failure)
        passed = accountable_ok and failure_ok
        ok = ok and passed
        report.append({"kind": "counterfactual", "id": mutation["mutation_id"], "passed": passed, "question": mutation["question"], "result": result, "expected_failure": expected_failure})

    return ok, report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keep-prolog", action="store_true", help="write generated .pl files under generated-prolog/")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON report")
    args = parser.parse_args(argv)

    try:
        ok, report = run_checks(keep_prolog=args.keep_prolog)
    except Exception as exc:  # noqa: BLE001 - CLI wants concise failure
        if args.json:
            print(json.dumps({"status": "tooling_error", "error": str(exc)}, indent=2))
        else:
            print(f"TOOLING_ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps({"status": "passed" if ok else "failed", "checks": report}, indent=2))
    else:
        print(f"status: {'PASSED' if ok else 'FAILED'}")
        for item in report:
            mark = "PASS" if item["passed"] else "FAIL"
            print(f"{mark}: {item['kind']} {item['id']}")
            if not item["passed"]:
                print(json.dumps(item, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
