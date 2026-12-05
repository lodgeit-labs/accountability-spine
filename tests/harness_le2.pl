% Harness for Logical English 2 (github.com/LogicalContractsOrg/LogicalEnglish2).
% Loads a Logical English file and prints every scenario x query answer,
% with any unknowns the answer depends on.
% Run from the LE2 folder:
%   swipl -q -p le2=<LE2 folder> -l harness_le2.pl -g "run('<file.le>',[scenarios],[queries])" -t halt
:- use_module(le2(le_kbs)).
run(File, Scenarios, Queries) :-
    load(File, KB),
    format("LOAD OK~n"),
    forall(member(S, Scenarios), forall(member(Q, Queries),
      ( catch(( createSession(KB, SM), setScenarion(SM, S),
                findall(I-Us, query(SM, Q, I, Us, _), L),
                destroySession(SM)), E, L = error(E)),
        format("ANS\t~w\t~w\t~q~n", [S, Q, L]) ))).
