# Accountability Spine RDF Bundle

Status: **candidate / non-canon**.

Generated: 2026-12-05 by Streamace from the verified Accountability Spine v0.2 Logical English bundle.

## Files

- ontology/accountability-spine.ttl — candidate RDF/OWL vocabulary.
- shapes/accountability-spine.shacl.ttl — SHACL validation shapes for the structural accountability gate.
- examples/passing-report.ttl — happy-path report graph.
- examples/failing-unresolved-exception.ttl — report graph expected to fail because trust/accountability is blocked by an unresolved exception.
- mappings/le-to-rdf-crosswalk.md — mapping from Logical English templates to RDF predicates/classes.

## Intended architecture

Accountability / ISO / SBRM concepts -> RDF vocabulary and instance graph -> SHACL structural validation -> Logical English proof and explanation -> Counterfactual tests / public Brain status.

## Important boundary

This RDF bundle does **not** replace Logical English. It captures the graph vocabulary and SHACL-checkable structure. Derived conclusions such as AccountableReport and TrustworthyReport remain proof-layer outputs unless and until LodgeiT ratifies an RDF/SHACL inference profile.
## Validation status

SHACL validation was run with the local virtual environment `.venv-rdf` on 2026-12-05.

Expected results were confirmed:

- `examples/passing-report.ttl` -> `Conforms: True`
- `examples/failing-unresolved-exception.ttl` -> `Conforms: False`

The failing fixture produced two intended violations:

1. `acct:unresolvedExceptionItem` violates the max-count-zero claim-accountability gate.
2. `acct:TrustworthyReportCandidateShape` rejects derived trust where a contained material claim has an unresolved exception.

Recorded outputs:

- `results/passing-report-pyshacl.txt`
- `results/failing-unresolved-exception-pyshacl.txt`

## Checksums

`SHA256SUMS.txt` in this directory covers the files here; the repository root
`SHA256SUMS.txt` covers the whole tree. Regenerate both when you change anything
in this directory.
