% dcg.pl - PROOF Example 8: Definite Clause Grammars (DCG)
% DCGs are a notation for grammars built into Prolog.
% --> rules expand to regular Prolog clauses automatically.
%
%   ?- phrase(greeting, [hello, world]).   → true.
%   ?- phrase(sentence, S).               → generates sentences.
%   ?- parse("3 + 4 * 2", E), Val is E.  → Val = 11

:- module(dcg_demo, []).

%% Simple grammar via DCG notation
greeting --> [hello], name.
name --> [world].
name --> [prolog].
name --> [grace].

%% Generate and test
demo_grammar :-
    writeln('Valid greetings:'),
    forall(phrase(greeting, S), (write(' '), write(S), nl)).

%% DCG for simple arithmetic expressions (left-recursive avoided)
%% Supports: expr = term ((+ | -) term)*
%% Parsed as a structure: plus(A,B), minus(A,B), times(A,B), N

expr(E) --> term(T), expr_rest(T, E).
expr_rest(T, E) --> [+], term(T2), { E1 = plus(T,T2) }, expr_rest(E1, E).
expr_rest(T, E) --> [-], term(T2), { E1 = minus(T,T2) }, expr_rest(E1, E).
expr_rest(T, T) --> [].

term(T) --> factor(F), term_rest(F, T).
term_rest(F, T) --> [*], factor(F2), { T1 = times(F,F2) }, term_rest(T1, T).
term_rest(F, F) --> [].

factor(N) --> [N], { number(N) }.
factor(E) --> ['('], expr(E), [')'].

eval(plus(A,B),  V) :- eval(A, VA), eval(B, VB), V is VA + VB.
eval(minus(A,B), V) :- eval(A, VA), eval(B, VB), V is VA - VB.
eval(times(A,B), V) :- eval(A, VA), eval(B, VB), V is VA * VB.
eval(N, N) :- number(N).

parse(Tokens, Value) :-
    phrase(expr(Tree), Tokens),
    eval(Tree, Value).

demo_expr :-
    Tokens = [3, +, 4, *, 2],
    ( parse(Tokens, V)
    -> format("~w = ~w~n", [Tokens, V])
    ;  writeln('Parse failed')
    ).
