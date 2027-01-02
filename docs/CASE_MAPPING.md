# Case mapping v0.6 to v0.7 (two ladders)

The v0.6 cases used one evidence level per material claim. v0.7 replaces it with
the two ordered ladders of D23. This file records (a) the ladder used for each old
evidence level, and (b) the case correspondence.

## Ladder mapping used for the old evidence levels

| v0.6 evidence level | Arrival (D23) | Reading (D23) | Why |
|---|---|---|---|
| connected_system | 1 | 1 | direct feed from the source system; already structured data |
| document_held | 4 | 4 | attached by hand by staff; read and typed by a person |
| client_confirmed | 3 | 4 | uploaded by the client through the portal; read and typed by a person |
| ledger_only | 5 | 4 | no document; what the client says was typed by a person |

The v0.7 floor (D24) is arrival 1 or reading 2. So under this mapping
connected_system meets the floor; document_held, client_confirmed and ledger_only
do not, and are not trustworthy. That is the same trust outcome v0.6 gave for
ledger_only (not trustworthy) but differs for document_held and client_confirmed
(v0.6 said trustworthy). This is a consequence of D24 and is flagged for Andrew:
under the two ladders a client-uploaded or hand-attached document read and typed
by a person is below the floor unless something also meets arrival 1 or reading 2.

A v0.7 material claim that meets the floor explicitly uses `arrival_level` and
`reading_level` facts. v0.6's `evidence_level` fact is not used in v0.7.

## Case correspondence

| v0.6 case | v0.7 case | Note |
|---|---|---|
| tc1_happy_path | v7_happy_path | |
| tc2_missing_evidence | v7_missing_evidence | |
| tc3_missing_provenance | v7_missing_provenance | |
| tc4_unauthorized_reviewer | v7_check_unauthorised | review became check |
| tc5_unresolved_exception | v7_unresolved_exception | |
| tc6_self_review_prohibited | v7_judge_checks_own | |
| tc8_missing_responsible_actor | v7_missing_responsible_person | |
| tc10_reviewer_conflict_of_interest | v7_check_conflicted | |
| d1_missing_preparer | v7_missing_preparer | |
| d3_materiality_not_stated | v7_materiality_not_stated | |
| d4_extra_superseded_evidence | v7_notice_unusable_evidence | |
| ev_ledger_only_not_trustworthy | v7_floor_arrival5 | arrival 5 |
| ev_connected_system_trustworthy | v7_floor_direct_feed | arrival 1 |
| ev_missing_evidence_level | v7_arrival_level_not_stated, v7_reading_level_not_stated | split into two |
| ae_claim_accepted_exception | v7_accepted_exception | |
| ae_acceptance_no_person | v7_report_exception_agent_acceptance | |
| ak_actor_kind_not_stated | v7_actor_kind_not_stated | |
| ak_actor_kind_contradictory | v7_actor_kind_contradictory | |
| t2_assurance_not_completed_with_signoff | v7_assurance_incomplete | |
| ch_cites_unassessed_link | v7_chain_link_unassessed | |
| ch_rests_on_failed_link | v7_chain_link_failed | |
| ch_rests_on_accepted_with_exceptions | v7_chain_link_accepted | |
| au_tax_return_without_statements | v7_au_tax_return_no_prior | |
| au_individual_return_no_accounts | v7_au_individual_no_source, v7_au_individual_with_source | |
| au_lodged_not_trustworthy | v7_chain_link_untrustworthy | |
| nt_unresolved_exception_on_immaterial_claim | v7_notice_immaterial_open_exception | |
| dg_materiality_contradictory | v7_dg_materiality_contradictory | |
| dg_derived_type_asserted | v7_dg_derived_type | |
| dg_malformed_value | v7_malformed_arrival_level | value bounds changed to the ladders |
| p6_claim_cites_its_own_report | v7_self_citation | |
| p7_two_reports_rest_on_each_other | v7_circular_chain | |
| p12_tax_return_rests_on_unassessed_statements | v7_au_tax_return_no_prior | near twin |

The remaining v0.6 cases were dropped with the model they tested: the review
ladder (independent / single_principal / unreviewed), required minimum review,
required single-principal, the one-person declaration and the v0.6 exception
carry-forward shapes. v0.7 adds new cases of its own for judgements, checks,
the two ladders, the floor, the practice setting and the Australian chain
(73 cases at the 2 January 2027 review fixes).

## Every dropped v0.6 case (v0.6 had 80 cases; 56 became v0.7 at first, 73 after the review fixes)

| v0.6 case id | Reason dropped |
|---|---|
| tc7_empty_report | Report with no claims. v0.7 still rejects it (`missing material claim`) but no case carries it forward. |
| tc9_missing_review | v0.6 review ladder removed; checking is now the three checking results (`checked by a second person`, `prepared, not independently reviewed`, `has unchecked judgements`). |
| d2_responsible_actor_reviews | v0.6 review-ladder case; review replaced by checks on judgements (D19, W-A). |
| d3_immaterial_claim_alongside | v0.6 model; immaterial-claim handling in v0.7 is covered by `v7_notice_immaterial_open_exception`. |
| d4_extra_unauthorised_reviewer | Reviewer role removed; an unauthorised checker is covered by `v7_check_unauthorised`. |
| m1_two_material_claims_one_bad | v0.6 multi-claim failure shape; not carried forward under the two-ladder model. |
| m2_two_reports | v0.6 multi-report shape; not carried forward. |
| ev_client_confirmed_trustworthy | v0.6 `evidence_level` removed; client-confirmed maps to arrival 3 / reading 4, below the floor (cf. `v7_floor_below`). |
| ev_immaterial_ledger_only_trustworthy | v0.6 `evidence_level` removed; the v0.7 floor reads material claims only. |
| ae_report_accepted_exception | Report-level accepted exception not carried as a case; claim-level acceptance is `v7_accepted_exception`, invalid acceptance `v7_report_exception_agent_acceptance`. |
| ae_accepted_and_unresolved | v0.6 multiple-exception shape; not carried forward. |
| ae_accepted_with_missing_review | v0.6 review ladder removed. |
| ae_acceptance_no_reason | The v0.7 rule still needs an acceptance reason (`acceptance reason`); not carried as its own case (`v7_report_exception_agent_acceptance` is the invalid-acceptance case). |
| ae_acceptance_person_and_agent | Actor-kind contradictions are covered by `v7_actor_kind_contradictory`. |
| ae_immaterial_claim_accepted_exception | v0.6 model; not carried forward. |
| ae_report_accepted_exception_no_material_claim | v0.6 combined shape; not carried forward. |
| sp_agent_prepares_practitioner_signs | v0.6 required single-principal (review ladder) removed. |
| sp_single_principal_with_independent_review | v0.6 required single-principal removed. |
| sp_two_people_act_not_a_failure | v0.6 required single-principal removed. |
| sp_agent_sole_no_review | v0.6 required single-principal removed. |
| sp_agent_declared_sole_practitioner | v0.6 one-person declaration removed (D31 replaces it with the separate label). |
| sp_declared_missing_evidence | v0.6 one-person declaration removed. |
| sp_sole_unresolved_exception | v0.6 one-person declaration removed. |
| sp_immaterial_claim_in_accepted_report | v0.6 single-principal model removed. |
| ak_no_signoff | Sign-off is still a v0.7 trust condition; not carried as its own case. |
| ak_agent_signoff | Agents cannot sign off (D17, natural person); covered by the person test, not carried as its own case. |
| ak_agent_reviewer_person_signoff | v0.6 reviewer role removed. |
| ch_claim_cites_assessed_prior_link | v0.7 reads locked results only (D18); citing an assessed result is now RDF-only data-gate input (`v7_self_citation`). |
| ch_rests_on_unsigned_link | v0.7 locks carry accountability/checking/trust values, not a separate sign-off; covered by the locked-untrustworthy cases. |
| ch_rests_on_single_principal_link | v0.6 review ladder removed; cf. `v7_chain_link_untrustworthy`. |
| au_tax_return_with_statements | Positive Australian chain not carried; v0.7 has the partial-link cases (`v7_au_*`). |
| au_lodgement_shows_lodged | Lodgement is not a link in v0.7 (D21); `shown as lodged` is defined on tax return links. |
| au_display_only_at_lodgement | Lodgement is not a link in v0.7 (D21). |
| p1_one_person_two_claims_one_reviewed | Fable v0.6 probe tied to the review ladder; removed with it. |
| p2_one_person_unreviewed_accepted_exception | Fable v0.6 probe tied to the review ladder; removed with it. |
| p3_one_person_reviewed_rests_on_single_principal | Fable v0.6 probe tied to single-principal links; removed with the ladder. |
| p4_clean_report_rests_on_accepted_with_exceptions | Fable v0.6 probe; covered in v0.7 by `v7_chain_link_accepted`. |
| p5_one_person_chain_cites_prior_result_only | Fable v0.6 probe tied to citing an assessed result; v0.7 reads locked results only. |
| p8_report_exception_accepted_by_agent_no_reason | Fable v0.6 probe; cf. `v7_report_exception_agent_acceptance`. |
| p9_cites_ledger_only_prior_without_rests_on | Fable v0.6 probe tied to citing an assessed result; removed (D18). |
| ch3_exception_carries_across_three_links | v0.6 exception carry-forward; v0.7 carries a locked accepted exception (`v7_chain_link_accepted`). |
| fw_firm_job_only_single_principal_review | v0.6 review ladder removed. |
| ag_agent_only_reviewer | Reviewer role removed; agents cannot check (D17), covered by `v7_check_unauthorised` and the unchecked path. |
| ag_agent_responsible_actor | v0.7 still needs a natural person responsible; not carried as its own case (cf. `v7_missing_responsible_person`). |
| cov_evidence_not_valid | v0.7 still requires valid support; not carried as its own case (cf. `v7_missing_evidence`, `v7_notice_unusable_evidence`). |
| cov_acceptance_person_and_agent_same | Actor-kind contradiction covered by `v7_actor_kind_contradictory`. |
| cov_acceptance_untyped_actor | Actor-kind not stated covered by `v7_actor_kind_not_stated`. |
| cov_authorized_preparer_reviews | v0.6 review ladder removed. |

## New cases added by the 2 January 2027 review-2 fixes (73 to 85)

v7_probe_floor_bypass_with_lock, v7_probe_floor_bypass_no_levels,
v7_probe_carried_claim_with_own_evidence, v7_two_prior_links,
v7_probe_other_person_accepts_exception, v7_probe_other_person_accepts_opening,
v7_chain_weaker_label, v7_evidence_not_valid, v7_failed_link_no_support,
v7_failed_link_no_traceable_support, v7_agent_records_judgement,
v7_agent_sets_policy, v7_cov_other_claim_outside_report, v7_cov_agent_judgement_alongside,
v7_cov_agent_signs_off, v7_cov_immaterial_claim_unchecked, v7_cov_carried_without_resting,
v7_cov_check_outside_report, v7_cov_report_exception_other_report,
v7_cov_agent_accepts_claim_exception, v7_cov_agent_accepts_report_exception,
v7_cov_agent_accepts_opening, v7_cov_agent_responsible, v7_cov_immaterial_unchecked_complete,
v7_cov_check_outside_report_hp, v7_cov_judgement_outside_report,
v7_cov_no_signoff, v7_cov_immaterial_accepted_exception,
v7_cov_immaterial_not_traceable, v7_cov_immaterial_not_counted_check,
v7_cov_immaterial_unusable_evidence, v7_cov_immaterial_ledger_accepted,
v7_cov_check_outside_report_op, v7_cov_judgement_outside_report_op (107 cases in total).
v7_carried_fact now uses the per-claim `carried_from` fact.
v7_two_people_unchecked is back in the classic run (practice accepts only
unchecked_judgements in that case).

## New cases added by the 2 January 2027 review fixes

v7_probe_judgement_by_other_signed_by_alice, v7_probe_policy_setter_checks_own,
v7_probe_second_preparer, v7_probe_second_responsible,
v7_probe_lock_accepted_with_trust_yes, v7_dg_lock_failed_trust_yes,
v7_dg_lock_unassessed_trust_yes, v7_dg_lock_single_hand_trust_yes,
v7_dg_two_locks_same_prior, v7_opening_accepted_allowed,
v7_opening_acceptance_not_allowed, v7_opening_acceptance_no_reason,
v7_opening_with_prior_statements, v7_profile_without_link, v7_carried_fact,
v7_checking_setting_no_setter, v7_checking_setting_not_stated
(17 new cases; 56 to 73).
