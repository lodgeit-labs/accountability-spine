% LE-native harness: loads a Logical English file and prints every scenario x query answer.
% Run from the LogicalEnglish engine folder:
%   swipl -q -l harness.pl -g "run('<file.le>')" -t halt
:- set_prolog_flag(encoding, utf8).
:- use_module(le_cli).
run(File) :-
    le_cli:load_program(File,'',en,false,Module,_,Expanded),
    format("LOAD OK~n",[]),
    findall(N,(member(example(N,_),Expanded),N\==null),Scs),
    findall(Q,(member(query(Q,_),Expanded),Q\==null),Qs),
    forall((member(S,Scs),member(Q,Qs)),
      ( catch(le_cli:query_program_all(Module,Q,with(S),_,Answers,_),E,(Answers=error(E)))
        -> format("ANS\t~w\t~w\t~q~n",[S,Q,Answers])
        ;  format("ANS\t~w\t~w\tQUERY_FAILED~n",[S,Q]))).
