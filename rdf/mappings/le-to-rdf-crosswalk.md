# Logical English to RDF crosswalk

Status: candidate mapping, generated 2026-12-05. This is not LodgeiT canon.

| Logical English v0.2 template | RDF mapping |
|---|---|
| a report contains a claim | ?report acct:containsClaim ?claim |
| a claim is material | ?claim a acct:MaterialClaim |
| an actor prepared a claim | ?claim acct:preparedBy ?actor |
| an actor is responsible for a claim | ?claim acct:responsibleActor ?actor |
| an evidence item is linked to a claim | ?claim acct:evidence ?evidence / inverse acct:supportsClaim |
| an evidence item is valid | ?evidence acct:valid true |
| an evidence item is superseded | ?evidence acct:superseded true |
| an evidence item has source a source | ?evidence acct:source ?source |
| an evidence item has timestamp a timestamp | ?evidence acct:generatedAtTime ?timestamp |
| an evidence item has system or actor an actor | ?evidence acct:generatedBy ?actor |
| an actor reviewed a claim | ?claim acct:reviewedBy ?actor |
| an actor is authorized to review a claim | ?claim acct:authorizedReviewer ?actor |
| an actor has a conflict of interest on a claim | ?claim acct:reviewerConflict ?actor |
| a claim has unresolved exception an exception | ?claim acct:unresolvedExceptionItem ?exception |
| a report has completed required assurance procedures | ?report acct:assuranceProceduresCompleted true |

## Layer boundary

RDF stores the graph facts and vocabulary. SHACL checks structural accountability constraints. Logical English remains the proof/explanation gate for derived concepts such as accountable claim, accountable report, and trustworthy report.
