% Prolog mirror of le/accountability_spine_v0_4.le.
%
% What this is for: it restates the Logical English rules clause by clause in
% plain Prolog, so that a fault in a Logical English ENGINE (parsing,
% translation, scenario handling) shows up as a disagreement.
%
% What it is not: independent proof that the rules are right. It was written
% from the same rules by the same author, so a wrong rule would be wrong here
% too. Whether a rule is right is settled by the hand-written expected results
% in cases.json and by review.
%
% Usage (the runner does this):
%   swipl -q -l mirror_v0_4.pl -g "run('<cases.pl>')" -t halt
% where <cases.pl> holds terms  case(Id, [Fact, ...]).

:- dynamic under_assessment/1, assurance_completed/1, contains/2, material/1,
           immaterial/1, prepared/2, responsible/2, linked/2, valid/1,
           superseded/1, source/2, timestamp/2, generated_by/2, reviewed/2,
           authorized/2, conflict/2, unresolved_exception/2,
           accepted_exception/2, report_accepted_exception/2, evidence_level/2,
           sole_practitioner/1, person/1, agent/1, signed_off/2.

% --- 1. Evidence and provenance ---
traceable_provenance(E) :- source(E, _), timestamp(E, _), generated_by(E, _).
valid_support(E, C) :- linked(E, C), valid(E), \+ superseded(E).
traceable_support(E, C) :- valid_support(E, C), traceable_provenance(E).
has_valid_supporting_evidence(C) :- valid_support(_, C), !.
has_traceable_supporting_evidence(C) :- traceable_support(_, C), !.

% --- 2. Facts that must be recorded ---
stated_materiality(C) :- material(C).
stated_materiality(C) :- immaterial(C).
has_recorded_preparer(C) :- prepared(_, C), !.
has_responsible_actor(C) :- responsible(_, C), !.

% --- 2a. Evidence level (decided 28 December 2026) ---
has_evidence_level(C) :- evidence_level(C, _), !.
report_has_ledger_only_claim(R) :- contains(R, C), material(C), evidence_level(C, ledger_only), !.

% --- 2b. Accepted exceptions (decided 28 December 2026) ---
report_has_accepted_exception(R) :- report_accepted_exception(R, _), !.
report_has_accepted_exception(R) :- contains(R, C), material(C), accepted_exception(C, _), !.

% --- 3. Review, authority and separation of duties ---
prepared_by_sole(C) :- prepared(A, C), sole_practitioner(A), !.
person_signoff(R) :- signed_off(A, R), person(A), \+ agent(A), !.
may_review(A, C) :- authorized(A, C), \+ prepared(A, C), \+ responsible(A, C), \+ conflict(A, C).
has_recorded_review(C) :- reviewed(_, C), !.
has_valid_independent_review(C) :- reviewed(A, C), may_review(A, C), !.
has_unresolved_exception(C) :- unresolved_exception(C, _), !.

% --- 4. Claim-level accountability ---
accountable_claim(C) :-
    contains(_, C), has_recorded_preparer(C), has_responsible_actor(C),
    has_evidence_level(C), has_traceable_supporting_evidence(C),
    has_valid_independent_review(C), \+ has_unresolved_exception(C).

% --- 5. Failure reasons ---
claim_fails(C, materiality_not_stated) :- contains(_, C), \+ stated_materiality(C).
claim_fails(C, evidence_level_not_stated) :- contains(_, C), material(C), \+ has_evidence_level(C).
claim_fails(C, missing_preparer) :- contains(_, C), material(C), \+ has_recorded_preparer(C).
claim_fails(C, missing_responsible_actor) :- contains(_, C), material(C), \+ has_responsible_actor(C).
claim_fails(C, missing_supporting_evidence) :- contains(_, C), material(C), \+ has_valid_supporting_evidence(C).
claim_fails(C, missing_traceable_provenance) :-
    contains(_, C), material(C), has_valid_supporting_evidence(C), \+ has_traceable_supporting_evidence(C).
claim_fails(C, missing_review) :- contains(_, C), material(C), \+ prepared_by_sole(C), \+ has_recorded_review(C).
claim_fails(C, unauthorized_reviewer) :-
    contains(_, C), material(C), \+ prepared_by_sole(C), reviewed(A, C), \+ authorized(A, C), \+ has_valid_independent_review(C).
claim_fails(C, self_review_prohibited) :-
    contains(_, C), material(C), \+ prepared_by_sole(C), reviewed(A, C), prepared(A, C), \+ has_valid_independent_review(C).
claim_fails(C, responsible_actor_review_prohibited) :-
    contains(_, C), material(C), \+ prepared_by_sole(C), reviewed(A, C), responsible(A, C), \+ has_valid_independent_review(C).
claim_fails(C, reviewer_conflict_of_interest) :-
    contains(_, C), material(C), \+ prepared_by_sole(C), reviewed(A, C), conflict(A, C), \+ has_valid_independent_review(C).
claim_fails(C, unresolved_exception) :- contains(_, C), material(C), has_unresolved_exception(C).

% --- 6. Notices ---
claim_notice(C, unusable_evidence_item) :-
    contains(_, C), material(C), linked(E, C), \+ valid_support(E, C), has_valid_supporting_evidence(C).
claim_notice(C, ineligible_reviewer) :-
    contains(_, C), material(C), reviewed(A, C), \+ may_review(A, C), has_valid_independent_review(C).
claim_notice(C, unresolved_exception_on_immaterial_claim) :-
    contains(_, C), immaterial(C), \+ material(C), has_unresolved_exception(C).

% --- 7. Report-level accountability ---
has_material_claim(R) :- contains(R, C), material(C), !.
has_unaccountable_material_claim(R) :- contains(R, C), material(C), \+ accountable_claim(C), !.
has_claim_without_stated_materiality(R) :- contains(R, C), \+ stated_materiality(C), !.
accountable_report(R) :-
    under_assessment(R), has_material_claim(R),
    \+ has_unaccountable_material_claim(R), \+ has_claim_without_stated_materiality(R),
    \+ report_has_accepted_exception(R).
lodged_report(R) :-
    under_assessment(R), has_material_claim(R), report_has_accepted_exception(R),
    \+ has_unaccountable_material_claim(R), \+ has_claim_without_stated_materiality(R).
% The gap state: under assessment and not accountable, lodged or failed.
prepared_not_reviewed_report(R) :-
    under_assessment(R), \+ accountable_report(R), \+ lodged_report(R), \+ report_fails(R).
report_fails_on(R, C, Reason) :- under_assessment(R), contains(R, C), claim_fails(C, Reason).
report_rejected(R, missing_material_claim) :- under_assessment(R), \+ has_material_claim(R).
report_fails(R) :- report_fails_on(R, _, _).
report_fails(R) :- report_rejected(R, _).
report_notice(R, C, Notice) :- under_assessment(R), contains(R, C), claim_notice(C, Notice).

% --- 8. Trust ---
trustworthy(R) :- accountable_report(R), assurance_completed(R), person_signoff(R), \+ report_has_ledger_only_claim(R).

% --- runner ---
clear :-
    forall(member(P/N, [under_assessment/1, assurance_completed/1, contains/2, material/1,
                        immaterial/1, prepared/2, responsible/2, linked/2, valid/1,
                        superseded/1, source/2, timestamp/2, generated_by/2, reviewed/2,
                        authorized/2, conflict/2, unresolved_exception/2,
                        accepted_exception/2, report_accepted_exception/2, evidence_level/2,
                        sole_practitioner/1, person/1, agent/1, signed_off/2]),
           ( functor(T, P, N), retractall(T) )).

answers(check_accountable, L) :- findall([R], accountable_report(R), L0), sort(L0, L).
answers(check_trustworthy, L) :- findall([R], trustworthy(R), L0), sort(L0, L).
answers(check_failure_reasons, L) :- findall([R, C, X], report_fails_on(R, C, X), L0), sort(L0, L).
answers(check_report_failure_reasons, L) :- findall([R, X], report_rejected(R, X), L0), sort(L0, L).
answers(check_failed_reports, L) :- findall([R], report_fails(R), L0), sort(L0, L).
answers(check_notices, L) :- findall([R, C, X], report_notice(R, C, X), L0), sort(L0, L).
answers(check_lodged, L) :- findall([R], lodged_report(R), L0), sort(L0, L).
answers(check_prepared_not_reviewed, L) :- findall([R], prepared_not_reviewed_report(R), L0), sort(L0, L).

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
