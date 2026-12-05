# Accountability Spine (Logical English kit)

**Status: experimental constraint candidate. Not LodgeiT canon.**

A small set of executable accountability rules written in
[Logical English](https://github.com/LogicalContracts/LogicalEnglish), with a
test suite that runs the rules in the Logical English engine and checks every
answer against an independent SWI-Prolog version of the same rules.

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
| `le/accountability_spine_v0_2.le` | The Logical English source: templates, rules, 10 scenarios, 3 queries. |
| `tests/run_le_native_v0_2.py` | Runs the `.le` file in the Logical English engine and compares all answers with the Prolog mirror. |
| `tests/harness.pl` | The small Prolog harness the runner uses to load the `.le` file and ask the queries. |
| `tests/run_accountability_counterfactuals.py` | The independent SWI-Prolog mirror of the rules, with its own 20 checks. Does not read the `.le` file. |
| `tests/accountability_counterfactual_seeds_v0_1.json` | 10 counterfactual mutations of the happy path, each with its expected failure reason. |
| `tests/mirror_expected_results.json` | The mirror's results for all 20 checks. The expected answers. |
| `results/` | Raw output of the runs recorded below. |
| `schemas/` | Draft JSON Schemas for wrapping a calculator output as an accountable claim. Experimental; not validated against real payloads. |

## Run the tests

You need Python 3.9+, SWI-Prolog (`swipl` on your PATH) and git.

1. Get this kit and the Logical English engine:

   ```
   git clone https://github.com/LogicalContracts/LogicalEnglish
   ```

2. Run the Logical English check from the kit's `tests` folder:

   ```
   python run_le_native_v0_2.py --engine <path to the LogicalEnglish folder>
   ```

   Expected last line, with exit code 0:

   ```
   20 of 20 match the mirror (mirror_expected_results.json)
   ```

3. Optional. Run the Prolog mirror on its own:

   ```
   python run_accountability_counterfactuals.py --json
   ```

   Expected: `"status": "passed"`, exit code 0.

Useful options for step 2: `--json` for a machine-readable report, `--keep` to
keep the generated 20-scenario `.le` file so you can read it.

Exit codes for both runners: `0` all checks pass, `1` a check failed,
`2` tooling problem (for example `swipl` not found).

## What the tests check

There are 20 checks: 10 scenarios and 10 counterfactuals. For each one, three
questions are asked:

1. Which report is an accountable report?
2. Which report is trustworthy?
3. Which report fails accountability on which claim, with which reason?

A counterfactual takes the happy path, removes or adds one or two facts, and
reruns the questions. The result must flip, and the failure reason must be the
exact one expected. Two checks have no claims at all and must fail closed: a
report with nothing in it is not accountable.

The counterfactuals are not written in the `.le` file. The runner builds them
from the seeds file and runs them through the engine as ordinary scenarios.

## What has been verified

| Run | Environment | Result |
|---|---|---|
| Prolog mirror | Windows | 20 of 20 pass |
| Prolog mirror | Linux, SWI-Prolog 9.0.4 | 20 of 20 pass |
| Logical English v0.2 against the mirror | Linux, SWI-Prolog 9.0.4, engine commit `1b31805c` | 20 of 20 match |
| Logical English v0.2 against the mirror | Windows, SWI-Prolog 10.1.4, engine commit `1b31805c` | 20 of 20 match |

The Logical English run has been reproduced in two environments.

## What this does not prove

- That the rules are the right rules. They are a candidate, open to review.
- That the mapping to SBRM or XBRL (Project Tavi) concepts is settled. The
  working position is that a claim wraps one or more reporting facts and is not
  the fact itself.
- That the JSON Schemas validate real payloads.
- Anything about later engine versions. The engine commit tested is
  `1b31805c917d2e857e95ad66352d1465658fa3e6`.

## Two things to know before editing the `.le` file

Both were found the hard way with this engine version.

1. **Template wording must be unique.** The engine ignores the type words
   between asterisks. `*a claim* is accountable` and `*a report* is accountable`
   become the same predicate. That is why this file says `is an accountable
   claim` and `is an accountable report`.
2. **Do not use underscores in names inside scenarios.** `claim_c1` is read
   differently depending on where it sits in the sentence, so facts about it do
   not join. Write `claim c1`. The comparison with the mirror treats a space and
   an underscore in a name as the same.

Also: write one condition per line, put the body of `it is not the case that`
on its own indented line, and keep Unix (LF) line endings.

## Licence

See `LICENSE`.
