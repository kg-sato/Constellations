"""Rough Luau block check for machines without Studio or a Luau compiler.

Strips comments and strings, then checks that every block opener (function, do, then of an if statement, repeat)
is closed by end / until, and that brackets balance. Luau if-expressions (`x = if a then b else c`) take no end, so an
`if` right after one of = ( , [ { return and or not, an operator or `then`/`else` inside an expression is skipped
along with its `then`/`elseif`/`else`. This catches the usual slip (a missing or extra `end`), not type or name errors:
Studio's compile check in tools/studio.py stays the real test.
    python tools/luau_blocks.py [files...]   (default: every src/**/*.luau)
"""
import glob, os, re, sys

TOKEN = re.compile(r"--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[.*?\]\2\]|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`"
                   r"|[A-Za-z_][A-Za-z_0-9]*|\d[\w.]*|==|~=|<=|>=|\.\.\.?|::|->|[-+*/%^#<>=(){}\[\];:,.]|\S", re.S)
EXPR_BEFORE = {"=", "(", ",", "[", "{", "return", "and", "or", "not", "==", "~=", "<", ">", "<=", ">=", "..", "+", "-",
               "*", "/", "%", "^", "#", "then", "else", "+=", "-=", "*=", "/=", "..=", "::", "in", "until"}


def check(path):
    src = open(path, encoding="utf-8").read()
    toks = []
    for m in TOKEN.finditer(src):
        t = m.group(0)
        if t.startswith("--"):
            continue
        if t[0] in "\"'`" or re.match(r"\[=*\[", t):
            t = "<string>"
        toks.append((t, src.count("\n", 0, m.start()) + 1))
    stack, errs = [], []
    expr = []      # open if-expressions: "cond" until their then, "then" until their else
    pending = []   # kinds of if/elseif waiting for their then
    prev, prev_kind = None, None
    for t, line in toks:
        kind = None
        if t == "if":
            if prev in EXPR_BEFORE and (prev not in ("then", "else") or prev_kind == "expr"):
                expr.append("cond")
                pending.append("expr")
            else:
                stack.append(("if", line))
                pending.append("stmt")
        elif t == "elseif":
            if expr and expr[-1] == "then":
                expr[-1] = "cond"
                pending.append("expr")
            else:
                pending.append("stmt")
        elif t == "then":
            kind = pending.pop() if pending else "stmt"
            if kind == "expr" and expr:
                expr[-1] = "then"
        elif t == "else":
            if expr and expr[-1] == "then":
                expr.pop()
                kind = "expr"
            else:
                kind = "stmt"
        elif t in ("function", "do", "repeat"):
            stack.append((t, line))
        elif t == "end":
            if not stack or stack[-1][0] == "repeat":
                errs.append(f"{path}:{line}: unexpected end")
            else:
                stack.pop()
        elif t == "until":
            if not stack or stack[-1][0] != "repeat":
                errs.append(f"{path}:{line}: unexpected until")
            else:
                stack.pop()
        prev, prev_kind = t, kind
    for kind, line in stack:
        errs.append(f"{path}:{line}: '{kind}' never closed")
    pairs = {")": "(", "]": "[", "}": "{"}
    br = []
    for t, line in toks:
        if t in "([{":
            br.append((t, line))
        elif t in ")]}":
            if not br or br[-1][0] != pairs[t]:
                errs.append(f"{path}:{line}: unbalanced {t}")
                break
            br.pop()
    for t, line in br:
        errs.append(f"{path}:{line}: '{t}' never closed")
    return errs



if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "src", "**", "*.luau"), recursive=True))
    bad = 0
    for f in files:
        for e in check(f):
            print(e)
            bad += 1
    print(f"{len(files)} files, {bad} problems")
    sys.exit(1 if bad else 0)
