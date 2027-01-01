# Accountability Spine (Logical English kit)

**Status: experimental constraint candidate, v0.6. Not LodgeiT canon.**

Built on Andrew's decisions D1 to D14 and on the proposed working design W1 to W12
(Gemini's review of v0.5 with Fable's additions). See `docs/DECISIONS.md`.

## What it says

Every report under assessment gets **two results**, each with an **own** value
(from its own facts) and an **effective** value (the weakest of its own value
and the effective value of every link it rests on, across the whole chain):

- **Accountability:** accountable > accepted_with_exceptions > failed
- **Review:** independent > single_principal > unreviewed

**Trustworthy** is derived and is the only top result: effective accountability
is accountable, effective review is independent, a person signed off, assurance
procedures are complete, and no material claim in the report or any link it
rests on is ledger only.

An exception (on a claim or on the report) is open unless validly accepted by a
person with a recorded reason. Only people count: the responsible actor must be
a person, a review counts only if a person did it, sign-off and acceptance are
by a person. An agent may prepare.

A report states a required minimum review level (`independent` or
`single_principal`; default `independent`). A report below its minimum fails
with `review_below_required_minimum`.

The chain: a claim may cite the assessed result of a prior report only if its
report rests on that prior report, the prior report is under assessment and has
not failed. Resting on an unassessed or failed link fails.

The Australian profile names the links, requires a tax return to rest on
financial statements unless it is an individual return with no accounts, and
shows "Lodged, with accepted exceptions" at the lodgement link only.

## Checks

```
python3 tests/run_all_layers.py --le2 <LogicalEnglish2> --classic <LogicalEnglish> --require-engines --check-generated
sha256sum -c SHA256SUMS.txt
python3 tests/check_rule_coverage.py --le2 <LogicalEnglish2>
```
