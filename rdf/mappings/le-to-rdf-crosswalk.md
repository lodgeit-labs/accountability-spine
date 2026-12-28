# Logical English to RDF crosswalk

Status: candidate mapping for v0.4. Not LodgeiT canon.

`tests/run_all_layers.py` implements this table when it turns a test case into
Turtle. If the table and the runner disagree, the runner is what was tested.

## Input facts

| Logical English v0.4 sentence | RDF |
|---|---|
| a report is under assessment | `?report a acct:Report` |
| a report contains a claim | `?report acct:containsClaim ?claim` (and `?claim a acct:Claim`) |
| a claim is material | `?claim a acct:MaterialClaim` |
| a claim is immaterial | `?claim a acct:ImmaterialClaim` |
| an actor prepared a claim | `?claim acct:preparedBy ?actor` |
| an actor is responsible for a claim | `?claim acct:responsibleActor ?actor` |
| an evidence item is linked to a claim | `?claim acct:evidence ?evidence` |
| an evidence item is valid | `?evidence acct:valid true` |
| an evidence item has been superseded | `?evidence acct:superseded true` |
| an evidence item has source a source | `?evidence acct:source ?source` |
| an evidence item has timestamp a timestamp | `?evidence acct:generatedAtTime ?timestamp` (xsd:dateTime) |
| an evidence item has system or actor an actor | `?evidence acct:generatedBy ?actor` |
| an actor reviewed a claim | `?claim acct:reviewedBy ?actor` |
| an actor is authorized to review a claim | `?claim acct:authorizedReviewer ?actor` |
| an actor has a conflict of interest on a claim | `?claim acct:reviewerConflict ?actor` |
| a claim has unresolved exception an exception | `?claim acct:unresolvedExceptionItem ?exception` |
| a report has completed required assurance procedures | `?report acct:assuranceProceduresCompleted true` |
| a claim has accepted exception E | `?claim acct:acceptedExceptionItem ?exception` |
| a report has accepted exception for the whole report E | `?report acct:acceptedExceptionItem ?exception` |
| a claim has evidence level L | `?claim acct:evidenceLevel acct:<L in camelCase>` (ledgerOnly, clientConfirmed, documentHeld, connectedSystem) |
| an actor is a sole practitioner | `?actor acct:solePractitioner true` |
| an actor is a person | `?actor a acct:Person` |
| an actor is an agent | `?actor a acct:Agent` |
| an actor signed off a report | `?report acct:signedOffBy ?actor` |

A fact that is absent in Logical English is absent in RDF. For example, an
evidence item that is not valid has no `acct:valid` triple.

## Results (output only; never in input)

| Logical English v0.4 result | RDF |
|---|---|
| a claim is an accountable claim | `?claim a acct:AccountableClaim` |
| a report is an accountable report | `?report a acct:AccountableReport` |
| a report is trustworthy | `?report a acct:TrustworthyReport` |
| a claim fails accountability with reason R | `?claim acct:failsWithReason acct:<R in camelCase>` |
| a report is rejected as a whole with reason R | `?report acct:rejectedWithReason acct:<R in camelCase>` |
| a claim carries notice N | `?claim acct:carriesNotice acct:<N in camelCase>` |
| a report is lodged with accepted exceptions | `?report a acct:LodgedWithAcceptedExceptionsReport` |
| a report is prepared but not independently reviewed | `?report a acct:PreparedNotReviewedReport` |

Example: `missing_preparer` is `acct:missingPreparer`.

## Layer boundary

RDF names things. SHACL checks that input data is complete and well formed.
Logical English decides, and gives reasons. See `docs/DECISIONS.md`.
