"""Ghidra alignment check: game functions, types, globals and data comments in Ghidra against src/.

    python tools/ghidra_align/ghidra_align.py [--out DIR] [--only NAME,NAME | --data] [--list]  (or --src-only [--only ...])

Runs AlignFacts.java in the live Ghidra (FD2.LE open, Ghidra MCP on 127.0.0.1:8089) into an
emptied output directory (default workspace/ghidra_align/), parses the function definitions and
headers in src/, reads the judge records in rebuild_info/records/ghidra/ and the label tables in
rebuild_info/records/data/, compares and writes
report.tsv (scope name where kind detail). Prints the count of every kind; --list also prints every
row. Exit 1 when there is any difference or any record error.

Game functions are the Ghidra functions named fd2_* and main. src/ is the source of truth for
names, types and headers; this script only compares, it decides nothing. The rules and every
kind are listed in src_side.md and kinds.md of tools/ghidra_align/.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "tools" / "ghidra_align" / "AlignFacts.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "ghidra_align"
SRC = REPO / "src"
RECORDS = REPO / "rebuild_info" / "records" / "ghidra"
DATA_RECORDS = REPO / "rebuild_info" / "records" / "data"
BUILD_SCRIPT = REPO / "tools" / "fd2_build" / "build_fd2.py"
GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"

FACT_FILES = ("functions.tsv", "params.tsv", "locals.tsv", "decomp.tsv", "plates.tsv",
              "callers.tsv", "overrides.tsv", "instructions.txt", "error_bookmarks.tsv",
              "types.tsv", "fields.tsv", "enum_values.tsv", "globals.tsv",
              "data_comments.tsv", "labels.tsv")
DATA_FACT_FILES = ("data_comments.tsv", "labels.tsv")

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
    with ghidra_slot.slot("ghidra_align"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def collect(out_dir: Path, only: list[str] | None = None, data_only: bool = False) -> str:
    """Empties out_dir (which must be inside workspace/), then fills it with the facts of
    AlignFacts.java (data_only: DATA_FACT_FILES alone, without decompiling). Raises when the script did not run on FD2.LE or did not complete."""
    out_dir = out_dir.resolve()
    if WORKSPACE not in out_dir.parents:
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out_dir}")
    if only is not None and (not only or any(not n or "," in n or " " in n for n in only)):
        raise ValueError(f"bad function list: {only}")
    shutil.rmtree(out_dir, ignore_errors=True)
    args = out_dir.as_posix() + (" @data" if data_only else "" if only is None else " " + ",".join(only))
    done = r"^data_comments=\d+" if data_only else r"^funcs=\d+ decompile_failed=\d+"
    resp = post_script(args)
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == PROGRAM):
        raise RuntimeError(f"script did not run on {PROGRAM}: {console[:400]}")
    if not resp.get("success") or not re.search(done, console, re.M):
        raise RuntimeError(f"AlignFacts.java did not complete: {console[-1500:]}")
    for name in DATA_FACT_FILES if data_only else FACT_FILES:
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


def parse_desc(s: str) -> tuple:
    """A descriptor as a tree: ("ptr", x), ("arr", x, count), ("fn", ret, args, varargs),
    ("bits", x, offset, size), ("td", name, x) or ("leaf", text). Raises ValueError."""
    i = 0

    def expect(c: str) -> None:
        nonlocal i
        if not s.startswith(c, i):
            raise ValueError(f"descriptor {s!r}: expected {c!r} at {i}")
        i += len(c)

    def leaf() -> str:
        nonlocal i
        j, depth = i, 0
        while j < len(s):
            c = s[j]
            if c in "({":
                depth += 1
            elif c in ")}":
                if depth == 0:
                    break
                depth -= 1
            elif c in ",;" and depth == 0:
                break
            j += 1
        text, i = s[i:j], j
        return text

    def node() -> tuple:
        nonlocal i
        if s.startswith("ptr(", i):
            i += 4
            x = node()
            expect(")")
            return ("ptr", x)
        if s.startswith("arr(", i):
            i += 4
            x = node()
            expect(",")
            n = leaf()
            expect(")")
            return ("arr", x, n)
        if s.startswith("bits(", i):
            i += 5
            x = node()
            expect(",")
            off = leaf()
            expect(",")
            size = leaf()
            expect(")")
            return ("bits", x, off, size)
        if s.startswith("fn(", i):
            i += 3
            ret = node()
            expect(";")
            args, varargs = [], False
            while not s.startswith(")", i):
                if s.startswith("...", i):
                    i += 3
                    varargs = True
                else:
                    args.append(node())
                if s.startswith(",", i):
                    i += 1
            expect(")")
            return ("fn", ret, tuple(args), varargs)
        if s.startswith("td:", i):
            j = s.index("=", i)
            name, i = s[i + 3:j], j + 1
            return ("td", name, node())
        return ("leaf", leaf())

    tree = node()
    if i != len(s):
        raise ValueError(f"descriptor {s!r}: trailing text at {i}")
    return tree


def tree_matches(g: tuple, s: tuple) -> bool:
    if g[0] == "td":
        return tree_matches(g[2], s)
    if g[0] != s[0]:
        return False
    if g[0] == "ptr":
        return tree_matches(g[1], s[1])
    if g[0] == "arr":
        return g[2] == s[2] and tree_matches(g[1], s[1])
    if g[0] == "bits":
        return g[2:] == s[2:] and tree_matches(g[1], s[1])
    if g[0] == "fn":
        return (g[3] == s[3] and len(g[2]) == len(s[2]) and tree_matches(g[1], s[1])
                and all(tree_matches(a, b) for a, b in zip(g[2], s[2])))
    m = re.fullmatch(r"enum:(.+):(\d+)", g[1])
    if m:
        sm = re.fullmatch(r"[su](\d+)\{(.+)\}", s[1])
        return bool(sm) and sm.group(1) == m.group(2) and sm.group(2) == m.group(1)
    return g[1] == s[1]


def type_matches(g: str, s: str) -> bool:
    """g: Ghidra descriptor; s: src descriptor. Structural equality with Ghidra typedefs
    removed, except that a Ghidra enum:X:N matches a src integer of N bytes annotated with enum X
    (ADR 0002), also under pointers, arrays and function signatures."""
    try:
        return tree_matches(parse_desc(g), parse_desc(s))
    except ValueError:
        return strip_td(g) == s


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
    body: list | None = None   # a collapsed "{...}" token: the tokens between the braces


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
    # line ranges (both ends inclusive) of the header comment and of the definition from its first
    # code token to the closing brace
    lines: list = field(default_factory=list)


@dataclass
class Src:
    defs: dict[str, list[SrcDef]]
    pragma_aux: dict[str, list[str]]   # function name -> text of each #pragma aux naming it
    proto_cc: dict[str, set]           # function name -> keyword of each prototype (None: none)
    default_cc: str
    types: "SrcTypes | None" = None    # types, enums, globals and macros
    protos: dict = field(default_factory=dict)   # function name -> [SrcDef] of its prototypes


@dataclass
class Decl:
    """A top-level declaration statement that is not a function prototype or definition."""
    stmt: list[Tok]
    path: str
    line: int
    pack: int                  # #pragma pack in effect
    trailing: list[Tok]        # comments after the ";" on the same line


@dataclass
class Macro:
    name: str
    func_like: bool
    body: str
    path: str
    line: int


@dataclass
class Scan:
    """What scan_file collects from the files."""
    defs: list = field(default_factory=list)
    pragmas: dict = field(default_factory=lambda: collections.defaultdict(list))
    typedef_stmts: list = field(default_factory=list)
    proto_cc: dict = field(default_factory=lambda: collections.defaultdict(set))
    protos: list = field(default_factory=list)      # SrcDef of every prototype (no header)
    decls: list = field(default_factory=list)       # Decl, typedefs included
    macros: list = field(default_factory=list)      # Macro
    enum_refs: list = field(default_factory=list)   # (enum name, path, line) of every enum comment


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
    if desc.startswith("arr("):
        elem, count = desc[4:-1].rsplit(",", 1)
        return f"arr({annotate(elem, enum_name)},{count})"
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


def same_line_comments(toks: list[Tok], i: int, line: int) -> list[Tok]:
    """The comment tokens from toks[i] on that start on the given line."""
    out = []
    while i < len(toks) and toks[i].kind in ("comment", "lcomment") and toks[i].line == line:
        out.append(toks[i])
        i += 1
    return out


def pragma_pack(text: str, pack: int, stack: list[int], default: int) -> int:
    """The packing after a #pragma pack line (pack(n), pack(), pack(push[, n]), pack(pop))."""
    m = re.match(r"\s*#\s*pragma\s+pack\s*\(([^)]*)\)", text)
    if not m:
        return pack
    args = [a.strip() for a in m.group(1).split(",") if a.strip()]
    if not args:
        return default
    if args[0] == "push":
        stack.append(pack)
        return int(args[1]) if len(args) > 1 else pack
    if args[0] == "pop":
        return stack.pop() if stack else default
    return int(args[0])


def blank_macros(files: list[Path]) -> frozenset[str]:
    """Object-like macros with a definition that has no body (include guards; FD2_EXTERN_C_BEGIN /
    FD2_EXTERN_C_END of src/include/fd2.h, whose other definition opens and closes a C++ linkage
    block). Read as C they are nothing, so scan_file drops them from the statements."""
    names = set()
    for p in files:
        text = re.sub(r"/\*.*?\*/", " ", p.read_text(encoding="utf-8", errors="replace"), flags=re.S)
        names.update(re.findall(r"^[ \t]*#[ \t]*define[ \t]+(\w+)[ \t]*$", text, re.M))
    return frozenset(names)


def scan_file(path: Path, resolver: TypeResolver | None, out: Scan, default_pack: int = 0,
              blank: frozenset[str] = frozenset()) -> None:
    """Collects the top-level typedef statements, #pragma aux texts, prototype calling
    conventions and, when resolver is given (the typedefs are known), the function definitions
    of one file into out. Without a resolver it also collects the other top-level declarations
    with the #pragma pack in effect (each file starts at default_pack), every #define and every
    enum comment."""
    defs, pragmas, typedef_stmts, proto_cc = out.defs, out.pragmas, out.typedef_stmts, out.proto_cc
    toks = [t for t in tokenize(path.read_text(encoding="utf-8", errors="replace"))
            if not (t.kind == "id" and t.text in blank)]
    rel = path.relative_to(REPO).as_posix()
    if resolver is None:
        for t in toks:
            if t.kind == "pp":
                m = re.match(r"\s*#\s*define\s+(\w+)(\()?(.*)", re.sub(r"\\\n", " ", t.text), re.S)
                if m:
                    out.macros.append(Macro(m.group(1), bool(m.group(2)), m.group(3).strip(), rel, t.line))
            elif t.kind == "comment":
                m = ENUM_COMMENT.fullmatch(t.text)
                if m:
                    out.enum_refs.append((m.group(1), rel, t.line))
    stmt: list[Tok] = []
    last_def_end = -1
    pack, pack_stack = default_pack, []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t.kind == "pp":
            m = re.match(r"\s*#\s*pragma\s+aux\s+(?:\(\s*\w+\s*\)\s*)?(\w+)", t.text)
            if m:
                pragmas[m.group(1)].append(t.text)
            pack = pragma_pack(t.text, pack, pack_stack, default_pack)
            i += 1
            continue
        if t.kind == "punct" and t.text == ";":
            c = code(stmt)
            # comments after the ";" on its line belong to this statement, not the next
            trailing = same_line_comments(toks, i + 1, t.line)
            k = None if not c or c[0].text == "typedef" else def_paren(c)
            if c and c[0].text == "typedef":
                typedef_stmts.append(stmt)
            elif k is not None:
                # a prototype: its calling convention keyword applies to the definition too
                cc = [x.text for x in c[:k - 1] if x.text in CC_WORDS]
                proto_cc[c[k - 1].text].add(cc[-1] if cc else None)
                if resolver is not None:
                    name_tok, ret, params, varargs, ccs = signature(stmt, c, k, resolver)
                    out.protos.append(SrcDef(name_tok.text, rel, name_tok.line, ret, params, varargs,
                                             ccs[-1] if ccs else None, None))
            if c and k is None and resolver is None:
                out.decls.append(Decl(stmt, rel, c[0].line, pack, trailing))
            stmt = []
            i += 1 + len(trailing)
            continue
        if t.kind == "punct" and t.text == "{":
            j = match_close(toks, i, "{", "}")
            c = code(stmt)
            k = def_paren(c)
            if k is not None:
                # a function definition: <declaration specifiers> name ( ... ) { body }
                if resolver is not None:
                    defs.append(make_def(rel, toks, stmt, c, k, last_def_end, i, resolver, toks[j].line))
                last_def_end = j
                stmt = []
                i = j + 1
                continue
            stmt.append(Tok("punct", "{...}", t.line, toks[i + 1:j]))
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


def signature(stmt: list[Tok], c: list[Tok], k: int, resolver: TypeResolver) -> tuple:
    """(name token, return descriptor, parameters, varargs, calling convention keywords) of the
    function declarator whose parameter list opens at code token k of stmt: a definition or a
    prototype."""
    name_tok = c[k - 1]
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
    return name_tok, ret, params, varargs, ccs


def make_def(rel: str, toks: list[Tok], stmt: list[Tok], c: list[Tok], k: int,
             last_def_end: int, brace: int, resolver: TypeResolver, close_line: int = 0) -> SrcDef:
    name_tok, ret, params, varargs, ccs = signature(stmt, c, k, resolver)
    name = name_tok.text
    # header: the last block comment between the previous definition and this one whose text
    # starts with the function name
    header, header_tok = None, None
    lo = last_def_end + 1
    hi = next(idx for idx in range(brace, -1, -1) if toks[idx] is name_tok)
    for t in toks[lo:hi]:
        if t.kind == "comment":
            h = header_text(t.text)
            if re.match(re.escape(name) + r"(?!\w)", h):
                header, header_tok = h, t
    lines = [(c[0].line, max(close_line, c[0].line))]
    if header_tok is not None:
        lines.insert(0, (header_tok.line, header_tok.line + header_tok.text.count("\n")))
    return SrcDef(name, rel, name_tok.line, ret, params, varargs,
                  ccs[-1] if ccs else None, header, lines)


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


def default_pack() -> int:
    """Structure packing of a file without #pragma pack, from the -zp<n> compile flag of
    tools/fd2_build/build_fd2.py."""
    text = BUILD_SCRIPT.read_text(encoding="utf-8")
    m = re.search(r'^CF = r?"([^"]*)"', text, re.M)
    if not m:
        raise RuntimeError(f"no CF line in {BUILD_SCRIPT}")
    zp = [f for f in m.group(1).split() if re.fullmatch(r"-zp\d+", f)]
    if len(zp) != 1:
        raise RuntimeError(f"packing flag -zp<n> not found exactly once in CF: {m.group(1)}")
    return int(zp[0][3:])


def parse_src(root: Path = SRC) -> Src:
    files = sorted(p for p in root.rglob("*") if p.suffix in (".c", ".h") and p.is_file())
    resolver = TypeResolver()
    pack = default_pack()
    first = Scan()   # pass 1: typedefs and declarations, so pass 2 can resolve every type
    blank = blank_macros(files)
    for p in files:
        scan_file(p, None, first, pack, blank)
    build_typedefs(first.typedef_stmts, resolver)
    scan = Scan()
    for p in files:
        scan_file(p, resolver, scan, pack, blank)
    by_name: dict[str, list[SrcDef]] = collections.defaultdict(list)
    for d in scan.defs:
        if d.name.startswith("fd2_") or d.name == "main":
            by_name[d.name].append(d)
    protos: dict[str, list[SrcDef]] = collections.defaultdict(list)
    for d in scan.protos:
        if d.name in by_name:
            protos[d.name].append(d)
    return Src(dict(by_name), dict(scan.pragmas), dict(scan.proto_cc), default_cc(),
               SrcTypes(resolver, first), dict(protos))


# ---------------------------------------------------------------------------------------------
# src/ types, enums, constants and globals

class NotConst(Exception):
    """The tokens are not an integer constant expression this script evaluates."""


class LayoutError(Exception):
    """The layout of a src/ struct or union is not computed."""


TWO_CHAR_OPS = {"<<", ">>", "<=", ">=", "==", "!=", "&&", "||"}
BIN_LEVELS = [{"||"}, {"&&"}, {"|"}, {"^"}, {"&"}, {"==", "!="}, {"<", ">", "<=", ">="},
              {"<<", ">>"}, {"+", "-"}, {"*", "/", "%"}]
INT_LIT = re.compile(r"(0[xX][0-9a-fA-F]+|0[0-7]*|[1-9]\d*)[uUlL]*")
C_ESC = {"n": 10, "t": 9, "r": 13, "a": 7, "b": 8, "f": 12, "v": 11, "\\": 92, "'": 39, '"': 34, "?": 63}
INT_DESC = re.compile(r"([su])(\d+)|char:1")


def char_values(body: str) -> list[int]:
    """The bytes of the text between the quotes of a C character or string literal."""
    out, i = [], 0
    while i < len(body):
        c = body[i]
        if c != "\\":
            out.extend(c.encode("utf-8"))
            i += 1
            continue
        n = body[i + 1] if i + 1 < len(body) else ""
        if n in ("x", "X"):
            m = re.match(r"[0-9a-fA-F]+", body[i + 2:])
            if not m:
                raise NotConst(f"bad escape in {body!r}")
            out.append(int(m.group(), 16) & 0xFF)
            i += 2 + len(m.group())
        elif n and n in "01234567":
            m = re.match(r"[0-7]{1,3}", body[i + 1:])
            out.append(int(m.group(), 8) & 0xFF)
            i += 1 + len(m.group())
        elif n in C_ESC:
            out.append(C_ESC[n])
            i += 2
        else:
            raise NotConst(f"bad escape in {body!r}")
    return out


def truncate(v: int, desc: str) -> int:
    """v converted to the integer type of desc (plain char is unsigned in Watcom without -j)."""
    m = INT_DESC.fullmatch(desc)
    bits = 8 * (int(m.group(2)) if m.group(2) else 1)
    v &= (1 << bits) - 1
    if m.group(1) == "s" and v >= 1 << (bits - 1):
        v -= 1 << bits
    return v


def c_binop(op: str, a: int, b: int) -> int:
    if op in ("/", "%"):
        if b == 0:
            raise NotConst("division by zero")
        q = abs(a) // abs(b)
        q = q if (a >= 0) == (b >= 0) else -q   # C truncates toward zero
        return q if op == "/" else a - b * q
    if op in ("<<", ">>") and b < 0:
        raise NotConst("negative shift")
    return {"||": lambda: int(bool(a) or bool(b)), "&&": lambda: int(bool(a) and bool(b)),
            "|": lambda: a | b, "^": lambda: a ^ b, "&": lambda: a & b,
            "==": lambda: int(a == b), "!=": lambda: int(a != b), "<": lambda: int(a < b),
            ">": lambda: int(a > b), "<=": lambda: int(a <= b), ">=": lambda: int(a >= b),
            "<<": lambda: a << b, ">>": lambda: a >> b, "+": lambda: a + b, "-": lambda: a - b,
            "*": lambda: a * b}[op]()


class ConstExpr:
    """Integer constant expression over code tokens: literals, character constants, enum
    constants, object-like macros, casts to integer types, sizeof(type), offsetof(type, field),
    unary, binary and ?: operators. Arbitrary precision; division truncates toward zero."""

    def __init__(self, toks: list[Tok], env: "SrcTypes"):
        self.t: list[Tok] = []
        for t in code(toks):
            if (self.t and t.kind == "punct" and self.t[-1].kind == "punct"
                    and self.t[-1].text + t.text in TWO_CHAR_OPS):
                self.t[-1] = Tok("punct", self.t[-1].text + t.text, t.line)
            else:
                self.t.append(t)
        self.env = env
        self.i = 0

    def value(self) -> int:
        if not self.t:
            raise NotConst("empty")
        v = self.cond()
        if self.i != len(self.t):
            raise NotConst(f"unexpected {self.t[self.i].text!r}")
        return v

    def peek(self) -> str | None:
        return self.t[self.i].text if self.i < len(self.t) else None

    def take(self, want: str | None = None) -> Tok:
        if self.i >= len(self.t):
            raise NotConst("unexpected end")
        t = self.t[self.i]
        if want is not None and t.text != want:
            raise NotConst(f"expected {want!r}, got {t.text!r}")
        self.i += 1
        return t

    def close_of(self, i: int) -> int:
        depth = 0
        for j in range(i, len(self.t)):
            if self.t[j].text == "(":
                depth += 1
            elif self.t[j].text == ")":
                depth -= 1
                if depth == 0:
                    return j
        raise NotConst("unbalanced (")

    def cond(self) -> int:
        c = self.binary(0)
        if self.peek() == "?":
            self.take()
            a = self.cond()
            self.take(":")
            b = self.cond()
            return a if c else b
        return c

    def binary(self, level: int) -> int:
        if level == len(BIN_LEVELS):
            return self.unary()
        v = self.binary(level + 1)
        while self.peek() in BIN_LEVELS[level] and self.t[self.i].kind == "punct":
            op = self.take().text
            v = c_binop(op, v, self.binary(level + 1))
        return v

    def unary(self) -> int:
        x = self.peek()
        if x in ("-", "+", "~", "!") and self.t[self.i].kind == "punct":
            self.take()
            v = self.unary()
            return {"-": -v, "+": v, "~": ~v, "!": int(not v)}[x]
        if x in ("sizeof", "offsetof"):
            self.take()
            j = self.close_of(self.i)
            inner = self.t[self.i + 1:j]
            self.take("(")
            self.i = j + 1
            if x == "sizeof":
                return self.env.sizeof(inner)
            parts = split_params(inner)
            if len(parts) != 2 or len(parts[1]) != 1 or parts[1][0].kind != "id":
                raise NotConst("offsetof(type, field) with a plain field name only")
            return self.env.offsetof(parts[0], parts[1][0].text)
        if x == "(":
            j = self.close_of(self.i)
            inner = self.t[self.i + 1:j]
            if inner and all(t.kind == "id" for t in inner):
                d = self.env.resolver.resolve(inner)
                if INT_DESC.fullmatch(d):   # a cast
                    self.i = j + 1
                    return truncate(self.unary(), d)
            self.take("(")
            v = self.cond()
            self.take(")")
            return v
        t = self.take()
        if t.kind == "num":
            m = INT_LIT.fullmatch(t.text)
            if not m:
                raise NotConst(f"not an integer literal: {t.text}")
            s = m.group(1)
            if s[:2] in ("0x", "0X"):
                return int(s, 16)
            return int(s, 8) if len(s) > 1 and s[0] == "0" else int(s)
        if t.kind == "chr":
            vals = char_values(t.text[1:-1])
            if len(vals) != 1:
                raise NotConst(f"multi-character constant {t.text}")
            return vals[0]
        if t.kind == "id":
            return self.env.ident(t.text)
        raise NotConst(f"unexpected {t.text!r}")


def split_top(toks: list[Tok], sep: str = ",") -> list[list[Tok]]:
    """toks split at sep outside (), [] and {}."""
    parts, cur, depth = [], [], 0
    for t in toks:
        if t.kind == "punct" and t.text in "([{":
            depth += 1
        elif t.kind == "punct" and t.text in ")]}":
            depth -= 1
        if depth == 0 and t.kind == "punct" and t.text == sep:
            parts.append(cur)
            cur = []
        else:
            cur.append(t)
    parts.append(cur)
    return parts


@dataclass
class SrcType:
    name: str            # typedef name, or the tag of a struct / union / enum without typedef
    kind: str            # struct | union | enum
    path: str
    line: int
    pack: int
    body: list[Tok]

    @property
    def category(self) -> str:
        return category_of(self.path)


def category_of(path: str) -> str:
    """The Ghidra category of the types defined in a src/ file: /fd2/<file stem>."""
    return "/fd2/" + Path(path).stem


@dataclass
class SrcField:
    name: str | None
    desc: str            # "unparsed:..." when it cannot be resolved
    line: int


@dataclass
class Layout:
    size: int
    fields: list         # (offset, size, name, desc)


def global_header(stmt: list[Tok], name: str) -> str | None:
    """The header of a global: the last block comment in front of its definition whose text starts
    with its name (stmt holds the comments after the end of the previous statement)."""
    out = None
    for t in stmt:
        if t.kind == "comment":
            text = header_text(t.text)
            if re.match(re.escape(name) + r"\b", text):
                out = text
        elif t.kind != "lcomment":
            break
    return out


@dataclass
class SrcGlobal:
    name: str
    path: str
    line: int
    desc: str
    extern: bool
    header: str | None = None   # definition: the block comment in front that starts with the name


class SrcTypes:
    """Structs, unions and enums defined at the top level of src/, typedef locations, global
    variables, object-like macros and enum comments, with constant evaluation and pack(1)
    struct layout."""

    def __init__(self, resolver: TypeResolver, scan: Scan):
        self.resolver = resolver
        self.types: dict[str, list[SrcType]] = collections.defaultdict(list)
        self.typedef_at: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
        self.macros: dict[str, list[Macro]] = collections.defaultdict(list)
        self.macro_list: list[Macro] = scan.macros
        self.enum_refs: list[tuple[str, str, int]] = scan.enum_refs
        self.globals: dict[str, list[SrcGlobal]] = collections.defaultdict(list)
        self.global_errors: list[tuple[str, str, int, str]] = []   # name, path, line, message
        self.enum_member_of: dict[str, str] = {}
        self.enum_member_dups: dict[str, list[str]] = {}   # member -> every enum defining it
        self._enum_parts_of: dict[str, list] = {}
        self._member_values: dict[tuple[str, int], int] = {}
        self._layouts: dict[str, Layout | str] = {}
        self._busy: set[str] = set()
        for m in scan.macros:
            self.macros[m.name].append(m)
        for d in scan.decls:
            self._add_types(d)
        for name, ts in self.types.items():
            if ts[0].kind == "enum":
                for part in split_top(code(ts[0].body)):
                    if part and part[0].kind == "id":
                        m = part[0].text
                        if m in self.enum_member_of:
                            self.enum_member_dups.setdefault(m, [self.enum_member_of[m]]).append(name)
                        else:
                            self.enum_member_of[m] = name
        for d in scan.decls:
            if code(d.stmt)[0].text != "typedef":
                self._add_globals(d)

    # -- registration

    def _add_types(self, d: Decl) -> None:
        c = code(d.stmt)
        k = 0
        while k < len(c) and (c[k].text == "typedef" or c[k].text in STORAGE or c[k].text in QUALIFIERS):
            k += 1
        is_typedef = c[0].text == "typedef"
        texts = [t.text for t in c]
        if is_typedef and c[-1].kind == "id":
            self.typedef_at[c[-1].text].append((d.path, d.line))
        elif is_typedef and "(" in texts and "*" in texts:   # typedef ret (*NAME)(...);
            star = texts.index("*")
            if star + 1 < len(c) and c[star + 1].kind == "id":
                self.typedef_at[c[star + 1].text].append((d.path, d.line))
        if k >= len(c) or c[k].text not in ("struct", "union", "enum"):
            return
        tag = c[k + 1].text if k + 1 < len(c) and c[k + 1].kind == "id" else None
        b = k + 2 if tag else k + 1
        if b >= len(c) or c[b].text != "{...}":
            return
        if is_typedef:
            names = [p[0].text for p in split_top(c[b + 1:]) if len(p) == 1 and p[0].kind == "id"]
            name = names[0] if names else None
        else:
            name = tag
        if name is not None:
            self.types[name].append(SrcType(name, c[k].text, d.path, c[k].line, d.pack, c[b].body))

    def _add_globals(self, d: Decl) -> None:
        stmt = d.stmt[next(i for i, t in enumerate(d.stmt) if t.kind not in ("comment", "lcomment")):]
        c = code(stmt)
        spec, parts = self.split_decl(c)
        if not parts:
            return
        extern = any(t.text == "extern" for t in spec)
        base = self.spec_desc(spec)
        enums = [m.group(1) for t in stmt + d.trailing if t.kind == "comment"
                 for m in [ENUM_COMMENT.fullmatch(t.text)] if m]
        for part in parts:
            try:
                name, desc, init, bitfield = self.declarator(part, base)
            except ValueError as e:
                names = [t.text for t in part if t.kind == "id" and t.text.startswith("data_fd2_")]
                self.global_errors.append((names[0] if names else "?", d.path, d.line, str(e)))
                continue
            if name is None:
                continue
            if bitfield:
                desc = "unparsed:bitfield outside a struct"
            if desc.startswith("arr(") and desc.endswith(",?)") and init is not None:
                n = self.init_count(init)
                if n is not None:
                    desc = desc[:-2] + f"{n})"
            if len(enums) > 1:
                desc = "unparsed:two enum comments"
            elif enums:
                desc = annotate(desc, enums[0])
            self.globals[name].append(SrcGlobal(name, d.path, d.line, desc, extern,
                                                None if extern else global_header(d.stmt, name)))

    # -- declarations

    @staticmethod
    def split_decl(c: list[Tok]) -> tuple[list[Tok], list[list[Tok]]]:
        """Declaration specifier tokens and the declarator token lists (with initializers)."""
        spec, i, seen_type = [], 0, False
        while i < len(c):
            t = c[i]
            if t.text in ("struct", "union", "enum"):
                spec.append(t)
                i += 1
                if i < len(c) and c[i].kind == "id":
                    spec.append(c[i])
                    i += 1
                if i < len(c) and c[i].text == "{...}":
                    spec.append(c[i])
                    i += 1
                seen_type = True
                continue
            if t.kind != "id":
                break
            if t.text == "typedef" or t.text in QUALIFIERS or t.text in STORAGE or t.text in CC_WORDS:
                spec.append(t)
            elif t.text in BASE_WORDS or not seen_type:
                spec.append(t)
                seen_type = True
            else:
                break
            i += 1
        rest = c[i:]
        return spec, ([p for p in split_top(rest)] if rest else [])

    def spec_desc(self, spec: list[Tok]) -> str:
        texts = [t.text for t in spec]
        if "{...}" in texts:
            k = next(i for i, x in enumerate(texts) if x in ("struct", "union", "enum"))
            tag = texts[k + 1] if texts[k + 1] != "{...}" else None
            if tag is None:
                return f"unparsed:anonymous {texts[k]}"
            return f"{texts[k]}:{self.resolver.tags.get(texts[k] + ' ' + tag, tag)}"
        return self.resolver.resolve([t for t in spec if t.text != "typedef"])

    def declarator(self, part: list[Tok], base: str) -> tuple[str | None, str, list[Tok] | None, bool]:
        """Name, descriptor, initializer tokens and whether it is a bitfield. Raises ValueError
        when the declarator cannot be parsed."""
        depth, cut, init, bitfield = 0, len(part), None, False
        for idx, t in enumerate(part):
            if t.kind == "punct" and t.text in "([":
                depth += 1
            elif t.kind == "punct" and t.text in ")]":
                depth -= 1
            elif depth == 0 and t.kind == "punct" and t.text in ("=", ":"):
                cut = idx
                init = part[idx + 1:] if t.text == "=" else None
                bitfield = t.text == ":"
                break
        d = part[:cut]
        pos = 0

        def decl():
            nonlocal pos
            ptrs = 0
            while pos < len(d) and (d[pos].text == "*" or d[pos].text in QUALIFIERS or d[pos].text in CC_WORDS):
                ptrs += d[pos].text == "*"
                pos += 1
            name, inner = None, None
            if (pos + 1 < len(d) and d[pos].text == "("
                    and (d[pos + 1].text in ("*", "(") or d[pos + 1].text in CC_WORDS)):
                pos += 1
                name, inner = decl()
                if pos >= len(d) or d[pos].text != ")":
                    raise ValueError("unbalanced declarator")
                pos += 1
            elif pos < len(d) and d[pos].kind == "id":
                name = d[pos].text
                pos += 1
            suffixes = []
            while pos < len(d) and d[pos].text in ("[", "("):
                close = "]" if d[pos].text == "[" else ")"
                j = match_close(d, pos, d[pos].text, close)
                suffixes.append((d[pos].text, d[pos + 1:j]))
                pos = j + 1

            def build(t: str) -> str:
                for _ in range(ptrs):
                    t = f"ptr({t})"
                for kind, toks in reversed(suffixes):
                    t = f"arr({t},{self.dim(toks)})" if kind == "[" else self.fn_desc(t, toks)
                return inner(t) if inner else t
            return name, build

        name, build = decl()
        if pos != len(d):
            raise ValueError(f"cannot parse declarator {' '.join(t.text for t in d)!r}")
        return name, build(base), init, bitfield

    def dim(self, toks: list[Tok]) -> str:
        if not code(toks):
            return "?"
        try:
            return str(ConstExpr(toks, self).value())
        except NotConst:
            return "unparsed:dimension " + " ".join(t.text for t in code(toks))

    def fn_desc(self, ret: str, toks: list[Tok]) -> str:
        parts = split_params(toks)
        args, varargs = [], False
        if not (len(parts) == 1 and [t.text for t in code(parts[0])] in ([], ["void"])):
            for part in parts:
                p = parse_param(part, self.resolver)
                if p == "...":
                    varargs = True
                else:
                    args.append(p.type)
        tail = (",..." if args else "...") if varargs else ""
        return f"fn({ret};{','.join(args)}{tail})"

    def init_count(self, init: list[Tok]) -> int | None:
        """Element count of an array initializer: a brace list or string literals."""
        c = code(init)
        if len(c) == 1 and c[0].text == "{...}":
            parts = split_top(code(c[0].body))
            if parts and not parts[-1]:
                parts.pop()
            return len(parts)
        if c and all(t.kind == "str" for t in c):
            try:
                return sum(len(char_values(t.text[1:-1])) for t in c) + 1
            except NotConst:
                return None
        return None

    # -- constants

    def ident(self, name: str) -> int:
        key = "ident " + name
        if key in self._busy:
            raise NotConst(f"{name} refers to itself")
        self._busy.add(key)
        try:
            if name in self.enum_member_dups:
                raise NotConst(f"enum constant {name} is defined in more than one enum")
            if name in self.enum_member_of:
                ename = self.enum_member_of[name]
                idx = next(i for i, (m, _, _) in enumerate(self._enum_parts(ename)) if m == name)
                try:
                    return self._member_value(ename, idx)
                except NotConst as e:
                    raise NotConst(f"enum constant {name} not evaluated: {e}") from e
            ms = [m for m in self.macros.get(name, []) if not m.func_like]
            if not ms:
                raise NotConst(f"unknown identifier {name}")
            vals = {self.macro_value(m) for m in ms}
            if len(vals) != 1:
                raise NotConst(f"macro {name} has different values")
            return vals.pop()
        finally:
            self._busy.discard(key)

    def macro_value(self, m: Macro) -> int:
        return ConstExpr(tokenize(m.body), self).value()

    def _enum_parts(self, name: str) -> list[tuple[str, list[Tok] | None, int]]:
        """(member, initializer tokens or None, line) of the first definition of an enum."""
        if name not in self._enum_parts_of:
            out = []
            for part in split_top(code(self.types[name][0].body)):
                if part:
                    init = part[2:] if len(part) > 1 and part[1].text == "=" else None
                    out.append((part[0].text, init, part[0].line))
            self._enum_parts_of[name] = out
        return self._enum_parts_of[name]

    def _member_value(self, ename: str, idx: int) -> int:
        """The value of the idx-th member of an enum: its own initializer, or the previous member
        plus one. It depends on nothing else, so it is cached by member and the order in which
        enums are evaluated cannot change it; a cycle raises NotConst."""
        ck = (ename, idx)
        if ck in self._member_values:
            return self._member_values[ck]
        key = f"member {ename} {idx}"
        if key in self._busy:
            raise NotConst(f"{self._enum_parts(ename)[idx][0]} refers to itself")
        self._busy.add(key)
        try:
            _, init, _ = self._enum_parts(ename)[idx]
            if init is not None:
                v = ConstExpr(init, self).value()
            else:
                v = 0 if idx == 0 else self._member_value(ename, idx - 1) + 1
        finally:
            self._busy.discard(key)
        self._member_values[ck] = v
        return v

    def enum_values(self, name: str) -> list[tuple[str, int | None, int]]:
        """(member, value or None, line) of the first definition of an enum."""
        out = []
        for i, (member, _, line) in enumerate(self._enum_parts(name)):
            try:
                v = self._member_value(name, i)
            except NotConst:
                v = None
            out.append((member, v, line))
        return out

    def sizeof(self, toks: list[Tok]) -> int:
        desc = self.resolver.resolve(code(toks))
        if "unparsed:" in desc:
            raise NotConst(f"sizeof({' '.join(t.text for t in toks)}) not resolved")
        try:
            return self.size_of(desc)
        except LayoutError as e:
            raise NotConst(str(e)) from e

    def offsetof(self, toks: list[Tok], fname: str) -> int:
        desc = self.resolver.resolve(code(toks))
        m = re.fullmatch(r"(?:struct|union):(\w+)", desc)
        if not m:
            raise NotConst(f"offsetof on {desc}")
        try:
            lay = self.layout(m.group(1))
        except LayoutError as e:
            raise NotConst(str(e)) from e
        for off, _, n, _ in lay.fields:
            if n == fname:
                return off
        raise NotConst(f"{m.group(1)} has no field {fname}")

    # -- layout

    def size_of(self, desc: str) -> int:
        return self._tree_size(parse_desc(desc))

    def _tree_size(self, t: tuple) -> int:
        if t[0] == "ptr":
            return 4
        if t[0] == "arr":
            if not t[2].isdigit():
                raise LayoutError(f"array count {t[2]}")
            return int(t[2]) * self._tree_size(t[1])
        if t[0] == "leaf":
            m = re.fullmatch(r"[su](\d+)(?:\{.*\})?|(?:char|float|bool):(\d+)", t[1])
            if m:
                return int(m.group(1) or m.group(2))
            m = re.fullmatch(r"(?:struct|union):(\w+)", t[1])
            if m:
                return self.layout(m.group(1)).size
            if t[1].startswith("enum:"):
                raise LayoutError(f"storage type {t[1]}: ADR 0002 stores enum values in a "
                                  "fixed-width integer with an enum comment")
        raise LayoutError(f"size of {t} unknown")

    def fields(self, t: SrcType) -> list[SrcField]:
        out: list[SrcField] = []
        body, stmt, i = t.body, [], 0
        while i < len(body):
            tok = body[i]
            if tok.kind == "punct" and tok.text == ";":
                trailing = same_line_comments(body, i + 1, tok.line)
                out.extend(self._field_decl(stmt, trailing))
                stmt = []
                i += 1 + len(trailing)
                continue
            stmt.append(tok)
            i += 1
        if code(stmt):
            out.append(SrcField(None, "unparsed:text after the last field", stmt[0].line))
        return out

    def _field_decl(self, stmt: list[Tok], trailing: list[Tok]) -> list[SrcField]:
        c = code(stmt)
        if not c:
            return []
        stmt = stmt[next(i for i, t in enumerate(stmt) if t.kind not in ("comment", "lcomment")):]
        if any(t.text in ("{", "}") for t in c):
            return [SrcField(None, "unparsed:nested type definition in a field", c[0].line)]
        spec, parts = self.split_decl(c)
        base = self.spec_desc(spec)
        enums = [m.group(1) for t in stmt + trailing if t.kind == "comment"
                 for m in [ENUM_COMMENT.fullmatch(t.text)] if m]
        out = []
        for part in parts:
            try:
                name, desc, _, bitfield = self.declarator(part, base)
            except ValueError as e:
                out.append(SrcField(None, f"unparsed:{e}", c[0].line))
                continue
            if bitfield:
                desc = "unparsed:bitfield"
            elif len(enums) > 1:
                desc = "unparsed:two enum comments"
            elif enums:
                desc = annotate(desc, enums[0])
            out.append(SrcField(name, desc, c[0].line))
        return out

    def layout(self, name: str) -> Layout:
        """Offsets and sizes of the fields of the first definition of a struct or union; only
        under #pragma pack(1). Raises LayoutError."""
        got = self._layouts.get(name)
        if isinstance(got, Layout):
            return got
        if isinstance(got, str):
            raise LayoutError(got)
        if name not in self.types or self.types[name][0].kind not in ("struct", "union"):
            raise LayoutError(f"no struct or union {name} in src/")
        key = "layout " + name
        if key in self._busy:
            raise LayoutError(f"{name} contains itself")
        self._busy.add(key)
        try:
            t = self.types[name][0]
            if t.pack != 1:
                raise LayoutError(f"layout outside #pragma pack(1) (pack {t.pack}) not computed")
            fields, off, size = [], 0, 0
            for f in self.fields(t):
                if "unparsed:" in f.desc or f.name is None:
                    raise LayoutError(f"field at line {f.line}: {f.desc}")
                n = self.size_of(f.desc)
                fields.append((off if t.kind == "struct" else 0, n, f.name, f.desc))
                if t.kind == "struct":
                    off += n
                size = off if t.kind == "struct" else max(size, n)
            lay = Layout(size, fields)
            self._layouts[name] = lay
            return lay
        except LayoutError as e:
            self._layouts[name] = str(e)
            raise
        finally:
            self._busy.discard(key)


# ---------------------------------------------------------------------------------------------
# Ghidra types and globals, and their comparison with src/

@dataclass
class GType:
    path: str
    kind: str
    name: str
    category: str
    length: int
    detail: str
    fields: list = field(default_factory=list)
    values: dict = field(default_factory=dict)


def load_type_facts(d: Path) -> tuple[dict[str, list[GType]], list[dict]]:
    """Ghidra types by name (every category), and the data_fd2_ label rows."""
    by_path: dict[str, GType] = {}
    for r in read_facts_tsv(d / "types.tsv"):
        by_path[r["path"]] = GType(r["path"], r["kind"], r["name"], r["category"], int(r["length"]),
                                   r["detail"])
    for r in read_facts_tsv(d / "fields.tsv"):
        by_path[r["path"]].fields.append(r)
    for r in read_facts_tsv(d / "enum_values.tsv"):
        by_path[r["path"]].values[r["name"]] = int(r["value"])
    by_name: dict[str, list[GType]] = collections.defaultdict(list)
    for g in by_path.values():
        g.fields.sort(key=lambda r: int(r["ordinal"]))
        by_name[g.name].append(g)
    return dict(by_name), read_facts_tsv(d / "globals.tsv")


def in_fd2(category: str) -> bool:
    return category == "/fd2" or category.startswith("/fd2/")


def compare_types(gtypes: dict[str, list[GType]], st: SrcTypes) -> list["Diff"]:
    diffs: list[Diff] = []

    def d(name: str, where: str, kind: str, detail: str = "") -> None:
        diffs.append(Diff(name, where, kind, detail, "type"))

    # one header (file stem) is one Ghidra category
    stems: dict[str, set[str]] = collections.defaultdict(set)
    for ts in st.types.values():
        for t in ts:
            stems[Path(t.path).stem].add(t.path)
    for stem, paths in sorted(stems.items()):
        if len(paths) > 1:
            d(stem, ", ".join(sorted(paths)), "src-ambiguous",
              f"types defined in files of the same name map to one category /fd2/{stem}")

    for name in sorted(st.types):
        ts = st.types[name]
        t = ts[0]
        where = f"{t.path}:{t.line}"
        if len({(x.kind, x.category, x.pack, tuple(y.text for y in code(x.body))) for x in ts}) > 1:
            d(name, where, "src-ambiguous",
              "definitions differ: " + ", ".join(f"{x.path}:{x.line}" for x in ts))
        # the src side first: a layout or enum value that is not computed is reported whatever
        # Ghidra has
        lay, vals = None, None
        try:
            if t.kind == "enum":
                vals = st.enum_values(name)
                for m, v, line in vals:
                    if v is None:
                        d(name, f"{t.path}:{line}", "src-unparsed", f"value of {m} not evaluated")
            else:
                lay = st.layout(name)
        except (NotConst, LayoutError) as e:
            d(name, where, "src-unparsed", str(e))
        gl = gtypes.get(name, [])
        if not gl:
            d(name, where, "type-missing", f"{t.kind} expected in {t.category}")
            continue
        if len(gl) > 1:
            d(name, where, "type-duplicate", ", ".join(sorted(g.path for g in gl)))
        g = next((x for x in gl if x.category == t.category), gl[0])
        if g.category != t.category:
            d(name, where, "type-category", f"Ghidra {g.category}, src {t.category}")
        if g.kind != t.kind:
            d(name, where, "type-kind", f"Ghidra {g.kind}, src {t.kind}")
            continue
        if t.kind == "enum":
            if vals is None:
                continue
            src_names = {m for m, _, _ in vals}
            for m, v, line in vals:
                if m not in g.values:
                    d(name, f"{t.path}:{line}", "enum-member-missing", m)
                elif v is not None and (v - g.values[m]) % (1 << (8 * g.length)) != 0:
                    d(name, f"{t.path}:{line}", "enum-value", f"{m}: Ghidra {g.values[m]}, src {v}")
            for m in sorted(set(g.values) - src_names):
                d(name, g.path, "enum-member-extra", f"{m} = {g.values[m]}")
            continue
        if lay is None:
            continue
        if g.length != lay.size:
            d(name, where, "struct-size", f"Ghidra {g.length}, src {lay.size}")
        gfields = list(g.fields)
        for off, size, fname, fdesc in lay.fields:
            if t.kind == "union":
                gf = gfields.pop(0) if gfields else None
            else:
                gf = next((x for x in gfields if int(x["offset"]) == off), None)
                if gf is not None:
                    gfields.remove(gf)
            if gf is None:
                d(name, where, "field-missing", f"+0x{off:x} {fname}")
                continue
            if gf["name"] != fname:
                d(name, where, "field-name", f"+0x{off:x} Ghidra {gf['name'] or '(none)'}, src {fname}")
            if int(gf["length"]) != size or not type_matches(gf["type"], fdesc):
                d(name, where, "field-type",
                  f"+0x{off:x} {fname}: Ghidra {gf['type']} ({gf['length']} bytes), src {fdesc} ({size} bytes)")
        for gf in gfields:
            d(name, g.path, "field-extra", f"+0x{int(gf['offset']):x} {gf['name'] or '(none)'} {gf['type']}")

    # Ghidra typedefs and function definitions under /fd2 follow a src typedef of the same name
    for name in sorted(gtypes):
        for g in gtypes[name]:
            if not in_fd2(g.category) or name in st.types:
                continue
            if g.kind in ("typedef", "funcdef") and name in st.typedef_at:
                path, line = st.typedef_at[name][0]
                want = category_of(path)
                if g.category != want:
                    d(name, f"{path}:{line}", "type-category", f"Ghidra {g.category}, src {want}")
                sd = st.resolver.typedefs.get(name, set())
                if g.kind == "typedef" and len(sd) == 1:
                    s = next(iter(sd))
                    if "unparsed:" not in s and "func:" not in s and not type_matches(g.detail, s):
                        d(name, f"{path}:{line}", "typedef-type", f"Ghidra {g.detail}, src {s}")
                continue
            d(name, g.path, "ghidra-only-type", g.kind)

    # an enum constant name belongs to one enum
    for m, enames in sorted(st.enum_member_dups.items()):
        t = st.types[enames[0]][0]
        d(m, f"{t.path}:{t.line}", "src-ambiguous", "enum constant defined in " + ", ".join(enames))

    # every enum comment names a src enum
    for ename, path, line in st.enum_refs:
        if ename not in st.types or st.types[ename][0].kind != "enum":
            d(ename, f"{path}:{line}", "enum-undefined", "an enum comment names no src/ enum")

    # integer constants are enum constants, not #define (ADR 0002)
    for m in st.macro_list:
        if m.func_like or not m.body or m.name.startswith("data_fd2_"):
            continue
        try:
            v = st.macro_value(m)
        except NotConst:
            continue
        d(m.name, f"{m.path}:{m.line}", "define-int", f"{m.body} = {v}")
    return diffs


def mapped_labels(rec_dir: Path, errs: list[str]) -> set[tuple[str, str]]:
    """(address, label) of the Ghidra labels whose datum a judge recorded as written another way in
    src/ (the initial value of a local array, a literal): the 對應 rows of the label tables of the
    data records. A table that cannot be read goes to errs. tools/data_rollcall/ checks the records
    themselves (judge, review, basis)."""
    # imported here: only a full run needs it, and it puts several tool folders on sys.path
    sys.path.insert(0, str(REPO / "tools" / "data_rollcall"))
    import data_rollcall as dr
    files = sorted(p for p in rec_dir.glob("*.md") if p.name != "_index.md")
    if not files:
        errs.append(f"{rec_dir.as_posix()}: no data records")
    out = set()
    for p in files:
        lines = list(enumerate(p.read_text(encoding="utf-8").splitlines(), 1))
        rows = dr.table_rows(lines, dr.TABLE_HEAD, dr.TABLE_COLS, f"data/{p.name}", errs)
        out |= {(cells[0], cells[1]) for _, cells in rows or [] if cells[2] == "對應"}
    return out


def compare_globals(grows: list[dict], st: SrcTypes,
                    mapped: set[tuple[str, str]] | frozenset = frozenset()) -> list["Diff"]:
    """mapped: the (address, label) pairs that need no src/ global of the name (mapped_labels)."""
    diffs: list[Diff] = []

    def d(name: str, where: str, kind: str, detail: str = "") -> None:
        diffs.append(Diff(name, where, kind, detail, "global"))

    aliases = {n for n in st.macros if n.startswith("data_fd2_")}
    for name, path, line, msg in st.global_errors:
        d(name, f"{path}:{line}", "src-unparsed", msg)
    src = {n: gs for n, gs in st.globals.items() if n.startswith("data_fd2_")}
    by_name: dict[str, list[dict]] = collections.defaultdict(list)
    for r in grows:
        by_name[r["name"]].append(r)
    for name in sorted(set(src) | set(by_name)):
        if name in aliases:
            continue
        gs, rs = src.get(name), by_name.get(name)
        if not gs:
            for r in rs:
                if (r["addr"], name) not in mapped:
                    d(name, r["addr"], "global-no-src")
            continue
        s = gs[0]
        where = f"{s.path}:{s.line}"
        descs = {x.desc for x in gs}
        sized = {x for x in descs if not x.endswith(",?)")}
        unsized_ok = all(any(re.fullmatch(re.escape(u[:-2]) + r"\d+\)", k) for k in sized)
                         for u in descs - sized)
        if len(sized) > 1 or (sized and not unsized_ok):
            d(name, where, "src-ambiguous",
              "declarations differ: " + ", ".join(f"{x.path}:{x.line} {x.desc}" for x in gs))
            continue
        sdesc = next(iter(sized)) if sized else next(iter(descs))
        if not rs:
            d(name, where, "global-no-ghidra")
            continue
        if len(rs) > 1:
            d(name, where, "global-duplicate", ", ".join(r["addr"] for r in rs))
        r = rs[0]
        if r["data"] == "none":
            d(name, r["addr"], "global-undefined", f"src {sdesc}")
            continue
        if r["data"] != "top":
            d(name, r["addr"], "global-mid-data", f"{r['data']} of the data at {r['data_addr']}: {r['type']}")
            continue
        if "unparsed:" in sdesc:
            d(name, where, "src-unparsed", sdesc)
        elif not type_matches(r["type"], sdesc):
            d(name, r["addr"], "global-type", f"Ghidra {r['type']}, src {sdesc}")
    return diffs


# Words of the finished analysis and emit pipelines, and of notes about earlier analysis states
PROCESS_WORDS = re.compile(
    r"emit[ _-]?action|emit_\w+|\bemit:|link_vendor\w*|byte_preserve|caller_pool|skip_unreachable\w*"
    r"|data_kind|inference_pending\w*|pending verif\w+|re-verif\w+|\bMethod [A-E]\b|\bPhase [A-Z]\b"
    r"|(?-i:\bPool: )|open_issues|\b[A-Z]\d follow-up|\bplaceholder comment|AUTO-CREATED|Best-effort"
    r"|\b(?:prior|previous|earlier|old|legacy) (?:\w+ )?(?:plate|name|label|note|layout|comment)\b"
    r"|\bmisnomer\b|\bpipeline\b|\bcreateFunction\b|\bfinal category\b"
    r"|(?-i:\b(?:DAT|FUN|LAB|SUB)_[0-9A-Fa-f]{4,8}\b)", re.I)
SYMBOL_NAME = re.compile(r"\b(?:data_(?:fd2|ail|crt|align|orphan|dllload)|fd2|crt)_\w+")
STRING_LABEL = re.compile(r"data_\w*string_\w+")
ALIGN_LABEL = re.compile(r"data_align_\w+")


def bad_words(text: str, known: set[str]) -> list[tuple[str, str]]:
    """(kind, detail) of what no comment on data may contain: process words, names with a type
    prefix, and names that exist neither in Ghidra nor in src/. A name written as a pattern
    (ending in "_", followed by "*" or "<") is not checked."""
    out = [("comment-process-word", w) for w in dict.fromkeys(PROCESS_WORDS.findall(text))]
    out += [("comment-hungarian", w) for w in dict.fromkeys(re.findall(r"\w+", text))
            if HUNGARIAN.fullmatch(w) and w not in known]
    for m in SYMBOL_NAME.finditer(text):
        n = m.group(0)
        if n not in known and not n.endswith("_") and text[m.end():m.end() + 1] not in ("*", "<"):
            out.append(("comment-stale-name", n))
    return list(dict.fromkeys(out))


def global_headers(st: "SrcTypes") -> dict[str, "SrcGlobal"]:
    """data_fd2_ global -> its definition."""
    return {n: d for n, gs in st.globals.items() if n.startswith("data_fd2_")
            for d in gs if not d.extern}


def compare_global_headers(st: "SrcTypes") -> list["Diff"]:
    """`global-header`: a data_fd2_ definition without a header whose first line is
    "<name> @ 0x<address>"."""
    out = []
    for n, g in sorted(global_headers(st).items()):
        first = (g.header or "").split("\n")[0]
        if not re.fullmatch(re.escape(n) + r" @ 0x[0-9A-F]+", first):
            out.append(Diff(n, f"{g.path}:{g.line}", "global-header",
                            f"first line {first[:80]!r}" if g.header else "no header", "data"))
    return out


def src_identifiers(root: Path) -> set[str]:
    """Every identifier in the code of root (comments excluded)."""
    out: set[str] = set()
    for p in root.rglob("*"):
        if p.suffix in (".c", ".h") and p.is_file():
            for t in tokenize(p.read_text(encoding="utf-8", errors="replace")):
                if t.kind == "id":
                    out.add(t.text)
                elif t.kind == "pp":
                    out.update(re.findall(r"\w+", t.text))
    return out


def compare_data_comments(rows: list[dict], labels: list[dict], st: "SrcTypes",
                          src_ids: set[str]) -> list["Diff"]:
    """The comments of Ghidra at addresses that are no function entry, against the rules of
    rebuild_info/src_conventions.md (see kinds.md)."""
    diffs: list[Diff] = []
    known = {r["name"] for r in labels} | src_ids
    headers = global_headers(st)
    plates = {r["addr"]: r["text"] for r in rows if r["ctype"] == "PLATE"}

    def d(name: str, where: str, kind: str, detail: str = "") -> None:
        diffs.append(Diff(name or "-", where, kind, detail, "data"))

    for r in rows:
        for kind, detail in bad_words(r["text"], known):
            d(r["label"], r["addr"], kind, f"{r['ctype']}: {detail}")
        if r["data"] == "code":
            continue
        if r["ctype"] != "PLATE":
            d(r["label"], r["addr"], "comment-kind", r["ctype"])
        if r["data"] != "top":
            d(r["label"], r["addr"], "comment-not-at-start", f"{r['ctype']}: {r['data']} {r['data_addr']}")
        elif not r["label"]:
            d(r["label"], r["addr"], "comment-no-label", r["ctype"])
    seen = set()
    for r in labels:
        name, addr = r["name"], r["addr"]
        if r["kind"] != "label" or r["data"] != "top" or addr in seen:
            continue
        seen.add(addr)
        plate = plates.get(addr)
        if name not in headers and (STRING_LABEL.fullmatch(name) or ALIGN_LABEL.fullmatch(name)):
            if plate is not None:
                d(name, addr, "comment-not-wanted", "a string literal or alignment padding")
            continue
        if plate is None:
            if name in headers:
                d(name, addr, "comment-missing")
            continue
        text, title = norm_plate(plate), f"{name} @ 0x{int(addr, 16):X}"
        if text.split("\n")[0] != title:
            d(name, addr, "comment-title", f"first line {text.split(chr(10))[0][:80]!r}")
        if name in headers and text != (headers[name].header or ""):
            d(name, addr, "comment-differs", first_diff(text, headers[name].header or "")
              .replace("/ header", "/ src"))
    return diffs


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
    name: str            # function, type, constant or global
    where: str           # function entry or label address, or src/ file:line, or Ghidra type path
    kind: str
    detail: str
    scope: str = "func"  # func | type | global | data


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
            elif HUNGARIAN.fullmatch(v["name"]):
                d("hungarian-name", f"{v['name']} {v['storage']}")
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


ENUM_LEAF = re.compile(r"[su](\d+)\{(\w+)\}")


def sig_types(s: SrcDef) -> tuple:
    return (s.ret, tuple(p.type for p in s.params), s.varargs)


def enum_widths(src: Src) -> dict[str, dict[int, list[str]]]:
    """enum name -> {width in bytes: [file:line of every integer annotated with it]}, over the
    game functions' definitions and prototypes, the struct and union fields and the globals."""
    out: dict[str, dict[int, list[str]]] = {}

    def add(desc: str, where: str) -> None:
        for m in ENUM_LEAF.finditer(desc):
            out.setdefault(m.group(2), {}).setdefault(int(m.group(1)), []).append(where)

    for sigs in (src.defs, src.protos):
        for name in sorted(sigs):
            for s in sigs[name]:
                for desc in (s.ret, *(p.type for p in s.params)):
                    add(desc, f"{s.path}:{s.line}")
    st = src.types
    if st is not None:
        for name in sorted(st.types):
            for t in st.types[name]:
                if t.kind in ("struct", "union"):
                    for f in st.fields(t):
                        add(f.desc, f"{t.path}:{f.line}")
        for name in sorted(st.globals):
            for g in st.globals[name]:
                add(g.desc, f"{g.path}:{g.line}")
    for ws in out.values():
        for w in ws:
            ws[w] = sorted(set(ws[w]))
    return out


def width_text(ws: dict[int, list[str]]) -> str:
    return "; ".join(f"{w} byte: {len(v)} ({', '.join(v[:3])}{', ...' if len(v) > 3 else ''})"
                     for w, v in sorted(ws.items()))


def compare_src_signatures(src: Src, names) -> list[Diff]:
    """What src/ alone shows about the functions in names (None: every game function): a
    prototype whose types are not the definition's (`proto-type`; the enum comments are part of
    the type), and an enum comment of the function on an integer of one width while src/
    annotates the same enum on another width as well (`enum-width`: a Ghidra enum has one
    size)."""
    diffs: list[Diff] = []
    widths = enum_widths(src)
    for name in sorted(src.defs if names is None else set(names) & set(src.defs)):
        defs = src.defs[name]
        if len({sig_types(s) for s in defs}) == 1:
            for pr in src.protos.get(name, []):
                if sig_types(pr) != sig_types(defs[0]):
                    diffs.append(Diff(name, f"{pr.path}:{pr.line}", "proto-type",
                                      f"prototype {sig_types(pr)}, definition {defs[0].path}:"
                                      f"{defs[0].line} {sig_types(defs[0])}"))
        seen = set()
        for s in defs + src.protos.get(name, []):
            for desc in (s.ret, *(p.type for p in s.params)):
                for m in ENUM_LEAF.finditer(desc):
                    e = m.group(2)
                    if len(widths.get(e, {})) > 1 and (e, s.path, s.line) not in seen:
                        seen.add((e, s.path, s.line))
                        diffs.append(Diff(name, f"{s.path}:{s.line}", "enum-width",
                                          f"enum {e} is annotated here on {m.group(1)} byte; "
                                          f"src/ has it on {width_text(widths[e])}"))
    return diffs


def compare_src_headers(src: Src, names) -> list[Diff]:
    """What src/ alone shows about the headers of the functions in names (None: every game
    function): the plate of a function is the one header of its definitions, so none
    (`header-missing`: for instance several functions under one shared comment, which begins with
    the name of none of them) or more than one (`src-ambiguous`, as the comparison with Ghidra
    reports it) leaves the Ghidra queue without a plate to write. Found here, the function's own unit writes the header before it is merged."""
    diffs: list[Diff] = []
    for name in sorted(src.defs if names is None else set(names) & set(src.defs)):
        defs = src.defs[name]
        heads = [s for s in defs if s.header is not None]
        if not heads:
            diffs.append(Diff(name, f"{defs[0].path}:{defs[0].line}", "header-missing",
                              "no definition has a header that begins with the function name"))
        elif len(heads) > 1:
            diffs.append(Diff(name, f"{heads[1].path}:{heads[1].line}", "src-ambiguous",
                              "headers at " + ", ".join(f"{h.path}:{h.line}" for h in heads)))
    return diffs


# a type letter before a capital (pBuf, dwCount, wHP_current); rebuild_info/src_conventions.md bans it.
# Names that begin with a capital (constants, types, library functions) never match.
HUNGARIAN = re.compile(r"(?:pp?|dw|sz|by|ui|[bwnlcuif])[A-Z]\w*")


def compare_src_names(src: Src, names) -> list[Diff]:
    """`hungarian-name`: identifiers with a type prefix in the code of the definitions of the functions in
    names (None: every game function), parameters included; each once, at its first line."""
    diffs: list[Diff] = []
    toks_of: dict[str, list[Tok]] = {}
    for name in sorted(src.defs if names is None else set(names) & set(src.defs)):
        seen: set[str] = set()
        for s in src.defs[name]:
            if s.path not in toks_of:
                toks_of[s.path] = tokenize((REPO / s.path).read_text(encoding="utf-8"))
            lo, hi = s.lines[-1]
            for t in toks_of[s.path]:
                if lo <= t.line <= hi and t.kind == "id" and HUNGARIAN.fullmatch(t.text) and t.text not in seen:
                    seen.add(t.text)
                    diffs.append(Diff(name, f"{s.path}:{t.line}", "hungarian-name", t.text))
    return diffs


GAME_NAME = re.compile(r"\b(?:data_fd2|fd2)_\w+")
TESTS = REPO / "tests"


def stale_header_names(root: Path = SRC, tests: Path = TESTS) -> list[Diff]:
    """`stale-name`: a game identifier (fd2_..., data_fd2_...) in a comment of a header under
    root/include that is no identifier of the code: not in any code token or preprocessor line of
    root, nor in the text of a .c / .h / .py file directly under tests (names the test build
    defines). A header belongs to no function, so a name that a rename left behind in its
    comments is not found by the rewrite of any function. A name written as a pattern is not
    one: ending in "_", or followed by "*", "<" or "N" placeholders ("_NNN")."""
    known: set[str] = set()
    files = sorted(p for p in root.rglob("*") if p.suffix in (".c", ".h") and p.is_file())
    toks_of = {}
    for p in files:
        toks_of[p] = tokenize(p.read_text(encoding="utf-8", errors="replace"))
        for t in toks_of[p]:
            if t.kind == "id":
                known.add(t.text)
            elif t.kind == "pp":
                known.update(GAME_NAME.findall(t.text))
    if tests.is_dir():
        for p in sorted(tests.iterdir()):
            if p.suffix in (".c", ".h", ".py") and p.is_file():
                known.update(GAME_NAME.findall(p.read_text(encoding="utf-8", errors="replace")))
    out = []
    for p in files:
        if p.parent.name != "include":
            continue
        rel = p.relative_to(root.parent).as_posix()
        for t in toks_of[p]:
            if t.kind not in ("comment", "lcomment"):
                continue
            for m in GAME_NAME.finditer(t.text):
                name, after = m.group(0), t.text[m.end():m.end() + 1]
                if name in known or name.endswith("_") or after in ("*", "<") or re.search(r"_N+$", name):
                    continue
                line = t.line + t.text.count("\n", 0, m.start())
                out.append(Diff(name, f"{rel}:{line}", "stale-name",
                                "named in a header comment, no identifier of src/", "type"))
    return out


def compare_enum_widths(src: Src) -> list[Diff]:
    """One `enum-width` per enum that src/ annotates on integers of more than one width."""
    out = []
    for e, ws in sorted(enum_widths(src).items()):
        if len(ws) > 1:
            where = min(ws.items(), key=lambda kv: (len(kv[1]), kv[0]))[1][0]
            out.append(Diff(e, where, "enum-width", width_text(ws), "type"))
    return out


KIND_ORDER = ["no-src", "src-ambiguous", "src-unparsed", "pragma-aux", "cc", "custom-storage",
              "varargs", "return-type", "return-undefined", "param-count", "param-name",
              "param-type", "proto-type", "enum-width", "param-auto-name", "param-undefined",
              "header-missing", "hungarian-name", "plate",
              "register-live-in", "stack-live-in", "local-auto", "db-local-auto",
              "decompile-error", "flow-override", "error-bookmark"]
TYPE_KIND_ORDER = ["src-ambiguous", "src-unparsed", "type-missing", "type-duplicate",
                   "type-category", "type-kind", "struct-size", "field-missing", "field-extra",
                   "field-name", "field-type", "enum-member-missing", "enum-member-extra",
                   "enum-value", "typedef-type", "ghidra-only-type", "enum-undefined", "enum-width",
                   "stale-name", "define-int",
                   "global-no-src", "global-no-ghidra", "global-duplicate", "global-undefined",
                   "global-mid-data", "global-type", "global-header",
                   "comment-differs", "comment-missing", "comment-title", "comment-kind",
                   "comment-not-at-start", "comment-no-label", "comment-not-wanted",
                   "comment-process-word", "comment-hungarian", "comment-stale-name"]


def write_report(diffs: list[Diff], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("scope\tname\twhere\tkind\tdetail\n")
        for x in diffs:
            detail = re.sub(r"[\t\r\n]+", " ", x.detail)
            f.write(f"{x.scope}\t{x.name}\t{x.where}\t{x.kind}\t{detail}\n")


@dataclass
class Result:
    funcs: dict[str, GFunc]
    src: Src
    kept: dict[str, dict]
    no_src: set[str]
    diffs: list[Diff]
    errs: list[str]
    gtypes: dict = field(default_factory=dict)   # Ghidra types by name (full runs)
    grows: list = field(default_factory=list)    # Ghidra data_fd2_ labels (full runs)
    mapped: set = field(default_factory=set)     # mapped_labels (full runs)


def analyze(facts_dir: Path, src_root: Path = SRC, rec_dir: Path = RECORDS,
            partial: bool = False, data_rec_dir: Path = DATA_RECORDS) -> Result:
    """Compares the facts in facts_dir with src_root and the records in rec_dir and data_rec_dir.
    A partial run compares functions only."""
    funcs, instrs = load_facts(facts_dir)
    src = parse_src(src_root)
    errs: list[str] = []
    kept, no_src = load_records(funcs, instrs, src, errs, rec_dir, partial)
    diffs = compare(funcs, src, kept, no_src)
    diffs += compare_src_signatures(src, set(funcs))
    # every Error bookmark is a difference; a partial run reports only those in its functions
    for b in read_facts_tsv(facts_dir / "error_bookmarks.tsv"):
        if b["func"] in funcs or not partial:
            diffs.append(Diff(b["func"] or "-", b["addr"], "error-bookmark",
                              f"{b['category']}: {b['comment']}"))
    gtypes, grows, mapped = {}, [], set()
    if not partial:
        gtypes, grows = load_type_facts(facts_dir)
        diffs += compare_types(gtypes, src.types)
        diffs += compare_enum_widths(src)
        diffs += stale_header_names(src_root)
        mapped = mapped_labels(data_rec_dir, errs)
        diffs += compare_globals(grows, src.types, mapped)
        diffs += compare_global_headers(src.types)
        diffs += compare_data_comments(read_facts_tsv(facts_dir / "data_comments.tsv"),
                                       read_facts_tsv(facts_dir / "labels.tsv"), src.types,
                                       src_identifiers(src_root))
    return Result(funcs, src, kept, no_src, diffs, errs, gtypes, grows, mapped)


def run(out_dir: Path, only: list[str] | None, show_all: bool) -> int:
    collect(out_dir, only)
    res = analyze(out_dir, partial=only is not None)
    funcs, src, kept, no_src, diffs, errs = (res.funcs, res.src, res.kept, res.no_src, res.diffs,
                                             res.errs)
    if only is not None and set(only) != set(funcs):
        raise RuntimeError(f"not game functions in Ghidra: {sorted(set(only) - set(funcs))}")
    write_report(diffs, out_dir / "report.tsv")

    fdiffs = [x for x in diffs if x.scope == "func"]
    counts = collections.Counter(x.kind for x in fdiffs)
    print(f"game functions: {len(funcs)}; with src/ definition: "
          f"{sum(1 for n in funcs if n in src.defs)}; recorded without src/: {len(no_src)}")
    print(f"flow overrides: {sum(len(g.overrides) for g in funcs.values())}; kept with a reason: "
          f"{len(kept)}")
    src_only = sorted(n for n in src.defs if n not in funcs)
    if only is None:          # in a partial run every function not asked for would be listed
        print(f"src/ definitions with no Ghidra function (not compared): {len(src_only)}"
              + (": " + ", ".join(src_only) if src_only else ""))
    print(f"functions with a difference: {len({x.name for x in fdiffs})}")
    for k in KIND_ORDER + sorted(set(counts) - set(KIND_ORDER)):
        if counts[k]:
            print(f"  {k:18} {counts[k]:6}  ({len({x.name for x in fdiffs if x.kind == k})} functions)")
    if only is None:
        st, gtypes, grows = src.types, res.gtypes, res.grows
        n_globals = sum(1 for n in st.globals if n.startswith("data_fd2_"))
        print(f"src/ types: {len(st.types)}; Ghidra types (outside /_le): "
              f"{sum(len(v) for v in gtypes.values())}; src/ data_fd2_ globals: {n_globals}; "
              f"Ghidra data_fd2_ labels: {len(grows)}")
        n_mapped = sum((r["addr"], r["name"]) in res.mapped and r["name"] not in st.globals for r in grows)
        print(f"labels without a src/ global, recorded as written another way in src/: {n_mapped}")
        tdiffs = [x for x in diffs if x.scope != "func"]
        tcounts = collections.Counter(x.kind for x in tdiffs)
        print(f"types, constants, globals and data comments with a difference: {len({x.name for x in tdiffs})}")
        for k in TYPE_KIND_ORDER + sorted(set(tcounts) - set(TYPE_KIND_ORDER)):
            if tcounts[k]:
                print(f"  {k:18} {tcounts[k]:6}  ({len({x.name for x in tdiffs if x.kind == k})} names)")
    if show_all:
        for x in diffs:
            print(f"{x.scope} {x.where} {x.name} {x.kind} {x.detail}")
    for e in errs:
        print(f"RECORD-ERROR {e}")
    print(f"report: {out_dir / 'report.tsv'}")
    return 1 if diffs or errs else 0


def run_src_only(only: list[str] | None, src_root: Path = SRC) -> int:
    """The checks that need src/ alone (no Ghidra): compare_src_signatures, compare_src_headers
    and compare_src_names of the functions in only (None: all), and with no --only compare_enum_widths,
    stale_header_names and compare_global_headers as well. One line per difference."""
    src = parse_src(src_root)
    if missing := [n for n in only or [] if n not in src.defs]:
        print(f"not defined in src/, nothing compared: {', '.join(missing)}", file=sys.stderr)
    diffs = compare_src_signatures(src, only)
    diffs += compare_src_headers(src, only)
    diffs += compare_src_names(src, only)
    if only is None:
        diffs += compare_enum_widths(src)
        diffs += stale_header_names(src_root)
        diffs += compare_global_headers(src.types)
    for x in diffs:
        print(f"{x.scope} {x.where} {x.name} {x.kind} {x.detail}")
    print(f"src-only differences: {len(diffs)}")
    return 1 if diffs else 0


def run_data(out_dir: Path, show_all: bool) -> int:
    """Only the comments on data: compare_global_headers and compare_data_comments."""
    collect(out_dir, data_only=True)
    st = parse_src().types
    diffs = compare_global_headers(st) + compare_data_comments(
        read_facts_tsv(out_dir / "data_comments.tsv"), read_facts_tsv(out_dir / "labels.tsv"), st,
        src_identifiers(SRC))
    write_report(diffs, out_dir / "report.tsv")
    counts = collections.Counter(x.kind for x in diffs)
    print(f"globals and data comments with a difference: {len({(x.name, x.where) for x in diffs})}")
    for k in TYPE_KIND_ORDER:
        if counts[k]:
            print(f"  {k:22} {counts[k]:6}")
    if show_all:
        for x in diffs:
            print(f"{x.scope} {x.where} {x.name} {x.kind} {x.detail}")
    print(f"report: {out_dir / 'report.tsv'}")
    return 1 if diffs else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=WORK)
    ap.add_argument("--only", help="comma separated game function names (partial run)")
    ap.add_argument("--list", action="store_true", help="print every difference")
    ap.add_argument("--src-only", action="store_true",
                    help="only the checks that read src/ alone (listed in _index.md); no Ghidra")
    ap.add_argument("--data", action="store_true",
                    help="only the comments on data (global-header, comment-*); nothing is decompiled")
    a = ap.parse_args(argv)
    if a.data and (a.only or a.src_only):
        ap.error("--data takes neither --only nor --src-only")
    if a.data:
        return run_data(WORKSPACE / "ghidra_align_data" if a.out == WORK else a.out, a.list)
    only = a.only.split(",") if a.only else None
    if a.src_only:
        return run_src_only(only)
    return run(a.out, only, a.list)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
