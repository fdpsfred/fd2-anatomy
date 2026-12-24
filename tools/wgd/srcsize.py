"""The length src/ gives a heap block: the argument of the malloc whose result a global pointer takes.

Read from the code, never from a comment: comments are removed first, and the argument is worked out from
the enum constants of src/include/ (ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE). Anything it cannot work out
(sizeof, a variable, an unknown name) is an error, not a guess.

The original-result cache does not hash this file: the lengths it returns are themselves inputs of the
cache's fingerprint (origcache.layout).
"""
from __future__ import annotations

import ast
import operator
import re
from pathlib import Path

COMMENT = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|/\*.*?\*/|//[^\n]*', re.S)
ENUM = re.compile(r"\benum\b\s*\w*\s*\{([^{}]*)\}")
SUFFIX = re.compile(r"\b(0[xX][0-9A-Fa-f]+|\d+)[uUlL]+\b")
OCTAL = re.compile(r"\b0\d+\b")
BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
          ast.LShift: operator.lshift, ast.RShift: operator.rshift, ast.BitOr: operator.or_,
          ast.BitAnd: operator.and_}


def strip_comments(text: str) -> str:
    """The text with every comment replaced by a blank; string and character literals stay."""
    return COMMENT.sub(lambda m: m[0] if m[0][0] in "\"'" else " ", text)


def evaluate(expr: str, constants: dict) -> int:
    """The value of a C integer expression of literals, names in `constants`, + - * << >> | & and
    parentheses."""
    def value(n) -> int:
        if isinstance(n, ast.Constant) and type(n.value) is int:
            return n.value
        if isinstance(n, ast.Name) and n.id in constants:
            return constants[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -value(n.operand)
        if isinstance(n, ast.BinOp) and type(n.op) in BINARY:
            return BINARY[type(n.op)](value(n.left), value(n.right))
        raise ValueError("cannot work out %r" % expr.strip())
    if OCTAL.search(expr):
        raise ValueError("cannot work out %r (octal)" % expr.strip())
    try:
        tree = ast.parse(" ".join(SUFFIX.sub(r"\1", expr).split()), mode="eval")
    except SyntaxError:
        raise ValueError("cannot work out %r" % expr.strip()) from None
    return value(tree.body)


def enum_constants(include: Path) -> dict:
    """name -> value of the enum constants of the headers of `include`. A constant whose value uses
    something else than constants (sizeof, offsetof) is left out, and so are the ones counted on from it."""
    todo = []           # (name, expression or None, the name before it or None)
    for p in sorted(include.glob("*.h")):
        for m in ENUM.finditer(strip_comments(p.read_text(encoding="utf-8"))):
            before = None
            for item in m[1].split(","):
                name, eq, expr = (s.strip() for s in item.partition("="))
                if name:
                    todo.append((name, expr if eq else None, before))
                    before = name
    out: dict = {}
    while todo:         # a header may use a constant of one read later
        left = []
        for name, expr, before in todo:
            try:
                if expr is not None:
                    out[name] = evaluate(expr, out)
                elif before is None:
                    out[name] = 0
                else:
                    out[name] = out[before] + 1
            except (ValueError, KeyError):
                left.append((name, expr, before))
        if len(left) == len(todo):
            break
        todo = left
    return out


def malloc_len(pointer: str, src: Path) -> int:
    """The allocated length of the heap block `pointer` is set to by a malloc in src/; every such
    malloc must give the same length, and there must be one."""
    pat = re.compile(r"\b%s\s*=\s*(?:\([^()]*\)\s*)?malloc\s*\(([^;]*)\)\s*;" % re.escape(pointer))
    found = [m[1] for p in sorted(src.rglob("*.c"))
             for m in pat.finditer(strip_comments(p.read_text(encoding="latin-1")))]
    constants = enum_constants(src / "include") if found else {}
    lengths = {evaluate(e, constants) for e in found}
    if len(lengths) != 1:
        raise ValueError("%s: expected one malloc length in src/, found %s" % (pointer, sorted(lengths)))
    return lengths.pop()
