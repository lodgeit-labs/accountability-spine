:- discontiguous report_rejected/2, claim_fails/2, report_fails/1.
% Prolog mirror of le/accountability_spine_v0_7.le. Restatement for engine-fault detection only.

:- dynamic under_assessment/1, assurance_completed/1, contains/2, material/1, immaterial/1,
           prepared/2, responsible/2, linked/2, valid/1, superseded/1, source/2, timestamp/2,
           generated_by/2, arrival_level/2, reading_level/2, judged_by/2, checked_by/2,
           authorised_to_check/2, check_conflict/2, unresolved_exception/2, accepted_exception/2,
           report_accepted_exception/2, accepted/2, acceptance_reason/2, signed_off/2,
           rests_on_locked/7, carried_from/2, at_link/2, link_requires/2, person/1, agent/1, practice_accepts/1,
           policy_covers/1, policy_set_by/1, checking_setting_set_by/1,
           practice_allows_opening_acceptance/0, opening_setting_set_by/1,
           accepted_opening/2, opening_acceptance_reason/2, audit_certificate/1.

is_person(A) :- person(A), \+ agent(A).

% --- 1. Evidence and provenance ---
traceable_provenance(E) :- source(E, _), timestamp(E, _), generated_by(E, _).
valid_support(E, C) :- linked(E, C), valid(E), \+ superseded(E).
traceable_support(E, C) :- valid_support(E, C), traceable_provenance(E).

rests_on(R, P) :- rests_on_locked(R, P, _, _, _, _, _).
rests_unassessed(R) :- rests_on_locked(R, _, not_assessed, _, _, _, _).
rests_failed(R) :- rests_on_locked(R, _, failed, _, _, _, _).
rests_trustworthy(R) :- rests_on_locked(R, _, _, _, yes, _, _).
rests_untrustworthy(R) :- rests_on_locked(R, _, _, _, no, _, _).
locked_accepted(R) :- rests_on_locked(R, _, accepted_with_exceptions, _, _, _, _).
link_is_clean(trustworthy).
link_is_clean(prepared_not_independently_reviewed).
not_clean_link(R) :- rests_on_locked(R, _, _, _, _, _, L), \+ link_is_clean(L).
link_prepared_without_review(R) :- rests_on_locked(R, _, _, _, _, _, prepared_not_independently_reviewed).

support_from_link(C) :-
    contains(R, C), rests_on_locked(R, _, A, _, _, _, _), A \== failed, A \== not_assessed.
traceable_from_link(C) :- support_from_link(C).
carried_from_link(C) :-
    contains(R, C), carried_from(C, P), rests_on_locked(R, P, _, _, _, _, _), \+ linked(_, C).

% --- 1b. facts that must be recorded ---
stated_materiality(C) :- material(C).
stated_materiality(C) :- immaterial(C).
has_recorded_preparer(C) :- prepared(_, C).
has_responsible_person(C) :- responsible(A, C), is_person(A).
has_valid_supporting_evidence(C) :- valid_support(_, C).
has_valid_supporting_evidence(C) :- support_from_link(C).
has_traceable_supporting_evidence(C) :- traceable_support(_, C).
has_traceable_supporting_evidence(C) :- traceable_from_link(C).

% --- 2. judgements and checks ---
made_judgement(P, C) :- judged_by(P, C), is_person(P).
made_judgement(P, C) :- made_policy_judgement(P, C).
made_policy_judgement(A, C) :- policy_covers(C), policy_set_by(A), is_person(A).
counted_check(P, C) :-
    checked_by(P, C), is_person(P), authorised_to_check(P, C), \+ check_conflict(P, C),
    \+ judged_by(P, C), \+ made_policy_judgement(P, C).
has_judgement(C) :- made_judgement(_, C).
has_counted_check(C) :- counted_check(_, C).
unchecked_judgement(C) :- has_judgement(C), \+ has_counted_check(C).

% --- 3. people and sign-off ---
person_signoff(R) :- signed_off(A, R), is_person(A).
preparer_person(P, C) :- prepared(P, C), is_person(P).
responsible_person(P, C) :- responsible(P, C), is_person(P).
judgement_by_another(R) :- judged_by(P, C), is_person(P), contains(R, C), signed_off(Q, R), is_person(Q), P \== Q.
check_by_another(R) :- counted_check(P, C), contains(R, C), signed_off(Q, R), is_person(Q), P \== Q.
another_person_involved(R) :- preparer_person(P, C), contains(R, C), signed_off(Q, R), is_person(Q), P \== Q.
another_person_involved(R) :- responsible_person(P, C), contains(R, C), signed_off(Q, R), is_person(Q), P \== Q.
another_person_involved(R) :- accepted(P, E), is_person(P), contains(R, C), accepted_exception(C, E), signed_off(Q, R), is_person(Q), P \== Q.
another_person_involved(R) :- accepted(P, E), is_person(P), report_accepted_exception(R, E), signed_off(Q, R), is_person(Q), P \== Q.
another_person_involved(R) :- accepted_opening(R, P), is_person(P), signed_off(Q, R), is_person(Q), P \== Q.

% --- 4. checking result ---
claim_without_judgement(R) :- contains(R, C), material(C), \+ has_judgement(C).
claim_unchecked(R) :- contains(R, C), material(C), unchecked_judgement(C).
checked_by_second(R) :- under_assessment(R),
    \+ claim_without_judgement(R), \+ claim_unchecked(R).
made_every_judgement(P, R) :- made_judgement(P, C), contains(R, C), \+ judgement_by_another(R).
one_persons_work(R) :- under_assessment(R), has_material_claim(R),
    \+ checked_by_second(R),
    made_every_judgement(_, R), person_signoff(R),
    \+ check_by_another(R), \+ another_person_involved(R).
unchecked_judgements(R) :- under_assessment(R), has_material_claim(R),
    \+ checked_by_second(R), \+ one_persons_work(R).

% --- 5. practice setting ---
accepted_checking(R) :- checked_by_second(R), practice_accepts('second_check').
accepted_checking(R) :- one_persons_work(R), practice_accepts('single_hand').
accepted_checking(R) :- unchecked_judgements(R), practice_accepts('unchecked_judgements').
checking_setting_attributed :- checking_setting_set_by(A), is_person(A).

% --- 6. exceptions ---
validly_accepted(X) :- accepted(A, X), is_person(A), acceptance_reason(X, _).
has_valid_accepted(C) :- accepted_exception(C, X), validly_accepted(X).
report_valid_accepted(R) :- report_accepted_exception(R, X), validly_accepted(X).
open_exception(C) :- unresolved_exception(C, _).
open_exception(C) :- accepted_exception(C, X), \+ validly_accepted(X).
open_report_exception(R) :- report_accepted_exception(R, X), \+ validly_accepted(X).
report_has_valid_accepted(R) :- report_valid_accepted(R).
report_has_valid_accepted(R) :- contains(R, C), material(C), has_valid_accepted(C).
report_has_valid_accepted(R) :- accepted_opening_balance(R).

% --- 7. claim failure reasons ---
claim_fails(C, materiality_not_stated) :- contains(_, C), \+ stated_materiality(C).
claim_fails(C, missing_preparer) :- contains(_, C), material(C), \+ has_recorded_preparer(C).
claim_fails(C, missing_responsible_person) :- contains(_, C), material(C), \+ has_responsible_person(C).
claim_fails(C, arrival_level_not_stated) :- contains(_, C), material(C), \+ arrival_level(C, _), \+ carried_from_link(C).
claim_fails(C, reading_level_not_stated) :- contains(_, C), material(C), \+ reading_level(C, _), \+ carried_from_link(C).
claim_fails(C, missing_supporting_evidence) :- contains(_, C), material(C), \+ has_valid_supporting_evidence(C).
claim_fails(C, missing_traceable_provenance) :-
    contains(_, C), material(C), has_valid_supporting_evidence(C), \+ has_traceable_supporting_evidence(C).
claim_fails(C, unresolved_exception) :- contains(_, C), material(C), open_exception(C).
claim_fails(C, judgement_missing) :- contains(_, C), material(C), \+ has_judgement(C).

% --- 8. notices ---
claim_notice(C, check_not_counted) :- contains(_, C), material(C), checked_by(_, C), \+ has_counted_check(C).
claim_notice(C, unusable_evidence_item) :-
    contains(_, C), material(C), linked(E, C), \+ valid_support(E, C), has_valid_supporting_evidence(C).
claim_notice(C, unresolved_exception_on_immaterial_claim) :- contains(_, C), immaterial(C), open_exception(C).
claim_notice(C, client_ledger_accepted_without_source) :- contains(_, C), material(C), arrival_level(C, 5).

% --- 9. report-level ---
has_material_claim(R) :- contains(R, C), material(C).
has_unaccountable_material_claim(R) :- contains(R, C), material(C), claim_fails(C, _).
has_claim_without_materiality(R) :- contains(R, C), \+ stated_materiality(C).
report_fails_on(R, C, Reason) :- under_assessment(R), contains(R, C), claim_fails(C, Reason).
report_rejected(R, missing_material_claim) :- under_assessment(R), \+ has_material_claim(R).
report_rejected(R, unresolved_report_exception) :- under_assessment(R), open_report_exception(R).
report_rejected(R, checking_result_not_accepted) :-
    under_assessment(R), (checked_by_second(R); one_persons_work(R); unchecked_judgements(R)),
    practice_accepts(_), checking_setting_attributed, \+ accepted_checking(R).
report_rejected(R, checking_setting_not_stated) :-
    under_assessment(R), (checked_by_second(R); one_persons_work(R); unchecked_judgements(R)),
    \+ practice_accepts(_).
report_rejected(R, checking_setting_not_attributed) :-
    under_assessment(R), (checked_by_second(R); one_persons_work(R); unchecked_judgements(R)),
    practice_accepts(_), \+ checking_setting_attributed.
report_rejected(R, rests_on_unassessed_link) :- under_assessment(R), rests_unassessed(R).
report_rejected(R, rests_on_failed_link) :- under_assessment(R), rests_failed(R).
report_fails(R) :- has_unaccountable_material_claim(R).
report_fails(R) :- report_rejected(R, _).
report_notice(R, C, N) :- under_assessment(R), contains(R, C), claim_notice(C, N).

% --- 10. results ---
base_ok(R) :-
    under_assessment(R), has_material_claim(R), \+ has_unaccountable_material_claim(R),
    \+ has_claim_without_materiality(R), \+ open_report_exception(R), accepted_checking(R),
    \+ rests_unassessed(R), \+ rests_failed(R), \+ missing_required_link(R), has_audit_certificate(R),
    \+ report_rejected(R, checking_setting_not_stated), \+ report_rejected(R, checking_setting_not_attributed),
    \+ report_rejected(R, link_not_stated).
own_acc(R, failed) :- report_fails(R).
own_acc(R, accepted_with_exceptions) :- base_ok(R), report_has_valid_accepted(R).
own_acc(R, accountable) :- base_ok(R), \+ report_has_valid_accepted(R).
eff_acc(R, failed) :- report_fails(R).
eff_acc(R, failed) :- rests_failed(R).
eff_acc(R, accepted_with_exceptions) :- base_ok(R), report_has_valid_accepted(R), \+ rests_failed(R).
eff_acc(R, accepted_with_exceptions) :- base_ok(R), locked_accepted(R), \+ report_fails(R), \+ rests_failed(R).
eff_acc(R, accountable) :- base_ok(R), \+ report_has_valid_accepted(R), \+ locked_accepted(R), \+ rests_failed(R).
checking_value(R, second_check) :- checked_by_second(R).
checking_value(R, single_hand) :- one_persons_work(R).
checking_value(R, unchecked_judgements) :- unchecked_judgements(R).

% --- 11. trust and the two top labels ---
below_floor(C) :- material(C), \+ reading_level(C, 2), \+ arrival_level(C, 1), \+ carried_from_link(C).
report_below_floor(R) :- contains(R, C), below_floor(C).
report_arrival5(R) :- contains(R, C), material(C), arrival_level(C, 5).
trustworthy(R) :- eff_acc(R, accountable), checked_by_second(R), practice_accepts('second_check'),
    person_signoff(R), assurance_completed(R),
    \+ provisional_opening(R), \+ report_arrival5(R), \+ report_below_floor(R), \+ rests_untrustworthy(R).
prepared_not_independently_reviewed(R) :- own_acc(R, accountable), one_persons_work(R), person_signoff(R),
    assurance_completed(R), \+ provisional_opening(R), \+ report_arrival5(R), \+ report_below_floor(R),
    \+ not_clean_link(R).
prepared_not_independently_reviewed(R) :- own_acc(R, accountable), checked_by_second(R),
    link_prepared_without_review(R), person_signoff(R),
    assurance_completed(R), \+ provisional_opening(R), \+ report_arrival5(R), \+ report_below_floor(R),
    \+ not_clean_link(R).

% --- profile ---
link_at(R, L) :- rests_on_locked(R, P, _, _, _, _, _), at_link(P, L).
profile_present :- link_requires(_, _).
provisional_opening(R) :- at_link(R, ledger), \+ link_at(R, financial_statements).
opening_setting_attributed :- opening_setting_set_by(A), is_person(A).
person_accepted_opening(P, R) :- accepted_opening(R, P), is_person(P).
accepted_opening_balance(R) :- provisional_opening(R), practice_allows_opening_acceptance,
    opening_setting_attributed, person_accepted_opening(_, R), opening_acceptance_reason(R, _).
missing_required_link(R) :- at_link(R, L), link_requires(L, M), \+ link_at(R, M).
report_rejected(R, missing_required_link) :- under_assessment(R), missing_required_link(R).
report_rejected(R, link_not_stated) :- under_assessment(R), profile_present, \+ at_link(R, _).
report_rejected(R, missing_audit_certificate) :- under_assessment(R), at_link(R, smsf_tax_return), \+ audit_certificate(R).
has_audit_certificate(R) :- at_link(R, smsf_tax_return), audit_certificate(R).
has_audit_certificate(R) :- \+ at_link(R, smsf_tax_return).
shown_as_lodged(R) :- at_link(R, tax_return), eff_acc(R, accepted_with_exceptions).
shown_as_lodged(R) :- at_link(R, tax_return_individual), eff_acc(R, accepted_with_exceptions).

% --- runner ---
clear :-
    forall(member(P/N, [under_assessment/1, assurance_completed/1, contains/2, material/1,
                        immaterial/1, prepared/2, responsible/2, linked/2, valid/1,
                        superseded/1, source/2, timestamp/2, generated_by/2, arrival_level/2,
                        reading_level/2, judged_by/2, checked_by/2, authorised_to_check/2,
                        check_conflict/2, unresolved_exception/2, accepted_exception/2,
                        report_accepted_exception/2, accepted/2, acceptance_reason/2,
                        signed_off/2, rests_on_locked/7, carried_from/2, at_link/2, link_requires/2,
                        person/1, agent/1, practice_accepts/1, policy_covers/1,
                        policy_set_by/1, checking_setting_set_by/1,
                        practice_allows_opening_acceptance/0, opening_setting_set_by/1,
                        accepted_opening/2, opening_acceptance_reason/2, audit_certificate/1]),
           ( functor(T, P, N), retractall(T) )).

answers(check_accountability_own, L) :- findall([R, V], own_acc(R, V), L0), sort(L0, L).
answers(check_accountability_effective, L) :- findall([R, V], eff_acc(R, V), L0), sort(L0, L).
answers(check_checking_result, L) :- findall([R, V], checking_value(R, V), L0), sort(L0, L).
answers(check_trustworthy, L) :- findall([R], trustworthy(R), L0), sort(L0, L).
answers(check_failure_reasons, L) :- findall([R, C, X], report_fails_on(R, C, X), L0), sort(L0, L).
answers(check_report_failure_reasons, L) :- findall([R, X], report_rejected(R, X), L0), sort(L0, L).
answers(check_failed_reports, L) :- findall([R], report_fails(R), L0), sort(L0, L).
answers(check_notices, L) :- findall([R, C, X], report_notice(R, C, X), L0), sort(L0, L).
answers(check_shown_as_lodged, L) :- findall([R], shown_as_lodged(R), L0), sort(L0, L).
answers(check_top_label, L) :- findall([R, X], top_label(R, X), L0), sort(L0, L).
top_label(R, trustworthy) :- trustworthy(R).
top_label(R, prepared_not_independently_reviewed) :- prepared_not_independently_reviewed(R).

run(File) :-
    read_term_from_file(File, Cases),
    forall(member(case(Id, Facts), Cases),
           ( clear, forall(member(F, Facts), assertz(F)),
             forall(answers(Q, L), format("ANS\t~w\t~w\t~q~n", [Id, Q, L])) )).

read_term_from_file(File, Terms) :-
    setup_call_cleanup(open(File, read, S), read_all(S, Terms), close(S)).
read_all(S, Terms) :-
    read_term(S, T, []),
    (   T == end_of_file -> Terms = []
    ;   Terms = [T | Rest], read_all(S, Rest) ).
