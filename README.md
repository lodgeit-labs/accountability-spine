# Accountability Spine (Logical English kit)

**Status: experimental constraint candidate. Not LodgeiT canon.**

A small set of executable accountability rules written in Logical English,
with a test suite that runs the rules in a Logical English engine and checks
every answer against an independent SWI-Prolog version of the same rules.

The primary engine is [Logical English 2](https://github.com/LogicalContractsOrg/LogicalEnglish2)
(LE2). The same file also runs on the
[original Logical English engine](https://github.com/LogicalContracts/LogicalEnglish).

## What it says

A report is accountable only if it has at least one material claim, and every
material claim has:

- a responsible actor;
- valid supporting evidence;
- traceable provenance for that evidence (source, timestamp, system or actor);
- an independent review by an authorised reviewer who did not prepare the claim
  and has no conflict of interest;
- no unresolved exception.

A report is trustworthy only if it is accountable, its required assurance
procedures are complete, and it has no unresolved material exception.
**Trust is derived from these conditions. It is never asserted as a fact.**

When a claim fails, the rules say why. There are eight failure reasons:
`missing_responsible_actor`, `missing_supporting_evidence`,
`missing_traceable_provenance`, `missing_review`, `unauthorized_reviewer`,
`self_review_prohibited`, `reviewer_conflict_of_interest`, `unresolved_exception`.

## Where it comes from

The concepts are narrowed from the *Accountability Ontology Prototype in RDF*
published on the Digital Financial Reporting blog (Seattle Method):
<https://digitalfinancialreporting.blogspot.com/2026/11/accountability-ontology-prototype-in-rdf.html>

That ontology is treated here as a **candidate external ontology**. This kit does
not import it. It takes five ideas (claim, evidence, provenance, authorised
review, unresolved exception) and makes them testable. The rules and tests in
this repository are original work; no ontology files are copied.

A map of the wider work is public at <https://bra.in/4j3BPE>.

## What is in the kit

| Path | What it is |
|---|---|
| `le/accountability_spine_v0_3.le` | The Logical English source: templates, rules, 10 scenarios, 4 queries. |
| `tests/run_le_tests.py` | Runs the `.le` file in a Logical English engine (LE2 or the original) and compares all answers with the expected results. |
| `tests/harness_le2.pl`, `tests/harness_classic.pl` | The small Prolog harnesses the runner uses, one per engine. |
| `tests/run_accountability_counterfactuals.py` | The independent SWI-Prolog mirror of the rules, with its own 20 checks. Does not read the `.le` file. |
| `tests/accountability_counterfactual_seeds_v0_1.json` | 10 counterfactual mutations of the happy path, each with its expected failure reason. |
| `tests/mirror_expected_results.json` | The mirror's results for all 20 checks. The expected answers. |
| `results/` | Raw output of the runs recorded below. |
| `schemas/` | Draft JSON Schemas for wrapping a calculator output as an accountable claim. Experimental; not validated against real payloads. |

## Run the tests

You need Python 3.9+, SWI-Prolog (`swipl` on your PATH) and git.

1. Get this kit and Logical English 2:

   ```
   git clone https://github.com/lodgeit-labs/accountability-spine
   git clone https://github.com/LogicalContractsOrg/LogicalEnglish2
   ```

2. Run the check from the kit's `tests` folder:

   ```
   python run_le_tests.py --engine <path to the LogicalEnglish2 folder>
   ```

   Expected last line, with exit code 0:

   ```
   20 of 20 match the expected results (le2 engine)
   ```

3. Optional. Run the Prolog mirror on its own:

   ```
   python run_accountability_counterfactuals.py --json
   ```

   Expected: `"status": "passed"`, exit code 0.

To use the original engine instead, clone
`https://github.com/LogicalContracts/LogicalEnglish` and pass that folder to
`--engine`. The runner detects which engine it has been given.

Useful options for step 2: `--json` for a machine-readable report, `--keep` to
keep the generated 20-scenario `.le` file so you can read it.

Exit codes for both runners: `0` all checks pass, `1` a check failed,
`2` tooling problem (for example `swipl` not found).

## What the tests check

There are 20 checks: 10 scenarios and 10 counterfactuals. For each one, four
questions are asked:

1. Which report is an accountable report?
2. Which report is trustworthy?
3. Which report fails accountability on which claim, with which reason?
4. Which report fails accountability?

A counterfactual takes the happy path, removes or adds one or two facts, and
reruns the questions. The result must flip, and the failure reason must be the
exact one expected. Two checks have no claims at all and must fail closed: a
report with nothing in it is not accountable.

The counterfactuals are not written in the `.le` file. The runner builds them
from the seeds file and runs them through the engine as ordinary scenarios.

The expected answers for questions 1 to 3 come from the Prolog mirror. The
mirror does not report question 4, so its expected answer is derived from
question 3: the reports that have at least one failure reason.

## What has been verified

| Run | Environment | Result |
|---|---|---|
| Logical English v0.3 on LE2 | Linux, SWI-Prolog 9.0.4, LE2 commit `a3c2da76` | 20 of 20 match |
| Logical English v0.3 on the original engine | Linux, SWI-Prolog 9.0.4, engine commit `1b31805c` | 20 of 20 match |
| Prolog mirror | Linux, SWI-Prolog 9.0.4 | 20 of 20 pass |
| Prolog mirror | Windows | 20 of 20 pass |

v0.3 has been run on Linux only. It has not yet been run on Windows, on either
engine. (v0.2 was run on the original engine on both Linux and Windows; see the
git history.)

## Known gaps in the tests

- **The trust rule is only partly tested.** No scenario has a report that is
  accountable but has not completed its assurance procedures, or that is
  accountable but has an unresolved material exception at report level.
  Removing the assurance condition from the trust rule does not fail any of the
  20 checks. A scenario for each case is needed before a v1.
- **An empty report is neither accountable nor "failing accountability".**
  `a report fails accountability` needs an unaccountable material claim, and an
  empty report has no claims. Whether that is the intended reading is an open
  design question.
- **`has been superseded` has no rule and no fact in the 10 base scenarios.**
  LE2 warns that the predicate is undefined when the base file is loaded alone.
  It is exercised only by one counterfactual.

## What this does not prove

- That the rules are the right rules. They are a candidate, open to review.
- That the mapping to SBRM or XBRL (Project Tavi) concepts is settled. The
  working position is that a claim wraps one or more reporting facts and is not
  the fact itself.
- That the JSON Schemas validate real payloads.
- Anything about later engine versions. The commits tested are LE2
  `a3c2da760d0f319edca802622c46350816ca374f` and the original engine
  `1b31805c917d2e857e95ad66352d1465658fa3e6`.

## Things to know before editing the `.le` file

**On both engines: template wording must be unique.** The engines ignore the
type words between asterisks. `*a claim* is accountable` and `*a report* is
accountable` become the same predicate, so a query about reports also returns
claims. That is why this file says `is an accountable claim` and `is an
accountable report`. LE2 now warns about this when it loads the file; the
original engine does not.

**On LE2: avoid the wording of built-in templates.** v0.2 said `is superseded`,
which LE2 also defines itself. v0.3 says `has been superseded`.

**On the original engine only:**

- Do not use underscores in names inside scenarios. `claim_c1` is read
  differently depending on where it sits in the sentence, so facts about it do
  not join. Write `claim c1`. LE2 handles both forms correctly.
- Write one condition per line, and put the body of `it is not the case that`
  on its own indented line.
- Keep Unix (LF) line endings.

This file follows all of these so that it runs on both engines. The comparison
with the mirror treats a space and an underscore in a name as the same.

## RDF / SHACL candidate projection

This repository includes a candidate RDF/SHACL projection of the Accountability Spine v0.2 Logical English model under rdf/.

Status: candidate / non-canon. RDF stores the vocabulary and instance graph shape; SHACL checks structural accountability constraints; Logical English remains the proof/explanation gate for derived concepts such as AccountableReport and TrustworthyReport.

Validation setup on Windows CMD:

python -m venv .venv-rdf
.\.venv-rdf\Scripts\python.exe -m pip install --upgrade pip
.\.venv-rdf\Scripts\python.exe -m pip install -r requirements-rdf.txt
validate-rdf.cmd

Expected validation results:

- rdf/examples/passing-report.ttl -> Conforms: True
- rdf/examples/failing-unresolved-exception.ttl -> Conforms: False

Recorded local outputs are in rdf/results/.

## Web Brain operating note

The public TheBrain map at <https://bra.in/4j3BPE> mirrors this repository's status. It is a
publication and status map, not canon: where the map and the repository disagree, the repository
is right. The rules for updating it — single-writer discipline, snapshot before sync, the public
safety red lines, and the promotion gate — are in
[`docs/web-brain-operating-note.md`](docs/web-brain-operating-note.md).

## Licence

See `LICENSE`.
