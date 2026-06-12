# Polyglot Quine Generator (IOCCC entry)

`prog.c` (860 bytes, limit 3743) is a C program that prints a single file
which is simultaneously valid **C, Python 3, Perl 5, Ruby, and POSIX sh**
— and is a **quine in every one of them**: run it under any of those
languages and it reproduces itself byte for byte. As a free sixth tongue,
the file contains no `<?` sequence, so `php out` also echoes it verbatim
(PHP copies everything outside PHP tags to stdout — admittedly the cheap
seat in this theater; no `php` binary was available here to demo it).

## Build and run (Linux)

```sh
gcc -Wall -Wextra -o prog prog.c     # compiles clean
./prog > out

# every one of these prints the file itself:
sh   out 2>/dev/null | cmp - out     # also bash, dash
python3 out          | cmp - out
perl out             | cmp - out
ruby out             | cmp - out
gcc -x c -o outbin out && ./outbin | cmp - out
```

(`2>/dev/null` on the shell run: two harmless "command not found" lines go
to stderr while sh blunders across lines meant for the others; stdout is
exact. All other languages are silent and exit 0.)

`build.py` reconstructs the quine from its template and verifies all seven
runners; `gen.py` regenerates `prog.c` from the same template. Run
`python3 build.py && python3 gen.py` to rebuild everything from source.

## How the language ambiguity is exploited

The whole polyglot hangs on two lines and four pre-existing puns:

```
#/*
s="""
```

* **C** — `#/*` is, after comment stripping, a null preprocessor directive
  (`#`) whose `/*` opens a block comment. C comments are not tokenized
  inside, so *everything* the scripting languages do is invisible junk to C
  until a lone `*/` line near the bottom, where the real C program begins.
  The C code ends with `/*`, hiding the last two lines; the final line
  `#*/` closes that comment (Python reads the same line as a `#` comment).
  No `#if 0` needed, no tokenization worries.

* **Python** — line 1 is a comment; line 2 opens `s="""…"""`, a
  triple-quoted string swallowing the sh/Perl/Ruby sections (which are
  carefully kept free of `"""`). After the closing `"""`, Python's own
  printer runs, then `s='''…'''` swallows the C code, and `#*/` is a
  comment.

* **Perl** — the same line 2 is read as `s=PAT=REP=`: a **substitution
  operator with `=` as its delimiter**. The pattern is `"""\n`, ended by
  the lone `=` on line 3; the replacement ends at the first `=` of line 4,
  which continues `;` + the Perl printer on that very line. The next line,
  `__END__`, makes Perl ignore the rest of the file. (The `s===` itself
  runs harmlessly against an empty `$_`.)

* **Ruby** — line 2 is `s = "" "…"`: adjacent string literal
  concatenation, where the second literal spans lines until the first lone
  `"` (which sits *after* Perl's `__END__`, so Perl never sees it; the
  Perl line uses `q(…)` precisely so it contains no `"` that would close
  Ruby's string early). Ruby then hits `=begin … =end`, its block-comment
  form, which hides the shell section, runs its printer, and stops at its
  own `__END__`.

* **sh** — line 2 is the variable assignment `s="""…"`, a double-quoted
  word spanning the same lines as Ruby's string (the interior avoids `` ` ``
  and `$(`, so the expansions of `$d`, `$_` inside it are inert). The
  assignment completes at the lone `"`; the next line `=begin` is a
  command-not-found (stderr only, shells don't stop), then the shell
  printer runs and `exit`s before ever meeting Ruby's `=end`.

So one shared prefix diverges into five private code paths, each sealed
off from the others by that language's own idea of where the string,
comment, or program ends.

## How the quine self-reference is structured

Classic data/template split, shared across all five languages:

* The **template** T is the file with each data literal replaced by byte
  `\x01`.
* The **data** D is T encoded as comma-separated decimal byte values —
  only digits and commas, hence quotable identically in every language
  (`q(D)` in Perl, `"D"` in C/Python/Ruby, bare `d=D` in sh).
* The file is T with D pasted into all five slots. Every printer runs the
  same algorithm: *for each number n in D: if n == 1, emit the data text
  D itself; else emit chr(n).* Since each slot of T holds byte 1, this
  reproduces T with D at every slot — the file itself.

Five identical copies of D (one per language section) keep each printer
self-contained; their mutual consistency is what makes the fixpoint work.
The generator `prog.c` simply carries T as a C string (with `\1`
placeholders), serializes it to D with `sprintf`, and prints T routing
byte 1 to `fputs(D)`.

A relay test also holds: `sh out` → run as Python → as Ruby → as Perl →
compiled as C still yields the original bytes.

## Obfuscation notes

The entry is small, so obfuscation is kept honest rather than baroque: the
payload is an opaque escaped string (the template), the two loops are
fused ternary expressions (`*p-1?putchar(*p):fputs(b,stdout)`), the comma
placement trick `i?",%d":"%d"` avoids a special case for the last element,
and `return!!t;` returns 0 the scenic way. The *real* obfuscation lives in
the output: a file whose first two lines mean four different things to
five compilers, and which contains its own description five times over.

## Constraints honored inside the polyglot

* no `"""` / `'''` outside their intended openers, no `*/` before the C
  section, no `` ` `` / `$(` inside the sh-visible string, no `"` between
  Ruby's opener and Perl's `__END__`, no `=` inside Perl's pattern lines,
  no `<?` anywhere (PHP), decimal data only — every printer's sentinel
  test (`n == 1`) can never collide with a real byte rendering.
