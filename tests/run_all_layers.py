#!/usr/bin/env python3
"""
Run the one set of test cases (cases.json) through every layer of the
Accountability Spine and fail on any disagreement.

Layers
------
  rules   Logical English rules, run in a Logical English engine.
          --le2 <folder>      Logical English 2 (primary)
          --classic <folder>  the original Logical English engine
  mirror  tests/mirror_v0_7.pl, the same rules restated in plain Prolog.
          It catches engine faults. It is not independent proof of the rules.
  data    rdf/shapes, the SHACL data gate. It checks that the input is
          complete and well formed. It does not decide accountability.

For each case the expected results are written by hand in cases.json. No layer
generates them.

What is checked
---------------
1. Every rules layer (each engine, and the mirror) gives exactly the expected
   accountable reports, trustworthy reports, claim failure reasons, report
   failure reasons, failed reports and notices.
2. The data gate gives exactly the expected data violations.
3. Where the data gate and the rules share a check (see
   vocabulary.data_violations_shared_with_rules), both must report it for the
   same claims.
4. In every rules layer, each report under assessment is in exactly one state:
   accountable, lodged with accepted exceptions, prepared but not independently
   reviewed, or failed. Never two, never none.
5. The reason and notice names used in the .le file, the mirror, the RDF
   vocabulary and the SHACL shapes are exactly those listed in cases.json.
6. With --check-generated: the generated files committed to the repository
   (le/..._with_cases.le, rdf/examples/*.ttl) are up to date.

Usage
-----
  python run_all_layers.py --le2 <LogicalEnglish2 folder> [--classic <LogicalEnglish folder>]
  python run_all_layers.py                 # mirror and data gate only
  python run_all_layers.py --write-generated   # refresh the generated files

Options: --json, --require-engines (fail if no engine was given),
--check-generated, --only <case id>.

Exit codes: 0 = everything agrees, 1 = a disagreement, 2 = tooling problem.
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
ROOT = HERE.parent
CASES = HERE / "cases.json"
LE_RULES = ROOT / "le" / "accountability_spine_v0_7.le"
LE_WITH_CASES = ROOT / "le" / "accountability_spine_v0_7_with_cases.le"
MIRROR = HERE / "mirror_v0_7.pl"
SHAPES = ROOT / "rdf" / "shapes" / "accountability-spine.shacl.ttl"
ONTOLOGY = ROOT / "rdf" / "ontology" / "accountability-spine.ttl"
EXAMPLES = ROOT / "rdf" / "examples"
NS = "https://lodgeit.org/ns/accountability-spine#"
EX = "https://lodgeit.org/examples/accountability-spine/"

QUERIES = ["check_accountability_own", "check_accountability_effective", "check_checking_result",
           "check_trustworthy", "check_failure_reasons", "check_report_failure_reasons",
           "check_failed_reports", "check_notices", "check_shown_as_lodged", "check_top_label"]
TEMPLATE_WORDS = {
    "check_accountability_own": {"has", "own", "accountability", "value"},
    "check_accountability_effective": {"has", "effective", "accountability", "value"},
    "check_checking_result": {"has", "checking", "result"},
    "check_trustworthy": {"is", "trustworthy"},
    "check_failure_reasons": {"fails", "accountability", "on", "with", "reason"},
    "check_report_failure_reasons": {"is", "rejected", "as", "a", "whole", "with", "reason"},
    "check_failed_reports": {"fails", "accountability"},
    "check_notices": {"carries", "notice", "on", "with"},
    "check_shown_as_lodged": {"is", "shown", "as", "lodged", "with", "accepted", "exceptions"},
    "check_top_label": {"has", "top", "label"},
}
ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})Z$")

LE_SENTENCES = {
    "under_assessment": "{0} is under assessment.",
    "assurance_completed": "{0} has completed required assurance procedures.",
    "contains": "{0} contains {1}.",
    "material": "{0} is material.",
    "immaterial": "{0} is immaterial.",
    "prepared": "{0} prepared {1}.",
    "responsible": "{0} is responsible for {1}.",
    "linked": "{0} is linked to {1}.",
    "valid": "{0} is valid.",
    "superseded": "{0} has been superseded.",
    "source": "{0} has source {1}.",
    "timestamp": "{0} has timestamp {1}.",
    "generated_by": "{0} has system or actor {1}.",
    "arrival_level": "{0} has arrival level {1}.",
    "reading_level": "{0} has reading level {1}.",
    "judged_by": "{0} recorded the judgement on {1}.",
    "checked_by": "{0} recorded a check on {1}.",
    "authorised_to_check": "{0} is authorised to check {1}.",
    "check_conflict": "{0} has a conflict of interest on checking {1}.",
    "unresolved_exception": "{0} has unresolved exception {1}.",
    "accepted_exception": "{0} has accepted exception {1}.",
    "report_accepted_exception": "{0} has accepted exception for the whole report {1}.",
    "accepted": "{0} accepted {1}.",
    "acceptance_reason": "{0} has acceptance reason {1}.",
    "person": "{0} is a person.",
    "agent": "{0} is an agent.",
    "signed_off": "{0} signed off {1}.",
    "rests_on_locked": "{0} rests on {1} with locked accountability {2} and locked checking {3} and locked trustworthy {4} and lock identifier {5} and locked top label {6}.",
    "carried_from": "{0} is carried from {1}.",
    "at_link": "{0} is at link {1}.",
    "link_requires": "{0} requires {1}.",
    "practice_accepts": "the practice accepts checking result {0}.",
    "policy_covers": "the practice evidence policy covers {0}.",
    "policy_set_by": "{0} set the practice evidence policy.",
    "checking_setting_set_by": "{0} set the practice checking setting.",
    "practice_allows_opening_acceptance": "the practice allows a person to accept opening balances.",
    "opening_setting_set_by": "{0} set the practice opening balance setting.",
    "accepted_opening": "{1} accepted the opening balances of {0}.",
    "opening_acceptance_reason": "{0} has opening acceptance reason {1}.",
    "audit_certificate": "{0} has an audit certificate.",
}
RDF_ONLY = {"asserted_derived_type", "cites_assessed_result"}


class Tooling(Exception):
    pass


# ---------------------------------------------------------------- rendering

def le_name(value: str) -> str:
    m = ISO.match(value)
    if m:
        return "timestamp %s%s%s %s%s%s z" % m.groups()
    return value.replace("_", " ")


def rdf_only(fact) -> bool:
    return fact[0] in RDF_ONLY


def le_scenario(case: dict) -> str:
    lines = [LE_SENTENCES[f[0]].format(*[le_name(a) for a in f[1:]])
             for f in case["facts"] if not rdf_only(f)]
    return "scenario %s is:\n%s" % (case["id"], "".join("    %s\n" % ln for ln in lines))


def le_with_cases(rules: str, cases: list[dict]) -> str:
    marker = "% =====================================================================\n% QUERIES"
    if rules.count(marker) != 1:
        raise Tooling("QUERIES banner not found exactly once in the rules file")
    head = ("% =====================================================================\n"
            "% SCENARIOS. GENERATED from tests/cases.json by tests/run_all_layers.py.\n"
            "% Do not edit by hand; edit cases.json and run --write-generated.\n"
            "% =====================================================================\n\n")
    return rules.replace(marker, head + "\n".join(le_scenario(c) for c in cases) + "\n" + marker)


def pl_atom(value: str) -> str:
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def pl_value(a: str) -> str:
    return a if a.isdigit() else pl_atom(a)


def mirror_cases(cases: list[dict]) -> str:
    out = []
    for c in cases:
        facts = ["%s(%s)" % (f[0], ",".join(pl_value(a) for a in f[1:]))
                 for f in c["facts"] if not rdf_only(f)]
        out.append("case(%s, [%s])." % (pl_atom(c["id"]), ", ".join(facts)))
    return "\n".join(out) + "\n"


def turtle(case: dict) -> str:
    """The case's facts as RDF input data. Follows rdf/mappings/le-to-rdf-crosswalk.md."""
    types: dict[str, set] = {}
    triples: list[tuple[str, str, str]] = []

    def node(n): return "ex:" + n
    def typ(n, cls): types.setdefault(n, set()).add(cls)

    for f in case["facts"]:
        k, a = f[0], f[1:]
        if k == "under_assessment":
            typ(a[0], "Report")
        elif k == "assurance_completed":
            typ(a[0], "Report"); triples.append((a[0], "acct:assuranceProceduresCompleted", "true"))
        elif k == "contains":
            typ(a[1], "Claim"); triples.append((a[0], "acct:containsClaim", node(a[1])))
        elif k == "material":
            typ(a[0], "Claim"); typ(a[0], "MaterialClaim")
        elif k == "immaterial":
            typ(a[0], "Claim"); typ(a[0], "ImmaterialClaim")
        elif k in ("prepared", "responsible", "judged_by", "checked_by", "authorised_to_check", "check_conflict"):
            prop = {"prepared": "preparedBy", "responsible": "responsibleActor", "judged_by": "judgedBy",
                    "checked_by": "checkedBy", "authorised_to_check": "authorisedChecker",
                    "check_conflict": "checkConflict"}[k]
            typ(a[0], "Actor"); typ(a[1], "Claim"); triples.append((a[1], "acct:" + prop, node(a[0])))
        elif k == "linked":
            typ(a[0], "EvidenceItem"); typ(a[1], "Claim"); triples.append((a[1], "acct:evidence", node(a[0])))
        elif k == "valid":
            typ(a[0], "EvidenceItem"); triples.append((a[0], "acct:valid", "true"))
        elif k == "superseded":
            typ(a[0], "EvidenceItem"); triples.append((a[0], "acct:superseded", "true"))
        elif k == "source":
            typ(a[0], "EvidenceItem"); typ(a[1], "Source"); triples.append((a[0], "acct:source", node(a[1])))
        elif k == "timestamp":
            typ(a[0], "EvidenceItem"); triples.append((a[0], "acct:generatedAtTime", '"%s"^^xsd:dateTime' % a[1]))
        elif k == "generated_by":
            typ(a[0], "EvidenceItem"); typ(a[1], "Actor"); triples.append((a[0], "acct:generatedBy", node(a[1])))
        elif k == "arrival_level":
            typ(a[0], "Claim"); triples.append((a[0], "acct:arrivalLevel", '"%s"^^xsd:integer' % a[1]))
        elif k == "reading_level":
            typ(a[0], "Claim"); triples.append((a[0], "acct:readingLevel", '"%s"^^xsd:integer' % a[1]))
        elif k == "unresolved_exception":
            typ(a[0], "Claim"); typ(a[1], "Exception"); triples.append((a[0], "acct:unresolvedExceptionItem", node(a[1])))
        elif k == "accepted_exception":
            typ(a[0], "Claim"); typ(a[1], "Exception"); triples.append((a[0], "acct:acceptedExceptionItem", node(a[1])))
        elif k == "report_accepted_exception":
            typ(a[0], "Report"); typ(a[1], "Exception"); triples.append((a[0], "acct:acceptedExceptionItem", node(a[1])))
        elif k == "accepted":
            typ(a[0], "Actor"); typ(a[1], "Exception"); triples.append((a[1], "acct:acceptedBy", node(a[0])))
        elif k == "acceptance_reason":
            typ(a[0], "Exception"); triples.append((a[0], "acct:acceptanceReason", node(a[1])))
        elif k == "person":
            typ(a[0], "Actor"); typ(a[0], "Person")
        elif k == "agent":
            typ(a[0], "Actor"); typ(a[0], "Agent")
        elif k == "signed_off":
            typ(a[0], "Actor"); typ(a[1], "Report"); triples.append((a[1], "acct:signedOffBy", node(a[0])))
        elif k == "rests_on_locked":
            # each lock is its own node, so one report can hold several locks
            lock = a[5]
            typ(a[0], "Report"); typ(a[1], "Report"); typ(lock, "Lock")
            triples.append((a[0], "acct:restsOnLock", node(lock)))
            triples.append((lock, "acct:priorReport", node(a[1])))
            triples.append((lock, "acct:lockedAccountability", '"%s"' % a[2]))
            triples.append((lock, "acct:lockedChecking", '"%s"' % a[3]))
            triples.append((lock, "acct:lockedTrustworthy", '"%s"' % a[4]))
            triples.append((lock, "acct:lockedTopLabel", '"%s"' % a[6]))
            triples.append((lock, "acct:lockId", '"%s"' % a[5]))
        elif k == "carried_from":
            typ(a[0], "Claim"); typ(a[1], "Report"); triples.append((a[0], "acct:carriedFrom", node(a[1])))
        elif k == "at_link":
            typ(a[0], "Report"); triples.append((a[0], "acct:atLink", '"%s"' % a[1]))
        elif k == "link_requires":
            typ("link_" + a[0], "Link"); typ("link_" + a[1], "Link")
            triples.append(("link_" + a[0], "acct:requiresLink", node("link_" + a[1])))
        elif k == "practice_accepts":
            triples.append(("practice", "acct:acceptsCheckingResult", '"%s"' % a[0]))
        elif k == "policy_covers":
            typ(a[0], "Claim"); triples.append((a[0], "acct:policyCovers", "true"))
        elif k == "policy_set_by":
            typ(a[0], "Actor"); triples.append((a[0], "acct:setEvidencePolicy", "true"))
        elif k == "checking_setting_set_by":
            typ(a[0], "Actor"); triples.append((a[0], "acct:setCheckingSetting", "true"))
        elif k == "practice_allows_opening_acceptance":
            triples.append(("practice", "acct:allowsOpeningAcceptance", "true"))
        elif k == "opening_setting_set_by":
            typ(a[0], "Actor"); triples.append((a[0], "acct:setOpeningSetting", "true"))
        elif k == "accepted_opening":
            typ(a[0], "Report"); typ(a[1], "Actor"); triples.append((a[0], "acct:acceptedOpeningBy", node(a[1])))
        elif k == "opening_acceptance_reason":
            typ(a[0], "Report"); triples.append((a[0], "acct:openingAcceptanceReason", node(a[1])))
        elif k == "audit_certificate":
            typ(a[0], "Report"); triples.append((a[0], "acct:auditCertificate", "true"))
        elif k == "cites_assessed_result":
            typ(a[0], "Report"); typ(a[1], "Claim"); triples.append((a[1], "acct:citesAssessedResult", node(a[0])))
        elif k == "asserted_derived_type":
            typ(a[0], a[1])
        else:
            raise Tooling("unknown fact form %r in case %s" % (k, case["id"]))
    lines = ["# GENERATED from tests/cases.json (case %s) by tests/run_all_layers.py. Do not edit by hand." % case["id"],
             "# %s" % case["title"],
             "@prefix acct: <%s> ." % NS, "@prefix ex: <%s> ." % EX,
             "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .", ""]
    for n in sorted(types):
        lines.append("%s a %s ." % (node(n), ", ".join("acct:" + t for t in sorted(types[n]))))
    for s, p, o in triples:
        lines.append("%s %s %s ." % (node(s), p, o))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- layers

def norm(atom: str) -> str:
    return re.sub(r"_+", "_", atom.strip().strip("'").replace(" ", "_").replace("-", "_"))


def parse_terms(term: str, query: str) -> list[list[str]]:
    """[pred('report r1','claim c1',reason), ...] from the original engine."""
    return [[norm(a) for a in args.split(",")] for args in re.findall(r"\w+\(([^()]*)\)", term)]


def parse_le2(term: str, query: str) -> list[list[str]]:
    """[['report r1',fails,accountability,...]-[unknowns], ...] from LE2."""
    rows = []
    for answer, unknowns in re.findall(r"\[([^\[\]]*)\]-\[(.*?)\](?=,\[|\]$)", term):
        if unknowns.strip():
            raise Tooling("%s: an answer depends on unknowns: %s" % (query, unknowns))
        items = [norm(x) for x in answer.split(",")]
        rows.append([x for x in items if x not in TEMPLATE_WORDS[query]])
    return rows


def parse_lists(term: str, query: str) -> list[list[str]]:
    """[[report_r1,claim_c1,reason], ...] from the mirror."""
    return [[norm(a) for a in row.split(",")] for row in re.findall(r"\[([^\[\]]+)\]", term)]


def collect(text: str, parse, label: str) -> dict:
    out: dict = {}
    for line in text.splitlines():
        if line.startswith("ANS\t"):
            _, case_id, q, term = line.split("\t", 3)
            if term.startswith("error(") or term == "QUERY_FAILED":
                raise Tooling("%s: query error in %s/%s: %s" % (label, case_id, q, term))
            # An engine can return the same answer once per way of proving it; answers are compared as sets.
            out.setdefault(case_id, {})[q] = [list(r) for r in sorted({tuple(r) for r in parse(term, q)})]
    return out


def commit_of(folder) -> str:
    try:
        return subprocess.run(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def swipl_version() -> str:
    try:
        return subprocess.run([swipl(), "--version"], capture_output=True, text=True).stdout.strip()
    except Tooling:
        return "unknown"


def swipl() -> str:
    exe = shutil.which("swipl")
    if not exe:
        raise Tooling("swipl not found on PATH")
    return exe


def run_le2(engine: Path, le_file: Path, ids: list[str]) -> tuple[dict, list[str]]:
    if not (engine / "le_kbs.pl").exists():
        raise Tooling("%s is not a LogicalEnglish2 clone (le_kbs.pl missing)" % engine)
    env = dict(os.environ)
    if os.name != "nt":
        env["LANG"] = env["LC_ALL"] = "C.UTF-8"   # LE2's sources are UTF-8
    goal = "run('%s',[%s],[%s])" % (le_file.as_posix(), ",".join(ids), ",".join(QUERIES))
    done = subprocess.run([swipl(), "-q", "-p", "le2=" + engine.as_posix(), "-l", str(HERE / "harness_le2.pl"),
                           "-g", goal, "-t", "halt"], cwd=engine, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)
    text = done.stdout + "\n" + done.stderr
    if "LOAD OK" not in text:
        raise Tooling("LE2 did not load the file\n" + text[-3000:])
    warnings = sorted({ln.strip() for ln in text.splitlines() if ln.startswith("Warning: LE ")})
    return collect(text, parse_le2, "le2"), warnings


def run_classic(engine: Path, le_file: Path) -> dict:
    if not (engine / "le_cli.pl").exists():
        raise Tooling("%s is not a LogicalEnglish clone (le_cli.pl missing)" % engine)
    goal = "run('%s')" % le_file.as_posix()
    done = subprocess.run([swipl(), "-q", "-l", str(HERE / "harness_classic.pl"), "-g", goal, "-t", "halt"],
                          cwd=engine, capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = done.stdout + "\n" + done.stderr
    if "LOAD OK" not in text:
        raise Tooling("the original engine did not load the file\n" + text[-3000:])
    results = collect(text, parse_terms, "classic")
    # A classic timeout is NOT an empty answer. An empty answer is the literal []
    # in the ANS line and prints no warning. The original engine prints
    # "Warning: Time limit of <n> seconds exceeded ..." when its internal reasoner
    # limit fires, and can return partial answers with unbound variables (_123).
    # Both are treated as a tooling error, never as an answer.
    if "Time limit of" in text or "time_limit_exceeded" in text:
        raise Tooling("the original engine hit its internal time limit (a timeout is not an empty answer); "
                      "keep the long chain out of the classic run")
    for case_id, qs in results.items():
        for q, rows in qs.items():
            for row in rows:
                if any(re.match(r"^_\d+$", a) for a in row):
                    raise Tooling("the original engine returned an unbound-variable answer in %s/%s (timeout, not an empty answer)" % (case_id, q))
    return results


def run_mirror(cases_pl: Path) -> dict:
    goal = "run('%s')" % cases_pl.as_posix()
    done = subprocess.run([swipl(), "-q", "-l", str(MIRROR), "-g", goal, "-t", "halt"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0 or "ANS\t" not in done.stdout:
        raise Tooling("mirror failed\nSTDOUT:\n%s\nSTDERR:\n%s" % (done.stdout[-2000:], done.stderr[-2000:]))
    if done.stderr.strip():
        raise Tooling("mirror printed warnings or errors:\n" + done.stderr[-2000:])
    return collect(done.stdout, parse_lists, "mirror")


def run_shacl(cases: list[dict]) -> dict:
    try:
        import rdflib
        from pyshacl import validate
    except ImportError as e:
        raise Tooling("the data gate needs rdflib and pyshacl (pip install -r requirements-rdf.txt): %s" % e)
    import logging
    logging.getLogger("rdflib.term").setLevel(logging.ERROR)   # a malformed literal is a test case, not noise
    SH = rdflib.Namespace("http://www.w3.org/ns/shacl#")
    ACCT = rdflib.Namespace(NS)
    shapes = rdflib.Graph().parse(str(SHAPES), format="turtle")
    ontology = rdflib.Graph().parse(str(ONTOLOGY), format="turtle")
    # a property shape's code is the code of the node shape that owns it
    owner = {}
    for node_shape, code in shapes.subject_objects(ACCT.violationCode):
        owner[node_shape] = str(code)
        for prop_shape in shapes.objects(node_shape, SH.property):
            owner[prop_shape] = str(code)
    out = {}
    for c in cases:
        data = rdflib.Graph().parse(data=turtle(c), format="turtle")
        conforms, report, _ = validate(data, shacl_graph=shapes, ont_graph=ontology, inference="none",
                                       advanced=True, meta_shacl=False)
        found = set()
        for result in report.subjects(rdflib.RDF.type, SH.ValidationResult):
            focus = report.value(result, SH.focusNode)
            shape = report.value(result, SH.sourceShape)
            code = owner.get(shape)
            if code is None:
                # pyshacl copies a blank-node property shape into the report; match it by its message
                msg = str(report.value(result, SH.resultMessage) or "")
                code = msg.split(":", 1)[0] if ":" in msg else None
            if code is None:
                raise Tooling("data gate: a violation has no code (case %s, shape %s)" % (c["id"], shape))
            found.add((str(focus).replace(EX, ""), code))
        if conforms != (not found):
            raise Tooling("data gate: conforms flag and violation list disagree in case %s" % c["id"])
        out[c["id"]] = sorted([list(x) for x in found])
    return out


# ---------------------------------------------------------------- checks

def pairs(d: dict) -> list[list[str]]:
    return sorted([[k, v] for k, v in d.items()])


def expected_rules(case: dict) -> dict:
    e = case["expected"]
    failed = sorted({f[0] for f in e["failures"]} | {f[0] for f in e["report_failures"]})
    return {"check_accountability_own": pairs(e["accountability_own"]),
            "check_accountability_effective": pairs(e["accountability_effective"]),
            "check_checking_result": pairs(e["checking_result"]),
            "check_trustworthy": sorted([r] for r in e["trustworthy"]),
            "check_failure_reasons": sorted(e["failures"]),
            "check_report_failure_reasons": sorted(e["report_failures"]),
            "check_failed_reports": [[r] for r in failed],
            "check_notices": sorted(e["notices"]),
            "check_shown_as_lodged": sorted([r] for r in e.get("shown_as_lodged", [])),
            "check_top_label": pairs(e.get("top_label", {}))}


BLOCKING_VIOLATIONS = {"self_citation", "circular_chain"}


def vocabulary_problems(doc: dict) -> list[str]:
    v = doc["vocabulary"]
    problems = []

    def same(label, found, wanted):
        if set(found) != set(wanted):
            problems.append("%s: has %s, vocabulary says %s" % (label, sorted(found), sorted(wanted)))

    le = LE_RULES.read_text(encoding="utf-8")
    same(".le claim failure reasons", [norm(x) for x in re.findall(r"^a claim fails accountability with reason (.+?) if", le, re.M)], v["claim_failure_reasons"])
    same(".le report failure reasons", [norm(x) for x in re.findall(r"^a report is rejected as a whole with reason (.+?) if", le, re.M)], v["report_failure_reasons"])
    same(".le notices", [norm(x) for x in re.findall(r"^a claim carries notice (.+?) if", le, re.M)], v["notices"])
    mirror = MIRROR.read_text(encoding="utf-8")
    same("mirror claim failure reasons", re.findall(r"^claim_fails\(C, (\w+)\)", mirror, re.M), v["claim_failure_reasons"])
    same("mirror report failure reasons", re.findall(r"^report_rejected\(R, (\w+)\)", mirror, re.M), v["report_failure_reasons"])
    same("mirror notices", re.findall(r"^claim_notice\(C, (\w+)\)", mirror, re.M), v["notices"])

    def camel(name):
        head, *rest = name.split("_")
        return head + "".join(w.capitalize() for w in rest)

    onto = ONTOLOGY.read_text(encoding="utf-8")
    same("RDF vocabulary FailureReason terms", re.findall(r"^acct:(\w+) a acct:FailureReason ", onto, re.M), [camel(x) for x in v["claim_failure_reasons"]])
    same("RDF vocabulary ReportFailureReason terms", re.findall(r"^acct:(\w+) a acct:ReportFailureReason ", onto, re.M), [camel(x) for x in v["report_failure_reasons"]])
    same("RDF vocabulary Notice terms", re.findall(r"^acct:(\w+) a acct:Notice ", onto, re.M), [camel(x) for x in v["notices"]])
    shapes = SHAPES.read_text(encoding="utf-8")
    same("SHACL violation codes", re.findall(r'acct:violationCode "(\w+)"', shapes), v["data_violations"])
    for msg_code in re.findall(r'sh:message "(\w+):', shapes):
        if msg_code not in v["data_violations"]:
            problems.append("SHACL message uses a code that is not in the vocabulary: %s" % msg_code)
    same(".le checking result values", [norm(x) for x in re.findall(r"^a report has checking result (.+?) if", le, re.M)], v["checking_results"])
    same("mirror checking result values", re.findall(r"^checking_value\(R, (\w+)\)", mirror, re.M), v["checking_results"])
    used = {"claim_failure_reasons": set(), "report_failure_reasons": set(), "notices": set(), "data_violations": set()}
    for c in doc["cases"]:
        e = c["expected"]
        used["claim_failure_reasons"] |= {f[2] for f in e["failures"]}
        used["report_failure_reasons"] |= {f[1] for f in e["report_failures"]}
        used["notices"] |= {f[2] for f in e["notices"]}
        used["data_violations"] |= {f[1] for f in e["data_violations"]}
        for f in c["facts"]:
            if f[0] not in doc["fact_forms"] or len(f) - 1 != len(doc["fact_forms"][f[0]]):
                problems.append("case %s: malformed fact %s" % (c["id"], f))
    for key, names in used.items():
        if names - set(v[key]):
            problems.append("cases use %s not in the vocabulary: %s" % (key, sorted(names - set(v[key]))))
        if set(v[key]) - names:
            problems.append("no case exercises these %s: %s" % (key, sorted(set(v[key]) - names)))
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--le2", help="folder holding a LogicalEnglish2 clone")
    ap.add_argument("--classic", help="folder holding an original LogicalEnglish clone")
    ap.add_argument("--require-engines", action="store_true", help="fail if --le2 was not given")
    ap.add_argument("--only", help="run a single case id")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--write-generated", action="store_true", help="rewrite the generated .le and .ttl files, then run")
    ap.add_argument("--check-generated", action="store_true", help="fail if the committed generated files are out of date")
    ap.add_argument("--no-data-mirror", action="store_true", help="LE2 only (used by check_rule_coverage.py for speed): skip the mirror and the data gate")
    a = ap.parse_args()
    problems: list[str] = []
    try:
        doc = json.loads(CASES.read_text(encoding="utf-8"))
        all_cases = doc["cases"]
        cases = [c for c in all_cases if not a.only or c["id"] == a.only]
        if not cases:
            raise Tooling("no case with id %r" % a.only)
        if a.require_engines and not a.le2:
            raise Tooling("--require-engines was given but --le2 was not")
        rules = LE_RULES.read_text(encoding="utf-8").replace("\r", "")
        generated = {LE_WITH_CASES: le_with_cases(rules, all_cases)}
        for c in all_cases:
            generated[EXAMPLES / (c["id"] + ".ttl")] = turtle(c)
        if a.write_generated:
            for stale in EXAMPLES.glob("*.ttl"):
                stale.unlink()
            for path, text in generated.items():
                path.write_text(text, encoding="utf-8", newline="\n")
        if a.check_generated:
            for path, text in generated.items():
                if not path.exists() or path.read_text(encoding="utf-8").replace("\r", "") != text:
                    problems.append("generated file is missing or out of date: %s (run --write-generated)" % path.relative_to(ROOT))
            for extra in set(EXAMPLES.glob("*.ttl")) - set(generated):
                problems.append("unexpected file in rdf/examples: %s" % extra.name)
        problems += vocabulary_problems(doc)

        layers: dict[str, dict] = {}
        warnings: list[str] = []
        # The data gate runs FIRST. Rules are skipped only when the gate itself
        # rejected the input (a cycle in restsOn or a self-citation), never
        # because a case's expected block says so.
        if a.no_data_mirror:
            data = {c["id"]: [] for c in cases}
            blocked = {c["id"] for c in cases if any(f[1] in BLOCKING_VIOLATIONS for f in c["expected"].get("data_violations", []))}
        else:
            data = run_shacl(cases)
            blocked = {cid for cid, v in data.items() if any(x[1] in BLOCKING_VIOLATIONS for x in v)}
        rule_cases = [c for c in cases if c["id"] not in blocked]
        for cid in sorted(blocked):
            print("rules skipped for %s: the data gate rejected the input" % cid, file=sys.stderr if a.json else sys.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            le_file = tmp / "cases.le"
            le_file.write_text(le_with_cases(rules, rule_cases), encoding="utf-8", newline="\n")
            cases_pl = tmp / "cases.pl"
            cases_pl.write_text(mirror_cases(rule_cases), encoding="utf-8", newline="\n")
            if not a.no_data_mirror:
                layers["mirror"] = run_mirror(cases_pl)
            if a.le2:
                layers["le2"], warnings = run_le2(Path(a.le2).resolve(), le_file, [c["id"] for c in rule_cases])
            if a.classic and not a.no_data_mirror:
                classic_cases = [c for c in rule_cases if not c.get("classic_skipped")]
                classic_file = tmp / "cases_classic.le"
                classic_file.write_text(le_with_cases(rules, classic_cases), encoding="utf-8", newline="\n")
                layers["classic"] = run_classic(Path(a.classic).resolve(), classic_file)
        generated[LE_WITH_CASES] = le_with_cases(rules, [c for c in all_cases if c["id"] not in blocked])
    except Tooling as e:
        print("TOOLING ERROR: %s" % e, file=sys.stderr)
        return 2

    shared = set(doc["vocabulary"]["data_violations_shared_with_rules"])
    rows = []
    for c in cases:
        want = expected_rules(c)
        row = {"id": c["id"], "title": c["title"], "layers": {}, "problems": []}
        if c["id"] in blocked:
            for name in layers:
                row["layers"][name] = True
            want_data = sorted(c["expected"]["data_violations"])
            row["layers"]["data"] = True if a.no_data_mirror else data[c["id"]] == want_data
            if not row["layers"]["data"]:
                row["problems"].append("data gate: got %s, expected %s" % (data[c["id"]], want_data))
            row["gate"] = "blocked at the data gate; rules skipped"
            rows.append(row)
            continue
        for name, results in layers.items():
            if name == "classic" and c.get("classic_skipped"):
                row["layers"]["classic"] = True
                row["classic_skipped"] = c.get("classic_skipped_reason", "skipped for the classic engine")
                continue
            got = results.get(c["id"])
            if got is None or any(q not in got for q in QUERIES):
                row["problems"].append("%s: case or query missing from the run" % name)
                row["layers"][name] = False
                continue
            diffs = [q for q in QUERIES if got[q] != want[q]]
            row["layers"][name] = not diffs
            for q in diffs:
                row["problems"].append("%s %s: got %s, expected %s" % (name, q, got[q], want[q]))
            # check 4: every report under assessment has exactly one value on each result
            under = sorted({f[1] for f in c["facts"] if f[0] == "under_assessment"})
            for q, label in (("check_accountability_own", "accountability own"),
                             ("check_accountability_effective", "accountability effective"),
                             ("check_checking_result", "checking result")):
                vals = {}
                for pair in got[q]:
                    vals.setdefault(pair[0], []).append(pair[1])
                for r in under:
                    if len(vals.get(r, [])) != 1:
                        row["problems"].append("%s: %s has %s %s values: %s" % (
                            name, r, label, len(vals.get(r, [])), vals.get(r, [])))
                for r in vals:
                    if r not in under:
                        row["problems"].append("%s: %s has a %s value but is not under assessment" % (name, r, label))
            # check 5: accountable equals (not failed and not accepted with exceptions)
            own = dict((a[0], a[1]) for a in got["check_accountability_own"])
            for r in under:
                v = own.get(r)
                if v is None:
                    continue
                if (v == "accountable") != (v not in ("failed", "accepted_with_exceptions")):
                    row["problems"].append("%s: %s own accountability %s is not 'not failed and not accepted'" % (name, r, v))
            # check 6: a checking result is one of the three names
            for pair in got["check_checking_result"]:
                if pair[1] not in ("second_check", "single_hand", "unchecked_judgements"):
                    row["problems"].append("%s: unknown checking result %s" % (name, pair[1]))
            # check 3: shared checks agree with the data gate
            rule_side = {(f[1], f[2]) for f in got["check_failure_reasons"] if f[2] in shared}
            data_side = {(f[0], f[1]) for f in data[c["id"]] if f[1] in shared}
            if not a.no_data_mirror and rule_side != data_side:
                row["problems"].append("%s and the data gate disagree on shared checks: rules %s, data gate %s"
                                       % (name, sorted(rule_side), sorted(data_side)))
        want_data = sorted(c["expected"]["data_violations"])
        if a.no_data_mirror:
            row["layers"]["data"] = True
        else:
            row["layers"]["data"] = data[c["id"]] == want_data
            if not row["layers"]["data"]:
                row["problems"].append("data gate: got %s, expected %s" % (data[c["id"]], want_data))
        row["data_complete"] = not want_data
        row["gate"] = "pass" if (not want_data and all(v == "accountable" for v in c["expected"]["accountability_effective"].values())
                                 and all(v == "second_check" for v in c["expected"]["checking_result"].values())
                                 and not c["expected"]["failures"]
                                 and not c["expected"]["report_failures"]) else "fail"
        rows.append(row)

    ok = not problems and all(not r["problems"] for r in rows)
    order = [n for n in ("le2", "classic", "mirror") if n in layers] + ["data"]
    classic_rows = [r for r in rows if not r.get("classic_skipped")]
    report = {"status": "agreed" if ok else "disagreement", "version": doc["version"], "layers_run": order,
              "classic_run": len(classic_rows), "classic_skipped": len(rows) - len(classic_rows),
              "classic_agreed": sum(1 for r in classic_rows if r["layers"].get("classic")) if "classic" in layers else None,
              "swipl": swipl_version(), "le2_commit": commit_of(a.le2) if a.le2 else None,
              "classic_commit": commit_of(a.classic) if a.classic else None,
              "cases": len(rows), "agreed": sum(not r["problems"] for r in rows),
              "le2_warnings": warnings, "problems": problems, "rows": rows}
    if a.json:
        print(json.dumps(report, indent=1))
    else:
        width = max(len(r["id"]) for r in rows)
        print("%-*s  %s  gate" % (width, "case", "  ".join("%-7s" % n for n in order)))
        for r in rows:
            print("%-*s  %s  %s" % (width, r["id"], "  ".join("%-7s" % ("ok" if r["layers"][n] else "DIFFER") for n in order), r["gate"]))
            for p in r["problems"]:
                print("    ! " + p)
        for w in warnings:
            print(w)
        for p in problems:
            print("! " + p)
        if "classic" in layers:
            classic_run = [r for r in rows if not r.get("classic_skipped")]
            skipped = [r for r in rows if r.get("classic_skipped")]
            classic_ok = sum(1 for r in classic_run if r["layers"].get("classic"))
            print("%d of %d cases agree across %s; classic %d of %d run, %d skipped" % (
                report["agreed"], len(rows), ", ".join(n for n in order if n != "classic"),
                classic_ok, len(classic_run), len(skipped)))
        else:
            print("%d of %d cases agree across %s" % (report["agreed"], len(rows), ", ".join(order)))
        if not a.le2:
            print("NOTE: no Logical English engine was run (give --le2). Only the mirror and the data gate were checked.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
