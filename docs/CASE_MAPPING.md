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
carry-forward shapes. v0.7 adds 47 new cases of its own for judgements, checks,
the two ladders, the floor, the practice setting and the Australian chain.
