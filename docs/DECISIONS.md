# Accountability Spine: rule decisions (v0.6)

**Status:** record of decisions. The rules remain an experimental candidate, not LodgeiT canon.

## Decided by Andrew

D1 to D5 (24 December 2026), C1 to C4 (28 December 2026, also called D6 to D9), and
D10 to D14 (1 January 2027) stand unchanged. In particular: a sole practitioner works
alone and that is not a failure; no sign-off by a person is not a failure, only not
trustworthy; the spine judges the accounts and lodgement depends on the chain;
accepting exceptions is routine and recorded. See the v0.5 record for the earlier text.

## Proposed working design for v0.6 (W1 to W12). NOT ruled by Andrew.

Implemented as described unless marked. Views are ClawDog's.

| # | Item | As built | My view |
|---|---|---|---|
| W1 | Two results: Accountability (accountable > accepted_with_exceptions > failed) and Review (independent > single_principal > unreviewed); drop "prepared but not independently reviewed". | Done. Every report under assessment has one own and one effective value on each result; the runner asserts it. | Agree. |
| W2 | Each result has an own value and an effective value, the weakest over the whole chain. | Done with positive carry-forward rules (`has effective failure`, `has effective accepted exception`, `has effective unreviewed claim`, `has effective single-principal review signal`, `has effective ledger-only claim`). | Agree. |
| W3 | Positive rules; negation only in the final summary. | Followed, except that the chain-citation rule negates `has effective failure` (a positive predicate) inside `has its assessed result support`, and that predicate feeds a claim failure reason that feeds own failure. LE2 therefore still warns non-stratified (predicates listed in the handoff). The gate rejects cycles, so the instance graph is acyclic. | The warning is a real loop at predicate level; acceptable only because circular input never reaches the rules (W10). |
| W4 | Review levels per material claim; report takes weakest material claim. independent: authorised person, not preparer, not responsible, no conflict. single_principal: no independent review, but a person reviewed the claim or a responsible person signed off the report. unreviewed: neither. | Done. | Agree. |
| W5 | Required minimum review on the report (independent or single_principal; default independent); below minimum fails with `review_below_required_minimum`; replaces the one-person declaration; two people acting is not a failure. | Done. One difference of reading: "a person responsible for the claim signed off the report" is implemented as that responsible person signing off; a sign-off by a different person does not count (W4's literal words). | Agree; flagged for Andrew. |
| W6 | Only people count: responsible actor must be a person, review counts only if a person did it, sign-off and acceptance by a person; agent may prepare. Work with no responsible person fails. | Done; the failure reason reuses `missing_responsible_actor` and now means "no responsible person". My own wording would be a new name, but reuse avoids name churn. | Agree; Andrew has not ruled. |
| W7 | One exception model at both levels; open unless validly accepted (person + reason); open fails the claim or the report. | Done. Claim: `unresolved_exception`. Report: `unresolved_report_exception` (new name). An invalid acceptance leaves it open. | Agree. |
| W8 | Trustworthy: effective accountability accountable, effective review independent, person signed-off, assurance complete, no effective ledger-only claim. | Done. Note: trust does NOT require the prior link to be trustworthy, only accountable and independent in effect (no effective ledger-only). So a report resting on an accountable-but-unsigned link can be trustworthy itself. | Flag: this differs from v0.5; I think W8's words are right, but Andrew may want the stronger rule. |
| W9 | Citation only if rests_on, prior under assessment, prior not failed; resting on failed/unassessed fails with a named reason. | Done: `rests_on_failed_link`, `rests_on_unassessed_link`. A citation without rests_on is simply not support (`missing_supporting_evidence`) - that is what stops p9. | Agree. |
| W10 | Circular input never reaches the rules; data gate rejects with named violations; runner does not hang, reports and skips rules. | Done in the runner's graph check (`self_citation`, `circular_chain`); SHACL shapes cannot traverse. Runner prints "rules skipped for <id>" and treats the case as data-only. | Agree. |
| W11 | Core + Australian profile. | Done: profile supplies link names, tax-return-needs-statements with the individual-return exception, and lodgement display. | Agree. |
| W12 | Evidence level on material claims only. | Done. | Agree. |

## Questions for Andrew

1. W6 name: keep `missing_responsible_actor` or rename to a person-specific name?
2. W8: should trust also require the prior link to be trustworthy?
3. Should single_principal require the responsible person themselves to sign off, or any person?
4. The non-stratified predicate loop (W3): accept, or redesign the citation rule (e.g. assess citations against the prior's raw facts only)?

## Names (one list checked across every layer)

- Claim failure reasons (7): materiality_not_stated, evidence_level_not_stated,
  missing_preparer, missing_responsible_actor, missing_supporting_evidence,
  missing_traceable_provenance, unresolved_exception.
- Report failure reasons (6): missing_material_claim, review_below_required_minimum,
  unresolved_report_exception, rests_on_unassessed_link, rests_on_failed_link,
  missing_required_prior_link.
- Notices (3): unusable_evidence_item, ineligible_reviewer,
  unresolved_exception_on_immaterial_claim.
- Data violations (10): materiality_not_stated, materiality_contradictory,
  missing_preparer, evidence_level_not_stated, actor_kind_not_stated,
  actor_kind_contradictory, derived_fact_asserted, malformed_value, self_citation,
  circular_chain.
- Accountability values (3): accountable, accepted_with_exceptions, failed.
- Review values (3): independent, single_principal, unreviewed.
- Required review values (2): independent, single_principal.
- Evidence levels (4): ledger_only, client_confirmed, document_held, connected_system.
- Australian profile links (5): source_records, ledger, financial_statements,
  tax_return, lodgement.
