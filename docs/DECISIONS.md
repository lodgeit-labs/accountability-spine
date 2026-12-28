# Accountability Spine: rule decisions

**Status of this file:** record of decisions. The rules themselves remain an
experimental candidate, not LodgeiT canon.

Only Andrew Noble decides what a rule means. Everything under "Decided" has his
answer and a date. Everything under "Proposed, not yet decided" was chosen by
the author of v0.4 (Fable) so that the rules could be written, and is waiting
for a decision.

## Decided

Decided by Andrew Noble on 24 December 2026. The questions and suggested
answers came from the Claude Opus 5.6 review of 23 December 2026, made against
this repository at commit `b0090da`.

| # | Question | Decision | Where it is enforced | Cases |
|---|---|---|---|---|
| D1 | Must the preparer of a claim be recorded? | **Yes.** A material claim with no recorded preparer is not accountable. | Rules: `missing_preparer`. Data gate: `missing_preparer`. | `d1_missing_preparer`, `d1_unrecorded_preparer_reviews` |
| D2 | May the responsible actor be the reviewer? | **No.** A reviewer must not be responsible for the claim, as well as not having prepared it. | Rules: `responsible_actor_review_prohibited`. | `d2_responsible_actor_reviews`, `d2_preparer_reviews_other_responsible` |
| D3 | Must every claim be marked material or not material? | **Yes.** A report containing a claim with no stated materiality is not accountable. | Rules: `materiality_not_stated`. Data gate: `materiality_not_stated`. | `d3_*` |
| D4 | Does an extra bad reviewer, or an extra superseded evidence item, spoil an otherwise good claim? | **No, but report it.** The claim stays accountable and carries a notice. | Rules: notices `ineligible_reviewer`, `unusable_evidence_item`. | `d4_*`, `m5_notice_belongs_to_its_report` |
| D5 | Is an empty report a named failure? | **Yes:** `missing_material_claim`. It applies to any report with no material claim. | Rules: report-level reason `missing_material_claim`. | `tc7_*`, `cf_07_*`, `d3_only_immaterial_claims`, `d5_claim_outside_report` |

### Decided by Andrew Noble on 28 December 2026

Four further changes were approved on 28 December 2026 and applied by ClawDog
to the same v0.4 branch.

| # | Question | Decision | Where it is enforced | Cases |
|---|---|---|---|---|
| D6 | An accepted exception, for a single claim or the whole report. | The job shows **"Lodged, with accepted exceptions"**, never "Trustworthy". An accepted exception on a material claim or for the whole report makes the report lodged. It is not a failure and it is not accountable. | Rules: `check_lodged`, report state `lodged with accepted exceptions`. | `ae_*` |
| D7 | An evidence level on each claim. | Four levels: **ledger only, client confirmed, document held, connected system**. A ledger export alone cannot support "Trustworthy". A material claim with no stated level fails (`evidence_level_not_stated`). | Rules: `evidence_level_not_stated`, trust rule. Data gate: `evidence_level_not_stated`. | `ev_*` |
| D8 | A sole practitioner's job. | Shows **"Prepared, not independently reviewed"**, not a failure. The review-related failure reasons do not apply to a claim prepared by a sole practitioner. | Rules: `check_prepared_not_reviewed`. | `sp_*` |
| D9 | Each actor is marked as a person or an agent. | A person must sign off. A report is trustworthy only if a person signed it off. | Rules: trust rule `signed off by a person`. Data gate: `actor_kind_not_stated`, `actor_kind_contradictory`. | `ak_*`, `t2_*` |

The states are exclusive: a report under assessment is in exactly one of
accountable, lodged with accepted exceptions, prepared but not independently
reviewed, or failed.

## Proposed, not yet decided

Each of these changes or fixes what the rules do. Each is implemented in v0.4
as described, and can be reversed.

| # | Question | What v0.4 does | Why | Alternative |
|---|---|---|---|---|
| P1 | The trust rule had a third condition, "no unresolved material exception". The review showed it could never fail for an accountable report. | **Removed.** A report is trustworthy if it is accountable and its assurance procedures are complete. | A condition that cannot fail does nothing and suggests a check that is not there. Removing it changes no result. | Give reports their own exception fact (an exception about the report as a whole, not about one claim) and keep the condition. |
| P2 | Are immaterial claims assessed at all? | **No.** They need nothing and produce no failure reasons. | That is what "material" means in the v0.3 rules; D3 only requires the marking. | Require a preparer, or a responsible actor, on every claim. |
| P3 | An immaterial claim with an open exception. | Passes, with notice `unresolved_exception_on_immaterial_claim`. | It follows the spirit of D4: do not fail, but report. | No notice; or fail the report. |
| P4 | A claim marked both material and immaterial. | The rules treat it as material (the stricter reading). The data gate rejects the input: `materiality_contradictory`. | The rules should not pass a claim because of a contradiction. | A rule-level failure reason for the contradiction. |
| P5 | When the preparer is also the responsible actor and reviews the claim. | Two reasons are given: `self_review_prohibited` and `responsible_actor_review_prohibited`. | Both are true. | Report only one. |
| P6 | A report whose only claim has no stated materiality. | Two reasons: `materiality_not_stated` on the claim and `missing_material_claim` on the report. | Both are true. | Report only the claim-level reason. |
| P7 | How do the rules know a report exists if it has no claims? | A new input fact, "a report is under assessment". Only reports under assessment are judged. | Without it an empty report cannot be named, so D5 could not be implemented. | Infer the report from any other fact that mentions it. |
| P8 | What does the data gate check? | Only: materiality stated exactly once, preparer recorded on material claims, no derived facts in the input, and values well formed. It does **not** require evidence to have a timestamp or source; the rules decide that (`missing_traceable_provenance`). | The review asked that the data gate should not decide accountability. An evidence item without a timestamp does not always fail a claim (D4), so requiring it in the data gate would reject reports the rules pass. | Require source, timestamp and generating system on every evidence item in the data gate. |

## Names

One list of names is used by every layer. It is in `tests/cases.json` under
`vocabulary`, and `tests/run_all_layers.py` fails if the rules, the mirror, the
RDF vocabulary or the SHACL shapes use a different set.

- **Claim failure reasons (12):** `materiality_not_stated`,
  `evidence_level_not_stated`, `missing_preparer`,
  `missing_responsible_actor`, `missing_supporting_evidence`,
  `missing_traceable_provenance`, `missing_review`, `unauthorized_reviewer`,
  `self_review_prohibited`, `responsible_actor_review_prohibited`,
  `reviewer_conflict_of_interest`, `unresolved_exception`.
- **Report failure reasons (1):** `missing_material_claim`.
- **Notices (3):** `unusable_evidence_item`, `ineligible_reviewer`,
  `unresolved_exception_on_immaterial_claim`.
- **Data violations (8):** `materiality_not_stated`, `materiality_contradictory`,
  `missing_preparer`, `evidence_level_not_stated`, `actor_kind_not_stated`,
  `actor_kind_contradictory`, `derived_fact_asserted`, `malformed_value`.
- **Report states (4):** accountable, lodged with accepted exceptions,
  prepared but not independently reviewed, failed.
- **Evidence levels (4):** `ledger_only`, `client_confirmed`, `document_held`,
  `connected_system`.

## Not covered by this file

- Whether the spine is a true profile of the external Accountability Ontology.
  The review found it is not yet. That mapping is not in this repository.
- Any mapping to SBRM or XBRL (Project Tavi).
