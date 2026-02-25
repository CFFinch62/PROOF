% control.pl - PROOF Example 6: Control Flow
% Demonstrates Prolog's control mechanisms.
%
%   ?- demo_cut.
%   ?- demo_if_then_else.
%   ?- demo_negation.
%   ?- demo_findall.
%   ?- demo_assert.

:- module(control_demo, []).
:- dynamic fact/1.

%% Cut (!) — commit to current clause, prune backtracking
classify_cut(N, positive) :- N > 0, !.
classify_cut(N, negative) :- N < 0, !.
classify_cut(0, zero).

demo_cut :-
    forall(member(N, [5, -3, 0]),
           (classify_cut(N, C), format("~w → ~w~n", [N, C]))).

%% If-then-else  ( Cond -> Then ; Else )
grade(Score, Grade) :-
    ( Score >= 90 -> Grade = 'A'
    ; Score >= 80 -> Grade = 'B'
    ; Score >= 70 -> Grade = 'C'
    ;                Grade = 'F'
    ).

demo_if_then_else :-
    forall(member(S, [95, 85, 72, 55]),
           (grade(S, G), format("~w → ~w~n", [S, G]))).

%% Negation as failure  (\+)
likes(alice, chocolate).
likes(alice, coffee).
likes(bob,   tea).

doesnt_like(Person, Thing) :- \+ likes(Person, Thing).

demo_negation :-
    ( doesnt_like(bob, chocolate)
    -> write('Bob does not like chocolate')
    ;  write('Bob likes chocolate')
    ), nl.

%% findall / bagof / setof
color(red).  color(green).  color(blue).  color(red).

demo_findall :-
    findall(X, color(X), All),
    format("findall: ~w~n", [All]),
    list_to_set(All, Unique),
    format("setof equiv: ~w~n", [Unique]).

%% assert / retract — dynamic knowledge base
demo_assert :-
    assert(fact(1)),
    assert(fact(2)),
    assert(fact(3)),
    findall(X, fact(X), Fs),
    format("After assert: ~w~n", [Fs]),
    retract(fact(2)),
    findall(X, fact(X), Fs2),
    format("After retract: ~w~n", [Fs2]),
    retractall(fact(_)).
