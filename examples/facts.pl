% facts.pl - PROOF Example 2: Facts and Queries
% Demonstrates Prolog's knowledge-base model.
% Load with Ctrl+L then query at ?- prompt.
%
%   ?- parent(tom, bob).        → true.
%   ?- parent(tom, X).          → X = bob ; X = liz.
%   ?- parent(X, pat).          → X = bob.
%   ?- listing(parent/2).       → show all parent facts

:- module(facts, [parent/2, grandparent/2, ancestor/2]).

% Facts — unconditional assertions
parent(tom, bob).
parent(tom, liz).
parent(bob, ann).
parent(bob, pat).
parent(pat, jim).

% Rules — derived from facts
grandparent(X, Z) :-
    parent(X, Y),
    parent(Y, Z).

% Recursive rule
ancestor(X, Y) :- parent(X, Y).
ancestor(X, Y) :-
    parent(X, Z),
    ancestor(Z, Y).

% Query example — print all grandparent pairs
print_grandparents :-
    forall(grandparent(GP, GC),
           format("~w is a grandparent of ~w~n", [GP, GC])).
