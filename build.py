#!/usr/bin/env python3
"""Builder/verifier for the polyglot quine and its IOCCC generator.

Template = the polyglot file with byte \x01 at each of the five data slots.
DATA     = comma-separated decimal byte values of the template.
File     = template with every \x01 replaced by the DATA text.
Each language's printer walks DATA: value 1 -> emit DATA text, else chr(value).
"""
import subprocess, sys

P = "\x01"  # placeholder byte (encoded as the number 1 in DATA)

TEMPLATE = (
    "#/*\n"
    's="""\n'
    "=\n"
    "=;$d=q(" + P + ");for(split q(,),$d){print$_==1?$d:chr$_}\n"
    "__END__\n"
    '"\n'
    "=begin\n"
    "d=" + P + "\n"
    "IFS=,\n"
    "for c in $d\n"
    "do\n"
    "if test 1 = $c\n"
    "then\n"
    'printf %s "$d"\n'
    "else\n"
    "printf \\\\$(printf %03o $c)\n"
    "fi\n"
    "done\n"
    "exit\n"
    "=end\n"
    'd="' + P + '"\n'
    'd.split(",").each{|c|print(c=="1" ? d : c.to_i.chr)}\n'
    "__END__\n"
    '"""\n'
    'd="' + P + '"\n'
    "import sys\n"
    'for c in d.split(","):sys.stdout.write(d if c=="1" else chr(int(c)))\n'
    "s='''\n"
    "*/\n"
    "#include <stdio.h>\n"
    'char*d="' + P + '";\n'
    "int main(){char*p=d;int n;while(*p){n=0;while(*p>47)n=10*n+*p++-48;"
    "if(n==1)fputs(d,stdout);else putchar(n);if(*p)p++;}return 0;}/*\n"
    "'''\n"
    "#*/\n"
)

def build():
    data = ",".join(str(ord(c)) for c in TEMPLATE)
    return TEMPLATE.replace(P, data)

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, **kw)

def verify(path):
    want = open(path, "rb").read()
    results = {}
    for name, cmd in [
        ("sh", ["sh", path]),
        ("bash", ["bash", path]),
        ("dash", ["dash", path]),
        ("python3", ["python3", path]),
        ("perl", ["perl", path]),
        ("ruby", ["ruby", path]),
    ]:
        r = run(cmd)
        results[name] = (r.stdout == want, len(r.stdout), r.returncode)
    # C
    r = run(["gcc", "-Wall", "-Wextra", "-x", "c", "-o", "outbin", path])
    if r.returncode == 0:
        r2 = run(["./outbin"])
        results["C(gcc)"] = (r2.stdout == want, len(r2.stdout),
                             "warn" if r.stderr else "clean")
    else:
        results["C(gcc)"] = (False, 0, r.stderr.decode()[:200])
    return results, len(want)

if __name__ == "__main__":
    quine = build()
    with open("out", "w") as f:
        f.write(quine)
    res, n = verify("out")
    print(f"quine file 'out': {n} bytes")
    ok = True
    for k, v in res.items():
        print(f"  {k:9} exact={v[0]}  ({v[1]} bytes, {v[2]})")
        ok &= v[0]
    sys.exit(0 if ok else 1)
