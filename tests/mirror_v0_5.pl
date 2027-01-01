% Prolog mirror of le/accountability_spine_v0_5.le.
%
% What this is for: it restates the Logical English rules clause by clause in
% plain Prolog, so that a fault in a Logical English ENGINE shows up as a
% disagreement. It is not independent proof that the rules are right.

:- dynamic under_assessment/1, assurance_completed/1, contains/2, material/1,
           immaterial/1, prepared/2, responsible/2, linked/2, valid/1,
           superseded/1, source/2, timestamp/2, generated_by/2, reviewed/2,
           authorized/2, conflict/2, unresolved_exception/2,
           accepted_exception/2, report_accepted_exception/2, accepted/2,
           acceptance_reason/2, evidence_level/2, one_person_job/1, person/1,
           agent/1, signed_off/2, rests_on/2, assessed_result_linked/2,
           at_link/2, individual_return_no_accounts/1.

% --- 1. Evidence and provenance ---
traceable_provenance(E) :- source(E, _), timestamp(E, _), generated_by(E, _).
valid_support(E, C) :- linked(E, C), valid(E), \+ superseded(E).
traceable_support(E, C) :- valid_support(E, C), traceable_provenance(E).

% --- 1a. Evidence level ---
has_evidence_level(C) :- evidence_level(C, _), !.
report_has_ledger_only_claim(R) :- contains(R, C), material(C), evidence_level(C, ledger_only), !.

% --- 1b. The chain: a claim may cite the assessed result of an earlier link ---
assessed_support(R, C) :- assessed_result_linked(R, C), accountable_report(R).
assessed_support(R, C) :- assessed_result_linked(R, C), accepted_with_exceptions(R).
has_valid_supporting_evidence(C) :- valid_support(_, C), !.
has_valid_supporting_evidence(C) :- assessed_support(_, C), !.
has_traceable_supporting_evidence(C) :- traceable_support(_, C), !.
has_traceable_supporting_evidence(C) :- assessed_support(_, C), !.

% --- 2. Facts that must be recorded ---
stated_materiality(C) :- material(C).
stated_materiality(C) :- immaterial(C).
has_recorded_preparer(C) :- prepared(_, C), !.
has_responsible_actor(C) :- responsible(_, C), !.

% --- 2a. Exceptions and their acceptance ---
validly_accepted(X) :- accepted(A, X), person(A), \+ agent(A), acceptance_reason(X, _).
has_validly_accepted_exception(C) :- accepted_exception(C, X), validly_accepted(X), !.
report_validly_accepted(R) :- report_accepted_exception(R, X), validly_accepted(X), !.
open_exception(C) :- unresolved_exception(C, _), !.
open_exception(C) :- accepted_exception(C, X), \+ validly_accepted(X), !.
report_has_accepted_exception(R) :- report_validly_accepted(R), !.
report_has_accepted_exception(R) :- contains(R, C), material(C), has_validly_accepted_exception(C), !.

% --- 3. Review, authority and separation of duties ---
may_review(A, C) :- authorized(A, C), \+ prepared(A, C), \+ responsible(A, C), \+ conflict(A, C).
has_recorded_review(C) :- reviewed(_, C), !.
has_valid_independent_review(C) :- reviewed(A, C), may_review(A, C), !.

% --- 3a. People and agents ---
person_signoff(R) :- signed_off(A, R), person(A), \+ agent(A), !.

% --- 3b. The one-person declaration ---
actor_acts(A, R) :- person(A), prepared(A, C), contains(R, C).
actor_acts(A, R) :- person(A), responsible(A, C), contains(R, C).
actor_acts(A, R) :- person(A), signed_off(A, R).
two_people_act(R) :- actor_acts(A, R), actor_acts(B, R), A \= B, !.
inconsistent_declaration(R) :- one_person_job(R), two_people_act(R), !.
declaration_without_person(R) :- one_person_job(R), \+ actor_acts(_, R), !.
consistent_declaration(R) :- one_person_job(R), \+ inconsistent_declaration(R), \+ declaration_without_person(R), !.
exempt(C) :- contains(R, C), consistent_declaration(R), !.

% --- 3c. The chain ---
weaker_link(P) :- \+ accountable_report(P), \+ accepted_with_exceptions(P).
failed_link(P) :- report_fails(P).
untrustworthy_link(P) :- \+ trustworthy(P).
rests_on_weaker(R) :- rests_on(R, P), weaker_link(P), !.
rests_on_failed(R) :- rests_on(R, P), failed_link(P), !.
rests_on_untrustworthy(R) :- rests_on(R, P), untrustworthy_link(P), !.
unmet_requirement(R) :- missing_required_prior_link(R), !.

% --- 4. Claim-level accountability ---
accountable_claim(C) :-
    contains(_, C), has_recorded_preparer(C), has_responsible_actor(C),
    has_evidence_level(C), has_traceable_supporting_evidence(C),
    has_valid_independent_review(C), \+ open_exception(C).
accountable_apart(C) :-
    contains(_, C), has_recorded_preparer(C), has_responsible_actor(C),
    has_evidence_level(C), has_traceable_supporting_evidence(C),
    \+ open_exception(C).

% --- 5. Failure reasons ---
claim_fails(C, materiality_not_stated) :- contains(_, C), \+ stated_materiality(C).
claim_fails(C, evidence_level_not_stated) :- contains(_, C), material(C), \+ has_evidence_level(C).
claim_fails(C, missing_preparer) :- contains(_, C), material(C), \+ has_recorded_preparer(C).
claim_fails(C, missing_responsible_actor) :- contains(_, C), material(C), \+ has_responsible_actor(C).
claim_fails(C, missing_supporting_evidence) :- contains(_, C), material(C), \+ has_valid_supporting_evidence(C).
claim_fails(C, missing_traceable_provenance) :-
    contains(_, C), material(C), has_valid_supporting_evidence(C), \+ has_traceable_supporting_evidence(C).
claim_fails(C, missing_review) :- contains(_, C), material(C), \+ exempt(C), \+ has_recorded_review(C).
claim_fails(C, unauthorized_reviewer) :-
    contains(_, C), material(C), \+ exempt(C), reviewed(A, C), \+ authorized(A, C), \+ has_valid_independent_review(C).
claim_fails(C, self_review_prohibited) :-
    contains(_, C), material(C), \+ exempt(C), reviewed(A, C), prepared(A, C), \+ has_valid_independent_review(C).
claim_fails(C, responsible_actor_review_prohibited) :-
    contains(_, C), material(C), \+ exempt(C), reviewed(A, C), responsible(A, C), \+ has_valid_independent_review(C).
claim_fails(C, reviewer_conflict_of_interest) :-
    contains(_, C), material(C), \+ exempt(C), reviewed(A, C), conflict(A, C), \+ has_valid_independent_review(C).
claim_fails(C, unresolved_exception) :- contains(_, C), material(C), open_exception(C).

% --- 6. Notices ---
claim_notice(C, unusable_evidence_item) :-
    contains(_, C), material(C), linked(E, C), \+ valid_support(E, C), has_valid_supporting_evidence(C).
claim_notice(C, ineligible_reviewer) :-
    contains(_, C), material(C), reviewed(A, C), \+ may_review(A, C), has_valid_independent_review(C).
claim_notice(C, unresolved_exception_on_immaterial_claim) :-
    contains(_, C), immaterial(C), \+ material(C), open_exception(C).

% --- 7. Report-level facts ---
has_material_claim(R) :- contains(R, C), material(C), !.
has_unaccountable_material_claim(R) :- contains(R, C), material(C), \+ accountable_claim(C), !.
has_claim_without_stated_materiality(R) :- contains(R, C), \+ stated_materiality(C), !.
has_claim_not_accountable_apart(R) :- contains(R, C), material(C), \+ accountable_apart(C), !.
has_reviewed_material_claim(R) :- contains(R, C), material(C), has_valid_independent_review(C), !.

% --- 8. The four results ---
accountable_report(R) :-
    under_assessment(R), has_material_claim(R),
    \+ has_unaccountable_material_claim(R), \+ has_claim_without_stated_materiality(R),
    \+ report_has_accepted_exception(R), \+ rests_on_weaker(R), \+ rests_on_failed(R), \+ unmet_requirement(R),
    \+ inconsistent_declaration(R), \+ declaration_without_person(R).
accepted_with_exceptions(R) :-
    under_assessment(R), has_material_claim(R), report_has_accepted_exception(R),
    \+ has_unaccountable_material_claim(R), \+ has_claim_without_stated_materiality(R),
    \+ rests_on_weaker(R), \+ rests_on_failed(R), \+ unmet_requirement(R),
    \+ inconsistent_declaration(R), \+ declaration_without_person(R).
prepared_not_reviewed(R) :-
    under_assessment(R), has_material_claim(R), consistent_declaration(R),
    \+ has_claim_not_accountable_apart(R), \+ has_claim_without_stated_materiality(R),
    \+ report_has_accepted_exception(R), \+ has_reviewed_material_claim(R), \+ rests_on_failed(R), \+ unmet_requirement(R).

% --- 9. Failure and rejection ---
report_fails_on(R, C, Reason) :- under_assessment(R), contains(R, C), claim_fails(C, Reason).
report_rejected(R, missing_material_claim) :- under_assessment(R), \+ has_material_claim(R).
report_rejected(R, one_person_declaration_inconsistent) :- under_assessment(R), inconsistent_declaration(R).
report_rejected(R, one_person_declaration_without_a_person) :- under_assessment(R), declaration_without_person(R).
report_rejected(R, rests_on_failed_link) :- under_assessment(R), rests_on_failed(R).
report_rejected(R, missing_required_prior_link) :- under_assessment(R), missing_required_prior_link(R).
report_rejected(R, rests_on_weaker_link) :-
    under_assessment(R), rests_on_weaker(R), \+ consistent_declaration(R).
report_fails(R) :- report_fails_on(R, _, _).
report_fails(R) :- report_rejected(R, _).
report_notice(R, C, Notice) :- under_assessment(R), contains(R, C), claim_notice(C, Notice).

% --- 10. Trust ---
trustworthy(R) :- accountable_report(R), assurance_completed(R), person_signoff(R),
    \+ report_has_ledger_only_claim(R), \+ rests_on_untrustworthy(R).

% --- Australian profile ---
has_fs_link(R) :- rests_on(R, P), at_link(P, financial_statements), !.
missing_required_prior_link(R) :- at_link(R, tax_return), \+ individual_return_no_accounts(R), \+ has_fs_link(R), !.
shown_as_lodged(R) :- at_link(R, lodgement), accepted_with_exceptions(R).

% --- runner ---
clear :-
    forall(member(P/N, [under_assessment/1, assurance_completed/1, contains/2, material/1,
                        immaterial/1, prepared/2, responsible/2, linked/2, valid/1,
                        superseded/1, source/2, timestamp/2, generated_by/2, reviewed/2,
                        authorized/2, conflict/2, unresolved_exception/2,
                        accepted_exception/2, report_accepted_exception/2, accepted/2,
                        acceptance_reason/2, evidence_level/2, one_person_job/1, person/1,
                        agent/1, signed_off/2, rests_on/2, assessed_result_linked/2,
                        at_link/2, individual_return_no_accounts/1]),
           ( functor(T, P, N), retractall(T) )).

answers(check_accountable, L) :- findall([R], accountable_report(R), L0), sort(L0, L).
answers(check_trustworthy, L) :- findall([R], trustworthy(R), L0), sort(L0, L).
answers(check_failure_reasons, L) :- findall([R, C, X], report_fails_on(R, C, X), L0), sort(L0, L).
answers(check_report_failure_reasons, L) :- findall([R, X], report_rejected(R, X), L0), sort(L0, L).
answers(check_failed_reports, L) :- findall([R], report_fails(R), L0), sort(L0, L).
answers(check_notices, L) :- findall([R, C, X], report_notice(R, C, X), L0), sort(L0, L).
answers(check_accepted_with_exceptions, L) :- findall([R], accepted_with_exceptions(R), L0), sort(L0, L).
answers(check_prepared_not_reviewed, L) :- findall([R], prepared_not_reviewed(R), L0), sort(L0, L).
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
