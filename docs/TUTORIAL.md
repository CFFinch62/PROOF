# Prolog Tutorial — PROOF IDE

This tutorial teaches Prolog using the PROOF IDE. Prolog is a **logic programming** language — you describe *what is true*, and Prolog figures out *how* to prove it. By the end you will understand facts, rules, unification, recursion, lists, and the REPL workflow.

---

## Getting Started

Open PROOF (`./run.sh`). A SWI-Prolog REPL starts in the lower panel. You can:

- Type queries directly at the `?-` prompt.
- Write code in the editor, **save it**, and press **`Ctrl+L`** to consult (load) it.
- Select any text and press **`Ctrl+Return`** to send it to the REPL.

---

## Lesson 1 — The REPL and Basic Queries

Prolog answers **queries** by trying to prove them:

```prolog
?- write('Hello, World!'), nl.
Hello, World!
true.

?- X = 42.
X = 42.

?- 3 + 4 =:= 7.
true.

?- member(X, [a, b, c]).
X = a ;
X = b ;
X = c.
```

Press `;` after a result to ask for more solutions. Press `Enter` to stop.

---

## Lesson 2 — Facts

Facts are unconditional truths in your knowledge base. Save this as `family.pl` and press `Ctrl+L`:

```prolog
% family.pl
parent(tom, bob).
parent(tom, liz).
parent(bob, ann).
parent(bob, pat).
```

Now query:
```prolog
?- parent(tom, Who).
Who = bob ;
Who = liz.

?- parent(Who, ann).
Who = bob.

?- parent(tom, liz).
true.

?- parent(tom, ann).
false.
```

---

## Lesson 3 — Rules

Rules derive new facts from existing ones:

```prolog
grandparent(X, Z) :-
    parent(X, Y),
    parent(Y, Z).

sibling(X, Y) :-
    parent(P, X),
    parent(P, Y),
    X \= Y.
```

Add these to `family.pl` and re-consult (`Ctrl+L`):
```prolog
?- grandparent(tom, ann).
true.

?- sibling(bob, liz).
true.
```

The `:-` reads as "**if**". A rule head is true **if** all goals in the body succeed.

---

## Lesson 4 — Unification

Prolog's core operation is **unification** — making two terms identical:

```prolog
?- foo(X, 2) = foo(1, Y).
X = 1, Y = 2.

?- [H|T] = [1, 2, 3].
H = 1, T = [2, 3].

?- point(X, Y) = point(3, 4).
X = 3, Y = 4.
```

`=` unifies. `is` **evaluates** arithmetic:
```prolog
?- X = 1 + 2.      % X = 1+2  (unevaluated structure)
?- X is 1 + 2.     % X = 3    (evaluated)
```

---

## Lesson 5 — Arithmetic

```prolog
?- X is 3 + 4 * 2.           % X = 11
?- X is 2 ** 10.             % X = 1024.0
?- X is sqrt(16.0).          % X = 4.0
?- X is 17 mod 5.            % X = 2
?- X is max(3, 7).           % X = 7
?- 5 > 3.                    % true
?- 3 =:= 3.0.                % true  (numeric equality)
?- 3 == 3.0.                 % false (structural equality — different types)
```

---

## Lesson 6 — Lists

Lists are written `[H|T]` — head and tail:

```prolog
?- [H|T] = [1,2,3].
H = 1, T = [2, 3].

?- length([a,b,c], N).
N = 3.

?- append([1,2], [3,4], R).
R = [1, 2, 3, 4].

?- member(X, [a,b,c]).
X = a ; X = b ; X = c.

?- last([1,2,3], L).
L = 3.

?- reverse([1,2,3], R).
R = [3, 2, 1].

?- msort([3,1,2,1], S).
S = [1, 1, 2, 3].
```

### Writing your own list predicates

```prolog
% Sum of a list
sum_list([], 0).
sum_list([H|T], Sum) :-
    sum_list(T, Rest),
    Sum is H + Rest.

% Length of a list
my_length([], 0).
my_length([_|T], N) :-
    my_length(T, N1),
    N is N1 + 1.
```

---

## Lesson 7 — Recursion

Prolog uses recursion where other languages use loops:

```prolog
% Factorial
factorial(0, 1) :- !.
factorial(N, F) :-
    N > 0,
    N1 is N - 1,
    factorial(N1, F1),
    F is N * F1.

% Print 1 to N
print_to(N, N) :- format("~w~n", [N]).
print_to(Low, High) :-
    Low < High,
    format("~w~n", [Low]),
    Low1 is Low + 1,
    print_to(Low1, High).
```

**Tail recursion** with an accumulator avoids stack overflow:
```prolog
factorial(N, F) :- fact_acc(N, 1, F).
fact_acc(0, Acc, Acc) :- !.
fact_acc(N, Acc, F) :-
    N > 0,
    Acc1 is N * Acc,
    N1 is N - 1,
    fact_acc(N1, Acc1, F).
```

---

## Lesson 8 — Control Flow

### Cut (`!`)
Commits to the current clause and prunes alternatives:

```prolog
max(X, Y, X) :- X >= Y, !.
max(_, Y, Y).
```

### If-Then-Else
```prolog
classify(N, positive) :- N > 0, !.
classify(N, negative) :- N < 0, !.
classify(0, zero).

% Or using ->
classify2(N, C) :-
    ( N > 0 -> C = positive
    ; N < 0 -> C = negative
    ;           C = zero
    ).
```

### Negation-as-failure (`\+`)
```prolog
not_member(X, L) :- \+ member(X, L).
```

---

## Lesson 9 — Meta-Predicates and the Database

```prolog
% findall/3 — collect all solutions
?- findall(X, member(X, [1,2,3,4,5]), Xs).
Xs = [1, 2, 3, 4, 5].

?- findall(X, (member(X, [1,2,3,4,5]), 0 =:= X mod 2), Evens).
Evens = [2, 4].

% assert/retract — dynamic knowledge base
:- dynamic counter/1.
counter(0).

increment :-
    retract(counter(N)),
    N1 is N + 1,
    assert(counter(N1)).

?- increment, increment, counter(X).
X = 2.

% forall/2 — check property holds for all
?- forall(member(X, [2,4,6,8]), 0 =:= X mod 2).
true.
```

---

## Next Steps

- Explore all 8 example files in the `examples/` folder.
- Read the [Prolog Language Reference](LANGUAGE-REFERENCE.md).
- Study Definite Clause Grammars (DCG) in `examples/dcg.pl` — a powerful built-in notation for parsers.
- Learn about `constraint logic programming` with SWI-Prolog's `library(clpfd)`.
