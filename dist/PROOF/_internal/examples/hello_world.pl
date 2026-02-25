% hello_world.pl - PROOF Example 1: Hello, World!
% Demonstrates basic output in Prolog.
% Try it: consult this file (Ctrl+L), then at the ?- prompt type:
%   ?- greet.
%   ?- greet_someone('Ada Lovelace').

:- initialization(main, main).

main :-
    greet,
    greet_someone('Grace Hopper').

greet :-
    write('Hello, World!'), nl.

greet_someone(Name) :-
    format("Hello, ~w!~n", [Name]).
