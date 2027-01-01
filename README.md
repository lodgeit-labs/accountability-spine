# Accountability Spine (Logical English kit)

**Status: experimental constraint candidate, v0.5. Not LodgeiT canon.**

A small gate that decides whether a report may be relied on, and names the
reason when it may not. The rules are written in Logical English. One set of
test cases is run through every layer of the kit, and any disagreement between
layers fails the build.

The primary engine is [Logical English 2](https://github.com/LogicalContractsOrg/LogicalEnglish2)
(LE2). The same rules also run on the
[original Logical English engine](https://github.com/LogicalContracts/LogicalEnglish).

v0.5 is built on Andrew's direction of 1 January 2027 (D10 to D14) and on the
working design F-a to F-f recorded in `docs/DECISIONS.md` (proposed, not
decided).

## What it says

The file has a **core** with no country in it, and an **Australian profile**
on top.

Core results (stage-neutral; no core result contains the word "lodged"):

- **Accountable** — every material claim has a recorded preparer, a responsible
  actor, an evidence level, traceable supporting evidence, a valid independent
  review, and no open exception; the report has no accepted exception and
  rests on a link that is at least as strong.
- **Accepted with exceptions** — the same, except that a material claim or the
  whole report has an exception accepted by a person, with a reason.
- **Prepared, not independently reviewed** — a declared one-person job, with a
  consistent declaration, every material claim accountable apart from review,
  and no independent review.
- **Failed** — a claim fails accountability with a named reason, or the report
  is rejected as a whole with a named reason.

**Trust is derived from these conditions. It is never asserted as a fact.**

The chain: a report may rest on a prior report and cite its assessed result as
evidence. A link cannot have a better result than the link it rests on, and a
report resting on an untrustworthy link is not trustworthy.

The Australian profile names the links (`source_records`, `ledger`,
`financial_statements`, `tax_return`, `lodgement`), requires a tax return to
rest on financial statements unless it is an individual return with no
accounts, and shows "Lodged, with accepted exceptions" at the lodgement link
only.

The full list of names is in [`docs/DECISIONS.md`](docs/DECISIONS.md).

## What has been verified

See `results/` for the recorded run. The commands are:

```
python3 tests/run_all_layers.py --le2 <LogicalEnglish2> --classic <LogicalEnglish> --require-engines --check-generated
sha256sum -c SHA256SUMS.txt
python3 tests/check_rule_coverage.py --le2 <LogicalEnglish2>
```

## What is not updated for v0.5

- `schemas/` are the v0.4 JSON schemas and have not been updated for the v0.5
  fact forms.
- `rdf/mappings/le-to-rdf-crosswalk.md` is the v0.4 crosswalk; the new v0.5
  properties are in the ontology and the shapes but not yet in the crosswalk.
