% lists.pl - PROOF Example 4: List Processing
% Demonstrates Prolog's core list operations.
%
%   ?- my_length([a,b,c], L).
%   ?- my_append([1,2], [3,4], R).
%   ?- my_member(X, [a,b,c]).
%   ?- my_reverse([1,2,3], R).
%   ?- flatten([1,[2,[3]],4], F).

:- module(lists_demo, []).

% Length
my_length([], 0).
my_length([_|T], N) :-
    my_length(T, N1),
    N is N1 + 1.

% Append
my_append([], L, L).
my_append([H|T], L, [H|R]) :-
    my_append(T, L, R).

% Member
my_member(X, [X|_]).
my_member(X, [_|T]) :- my_member(X, T).

% Reverse (using accumulator — tail-recursive)
my_reverse(L, R) :- my_reverse(L, [], R).
my_reverse([], Acc, Acc).
my_reverse([H|T], Acc, R) :- my_reverse(T, [H|Acc], R).

% Last element
my_last([X], X).
my_last([_|T], X) :- my_last(T, X).

% Delete all occurrences
my_delete([], _, []).
my_delete([H|T], H, R) :- !, my_delete(T, H, R).
my_delete([H|T], X, [H|R]) :- my_delete(T, X, R).

% Flatten nested lists
flatten([], []).
flatten([H|T], R) :-
    is_list(H), !,
    flatten(H, FH),
    flatten(T, FT),
    append(FH, FT, R).
flatten([H|T], [H|FT]) :-
    flatten(T, FT).

% Sum of a list
sum_list([], 0).
sum_list([H|T], Sum) :-
    sum_list(T, Rest),
    Sum is H + Rest.

% Demonstrate standard library list predicates
demo :-
    numlist(1, 5, L),
    format("List: ~w~n", [L]),
    length(L, Len),
    format("Length: ~w~n", [Len]),
    last(L, Last),
    format("Last: ~w~n", [Last]),
    msort([3,1,2,1], Sorted),
    format("Sorted: ~w~n", [Sorted]).
