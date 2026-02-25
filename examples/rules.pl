% rules.pl - PROOF Example 3: Rules and Unification
% Demonstrates rule bodies, unification, and pattern matching.
%
%   ?- likes(mary, What).
%   ?- classify(42, Class).
%   ?- max_of(7, 3, M).

:- module(rules, []).

% Simple facts
likes(mary, food).
likes(mary, wine).
likes(john, wine).
likes(john, mary).

% Derived rule using conjunction (,)
likes(X, Y) :-
    likes(X, Z),
    likes(Z, Y).

% Pattern matching on arguments
describe(0) :- write('zero'), nl.
describe(N) :-
    N > 0, write('positive'), nl.
describe(N) :-
    N < 0, write('negative'), nl.

% Using `is` for arithmetic evaluation
classify(N, Class) :-
    ( N =:= 0 -> Class = zero
    ; N > 0   -> Class = positive
    ;             Class = negative
    ).

% Minimum and maximum via unification
min_of(X, Y, X) :- X =< Y, !.
min_of(_, Y, Y).

max_of(X, Y, X) :- X >= Y, !.
max_of(_, Y, Y).

% First-class terms — functor decomposition
show_functor(Term) :-
    functor(Term, Name, Arity),
    format("Term: ~w  Functor: ~w/~w~n", [Term, Name, Arity]).
