% Prolog mirror of le/accountability_spine_v0_6.le.
%
% Restates the Logical English rules clause by clause in plain Prolog so that
% a fault in a Logical English ENGINE shows up as a disagreement. It is not
% independent proof that the rules are right.

:- discontiguous report_rejected/2, claim_fails/2, report_fails/1.
:- dynamic under_assessment/1, assurance_completed/1, contains/2, material/1,
           immaterial/1, prepared/2, responsible/2, linked/2, valid/1,
           superseded/1, source/2, timestamp/2, generated_by/2, reviewed/2,
           authorized/2, conflict/2, unresolved_exception/2,
           accepted_exception/2, report_accepted_exception/2, accepted/2,
           acceptance_reason/2, evidence_level/2, person/1, agent/1,
           signed_off/2, rests_on/2, assessed_result_linked/2,
           required_review/2, at_link/2, individual_return_no_accounts/1.

% --- 1. Evidence and provenance ---
traceable_provenance(E) :- source(E, _), timestamp(E, _), generated_by(E, _).
valid_support(E, C) :- linked(E, C), valid(E), \+ superseded(E).
traceable_support(E, C) :- valid_support(E, C), traceable_provenance(E).

% --- 1a. Evidence level ---
has_evidence_level(C) :- evidence_level(C, _), !.
own_ledger_only(R) :- contains(R, C), material(C), evidence_level(C, ledger_only), !.
report_has_ledger_only(R) :- own_ledger_only(R).

% --- 2. Facts that must be recorded ---
stated_materiality(C) :- material(C).
stated_materiality(C) :- immaterial(C).
has_recorded_preparer(C) :- prepared(_, C), !.
has_responsible_person(C) :- responsible(A, C), person(A), \+ agent(A), !.

% --- 2a. Exceptions and their acceptance ---
validly_accepted(X) :- accepted(A, X), person(A), \+ agent(A), acceptance_reason(X, _).
has_validly_accepted_exception(C) :- accepted_exception(C, X), validly_accepted(X), !.
report_validly_accepted(R) :- report_accepted_exception(R, X), validly_accepted(X), !.
open_exception(C) :- unresolved_exception(C, _), !.
open_exception(C) :- accepted_exception(C, X), \+ validly_accepted(X), !.
open_report_exception(R) :- report_accepted_exception(R, X), \+ validly_accepted(X), !.
report_has_valid_accepted(R) :- report_validly_accepted(R), !.
report_has_valid_accepted(R) :- contains(R, C), material(C), has_validly_accepted_exception(C), !.

% --- 3. Review levels ---
person_review(C) :- reviewed(A, C), person(A), \+ agent(A), !.
responsible_person_signoff(C) :- responsible(A, C), person(A), \+ agent(A), signed_off(A, R), contains(R, C), !.
independent_review(C) :-
    reviewed(A, C), person(A), \+ agent(A), authorized(A, C), \+ prepared(A, C),
    \+ responsible(A, C), \+ conflict(A, C), !.
at_least_single(C) :- person_review(C), !.
at_least_single(C) :- responsible_person_signoff(C), !.
not_independent_claim(R) :- contains(R, C), material(C), \+ independent_review(C).
not_single_claim(R) :- contains(R, C), material(C), \+ at_least_single(C).
own_review_independent(R) :- has_material_claim(R), \+ not_independent_claim(R).
own_review_at_least_single(R) :- has_material_claim(R), \+ not_single_claim(R).
own_unreviewed_claim(R) :- not_single_claim(R), !.
own_single_signal(R) :- own_review_at_least_single(R), !.

% --- 3a. Sign-off by a person ---
person_signoff(R) :- signed_off(A, R), person(A), \+ agent(A), !.

% --- 4. Required minimum review ---
req_independent(R) :- required_review(R, independent), !.
req_independent(R) :- \+ required_review(R, single_principal), \+ required_review(R, independent), !.
req_single(R) :- required_review(R, single_principal), !.
below_independent(R) :- req_independent(R), \+ own_review_independent(R), !.
below_single(R) :- req_single(R), \+ own_review_at_least_single(R), !.

% --- 5. Claim-level failure reasons ---
claim_fails(C, materiality_not_stated) :- contains(_, C), \+ stated_materiality(C).
claim_fails(C, evidence_level_not_stated) :- contains(_, C), material(C), \+ has_evidence_level(C).
claim_fails(C, missing_preparer) :- contains(_, C), material(C), \+ has_recorded_preparer(C).
claim_fails(C, missing_responsible_actor) :- contains(_, C), material(C), \+ has_responsible_person(C).
claim_fails(C, missing_supporting_evidence) :- contains(_, C), material(C), \+ has_valid_supporting_evidence(C).
claim_fails(C, missing_traceable_provenance) :-
    contains(_, C), material(C), has_valid_supporting_evidence(C), \+ has_traceable_supporting_evidence(C).
claim_fails(C, unresolved_exception) :- contains(_, C), material(C), open_exception(C).

% --- 6. Notices ---
claim_notice(C, unusable_evidence_item) :-
    contains(_, C), material(C), linked(E, C), \+ valid_support(E, C), has_valid_supporting_evidence(C).
claim_notice(C, ineligible_reviewer) :-
    contains(_, C), material(C), reviewed(A, C), \+ authorized(A, C), independent_review(C).
claim_notice(C, unresolved_exception_on_immaterial_claim) :-
    contains(_, C), immaterial(C), \+ material(C), open_exception(C).

% --- 7. Report-level facts and own failures ---
has_material_claim(R) :- contains(R, C), material(C), !.
has_failing_claim(R) :- report_fails_on(R, _, _), !.
has_claim_without_stated_materiality(R) :- contains(R, C), \+ stated_materiality(C), !.
report_fails_on(R, C, Reason) :- under_assessment(R), contains(R, C), claim_fails(C, Reason).
report_rejected(R, missing_material_claim) :- under_assessment(R), \+ has_material_claim(R).
report_rejected(R, review_below_required_minimum) :- under_assessment(R), below_independent(R).
report_rejected(R, review_below_required_minimum) :- under_assessment(R), below_single(R).
report_rejected(R, unresolved_report_exception) :- under_assessment(R), open_report_exception(R).
report_rejected(R, rests_on_unassessed_link) :- under_assessment(R), rests_on_unassessed(R).
own_basic_failure(R) :- contains(R, C), C == C, report_fails_on(R, _, _).
own_basic_failure(R) :- contains(R, C), \+ stated_materiality(C).
own_basic_failure(R) :- report_rejected(R, _).
own_accountability_failed(R) :- own_basic_failure(R).

% --- 8. Positive carry-forward ---
rests_on_unassessed(R) :- rests_on(R, P), \+ under_assessment(P), !.
eff_failure(R) :- own_accountability_failed(R).
eff_failure(R) :- rests_on(R, P), eff_failure(P).
rests_on_failed(R) :- rests_on(R, P), eff_failure(P), !.
own_accepted(R) :- under_assessment(R), \+ own_basic_failure(R), report_has_valid_accepted(R), !.
own_has_accepted(R) :- own_accepted(R), !.
eff_accepted(R) :- own_has_accepted(R).
eff_accepted(R) :- rests_on(R, P), eff_accepted(P).
own_review_unreviewed(R) :- under_assessment(R), \+ own_review_at_least_single(R).
own_review_single(R) :- under_assessment(R), own_review_at_least_single(R), \+ own_review_independent(R).
own_review_indep(R) :- under_assessment(R), own_review_independent(R).
eff_unreviewed(R) :- own_review_unreviewed(R).
eff_unreviewed(R) :- rests_on(R, P), eff_unreviewed(P).
eff_single_signal(R) :- own_review_single(R).
eff_single_signal(R) :- rests_on(R, P), eff_single_signal(P).
eff_ledger_only(R) :- own_ledger_only(R).
eff_ledger_only(R) :- rests_on(R, P), eff_ledger_only(P).

% --- chain citation support ---
assessed_support(P, C) :-
    assessed_result_linked(P, C), contains(R, C), rests_on(R, P), under_assessment(P),
    \+ eff_failure(P).
has_valid_supporting_evidence(C) :- valid_support(_, C), !.
has_valid_supporting_evidence(C) :- assessed_support(_, C), !.
has_traceable_supporting_evidence(C) :- traceable_support(_, C), !.
has_traceable_supporting_evidence(C) :- assessed_support(_, C), !.

% --- 9. Final summaries ---
own_acc_accountable(R) :- under_assessment(R), \+ own_accountability_failed(R), \+ own_accepted(R).
eff_acc_accountable(R) :- under_assessment(R), \+ eff_failed(R), \+ eff_accepted(R).
eff_failed(R) :- under_assessment(R), eff_failure(R).
eff_acc_accepted(R) :- under_assessment(R), \+ eff_failed(R), eff_accepted(R).
eff_review_unreviewed(R) :- under_assessment(R), eff_unreviewed(R).
eff_review_single(R) :- under_assessment(R), \+ eff_review_unreviewed(R), eff_single_signal(R).
eff_review_indep(R) :- under_assessment(R), \+ eff_review_unreviewed(R), \+ eff_review_single(R).

% --- 10. Failure reporting ---
report_rejected(R, rests_on_failed_link) :- under_assessment(R), rests_on_failed(R).
report_fails(R) :- own_basic_failure(R).
report_fails(R) :- report_rejected(R, rests_on_unassessed_link).
report_fails(R) :- report_rejected(R, rests_on_failed_link).
report_notice(R, C, Notice) :- under_assessment(R), contains(R, C), claim_notice(C, Notice).

% --- 11. Trust ---
trustworthy(R) :- under_assessment(R), eff_acc_accountable(R), eff_review_indep(R),
    person_signoff(R), assurance_completed(R), \+ eff_ledger_only(R).

% --- Australian profile ---
at_tax_return(R) :- at_link(R, tax_return), !.
has_fs_link(R) :- rests_on(R, P), at_link(P, financial_statements), !.
missing_required_prior_link(R) :- at_tax_return(R), \+ individual_return_no_accounts(R), \+ has_fs_link(R), !.
report_rejected(R, missing_required_prior_link) :- under_assessment(R), missing_required_prior_link(R).
shown_as_lodged(R) :- at_link(R, lodgement), eff_acc_accepted(R).

% --- runner ---
clear :-
    forall(member(P/N, [under_assessment/1, assurance_completed/1, contains/2, material/1,
                        immaterial/1, prepared/2, responsible/2, linked/2, valid/1,
                        superseded/1, source/2, timestamp/2, generated_by/2, reviewed/2,
                        authorized/2, conflict/2, unresolved_exception/2,
                        accepted_exception/2, report_accepted_exception/2, accepted/2,
                        acceptance_reason/2, evidence_level/2, person/1, agent/1,
                        signed_off/2, rests_on/2, assessed_result_linked/2,
                        required_review/2, at_link/2, individual_return_no_accounts/1]),
           ( functor(T, P, N), retractall(T) )).

own_acc_value(R, accountable) :- own_acc_accountable(R).
own_acc_value(R, accepted_with_exceptions) :- own_accepted(R).
own_acc_value(R, failed) :- own_accountability_failed(R).
eff_acc_value(R, accountable) :- eff_acc_accountable(R).
eff_acc_value(R, accepted_with_exceptions) :- eff_acc_accepted(R).
eff_acc_value(R, failed) :- eff_failed(R).
own_review_value(R, independent) :- own_review_indep(R).
own_review_value(R, single_principal) :- own_review_single(R).
own_review_value(R, unreviewed) :- own_review_unreviewed(R).
eff_review_value(R, independent) :- eff_review_indep(R).
eff_review_value(R, single_principal) :- eff_review_single(R).
eff_review_value(R, unreviewed) :- eff_review_unreviewed(R).

answers(check_accountability_own, L) :- findall([R, V], own_acc_value(R, V), L0), sort(L0, L).
answers(check_accountability_effective, L) :- findall([R, V], eff_acc_value(R, V), L0), sort(L0, L).
answers(check_review_own, L) :- findall([R, V], own_review_value(R, V), L0), sort(L0, L).
answers(check_review_effective, L) :- findall([R, V], eff_review_value(R, V), L0), sort(L0, L).
answers(check_trustworthy, L) :- findall([R], trustworthy(R), L0), sort(L0, L).
answers(check_failure_reasons, L) :- findall([R, C, X], report_fails_on(R, C, X), L0), sort(L0, L).
answers(check_report_failure_reasons, L) :- findall([R, X], report_rejected(R, X), L0), sort(L0, L).
answers(check_failed_reports, L) :- findall([R], report_fails(R), L0), sort(L0, L).
answers(check_notices, L) :- findall([R, C, X], report_notice(R, C, X), L0), sort(L0, L).
answers(check_shown_as_lodged, L) :- findall([R], shown_as_lodged(R), L0), sort(L0, L).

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
