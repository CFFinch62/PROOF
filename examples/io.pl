% io.pl - PROOF Example 7: Input / Output and File I/O
%
%   ?- demo_output.
%   ?- demo_file_io.
%   ?- demo_read.

:- module(io_demo, []).

%% Basic output
demo_output :-
    write('write/1 — no quotes'), nl,
    writeq('writeq/1 — with quotes if needed'), nl,
    writeln('writeln/1 — with newline'),
    format("format/2 — ~w ~d ~f~n", [hello, 42, 3.14]),
    format(atom(S), "built ~w atom", [output]),
    writeln(S),
    print([1, 2, 3]).

%% File output and input
demo_file_io :-
    Filename = '/tmp/proof_test.txt',
    % Write
    open(Filename, write, OutStream),
    writeln(OutStream, 'Hello from PROOF!'),
    format(OutStream, "Line ~w~n", [2]),
    close(OutStream),
    writeln('File written.'),
    % Read back line by line
    open(Filename, read, InStream),
    read_lines(InStream),
    close(InStream).

read_lines(Stream) :-
    read_line_to_string(Stream, Line),
    ( Line == end_of_file
    -> true
    ;  writeln(Line),
       read_lines(Stream)
    ).

%% Read a Prolog term from a string
demo_read :-
    term_to_atom(T, 'foo(bar, 42)'),
    format("Term: ~w~n", [T]),
    functor(T, Name, Arity),
    format("Functor: ~w/~w~n", [Name, Arity]),
    T =.. List,
    format("Univ list: ~w~n", [List]).
