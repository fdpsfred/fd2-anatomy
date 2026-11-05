"""Ghidra alignment check, function level: every game function in Ghidra against src/.

    python tools/ghidra_align/ghidra_align.py [--out DIR] [--only NAME,NAME] [--list]

Runs AlignFacts.java in the live Ghidra (FD2.LE open, Ghidra MCP on 127.0.0.1:8089) into an
emptied output directory (default workspace/ghidra_align/), parses the function definitions and
headers in src/, reads the judge records in rebuild_info/records/ghidra/, compares and writes
report.tsv (func entry kind detail). Prints the count of every kind; --list also prints every
row. Exit 1 when there is any difference or any record error.

Game functions are the Ghidra functions named fd2_* and main. src/ is the source of truth for
names, types and headers; this script only compares, it decides nothing. The rules and every
kind are listed in tools/ghidra_align/_index.md.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "tools" / "ghidra_align" / "AlignFacts.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "ghidra_align"
SRC = REPO / "src"
RECORDS = REPO / "rebuild_info" / "records" / "ghidra"
BUILD_SCRIPT = REPO / "tools" / "fd2_build" / "build_fd2.py"
GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"

FACT_FILES = ("functions.tsv", "params.tsv", "locals.tsv", "decomp.tsv", "plates.tsv",
              "callers.tsv", "overrides.tsv", "instructions.txt", "error_bookmarks.tsv")

OVERRIDE_COLS = ["instr", "func", "override", "reason", "basis", "judge"]
NO_SRC_COLS = ["func", "reason", "basis", "judge"]


# ---------------------------------------------------------------------------------------------
# Ghidra facts

def post_script(args: str, program: str = PROGRAM, timeout: int = 3600) -> dict:
    """Raw JSON response of running AlignFacts.java with args on program. The program goes in
    the query string: the server ignores a "program" key in the JSON body."""
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def collect(out_dir: Path, only: list[str] | None = None) -> str:
    """Empties out_dir (which must be inside workspace/), then fills it with the facts of
    AlignFacts.java. Raises when the script did not run on FD2.LE or did not complete."""
    out_dir = out_dir.resolve()
    if not out_dir.is_relative_to(WORKSPACE):
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out_dir}")
    if only is not None and (not only or any(not n or "," in n or " " in n for n in only)):
        raise ValueError(f"bad function list: {only}")
    shutil.rmtree(out_dir, ignore_errors=True)
    args = out_dir.as_posix() + ("" if only is None else " " + ",".join(only))
    resp = post_script(args)
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == PROGRAM):
        raise RuntimeError(f"script did not run on {PROGRAM}: {console[:400]}")
    if not resp.get("success") or not re.search(r"^funcs=\d+ decompile_failed=\d+", console, re.M):
        raise RuntimeError(f"AlignFacts.java did not complete: {console[-1500:]}")
    for name in FACT_FILES:
        if not (out_dir / name).is_file():
            raise RuntimeError(f"AlignFacts.java wrote no {name}: {console[-1500:]}")
    return console


def unescape(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            out.append({"\\": "\\", "t": "\t", "n": "\n", "r": "\r"}[s[i + 1]])
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def read_facts_tsv(p: Path) -> list[dict]:
    lines = p.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    head = lines[0].split("\t")
    rows = []
    for ln in lines[1:]:
        cells = ln.split("\t")
        if len(cells) != len(head):
            raise ValueError(f"{p.name}: bad row {ln!r}")
        rows.append({k: unescape(v) for k, v in zip(head, cells)})
    return rows


@dataclass
class GFunc:
    entry: str
    name: str
    cc: str
    varargs: bool
    custom_storage: bool
    ret: str
    params: list[dict] = field(default_factory=list)
    locals: list[dict] = field(default_factory=list)
    decomp: list[dict] = field(default_factory=list)
    plate: str = ""
    callers: set[str] = field(default_factory=set)
    overrides: list[dict] = field(default_factory=list)


def load_facts(d: Path) -> tuple[dict[str, GFunc], set[int]]:
    """Game functions by name, and the set of instruction addresses of the program."""
    funcs: dict[str, GFunc] = {}
    by_entry: dict[str, GFunc] = {}
    for r in read_facts_tsv(d / "functions.tsv"):
        if r["name"] in funcs:
            raise ValueError(f"two game functions named {r['name']}")
        g = GFunc(r["entry"], r["name"], r["cc"], r["varargs"] == "1", r["custom_storage"] == "1",
                  r["ret"])
        funcs[g.name] = g
        by_entry[g.entry] = g
    for fname, attr in (("params.tsv", "params"), ("locals.tsv", "locals"),
                        ("decomp.tsv", "decomp"), ("overrides.tsv", "overrides")):
        for r in read_facts_tsv(d / fname):
            getattr(by_entry[r["entry"]], attr).append(r)
    for r in read_facts_tsv(d / "plates.tsv"):
        by_entry[r["entry"]].plate = r["plate"]
    for r in read_facts_tsv(d / "callers.tsv"):
        if r["caller"]:
            by_entry[r["entry"]].callers.add(r["caller"])
    for g in funcs.values():
        g.params.sort(key=lambda p: int(p["ordinal"]))
    instrs = {int(a, 16) for a in (d / "instructions.txt").read_text(encoding="utf-8").split()}
    return funcs, instrs


# ---------------------------------------------------------------------------------------------
# Types: both sides become descriptors of the AlignFacts.java grammar with typedefs removed;
# an integer annotated with a src /* enum X */ comment is written "u1{X}".

def strip_td(d: str) -> str:
    """Removes every td:<name>= wrapper of a Ghidra descriptor."""
    return re.sub(r"td:[^=()]*=", "", d)


def type_matches(g: str, s: str) -> bool:
    """g: Ghidra descriptor without typedefs; s: src descriptor. Equality, except that a Ghidra
    enum:X:N matches a src integer of N bytes annotated with enum X (ADR 0002)."""
    if g.startswith("ptr(") and s.startswith("ptr("):
        return type_matches(g[4:-1], s[4:-1])
    m = re.fullmatch(r"enum:(.+):(\d+)", g)
    if m:
        sm = re.fullmatch(r"[su](\d+)\{(.+)\}", s)
        return bool(sm) and sm.group(1) == m.group(2) and sm.group(2) == m.group(1)
    return g == s


# ---------------------------------------------------------------------------------------------
# src/ parsing

TOKEN = re.compile(r"""
    (?P<comment>/\*.*?\*/)
  | (?P<lcomment>//[^\n]*)
  | (?P<pp>^[ \t]*\#(?:\\.|[^\n\\])*)
  | (?P<str>"(?:\\.|[^"\\\n])*")
  | (?P<chr>'(?:\\.|[^'\\\n])*')
  | (?P<id>[A-Za-z_]\w*)
  | (?P<num>\.?\d[\w.]*)
  | (?P<ws>\s+)
  | (?P<punct>\.\.\.|->|\S)
""", re.S | re.M | re.X)

INT_SPECS = {
    ("char",): "char:1", ("char", "signed"): "s1", ("char", "unsigned"): "u1",
    ("short",): "s2", ("int", "short"): "s2", ("short", "signed"): "s2",
    ("int", "short", "signed"): "s2",
    ("short", "unsigned"): "u2", ("int", "short", "unsigned"): "u2",
    ("int",): "s4", ("signed",): "s4", ("int", "signed"): "s4", ("long",): "s4",
    ("int", "long"): "s4", ("long", "signed"): "s4", ("int", "long", "signed"): "s4",
    ("unsigned",): "u4", ("int", "unsigned"): "u4", ("long", "unsigned"): "u4",
    ("int", "long", "unsigned"): "u4",
    ("float",): "float:4", ("double",): "float:8", ("double", "long"): "float:8",
    ("void",): "void",
}
BASE_WORDS = {"char", "short", "int", "long", "signed", "unsigned", "float", "double", "void"}
QUALIFIERS = {"const", "volatile", "register"}
STORAGE = {"static", "extern"}
CC_WORDS = {"__cdecl", "__watcall", "__stdcall", "__pascal", "__fortran", "__syscall"}
ENUM_COMMENT = re.compile(r"/\*\s*enum\s+(\w+)\s*\*/")


@dataclass
class Tok:
    kind: str
    text: str
    line: int


def tokenize(text: str) -> list[Tok]:
    toks, line = [], 1
    for m in TOKEN.finditer(text):
        k = m.lastgroup
        if k != "ws":
            toks.append(Tok(k, m.group(), line))
        line += m.group().count("\n")
    return toks


def match_close(toks: list[Tok], i: int, open_: str, close: str) -> int:
    depth = 0
    for j in range(i, len(toks)):
        t = toks[j]
        if t.kind == "punct" and t.text == open_:
            depth += 1
        elif t.kind == "punct" and t.text == close:
            depth -= 1
            if depth == 0:
                return j
    raise ValueError(f"unbalanced {open_} at line {toks[i].line}")


@dataclass
class SrcParam:
    name: str | None
    type: str          # src descriptor; "unparsed:<text>" when it cannot be resolved


@dataclass
class SrcDef:
    name: str
    path: str
    line: int
    ret: str
    params: list[SrcParam]
    varargs: bool
    cc: str | None     # explicit calling convention keyword, or None
    header: str | None


@dataclass
class Src:
    defs: dict[str, list[SrcDef]]
    pragma_aux: dict[str, list[str]]   # function name -> text of each #pragma aux naming it
    proto_cc: dict[str, set]           # function name -> keyword of each prototype (None: none)
    default_cc: str


@dataclass
class Scan:
    """What scan_file collects from the files."""
    defs: list = field(default_factory=list)
    pragmas: dict = field(default_factory=lambda: collections.defaultdict(list))
    typedef_stmts: list = field(default_factory=list)
    proto_cc: dict = field(default_factory=lambda: collections.defaultdict(set))


def code(stmt: list[Tok]) -> list[Tok]:
    return [t for t in stmt if t.kind not in ("comment", "lcomment")]


def header_text(comment: str) -> str:
    """The text of a block comment: delimiters removed, a leading '*' and one space removed from
    every line, trailing blanks removed, leading and trailing lines that are empty or only '-'
    / '=' characters removed."""
    body = comment[2:-2]
    lines = []
    for ln in body.split("\n"):
        s = ln.lstrip()
        if s.startswith("*"):
            s = s[1:]
            if s.startswith(" "):
                s = s[1:]
        else:
            s = s.strip()
        lines.append(s.rstrip())
    decor = re.compile(r"[-=]*")
    while lines and decor.fullmatch(lines[0].strip()):
        lines.pop(0)
    while lines and decor.fullmatch(lines[-1].strip()):
        lines.pop()
    return "\n".join(lines)


class TypeResolver:
    def __init__(self) -> None:
        self.typedefs: dict[str, set[str]] = collections.defaultdict(set)
        # "struct tag" written in a declaration -> the typedef name of typedef struct tag {} X
        self.tags: dict[str, str] = {}

    def add(self, name: str, desc: str) -> None:
        self.typedefs[name].add(desc)

    def resolve(self, toks: list[Tok]) -> str:
        """Descriptor of a type written as code tokens (no declarator name)."""
        words = [t.text for t in toks if t.text not in QUALIFIERS and t.text not in STORAGE
                 and t.text not in CC_WORDS]
        stars = words.count("*")
        base = [w for w in words if w != "*"]
        if stars and words[len(base):] != ["*"] * stars:
            return "unparsed:" + " ".join(words)
        if len(base) == 2 and base[0] in ("struct", "union", "enum"):
            desc = f"{base[0]}:{self.tags.get(base[0] + ' ' + base[1], base[1])}"
        elif base and all(w in BASE_WORDS for w in base):
            desc = INT_SPECS.get(tuple(sorted(base)), "unparsed:" + " ".join(base))
        elif len(base) == 1 and base[0] in self.typedefs:
            ds = self.typedefs[base[0]]
            desc = next(iter(ds)) if len(ds) == 1 else "unparsed:ambiguous typedef " + base[0]
        else:
            desc = "unparsed:" + " ".join(base)
        for _ in range(stars):
            desc = f"ptr({desc})"
        return desc


def annotate(desc: str, enum_name: str) -> str:
    """Puts an enum annotation on the integer at the bottom of desc."""
    if desc.startswith("ptr("):
        return f"ptr({annotate(desc[4:-1], enum_name)})"
    if re.fullmatch(r"[su]\d+", desc):
        return f"{desc}{{{enum_name}}}"
    return f"unparsed:enum comment {enum_name} on {desc}"


def typed(stmt: list[Tok], resolver: TypeResolver) -> str:
    """Descriptor of a declaration's type part, enum comment applied."""
    enums = [m.group(1) for t in stmt if t.kind == "comment" for m in [ENUM_COMMENT.fullmatch(t.text)] if m]
    desc = resolver.resolve(code(stmt))
    if len(enums) > 1:
        return "unparsed:two enum comments"
    return annotate(desc, enums[0]) if enums else desc


def split_params(toks: list[Tok]) -> list[list[Tok]]:
    parts, cur, depth = [], [], 0
    for t in toks:
        if t.kind == "punct" and t.text in "([":
            depth += 1
        elif t.kind == "punct" and t.text in ")]":
            depth -= 1
        if depth == 0 and t.kind == "punct" and t.text == ",":
            parts.append(cur)
            cur = []
        else:
            cur.append(t)
    parts.append(cur)
    return parts


def parse_param(part: list[Tok], resolver: TypeResolver) -> SrcParam | str:
    """A parameter, or the string "..." for varargs."""
    c = code(part)
    texts = [t.text for t in c]
    if texts == ["..."]:
        return "..."
    if "(" in texts:
        return SrcParam(None, "unparsed:function pointer parameter")
    # array declarators decay to pointers
    arrays, kept, depth = 0, [], 0
    for t in c:
        if t.kind == "punct" and t.text == "[":
            if depth == 0:
                arrays += 1
            depth += 1
        elif t.kind == "punct" and t.text == "]":
            depth -= 1
        elif depth == 0:
            kept.append(t)
    nonqual = [t for t in kept if t.text not in QUALIFIERS]
    named = (len(nonqual) >= 2 and nonqual[-1].kind == "id" and nonqual[-1].text not in BASE_WORDS
             and nonqual[-2].text not in ("struct", "union", "enum"))
    type_code = [t for t in kept if t is not nonqual[-1]] if named else kept
    comments = [t for t in part if t.kind in ("comment", "lcomment")]
    desc = typed(comments + type_code, resolver)
    for _ in range(arrays):
        desc = f"ptr({desc})"
    return SrcParam(nonqual[-1].text if named else None, desc)


def scan_file(path: Path, resolver: TypeResolver | None, out: Scan) -> None:
    """Collects the top-level typedef statements, #pragma aux texts, prototype calling
    conventions and, when resolver is given (the typedefs are known), the function definitions
    of one file into out."""
    defs, pragmas, typedef_stmts, proto_cc = out.defs, out.pragmas, out.typedef_stmts, out.proto_cc
    toks = tokenize(path.read_text(encoding="utf-8", errors="replace"))
    rel = path.relative_to(REPO).as_posix()
    stmt: list[Tok] = []
    last_def_end = -1
    i = 0
    while i < len(toks):
        t = toks[i]
        if t.kind == "pp":
            m = re.match(r"\s*#\s*pragma\s+aux\s+(?:\(\s*\w+\s*\)\s*)?(\w+)", t.text)
            if m:
                pragmas[m.group(1)].append(t.text)
            i += 1
            continue
        if t.kind == "punct" and t.text == ";":
            c = code(stmt)
            if c and c[0].text == "typedef":
                typedef_stmts.append(stmt)
            else:
                # a prototype: its calling convention keyword applies to the definition too
                k = def_paren(c)
                if k is not None:
                    cc = [x.text for x in c[:k - 1] if x.text in CC_WORDS]
                    proto_cc[c[k - 1].text].add(cc[-1] if cc else None)
            stmt = []
            i += 1
            continue
        if t.kind == "punct" and t.text == "{":
            j = match_close(toks, i, "{", "}")
            c = code(stmt)
            k = def_paren(c)
            if k is not None:
                # a function definition: <declaration specifiers> name ( ... ) { body }
                if resolver is not None:
                    defs.append(make_def(rel, toks, stmt, c, k, last_def_end, i, resolver))
                last_def_end = j
                stmt = []
                i = j + 1
                continue
            stmt.append(Tok("punct", "{...}", t.line))
            i = j + 1
            continue
        stmt.append(t)
        i += 1


def def_paren(c: list[Tok]) -> int | None:
    """When the code tokens before a top-level "{" end a function declarator, the index of the
    "(" of its parameter list; otherwise None (struct / union / enum bodies, initializers)."""
    if not c or c[-1].text != ")" or c[0].text == "typedef" or any(x.text == "=" for x in c):
        return None
    depth = 0
    for k in range(len(c) - 1, -1, -1):
        if c[k].text == ")":
            depth += 1
        elif c[k].text == "(":
            depth -= 1
            if depth == 0:
                return k if k >= 1 and c[k - 1].kind == "id" else None
    return None


def make_def(rel: str, toks: list[Tok], stmt: list[Tok], c: list[Tok], k: int,
             last_def_end: int, brace: int, resolver: TypeResolver) -> SrcDef:
    name_tok = c[k - 1]
    name = name_tok.text
    # tokens of stmt before the name, from the first code token on: return type region
    first_code = next(idx for idx, t in enumerate(stmt) if t.kind not in ("comment", "lcomment"))
    name_idx = next(idx for idx, t in enumerate(stmt) if t is name_tok)
    ret_region = stmt[first_code:name_idx]
    ccs = [t.text for t in ret_region if t.text in CC_WORDS]
    ret = typed(ret_region, resolver)
    # parameter tokens (with comments) between the parens following the name
    open_idx = name_idx + 1
    close_idx = len(stmt) - 1
    while stmt[close_idx].text != ")":
        close_idx -= 1
    inner = stmt[open_idx + 1:close_idx]
    params, varargs = [], False
    parts = split_params(inner)
    if not (len(parts) == 1 and [t.text for t in code(parts[0])] in ([], ["void"])):
        for part in parts:
            p = parse_param(part, resolver)
            if p == "...":
                varargs = True
            else:
                params.append(p)
    # header: the last block comment between the previous definition and this one whose text
    # starts with the function name
    header = None
    lo = last_def_end + 1
    hi = next(idx for idx in range(brace, -1, -1) if toks[idx] is name_tok)
    for t in toks[lo:hi]:
        if t.kind == "comment":
            h = header_text(t.text)
            if re.match(re.escape(name) + r"(?!\w)", h):
                header = h
    return SrcDef(name, rel, name_tok.line, ret, params, varargs,
                  ccs[-1] if ccs else None, header)


def build_typedefs(stmts: list[list[Tok]], resolver: TypeResolver) -> None:
    pending = []
    for stmt in stmts:
        c = code(stmt)
        texts = [t.text for t in c]
        name = texts[-1]
        if not re.fullmatch(r"[A-Za-z_]\w*", name):
            if "(" in texts:  # typedef ret (*NAME)(...);  -> pointer to function
                star = texts.index("*") if "*" in texts else -1
                if star >= 0 and star + 1 < len(texts):
                    resolver.add(texts[star + 1], f"ptr(func:{texts[star + 1]})")
            continue
        if "{...}" in texts:
            kind = texts[1]
            if kind in ("struct", "union", "enum"):
                resolver.add(name, f"{kind}:{name}")
                if texts[2] != "{...}":   # typedef struct tag {...} name
                    resolver.tags[f"{kind} {texts[2]}"] = name
            continue
        if "(" in texts:
            resolver.add(name, f"func:{name}")
            continue
        # the type part: everything after "typedef" except the declared name
        type_part = [t for t in stmt if t is not c[0] and t is not c[-1]]
        pending.append((name, type_part))
    # plain typedefs may refer to each other: resolve every one again until nothing changes
    fixed = {k: set(v) for k, v in resolver.typedefs.items()}
    for _ in range(10):
        before = {k: set(v) for k, v in resolver.typedefs.items()}
        new: dict[str, set[str]] = collections.defaultdict(set)
        for name, type_part in pending:
            new[name].add(typed(type_part, resolver))
        for name, ds in new.items():
            resolver.typedefs[name] = fixed.get(name, set()) | ds
        if {k: set(v) for k, v in resolver.typedefs.items()} == before:
            break
    else:
        raise RuntimeError("typedefs do not settle")


def default_cc() -> str:
    """Ghidra calling convention of a function without a keyword, from the -3s / -3r compile
    flag of tools/fd2_build/build_fd2.py."""
    text = BUILD_SCRIPT.read_text(encoding="utf-8")
    m = re.search(r'^CF = r?"([^"]*)"', text, re.M)
    if not m:
        raise RuntimeError(f"no CF line in {BUILD_SCRIPT}")
    flags = m.group(1).split()
    conv = [f for f in flags if re.fullmatch(r"-[3-6][rs]", f)]
    if len(conv) != 1:
        raise RuntimeError(f"calling convention flag not found exactly once in CF: {flags}")
    return {"s": "__cdecl", "r": "__watcall"}[conv[0][-1]]


def parse_src(root: Path = SRC) -> Src:
    files = sorted(p for p in root.rglob("*") if p.suffix in (".c", ".h") and p.is_file())
    resolver = TypeResolver()
    first = Scan()   # pass 1: typedefs only, so pass 2 can resolve every type
    for p in files:
        scan_file(p, None, first)
    build_typedefs(first.typedef_stmts, resolver)
    scan = Scan()
    for p in files:
        scan_file(p, resolver, scan)
    by_name: dict[str, list[SrcDef]] = collections.defaultdict(list)
    for d in scan.defs:
        if d.name.startswith("fd2_") or d.name == "main":
            by_name[d.name].append(d)
    return Src(dict(by_name), dict(scan.pragmas), dict(scan.proto_cc), default_cc())


# ---------------------------------------------------------------------------------------------
# Judge records

# same basis syntax as tools/rollcall/: hex address or ascending range, no 0x
ADDR_BASIS = re.compile(r"([0-9a-fA-F]{1,8})(?:-([0-9a-fA-F]{1,8}))?")


def read_record(path: Path, cols: list[str], errs: list[str]) -> list[dict]:
    name = path.relative_to(REPO).as_posix()
    if not path.is_file():
        errs.append(f"{name}: missing")
        return []
    # a Windows checkout may give the committed record CRLF line ends
    lines = path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    if lines[-1] == "":
        lines.pop()
    if not lines or lines[0].split("\t") != cols:
        errs.append(f"{name}: header must be {' '.join(cols)}")
        return []
    rows = []
    for n, ln in enumerate(lines[1:], 2):
        cells = ln.split("\t")
        if len(cells) != len(cols):
            errs.append(f"{name}:{n}: {len(cells)} columns, expected {len(cols)}")
            continue
        r = dict(zip(cols, cells))
        r["_where"] = f"{name}:{n}"
        if any(not v.strip() for k, v in r.items()):
            errs.append(f"{r['_where']}: empty column")
            continue
        if r["judge"].strip().lower() == "script":
            errs.append(f"{r['_where']}: judge cannot be script")
        rows.append(r)
    return rows


def check_basis(r: dict, instrs: set[int], errs: list[str]) -> None:
    for part in r["basis"].split(","):
        part = part.strip()
        m = ADDR_BASIS.fullmatch(part)
        if not m:
            errs.append(f"{r['_where']}: bad basis {part!r}")
            continue
        lo = int(m.group(1), 16)
        hi = int(m.group(2), 16) if m.group(2) else lo
        for a in sorted({lo, hi}):
            if a not in instrs:
                errs.append(f"{r['_where']}: basis {a:08x} is not an instruction start")
        if hi < lo:
            errs.append(f"{r['_where']}: basis range {part} descending")


def load_records(funcs: dict[str, GFunc], instrs: set[int], src: Src, errs: list[str],
                 rec_dir: Path = RECORDS, partial: bool = False) -> tuple[dict[str, dict], set[str]]:
    """Kept flow overrides by instruction address, and the functions recorded as having no
    src/ definition. Every inconsistency goes to errs. partial: the facts cover only some game
    functions, so a record of a function outside them is not checked against Ghidra."""
    ov_rows = read_record(rec_dir / "flow_overrides.tsv", OVERRIDE_COLS, errs)
    ns_rows = read_record(rec_dir / "no_src.tsv", NO_SRC_COLS, errs)
    live = {o["instr"]: (g, o) for g in funcs.values() for o in g.overrides}
    kept: dict[str, dict] = {}
    for r in ov_rows:
        check_basis(r, instrs, errs)
        if r["instr"] in kept:
            errs.append(f"{r['_where']}: instruction {r['instr']} recorded twice")
            continue
        kept[r["instr"]] = r
        if r["instr"] not in live:
            if not (partial and r["func"] not in funcs):
                errs.append(f"{r['_where']}: no flow override at {r['instr']} in a game function")
            continue
        g, o = live[r["instr"]]
        if r["func"] != g.name:
            errs.append(f"{r['_where']}: {r['instr']} is in {g.name}, not {r['func']}")
        if r["override"] != o["override"]:
            errs.append(f"{r['_where']}: override at {r['instr']} is {o['override']}, "
                        f"not {r['override']}")
    no_src: set[str] = set()
    for r in ns_rows:
        check_basis(r, instrs, errs)
        if r["func"] in no_src:
            errs.append(f"{r['_where']}: {r['func']} recorded twice")
            continue
        no_src.add(r["func"])
        if r["func"] not in funcs:
            if not partial:
                errs.append(f"{r['_where']}: {r['func']} is not a game function in Ghidra")
        elif r["func"] in src.defs:
            errs.append(f"{r['_where']}: {r['func']} has a src/ definition")
    return kept, no_src


# ---------------------------------------------------------------------------------------------
# Comparison

AUTO_PARAM = re.compile(r"param_\d+")


@dataclass
class Diff:
    func: str
    entry: str
    kind: str
    detail: str


def plate_expected(header: str, callers: set[str]) -> list[str]:
    """The plate texts accepted for a header: the header itself, or the header followed by a
    blank line and the Ghidra caller list."""
    with_callers = header + "\n\nCallers:\n" + "\n".join("  " + c for c in sorted(callers))
    return [header, with_callers] if callers else [header]


def norm_plate(p: str) -> str:
    lines = [ln.rstrip() for ln in p.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


def first_diff(a: str, b: str) -> str:
    la, lb = a.split("\n"), b.split("\n")
    for n in range(max(len(la), len(lb))):
        x = la[n] if n < len(la) else "<end>"
        y = lb[n] if n < len(lb) else "<end>"
        if x != y:
            return f"line {n + 1}: plate {x[:60]!r} / header {y[:60]!r}"
    return "identical"


def pragma_changes_cc(texts: list[str]) -> bool:
    """True when a #pragma aux for a function does more than replace the modify set (ADR 0001):
    a parent convention "(name)", any parm / value / caller / routine clause, inline code or an
    alias name. Comments inside the pragma are ignored."""
    for t in texts:
        body = re.sub(r"/\*.*?\*/", " ", re.sub(r"\\\n", " ", t), flags=re.S)
        m = re.match(r"\s*#\s*pragma\s+aux\s+(\(\s*\w+\s*\)\s*)?\w+\s*(.*)", body, re.S)
        if not m or m.group(1):
            return True
        rest = m.group(2).strip().rstrip(";").strip()
        if not re.fullmatch(r"modify(\s+exact|\s+nomemory)*\s*\[[a-z\s]*\]", rest, re.I):
            return True
    return False


def compare(funcs: dict[str, GFunc], src: Src, kept: dict[str, dict], no_src: set[str]) -> list[Diff]:
    diffs: list[Diff] = []

    for g in sorted(funcs.values(), key=lambda g: g.entry):
        def d(kind: str, detail: str = "") -> None:
            diffs.append(Diff(g.name, g.entry, kind, detail))

        # Ghidra-only checks, every game function
        if strip_td(g.ret).replace("ptr(", "").startswith("undef"):
            d("return-undefined", g.ret)
        for p in g.params:
            if AUTO_PARAM.fullmatch(p["name"]) or p["source"] == "DEFAULT":
                d("param-auto-name", f"#{p['ordinal']} {p['name']}")
            if strip_td(p["type"]).replace("ptr(", "").startswith("undef"):
                d("param-undefined", f"#{p['ordinal']} {p['name']} {p['type']}")
        for v in g.locals:
            if v["source"] == "DEFAULT":
                d("db-local-auto", f"{v['name']} {v['storage']}")
        for v in g.decomp:
            if v["kind"] == "error":
                d("decompile-error", v["name"])
                continue
            # committed names pass; parameters are checked from params.tsv
            if v["locked"] == "1" or v["class"] == "HighParam":
                continue
            n = v["name"]
            if n.startswith("in_stack_"):
                d("stack-live-in", n)
            elif n.startswith(("in_", "unaff_")):
                d("register-live-in", n)
            else:
                d("local-auto", f"{n} ({v['class']})")
        for o in g.overrides:
            if o["instr"] not in kept:
                d("flow-override", f"{o['instr']} {o['override']} {o['text']}")

        # src comparison
        sdefs = src.defs.get(g.name)
        if not sdefs:
            if g.name not in no_src:
                d("no-src")
            continue
        protos = {(s.ret, tuple((p.name, p.type) for p in s.params), s.varargs, s.cc) for s in sdefs}
        if len(protos) > 1:
            d("src-ambiguous", "definitions differ: " + ", ".join(f"{s.path}:{s.line}" for s in sdefs))
            continue
        headers = [s for s in sdefs if s.header is not None]
        if len(headers) > 1:
            d("src-ambiguous", "headers at " + ", ".join(f"{s.path}:{s.line}" for s in headers))
        s = sdefs[0]
        where = f"{s.path}:{s.line}"

        unparsed = [t for t in [s.ret] + [p.type for p in s.params] if "unparsed:" in t]
        for t in unparsed:
            d("src-unparsed", f"{where} {t}")

        if g.name in src.pragma_aux and pragma_changes_cc(src.pragma_aux[g.name]):
            d("pragma-aux", "a #pragma aux changes more than the modify set")
        else:
            # a keyword on the definition or on any prototype decides; src keywords are spelled
            # as Ghidra names the conventions
            keys = ({s.cc} | src.proto_cc.get(g.name, set())) - {None}
            if len(keys) > 1:
                d("src-ambiguous", "calling convention keywords differ: " + ", ".join(sorted(keys)))
            else:
                want = next(iter(keys)) if keys else src.default_cc
                if g.cc != want:
                    d("cc", f"Ghidra {g.cc}, src {want}")
        if g.custom_storage:
            d("custom-storage")
        if g.varargs != s.varargs:
            d("varargs", f"Ghidra {int(g.varargs)}, src {int(s.varargs)}")
        if "unparsed:" not in s.ret and not type_matches(strip_td(g.ret), s.ret):
            d("return-type", f"Ghidra {g.ret}, src {s.ret}")
        if len(g.params) != len(s.params):
            d("param-count", f"Ghidra {len(g.params)}, src {len(s.params)}")
        for gp, sp in zip(g.params, s.params):
            if sp.name is None:
                d("src-unparsed", f"{where} parameter #{gp['ordinal']} has no name")
            elif gp["name"] != sp.name:
                d("param-name", f"#{gp['ordinal']} Ghidra {gp['name']}, src {sp.name}")
            if "unparsed:" not in sp.type and not type_matches(strip_td(gp["type"]), sp.type):
                d("param-type", f"#{gp['ordinal']} {sp.name}: Ghidra {gp['type']}, src {sp.type}")

        hs = next((x for x in sdefs if x.header is not None), None)
        if hs is None:
            d("header-missing", where)
        else:
            plate = norm_plate(g.plate)
            accepted = plate_expected(hs.header, g.callers)
            if plate not in accepted:
                # with a caller list, point at the first wrong line of the list
                d("plate", first_diff(plate, accepted[-1] if "\n\nCallers:\n" in plate else hs.header))
    return diffs


KIND_ORDER = ["no-src", "src-ambiguous", "src-unparsed", "pragma-aux", "cc", "custom-storage",
              "varargs", "return-type", "return-undefined", "param-count", "param-name",
              "param-type", "param-auto-name", "param-undefined", "header-missing", "plate",
              "register-live-in", "stack-live-in", "local-auto", "db-local-auto",
              "decompile-error", "flow-override", "error-bookmark"]


def write_report(diffs: list[Diff], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("func\tentry\tkind\tdetail\n")
        for x in diffs:
            detail = re.sub(r"[\t\r\n]+", " ", x.detail)
            f.write(f"{x.func}\t{x.entry}\t{x.kind}\t{detail}\n")


@dataclass
class Result:
    funcs: dict[str, GFunc]
    src: Src
    kept: dict[str, dict]
    no_src: set[str]
    diffs: list[Diff]
    errs: list[str]


def analyze(facts_dir: Path, src_root: Path = SRC, rec_dir: Path = RECORDS,
            partial: bool = False) -> Result:
    """Compares the facts in facts_dir with src_root and the records in rec_dir."""
    funcs, instrs = load_facts(facts_dir)
    src = parse_src(src_root)
    errs: list[str] = []
    kept, no_src = load_records(funcs, instrs, src, errs, rec_dir, partial)
    diffs = compare(funcs, src, kept, no_src)
    # every Error bookmark is a difference; a partial run reports only those in its functions
    for b in read_facts_tsv(facts_dir / "error_bookmarks.tsv"):
        if b["func"] in funcs or not partial:
            diffs.append(Diff(b["func"] or "-", b["addr"], "error-bookmark",
                              f"{b['category']}: {b['comment']}"))
    return Result(funcs, src, kept, no_src, diffs, errs)


def run(out_dir: Path, only: list[str] | None, show_all: bool) -> int:
    collect(out_dir, only)
    res = analyze(out_dir, partial=only is not None)
    funcs, src, kept, no_src, diffs, errs = (res.funcs, res.src, res.kept, res.no_src, res.diffs,
                                             res.errs)
    if only is not None and set(only) != set(funcs):
        raise RuntimeError(f"not game functions in Ghidra: {sorted(set(only) - set(funcs))}")
    write_report(diffs, out_dir / "report.tsv")

    counts = collections.Counter(x.kind for x in diffs)
    print(f"game functions: {len(funcs)}; with src/ definition: "
          f"{sum(1 for n in funcs if n in src.defs)}; recorded without src/: {len(no_src)}")
    print(f"flow overrides: {sum(len(g.overrides) for g in funcs.values())}; kept with a reason: "
          f"{len(kept)}")
    src_only = sorted(n for n in src.defs if n not in funcs)
    print(f"src/ definitions with no Ghidra function (not compared): {len(src_only)}"
          + (": " + ", ".join(src_only) if src_only else ""))
    print(f"functions with a difference: {len({x.func for x in diffs})}")
    for k in KIND_ORDER + sorted(set(counts) - set(KIND_ORDER)):
        if counts[k]:
            print(f"  {k:18} {counts[k]:6}  ({len({x.func for x in diffs if x.kind == k})} functions)")
    if show_all:
        for x in diffs:
            print(f"{x.entry} {x.func} {x.kind} {x.detail}")
    for e in errs:
        print(f"RECORD-ERROR {e}")
    print(f"report: {out_dir / 'report.tsv'}")
    return 1 if diffs or errs else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK)
    ap.add_argument("--only", help="comma separated game function names (partial run)")
    ap.add_argument("--list", action="store_true", help="print every difference")
    a = ap.parse_args(argv)
    only = a.only.split(",") if a.only else None
    return run(a.out, only, a.list)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
