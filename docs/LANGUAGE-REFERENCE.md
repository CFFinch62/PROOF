# Prolog Language Reference — PROOF IDE

A concise reference for SWI-Prolog as used in the PROOF IDE.

---

## Syntax Basics

| Element  | Example                        | Notes                                            |
| -------- | ------------------------------ | ------------------------------------------------ |
| Atom     | `hello`, `'Hello World'`, `[]` | Lowercase, or single-quoted                      |
| Variable | `X`, `_Ignore`, `_`            | Uppercase or `_`; `_` is anonymous               |
| Number   | `42`, `3.14`, `0xff`, `0b1011` | Integer or float                                 |
| Compound | `foo(1,X)`, `[H\|T]`           | Functor + arguments                              |
| List     | `[1,2,3]`, `[H\|T]`, `[]`      | Syntactic sugar for `'.'(H,T)`                   |
| Operator | `X is 1+2`, `X=Y`, `\+G`       | Built-in or user-defined                         |
| String   | `"hello"`                      | List of char codes (traditional) or string (SWI) |
| Comment  | `% line` and `/* block */`     |                                                  |

---

## Operators

### Arithmetic (evaluated by `is/2`)
| Op                                             | Operation                    |
| ---------------------------------------------- | ---------------------------- |
| `+` `-` `*` `/`                                | Add/sub/mul/div              |
| `//`                                           | Integer division             |
| `mod`                                          | Modulo (sign of divisor)     |
| `rem`                                          | Remainder (sign of dividend) |
| `**`                                           | Exponentiation               |
| `abs(X)` `sign(X)`                             | Absolute value / sign        |
| `min(X,Y)` `max(X,Y)`                          | Min/max                      |
| `sqrt(X)` `exp(X)` `log(X)`                    | Math functions               |
| `sin` `cos` `tan` `asin` `acos` `atan` `atan2` | Trig (radians)               |
| `truncate` `round` `ceiling` `floor`           | Rounding                     |
| `float(X)` `integer(X)`                        | Type coercion                |
| `\` `\/` `/\` `xor` `>>` `<<`                  | Bitwise ops                  |
| `msb(X)` `lsb(X)`                              | Most/least significant bit   |

### Comparison
| Op                    | Meaning                              |
| --------------------- | ------------------------------------ |
| `=:=`                 | Arithmetic equality                  |
| `=\=`                 | Arithmetic inequality                |
| `<` `>` `=<` `>=`     | Numeric comparison                   |
| `==`                  | Structural equality (no unification) |
| `\==`                 | Structural inequality                |
| `=`                   | Unification                          |
| `\=`                  | Non-unifiable                        |
| `@<` `@>` `@=<` `@>=` | Standard order comparison            |

### Logical / Control
| Op   | Meaning                   |
| ---- | ------------------------- |
| `,`  | Conjunction (AND)         |
| `;`  | Disjunction (OR)          |
| `\+` | Negation-as-failure (NOT) |
| `->` | If-then (no else)         |
| `!`  | Cut                       |

---

## Built-in Predicates

### Unification and Type Testing
```prolog
X = Y              % unify X and Y
X \= Y             % fail if X and Y unify
X == Y             % succeed if identical, no binding
X \== Y            % not identical
copy_term(X, Y)    % fresh copy of X in Y

var(X)      nonvar(X)   % variable or not
atom(X)     compound(X) % atom or compound term
number(X)   integer(X)  float(X)
is_list(X)  callable(X) atomic(X)
string(X)                             % SWI-Prolog string
```

### Term Inspection
```prolog
functor(Term, Name, Arity)
arg(N, Term, Arg)           % 1-indexed
Term =.. List               % univ: foo(1,2) =.. [foo,1,2]
copy_term(X, Y)
numbervars(Term, Start, End)
```

### Arithmetic
```prolog
X is Expr           % evaluate Expr and unify with X
succ(X, Y)         % Y = X+1
plus(X, Y, Z)      % X+Y=Z (works in multiple modes)
between(Low, High, X)  % generates X in [Low..High]
```

### Control
```prolog
true                fail
halt                halt(Code)
call(Goal)          call(Goal, Arg1, ...)
once(Goal)          % succeed at most once
ignore(Goal)        % always succeed (even if Goal fails)
forall(Cond, Action) % check for all solutions of Cond
catch(Goal, Error, Recovery)
throw(Error)
```

### Assert / Retract
```prolog
assert(Clause)     asserta(Clause)   assertz(Clause)
retract(Clause)    retractall(Head)
abolish(Functor/Arity)
:- dynamic functor/arity.
clause(Head, Body)
predicate_property(Head, dynamic)
```

### Meta-Predicates
```prolog
findall(Template, Goal, List)
bagof(Template, Goal, List)    % groups by free variables
setof(Template, Goal, List)    % like bagof, sorted & unique
aggregate_all(count, Goal, Count)
maplist(Goal, List)
maplist(Goal, List1, List2)
include(Goal, List, Filtered)
exclude(Goal, List, Filtered)
foldl(Goal, List, V0, V)
```

### List Predicates
```prolog
length(List, N)
append(L1, L2, L)
member(X, List)       memberchk(X, List)
last(List, X)
reverse(List, Rev)
nth0(N, List, Elem)   nth1(N, List, Elem)
flatten(Nested, Flat)
msort(List, Sorted)   sort(List, Sorted)
permutation(List, Perm)
select(Elem, List, Rest)
numlist(Low, High, List)
list_to_set(List, Set)
intersection(L1, L2, I)  subtract(L1, L2, D)  union(L1, L2, U)
sumlist(List, Sum)   / sum_list(List, Sum)
max_list(List, Max)  min_list(List, Min)
```

### String and Atom
```prolog
atom_length(Atom, N)
atom_concat(A, B, C)
atom_chars(Atom, Chars)     % Atom ↔ list of single-char atoms
atom_codes(Atom, Codes)     % Atom ↔ list of char codes
atom_string(Atom, String)
atom_number(Atom, Number)
sub_atom(Atom, Before, Length, After, Sub)
upcase_atom(Atom, Upper)
downcase_atom(Atom, Lower)
char_code(Char, Code)
number_chars(N, Cs)   number_codes(N, Cs)
term_to_atom(Term, Atom)
format(atom(A), Fmt, Args)  % build atom from format
split_string(Str, Sep, Pad, SubStrings)  % SWI
string_concat(S1, S2, S3)
string_length(S, N)
string_upper(S, U)  string_lower(S, L)
```

### I/O
```prolog
write(Term)    writeln(Term)   print(Term)
writeq(Term)   write_canonical(Term)
read(Term)     read_term(Term, Options)
nl             tab(N)

format(Fmt)    format(Fmt, Args)
format(Stream, Fmt, Args)

% Common format directives:
% ~w  — write (human-readable)
% ~q  — writeq (machine-readable)  
% ~a  — atom
% ~d  — decimal integer
% ~f  — float (6 decimal places)
% ~e  — scientific notation
% ~g  — float, drop trailing zeros
% ~r  — radix (e.g. ~16r for hex)
% ~n  — newline
% ~N  — newline if not at column 0
% ~t  — fill (with ~|)
% ~`X — character X
% ~i  — ignore argument
% ~`  — ~10|  — column position

open(File, Mode, Stream)     % Mode: read/write/append
close(Stream)
read_line_to_string(Stream, Line)
read_term(Stream, Term, Opts)
write_term(Stream, Term, Opts)
at_end_of_stream(Stream)
with_output_to(atom(A), Goal)
```

---

## Definite Clause Grammars (DCG)

DCG rules use `-->` and expand to regular Prolog clauses:

```prolog
% DCG rule               expands to:
% sentence --> np, vp.   sentence(S0, S) :- np(S0, S1), vp(S1, S).
% np --> [the], noun.    np([the|S0], S) :- noun(S0, S).
% noun --> [cat].        noun([cat|S], S).

% Calling a DCG rule
phrase(RuleName, List)        % check/generate
phrase(RuleName, List, Rest)  % with leftover

% Inline Prolog goals in DCG: { Goal }
expr(E) --> term(T), [+], expr(E2), { E is T + E2 }.

% Pushback notation (keep tokens)
% RuleName, [token] --> body.
```

---

## Module System

```prolog
:- module(my_module, [exported_pred/2]).

:- use_module(library(lists)).
:- use_module(library(apply)).     % maplist, include, etc.
:- use_module(library(aggregate)).
:- use_module(library(clpfd)).     % constraint logic programming
:- use_module(library(yall)).      % lambda (\ notation)

% Lambda via yall
maplist([X]>>(Y is X*2, write(Y)), [1,2,3]).
```

---

## Directives

```prolog
:- module(name, [exports]).
:- use_module(library(name)).
:- dynamic pred/arity.
:- discontiguous pred/arity.
:- multifile pred/arity.
:- meta_predicate pred(+, :, ?).
:- op(700, xfx, ===).      % define operator
:- initialization(main, main).  % call main/0 on startup
:- set_prolog_flag(double_quotes, atom).
```

---

## Standard Order of Terms

`var < number < atom < string < compound`

Within compounds: arity first, then functor name, then args left-to-right.

---

## SWI-Prolog Specific

```bash
swipl              # interactive REPL
swipl file.pl      # consult and enter REPL
swipl -g main -t halt file.pl  # run main/0 and exit
```

---

*SWI-Prolog documentation: [swi-prolog.org](https://www.swi-prolog.org/)*
*Learn Prolog Now!: [lpn.swi-prolog.org](https://lpn.swi-prolog.org/)*
