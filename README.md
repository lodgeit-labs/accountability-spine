# Accountability Spine (Logical English kit)

**Status: experimental constraint candidate, v0.4. Not LodgeiT canon.**

A small gate that decides whether a report may be relied on, and names the
reason when it may not. The rules are written in Logical English. One set of
test cases is run through every layer of the kit, and any disagreement between
layers fails the build.

The primary engine is [Logical English 2](https://github.com/LogicalContractsOrg/LogicalEnglish2)
(LE2). The same rules also run on the
[original Logical English engine](https://github.com/LogicalContracts/LogicalEnglish).

## What it says

A report is **accountable** only if it has at least one material claim, every
claim in it is marked material or immaterial, and every material claim has:

- a recorded preparer;
- a responsible actor;
- valid supporting evidence that has not been superseded;
- traceable provenance for that evidence (source, timestamp, system or actor);
- a review by an authorised reviewer who did not prepare the claim, is not
  responsible for it, and has no conflict of interest;
- no unresolved exception.

Every material claim also carries an **evidence level**: ledger only, client
confirmed, document held, or connected system. A ledger export alone cannot
support a trustworthy report.

A report is **trustworthy** only if it is accountable, its required assurance
procedures are complete, a person signed it off, and no material claim rests on
ledger-only evidence. Every actor is marked as a person or an agent; an agent
sign-off does not count.
**Trust is derived from these conditions. It is never asserted as a fact.**

Two further states, neither of them a failure:

- **Lodged, with accepted exceptions**: the report is otherwise sound but a
  material claim, or the report as a whole, has an accepted exception. It is
  never trustworthy.
- **Prepared, not independently reviewed**: a sole practitioner's report that is
  otherwise sound but has no independent review.

A report under assessment is always in exactly one of four states: accountable,
lodged with accepted exceptions, prepared but not independently reviewed, or
failed.

When a report fails, the rules say why:

- twelve reasons a claim can fail, for example `missing_preparer`,
  `evidence_level_not_stated` or `responsible_actor_review_prohibited`;
- one reason a report can be rejected as a whole: `missing_material_claim`;
- three notices, which are reported but do not fail the claim, for example an
  extra evidence item that has been superseded.

The full list of names is in [`docs/DECISIONS.md`](docs/DECISIONS.md), with the
decisions behind the rules and the questions that are still open.

## The layers, and what each one is for

| Layer | Where | Job | Does not |
|---|---|---|---|
| Logical English rules | `le/` | **Decide**, and give reasons | Assume a missing fact is harmless |
| Prolog mirror | `tests/mirror_v0_4.pl` | Catch faults in a Logical English engine | Prove the rules are right. It restates the same rules, by the same author. |
| SHACL data gate | `rdf/shapes/` | Check the input is complete and well formed | Decide accountability |
| RDF vocabulary | `rdf/ontology/` | Name things | Assert results |
| Test cases | `tests/cases.json` | State, by hand, what the right answer is for each case | Get generated from any layer |

Whether a rule is right is settled by the hand-written expected results and by
review. Agreement between the layers shows only that they implement the same
thing.

## Where it comes from

The concepts are narrowed from the *Accountability Ontology Prototype in RDF*
published on the Digital Financial Reporting blog (Seattle Method):
<https://digitalfinancialreporting.blogspot.com/2026/11/accountability-ontology-prototype-in-rdf.html>

That ontology is treated here as a **candidate external ontology**. This kit does
not import it and is **not yet a profile of it**: a report that passes this gate
does not satisfy that ontology's own shapes. The accurate description today is
an executable gate whose terms are aligned to that ontology. The rules and tests
in this repository are original work; no ontology files are copied.

## What is in the kit

| Path | What it is |
|---|---|
| `le/accountability_spine_v0_4.le` | The Logical English rules and queries. |
| `le/accountability_spine_v0_4_with_cases.le` | The same, with all test cases as scenarios. Generated; load this one to try it in an engine. |
| `tests/cases.json` | The one set of test cases: facts and hand-written expected results. |
| `tests/run_all_layers.py` | Runs every case through every layer and compares. |
| `tests/check_rule_coverage.py` | Removes each rule condition in turn and checks that a case notices. |
| `tests/mirror_v0_4.pl` | The Prolog mirror. |
| `tests/harness_le2.pl`, `tests/harness_classic.pl` | Small Prolog harnesses, one per engine. |
| `rdf/` | RDF vocabulary, SHACL data gate, crosswalk, and one generated Turtle file per case. |
| `docs/DECISIONS.md` | The rule decisions, who made them, and what is still open. |
| `results/` | Raw output of the runs recorded below. |
| `schemas/` | Draft JSON Schemas for wrapping a calculator output as an accountable claim. Experimental; not validated against real payloads. Extended on 28 December 2026 for the evidence level, accepted exceptions and actor kind; the four v0.4 decisions of 24 December (preparer, materiality, notices) are not yet in them. |

## Run the tests

You need Python 3.9+, SWI-Prolog (`swipl` on your PATH) and git.

```
git clone https://github.com/lodgeit-labs/accountability-spine
git clone https://github.com/LogicalContractsOrg/LogicalEnglish2
cd accountability-spine
pip install -r requirements-rdf.txt
python tests/run_all_layers.py --le2 ../LogicalEnglish2
```

Expected last line, with exit code 0:

```
69 of 69 cases agree across le2, mirror, data
```

Options:

- `--classic <folder>` also runs the original engine
  (`https://github.com/LogicalContracts/LogicalEnglish`).
- With no engine given, only the mirror and the data gate run, and the output
  says so. That is not a test of the Logical English rules.
- `--json` gives a machine-readable report. `--only <case id>` runs one case.
- `--write-generated` refreshes the generated `.le` and `.ttl` files after you
  edit `cases.json` or the rules.

Exit codes: `0` everything agrees, `1` a disagreement, `2` a tooling problem
(for example `swipl` not found).

## What the tests check

There are 69 cases. Each one lists its facts and the expected results. For each
case:

1. Every rules layer (each engine, and the mirror) must give exactly the
   expected accountable reports, trustworthy reports, lodged reports,
   prepared-not-reviewed reports, claim failure reasons, report failure
   reasons, failed reports and notices.
2. The data gate must give exactly the expected data violations.
3. Where the data gate and the rules make the same check (materiality stated,
   preparer recorded, evidence level stated), they must report it for the same
   claims.
4. Every report under assessment must be in exactly one of the four states:
   never two, never none.
5. The reason and notice names in the rules, the mirror, the RDF vocabulary and
   the SHACL shapes must be exactly the one list in `cases.json`.

Separately, `tests/check_rule_coverage.py` removes each of the 93 "and"
conditions in the rules, one at a time, and checks that at least one case then
disagrees. All 93 removals are noticed.

## What has been verified

| Run | Environment | Result |
|---|---|---|
| All 69 cases, LE2 + original engine + mirror + data gate | Linux, SWI-Prolog 9.0.4, LE2 `a3c2da76`, original engine `1b31805c`, pyshacl 0.40.2 | 69 of 69 agree |
| Rule coverage on LE2 | same | 93 of 93 condition removals noticed |

v0.4 has been run on Linux only. It has not been run on Windows. The first
commit (the five decisions of 24 December) was written by Fable and reviewed
independently on 28 December 2026. The four changes approved on 28 December
2026 were written by ClawDog and have been reviewed independently by a reviewer
other than their author; the review is in
[`docs/reviews/2026-12-28-v0.4-changes-independent-review.md`](docs/reviews/2026-12-28-v0.4-changes-independent-review.md).

## What this does not prove, and what is still open

- **That the rules are the right rules.** Five rule questions were decided on
  24 December 2026, and four changes were approved on 28 December 2026. Eight
  more choices were made by the author to write v0.4 and are waiting for a
  decision. All three lists are in `docs/DECISIONS.md`.
- **That this is a profile of the external ontology.** It is not yet. See
  "Where it comes from".
- **That it works on real data.** Every case is a small made-up example. No
  real calculator output has been put through the gate.
- **That the JSON Schemas match v0.4.** They only partly do: they were extended
  for the 28 December changes, but they predate the preparer and materiality
  requirements of 24 December.
- **That the mapping to SBRM or XBRL (Project Tavi) is settled.** The working
  position is that a claim wraps one or more reporting facts and is not the
  fact itself.
- **Anything about other engine versions.** The commits tested are LE2
  `a3c2da760d0f319edca802622c46350816ca374f` and the original engine
  `1b31805c917d2e857e95ad66352d1465658fa3e6`.
- **Coverage has limits.** The coverage check does not remove the first
  condition of a rule, and removing a condition is only one way a rule can be
  wrong.

## Things to know before editing the rules

**On both engines: template wording must be unique.** The engines ignore the
type words between asterisks. `*a claim* is accountable` and `*a report* is
accountable` become the same predicate, so a query about reports also returns
claims. That is why the rules say `is an accountable claim` and `is an
accountable report`. LE2 warns about this when it loads a file; the original
engine does not.

**On LE2: avoid the wording of built-in templates.** `is superseded` is one;
the rules say `has been superseded`.

**On the original engine only:**

- Do not use underscores in names inside scenarios. `claim_c1` is read
  differently depending on where it sits in the sentence. The generated
  scenarios write `claim c1`. LE2 handles both forms.
- Write one condition per line, and put the body of `it is not the case that`
  on its own indented line.
- Keep Unix (LF) line endings.

The rules follow all of these so that they run on both engines. Comparisons
treat a space and an underscore in a name as the same.

**An engine may return the same answer more than once,** once for each way of
proving it. Answers are compared as sets.

## RDF and the SHACL data gate

See [`rdf/README.md`](rdf/README.md). In short: the SHACL shapes check that the
input is complete and well formed, and reject input that asserts a result such
as "this report is trustworthy". They do not decide accountability.

## Web Brain operating note

The public TheBrain map at <https://bra.in/4j3BPE> mirrors this repository's status. It is a
publication and status map, not canon: where the map and the repository disagree, the repository
is right. The rules for updating it — single-writer discipline, snapshot before sync, the public
safety red lines, and the promotion gate — are in
[`docs/web-brain-operating-note.md`](docs/web-brain-operating-note.md).

## Licence

See `LICENSE`.
