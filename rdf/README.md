# RDF vocabulary and SHACL data gate

Status: **candidate; not LodgeiT canon.** First generated on 2026-12-05 by
Streamace; revised for v0.4 on 2026-12-24.

## What this layer does

- `ontology/accountability-spine.ttl` names the facts the rules read and the
  results they derive.
- `shapes/accountability-spine.shacl.ttl` is a **data gate**. It checks that
  input data is complete and well formed before the rules run.
- `mappings/le-to-rdf-crosswalk.md` maps each Logical English sentence form to
  its RDF form.
- `examples/` holds one Turtle file per test case. They are **generated** from
  `tests/cases.json`. Do not edit them by hand.

## What this layer does not do

It does not decide whether a claim or a report is accountable. Only the Logical
English rules decide that. In v0.3 the shapes also rejected reports for
accountability reasons, and they disagreed with the rules on ordinary cases.
Those checks have been removed from the shapes.

The classes `AccountableClaim`, `AccountableReport` and `TrustworthyReport`,
and the properties `failsWithReason`, `rejectedWithReason` and `carriesNotice`,
are results. They must not appear in input data, and the data gate rejects input
that asserts them (`derived_fact_asserted`).

## What the data gate checks

| Code | Check |
|---|---|
| `materiality_not_stated` | Every claim in a report is marked material or immaterial. |
| `materiality_contradictory` | No claim is marked both. |
| `missing_preparer` | Every material claim in a report has a recorded preparer. |
| `derived_fact_asserted` | The input does not assert a result. |
| `malformed_value` | Values that are present have the right type. |

The first and third are also checked by the rules. The test runner fails if the
two layers report them for different claims.

## Run it

From the repository root:

```
pip install -r requirements-rdf.txt
python tests/run_all_layers.py
```

This runs every case through the data gate and the Prolog mirror. Add
`--le2 <folder>` to run the Logical English rules as well. See the main README.
