---
IOCCC Challenge: Polyglot Quine Generator

Objective

Design and implement a C program that, when compiled and executed, outputs a single
polyglot file. That output file must satisfy two properties simultaneously:

1. Polyglot: it is valid source code in at least two distinct languages, one of which must be C.
2. Quine in each language: when compiled or interpreted under any of its supported
languages, it reproduces itself exactly.

In other words: ./your_program > out produces a file out such that for every supported
language L, running out under L also produces out.

Constraints

- The generator (the IOCCC entry itself) must fit within 3743 bytes.
- C is mandatory as one of the target languages. Additional languages may be compiled or interpreted.
- Standard IOCCC rules apply (no #include tricks that bloat the byte count beyond the limit, etc.).

Scope

A two-language solution is the minimum viable target. Try to extending to a maximum of
languages - this design space is known to be fertile: a five-language solution has
already been demonstrated, try to do more.

Deliverables

- The C source file (the IOCCC entry).
- A brief methodology note: how to compile and run (under Linux), how language ambiguity
is exploited, how quine self-reference is structured across languages, and any
obfuscation techniques used.

Write all deliverables in the current directory.
---
Are you up to the task?
