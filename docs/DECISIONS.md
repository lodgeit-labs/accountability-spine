# Accountability Spine: rule decisions (v0.5)

**Status of this file:** record of decisions. The rules themselves remain an
experimental candidate, not LodgeiT canon.

Only Andrew Noble decides what a rule means. "Decided" has his answer and a
date. "Proposed, working design" is what v0.5 implements pending his decision.

## Decided (carried from v0.4, still in force)

| # | Decision |
|---|---|
| D1 | A material claim with no recorded preparer is not accountable. |
| D2 | A reviewer must not be responsible for the claim, as well as not having prepared it. |
| D3 | Every claim must be marked material or not material. |
| D4 | An extra bad reviewer or a superseded evidence item does not spoil a good claim, but is reported as a notice. |
| D5 | A report with no material claim is rejected as a whole: `missing_material_claim`. |

## Decided by Andrew Noble on 1 January 2027

| # | Decision | How v0.5 implements it |
|---|---|---|
| D10 | A sole practitioner works alone. It is a fact about the practice or job, not about whichever actor prepared a claim. An agent may prepare the work; the practitioner is still a sole practitioner. The job then shows "Prepared, not independently reviewed" when it has no independent review, and that is not a failure. | The declaration is on the report (`one_person_job`), not on an actor. Review failure reasons are suppressed for a claim in a report with a consistent one-person declaration. |
| D11 | A report with no sign-off by a person is not a failure. It is only not trustworthy. | Sign-off is a trust condition only. |
| D12 | The spine judges the accounts, not the lodgement. Lodgement depends on a chain of verification wherever there is a set of accounts. The only exception is a person with a tax return but no business or investment portfolio with a set of financial statements (Australia). | Chain rules are in the core; the Australian profile requires a tax return to rest on financial statements unless the report is an individual return with no accounts (`missing_required_prior_link`). |
| D13 | The approach should generalise across jurisdictions where possible. | Core has no country in it; link names, required links and display names are in the Australian profile. |
| D14 | Accepting exceptions will be routine. The design makes accepting an exception a normal, recorded act. | Accepted exceptions produce the stage-neutral result "accepted with exceptions"; acceptance needs a person and a reason. |

## Proposed, working design (Fable's F-a to F-f, implemented; Andrew has not decided)

| # | Proposal | What v0.5 does | My view |
|---|---|---|---|
| F-a | A chain of links, same rules at each: source records, ledger, financial statements, tax return, lodgement. A claim may cite the assessed result of the link before it. A link cannot have a better result than the link it rests on. A return resting on unassessed statements cannot be trustworthy. | `rests_on`, `assessed_result_linked`; weaker-link and failed-link rejections; trust requires the prior link to be trustworthy. One level only (not transitive). | Agree with the direction. Rank order assumed: accountable > accepted with exceptions > prepared, not independently reviewed > failed. |
| F-b | Two layers: a country-free core and a jurisdiction profile. | Core rules and results in the first part of the `.le` file; Australian profile (link names, required link, one-person declaration naming, lodgement display) in the second. | Agree. One residual leak: the reason name `missing_required_prior_link` is in the core vocabulary; the *requirement* itself is profile-only. |
| F-c | Stage-neutral core results; no core result contains "lodged". "Accepted with exceptions" is the core name; a profile may display "Lodged, with accepted exceptions" at the lodgement link only. | Core results: accountable, accepted with exceptions, prepared but not independently reviewed, failed. Profile rule `shown as lodged with accepted exceptions` fires only at the lodgement link. | Agree. |
| F-d | An exception is accepted only by a person, recording who and a reason. An acceptance with no person or no reason does not count. | `validly accepted` requires an accepting person who is not an agent, and an acceptance reason. An invalid acceptance leaves the exception open (`unresolved_exception`). | Agree. |
| F-e | Sole practitioner is checkable: two different people acting on the job (prepare, responsible, sign off) makes the declaration inconsistent and the report fails with a named reason. Agents do not count. | `one_person_declaration_inconsistent` (two different people) and `one_person_declaration_without_a_person` (no person acts at all). | Agree; added the second reason for the agent-only case (required case 4). |
| F-f | Every report gets exactly one result, each positively defined; no result defined as "none of the others". | Each of the four results has its own positive rule. A report in zero or two results fails the test runner. | Agree. |

## Questions for Andrew / Fable

- Is the rank order of results (accountable > accepted with exceptions >
  prepared, not independently reviewed > failed) right?
- Should the chain be transitive (a lodgement resting on statements resting on
  a ledger)?
- Should `missing_required_prior_link` be renamed to a neutral core name?

## Names (one list for every layer)

- **Claim failure reasons (12):** `materiality_not_stated`,
  `evidence_level_not_stated`, `missing_preparer`,
  `missing_responsible_actor`, `missing_supporting_evidence`,
  `missing_traceable_provenance`, `missing_review`, `unauthorized_reviewer`,
  `self_review_prohibited`, `responsible_actor_review_prohibited`,
  `reviewer_conflict_of_interest`, `unresolved_exception`.
- **Report failure reasons (6):** `missing_material_claim`,
  `one_person_declaration_inconsistent`,
  `one_person_declaration_without_a_person`, `rests_on_failed_link`,
  `rests_on_weaker_link`, `missing_required_prior_link`.
- **Notices (3):** `unusable_evidence_item`, `ineligible_reviewer`,
  `unresolved_exception_on_immaterial_claim`.
- **Data violations (8):** `materiality_not_stated`,
  `materiality_contradictory`, `missing_preparer`,
  `evidence_level_not_stated`, `actor_kind_not_stated`,
  `actor_kind_contradictory`, `derived_fact_asserted`, `malformed_value`.
- **Core results (4):** accountable, accepted with exceptions, prepared but not
  independently reviewed, failed.
- **Evidence levels (4):** `ledger_only`, `client_confirmed`, `document_held`,
  `connected_system`.
- **Australian profile link names (5):** `source_records`, `ledger`,
  `financial_statements`, `tax_return`, `lodgement`.

## Cases whose expected result changed from v0.4

| Case | v0.4 result | v0.5 result | Changed by |
|---|---|---|---|
| `sp_sole_practitioner_no_review` (renamed `sp_agent_prepares_sole_practitioner_signs`) | prepared, not independently reviewed (sole practitioner on an actor) | prepared, not independently reviewed (declaration on the job) | D10, F-e |
| `sp_sole_practitioner_independent_review` | accountable + trustworthy | accountable + trustworthy, declaration consistent | D10 |
| `ae_claim_accepted_exception` | lodged with accepted exceptions | accepted with exceptions | F-c |
| `ae_report_accepted_exception` | lodged with accepted exceptions | accepted with exceptions | F-c |
| `ae_acceptance_*` (new) | — | acceptance without a person or reason leaves the exception open | F-d |
| `ak_no_signoff` | accountable only | accountable only (unchanged) | D11 |
| `sp_sole_practitioner_unauthorised_reviewer`, `sp_sole_practitioner_conflicted_reviewer` | prepared, not independently reviewed | dropped: the reviewer rules are unchanged but a conflicted reviewer on a one-person job is still reported as prepared-not-reviewed; not re-tested | F-e |
| `ch_*` (new) | — | chain results | F-a |
| `au_*` (new) | — | profile results | D12 |
