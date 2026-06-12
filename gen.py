#!/usr/bin/env python3
"""Emit prog.c — the IOCCC entry: a C program that prints the polyglot quine."""
import subprocess
from build import TEMPLATE, build

def c_escape(s):
    out = []
    for ch in s:
        if ch == "\x01":
            out.append("\\1")
        elif ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        else:
            out.append(ch)
    return "".join(out)

esc = c_escape(TEMPLATE)
# split the long string into source lines of ~70 cols (C string concatenation)
chunks, cur = [], ""
i = 0
while i < len(esc):
    # never split inside an escape sequence
    j = i + 1
    if esc[i] == "\\":
        j = i + 2
    cur += esc[i:j]
    i = j
    if len(cur) >= 66:
        chunks.append(cur)
        cur = ""
if cur:
    chunks.append(cur)
body = "\n".join('"%s"' % c for c in chunks)

prog = (
    "/* ./prog > out ; out is one file, five tongues, each telling itself */\n"
    "#include <stdio.h>\n"
    "char b[1<<15],*t=\n"
    + body + ";\n"
    "int main(){char*p=t;int i=0;for(;*p;p++)i+=sprintf(b+i,i?\",%d\":\"%d\",*p);\n"
    "for(p=t;*p;p++)*p-1?putchar(*p):fputs(b,stdout);\n"
    "return!!t;}\n"
)
open("prog.c", "w").write(prog)
n = len(prog.encode())
print(f"prog.c: {n} bytes (limit 3743) -> {'OK' if n <= 3743 else 'TOO BIG'}")

subprocess.run(["gcc", "-Wall", "-Wextra", "-o", "prog", "prog.c"], check=True)
got = subprocess.run(["./prog"], capture_output=True).stdout
want = build().encode()
print("generator output == quine file:", got == want)
