# Logical English to RDF crosswalk

Status: candidate mapping for v0.6. Not LodgeiT canon.

`tests/run_all_layers.py` implements this table when it turns a test case into
Turtle. If the table and the runner disagree, the runner is what was tested.

## Input facts

| Logical English v0.6 sentence | RDF |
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
| a claim has accepted exception an exception | `?claim acct:acceptedExceptionItem ?exception` |
| a report has accepted exception for the whole report an exception | `?report acct:acceptedExceptionItem ?exception` |
| an actor accepted an exception | `?exception acct:acceptedBy ?actor` |
| an exception has acceptance reason a reason | `?exception acct:acceptanceReason ?reason` |
| a claim has evidence level L | `?claim acct:evidenceLevel acct:<camel(L)>` |
| a report requires review L | `?report acct:requiredReview "L"` (independent or single_principal) |
| an actor is a person | `?actor a acct:Person` |
| an actor is an agent | `?actor a acct:Agent` |
| an actor signed off a report | `?report acct:signedOffBy ?actor` |
| a report rests on a prior report | `?report acct:restsOn ?prior` |
| a prior report has its assessed result linked to a claim | `?claim acct:citesAssessedResult ?prior` |
| a report is at link L | `?report acct:atLink "L"` |
| a report is an individual return with no accounts | `?report acct:individualReturnNoAccounts true` |
| a report has completed required assurance procedures | `?report acct:assuranceProceduresCompleted true` |

A fact that is absent in Logical English is absent in RDF.

## Results (output only; never in input)

| Logical English v0.6 result | RDF |
|---|---|
| a report has own accountability V | `?report acct:hasOwnAccountability acct:<V value>` |
| a report has effective accountability V | `?report acct:hasEffectiveAccountability acct:<V value>` |
| a report has own review value V | `?report acct:hasOwnReviewValue acct:<V value>` |
| a report has effective review value V | `?report acct:hasEffectiveReviewValue acct:<V value>` |
| a report is trustworthy | `?report a acct:TrustworthyReport` |
| a claim fails accountability with reason R | `?claim acct:failsWithReason acct:<R in camelCase>` |
| a report is rejected as a whole with reason R | `?report acct:rejectedWithReason acct:<R in camelCase>` |
| a claim carries notice N | `?claim acct:carriesNotice acct:<N in camelCase>` |

Accountability values: accountable, accepted with exceptions, failed. Review
values: independent, single principal, unreviewed.

## Data gate violations the shapes cannot express

`self_citation` (a claim cites the assessed result of its own report) and
`circular_chain` (a cycle in restsOn) are detected by the runner's graph check
(`gate_chain_violations`), not by SHACL. A case with either is reported as a
data violation and the rules are skipped for that case (W10).
