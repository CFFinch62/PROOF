% arithmetic.pl - PROOF Example 5: Arithmetic in Prolog
% Demonstrates arithmetic evaluation, comparison, and common predicates.
%
%   ?- evaluate.
%   ?- factorial(6, F).
%   ?- fibonacci(10, F).
%   ?- gcd(48, 18, G).

:- module(arithmetic_demo, []).

evaluate :-
    X is 3 + 4 * 2,
    format("3 + 4*2 = ~w~n", [X]),
    Y is 2 ** 10,
    format("2^10 = ~w~n", [Y]),
    Z is sqrt(144.0),
    format("sqrt(144) = ~w~n", [Z]),
    Q is 17 div 5,
    R is 17 mod 5,
    format("17 div 5 = ~w, remainder ~w~n", [Q, R]),
    format("abs(-42) = ~w~n", [abs(-42)]),
    format("max(3,7) = ~w~n", [max(3,7)]).

% Factorial — recursive
factorial(0, 1) :- !.
factorial(N, F) :-
    N > 0,
    N1 is N - 1,
    factorial(N1, F1),
    F is N * F1.

% Fibonacci — accumuluator (efficient)
fibonacci(N, F) :- fib(N, 0, 1, F).
fib(0, A, _, A) :- !.
fib(N, A, B, F) :-
    N1 is N - 1,
    C is A + B,
    fib(N1, B, C, F).

% GCD — Euclidean algorithm
gcd(A, 0, A) :- A > 0, !.
gcd(A, B, G) :-
    B > 0,
    R is A mod B,
    gcd(B, R, G).

% Sum of 1..N via between/3
sum_to(N, Sum) :-
    findall(X, between(1, N, X), Xs),
    sumlist(Xs, Sum).

% Arithmetic comparisons
compare_demo :-
    ( 5 > 3  -> write('5 > 3') ; true ), nl,
    ( 5 >= 5 -> write('5 >= 5') ; true ), nl,
    ( 3 =:= 3.0 -> write('3 =:= 3.0') ; true ), nl,
    ( 3 =\= 4   -> write('3 ≠ 4') ; true ), nl.
