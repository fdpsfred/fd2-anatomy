"""English check: list every run of CJK text and of letters outside ASCII in src/ and Ghidra, and
pass only the runs in comments that are a Chinese name of the proper noun table
(assets/proper_nouns.md).

Usage:
    python tools/english_check/english_check.py            # write workspace/english_check/
    python tools/english_check/english_check.py --list     # also print every pending segment
    python tools/english_check/english_check.py --out DIR  # another directory under workspace/
    python tools/english_check/english_check.py --scope data   # only the headers and the data
    python tools/english_check/english_check.py --scope code   # only the functions
    python tools/english_check/english_check.py --only A,B     # only these game functions

Exits 1 when any segment (of the scope, of the functions) is pending or any file of src/ could not
be read. The rules, scopes and outputs are described in tools/english_check/rules.md.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import json
import re
import shutil
import sys
import unicodedata
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "ghidra_align"))
import ghidra_align as ga  # noqa: E402  (its C tokenizer and its top-level statement rules)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

SCRIPT = REPO / "tools" / "english_check" / "TextFacts.java"
BODY_SCRIPT = REPO / "tools" / "worklist" / "BodyRanges.java"   # body ranges of every game function
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "english_check"
SRC = REPO / "src"
NAMES = REPO / "assets" / "proper_nouns.md"
GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"

# CJK text: CJK symbols and punctuation, kana, bopomofo, Hangul, the CJK ideograph blocks,
# compatibility ideographs and forms, half- and full-width forms, and the supplementary
# ideograph planes.
CJK_RANGES = (
    (0x2E80, 0x2FDF),    # CJK radicals supplement, Kangxi radicals
    (0x3000, 0x303F),    # CJK symbols and punctuation
    (0x3040, 0x30FF),    # hiragana, katakana
    (0x3100, 0x312F),    # bopomofo
    (0x3130, 0x318F),    # Hangul compatibility jamo
    (0x31A0, 0x31FF),    # bopomofo extended, CJK strokes, katakana phonetic extensions
    (0x3200, 0x33FF),    # enclosed CJK letters, CJK compatibility
    (0x3400, 0x4DBF),    # CJK unified ideographs extension A
    (0x4E00, 0x9FFF),    # CJK unified ideographs
    (0xAC00, 0xD7AF),    # Hangul syllables
    (0xF900, 0xFAFF),    # CJK compatibility ideographs
    (0xFE30, 0xFE4F),    # CJK compatibility forms
    (0xFF00, 0xFFEF),    # half-width and full-width forms
    (0x20000, 0x3FFFF),  # supplementary ideographic and tertiary ideographic planes
)


def other_letters() -> list[tuple[int, int]]:
    """The ranges of the letters and combining marks outside ASCII and CJK_RANGES (Unicode
    categories L* and M*): accented Latin, Greek, Cyrillic and so on. English uses none."""
    out: list[tuple[int, int]] = []
    for c in range(0x80, 0x20000):
        if unicodedata.category(chr(c))[0] in "LM" and not any(a <= c <= b for a, b in CJK_RANGES):
            if out and out[-1][1] == c - 1:
                out[-1] = (out[-1][0], c)
            else:
                out.append((c, c))
    return out


# Text that is not English by its characters: CJK text and the letters of every other script.
FOREIGN_RUN = re.compile("[" + "".join(
    f"{chr(a)}-{chr(b)}" for a, b in [*CJK_RANGES, *other_letters()]) + "]+")

# An id whose name page is blank (GLOSSARY.md "空槽", the speakers) has no Chinese name; its
# 中文名 cell holds this marker, not a name.
BLANK_NAME = "（空白）"


# ---------------------------------------------------------------------------------------------
# Proper noun table

def load_names(path: Path = NAMES) -> dict[str, list[str]]:
    """Chinese name -> the table entries that carry it ("<section> <id>", or "<section>" for a
    table without an id column). Raises when the file has no name table or a malformed row."""
    names: dict[str, list[str]] = collections.defaultdict(list)
    section, head, rows = "", None, 0
    for no, raw in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        line = raw.rstrip("\r")
        if line.startswith("## "):
            section, head = line[3:].split("（")[0].strip(), None
            continue
        if not line.startswith("|"):
            head = None
            continue
        # strip ASCII space only: a name may be full-width spaces (a blank name page)
        cells = [c.strip(" \t") for c in line.strip().strip("|").split("|")]
        if "中文名" in cells:
            head = cells
            continue
        if head is None or all(set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) != len(head):
            raise ValueError(f"{path.name}:{no}: {len(cells)} cells, header has {len(head)}")
        name = cells[head.index("中文名")]
        if name == BLANK_NAME:
            continue
        if not name:
            raise ValueError(f"{path.name}:{no}: empty 中文名")
        entry = section if "id" not in head else f"{section} {cells[head.index('id')]}"
        names[name].append(entry)
        rows += 1
    if not rows:
        raise ValueError(f"{path.name}: no table with a 中文名 column")
    return dict(names)


# ---------------------------------------------------------------------------------------------
# Segments

@dataclass(frozen=True)
class Segment:
    side: str      # src | ghidra
    where: str     # src: file:line:col, or the path (kind path); ghidra: the row's where
    kind: str      # src: comment | string | char | code | text | path; ghidra: the row's kind
    line: int      # src: file line (0 for a path); ghidra: line inside the text (1-based)
    text: str      # the run
    context: str   # the whole line the run is on, stripped
    scope: str = ""  # data | code (see SCOPES)


def runs(text: str):
    """(start, end, run) for every maximal run of CJK characters and letters of other scripts.
    Other non-ASCII characters (dashes, arrows, x signs) are not text of a language."""
    for m in FOREIGN_RUN.finditer(text):
        yield m.start(), m.end(), m.group()


SPLICE = "\\\n"   # backslash-newline, removed in translation phase 2


def c_regions(text: str) -> list[tuple[int, str]]:
    """Sorted (start offset, kind) of the C lexical regions of text, which must already have
    its backslash-newline splices removed (translation phase 2): code, comment (block and line
    comments), string, char. Line comments end at a newline; string and char literals honour
    backslash escapes and end at a newline."""
    out: list[tuple[int, str]] = []

    def mark(pos: int, kind: str) -> None:
        if out and out[-1][0] == pos:
            out[-1] = (pos, kind)
        elif not out or out[-1][1] != kind:
            out.append((pos, kind))

    i, n = 0, len(text)
    mark(0, "code")
    while i < n:
        c = text[i]
        if text.startswith("/*", i):
            mark(i, "comment")
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            mark(i, "code")
        elif text.startswith("//", i):
            mark(i, "comment")
            j = text.find("\n", i + 2)
            i = n if j < 0 else j
            mark(i, "code")
        elif c in "\"'":
            mark(i, "string" if c == '"' else "char")
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" and j + 1 < n else 1
            i = min(j + 1, n)
            mark(i, "code")
        else:
            i += 1
    return out


# The two scopes split the work of the English rule between the stages: "data" is the headers
# and the data (the vocabulary design answers for it), "code" is everything else (the function
# rewrite answers for it). Every segment is in exactly one.
SCOPES = ("data", "code")


def tok_end(t: "ga.Tok") -> int:
    """The last line a token of ga.tokenize touches."""
    return t.line + t.text.count("\n")


def c_data_lines(text: str) -> set[int]:
    """The lines (1-based) of the data definitions of a C file: every top-level statement that is
    neither a function definition nor a prototype (objects with or without an initializer, extern
    declarations, typedefs, struct / union / enum definitions), from its first code token to its
    ";" with the comments that follow the ";" on its line, and the one comment attached above it.
    A comment is attached when the first code token of the statement starts on the line it ends on
    or on the following line, so a comment set apart by a blank line or by a preprocessor line is
    not, and neither is a comment above the attached one (a function's header comment written right
    above the comment of a table that precedes the function stays the function's). The top-level
    statements are told apart as tools/ghidra_align/ does (def_paren)."""
    toks = ga.tokenize(text)
    lines: set[int] = set()
    stmt: list = []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t.kind == "pp":
            i += 1
            continue
        if t.kind == "punct" and t.text == ";":
            c = ga.code(stmt)
            trailing = ga.same_line_comments(toks, i + 1, t.line)
            if c and (c[0].text == "typedef" or ga.def_paren(c) is None):
                first = next(k for k, x in enumerate(stmt) if x.kind not in ("comment", "lcomment"))
                start = stmt[first].line
                if first and tok_end(stmt[first - 1]) + 1 >= start:   # the comment attached above
                    start = stmt[first - 1].line
                lines.update(range(start, max([t.line] + [tok_end(x) for x in trailing]) + 1))
            stmt = []
            i += 1 + len(trailing)
            continue
        if t.kind == "punct" and t.text == "{":
            j = ga.match_close(toks, i, "{", "}")
            if ga.def_paren(ga.code(stmt)) is not None:   # a function definition, body included
                stmt = []
            else:
                stmt.append(t)                            # an initializer or a type body
            i = j + 1
            continue
        stmt.append(t)
        i += 1
    return lines


def scan_src(root: Path = SRC, rel_to: Path = REPO) -> tuple[list[Segment], list[str]]:
    """Segments of every file under root (first those of its name, and of each folder's name, kind
    "path"), and errors for files that are not UTF-8. .c and .h files are split into C regions
    after joining backslash-newline splices; other files are kind "text". Scope: data
    for every segment of a header and for the segments on the data definition lines of a .c file
    (c_data_lines), code for the rest."""
    segs: list[Segment] = []
    errs: list[str] = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(rel_to).as_posix()
        segs += [Segment("src", rel, "path", 0, run, p.name, "data" if p.suffix.lower() == ".h" else "code")
                 for _, _, run in runs(p.name)]
        if not p.is_file():
            continue
        try:
            text = p.read_bytes().decode("utf-8")
        except UnicodeDecodeError as e:
            errs.append(f"{rel}: not UTF-8 ({e})")
            continue
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        is_c = p.suffix.lower() in (".c", ".h")
        data_lines = c_data_lines(text) if p.suffix.lower() == ".c" else None
        splices = [m.start() for m in re.finditer(re.escape(SPLICE), text)] if is_c else []
        regions = c_regions(text.replace(SPLICE, "")) if is_c else [(0, "text")]
        starts = [r[0] for r in regions]
        line_starts = [0] + [m.end() for m in re.finditer("\n", text)]
        for s, _, run in runs(text):
            # offset in the spliced text: each splice before s removed two characters
            joined = s - 2 * bisect.bisect_left(splices, s)
            kind = regions[bisect.bisect_right(starts, joined) - 1][1]
            ln = bisect.bisect_right(line_starts, s)
            ls = line_starts[ln - 1]
            le = text.find("\n", ls)
            scope = "data" if p.suffix.lower() == ".h" or (data_lines and ln in data_lines) else "code"
            segs.append(Segment("src", f"{rel}:{ln}:{s - ls + 1}", kind, ln, run,
                                text[ls:len(text) if le < 0 else le].strip(), scope))
    return segs, errs


# ---------------------------------------------------------------------------------------------
# Ghidra

def post_script(args: str, program: str = PROGRAM, timeout: int = 3600, script: Path = SCRIPT) -> dict:
    """Raw JSON response of running a script (TextFacts.java) with args on program. The program
    goes in the query string: the server ignores a "program" key in the JSON body."""
    body = json.dumps({"script_name": script.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("english_check"), urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def prepare_out(out_dir: Path) -> Path:
    """out_dir resolved against the repo, checked to be inside workspace/, emptied and created."""
    out_dir = (REPO / out_dir).resolve()
    if not out_dir.is_relative_to(WORKSPACE):
        raise ValueError(f"output directory must be inside {WORKSPACE}: {out_dir}")
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True)
    return out_dir


def collect(out_dir: Path) -> str:
    """Empties out_dir (which must be inside workspace/), then writes texts.tsv and
    code.tsv of TextFacts.java into it. Raises when the script did not run on FD2.LE or did not complete."""
    out_dir = prepare_out(out_dir)
    resp = post_script(out_dir.as_posix())
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == PROGRAM):
        raise RuntimeError(f"script did not run on {PROGRAM}: {console[:400]}")
    done = re.search(r"^texts=(\d+)\r?$", console, re.M)
    if not resp.get("success") or not done:
        raise RuntimeError(f"TextFacts.java did not complete: {console[-1500:]}")
    for name in ("texts.tsv", "code.tsv"):
        if not (out_dir / name).is_file():
            raise RuntimeError(f"TextFacts.java wrote no {name}: {console[-1500:]}")
    return console


ESCAPES = {"\\": "\\", "t": "\t", "n": "\n", "r": "\r"}


def unescape(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\":
            if i + 1 == len(s) or s[i + 1] not in ESCAPES:
                raise ValueError(f"bad escape at {i} in {s[:80]!r}")
            out.append(ESCAPES[s[i + 1]])
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def read_texts(path: Path) -> list[tuple[str, str, str]]:
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines[-1] == "":
        lines.pop()
    if not lines or lines[0] != "kind\twhere\ttext":
        raise ValueError(f"{path}: bad header {lines[0] if lines else ''!r}")
    out = []
    for no, ln in enumerate(lines[1:], 2):
        cells = ln.split("\t")
        if len(cells) != 3:
            raise ValueError(f"{path}:{no}: {len(cells)} cells")
        try:
            out.append(tuple(unescape(c) for c in cells))
        except ValueError as e:
            raise ValueError(f"{path}:{no}: {e}") from None
    return out


PLAIN_ADDR = re.compile(r"[0-9a-f]{8}")
# kinds whose where starts with an address: on an instruction they belong to a function
ADDRESSED = re.compile(r"comment:.*|symbol:.*|bookmark|bookmark-category")
# kinds that belong to a function wherever they are: its variables and its tags
FUNCTION_KINDS = frozenset(("param", "local", "param-comment", "local-comment", "tag", "tag-comment"))


def read_code_ranges(path: Path) -> list[tuple[int, int]]:
    """The instruction ranges of code.tsv (default address space), sorted, both ends inclusive."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines[-1] == "":
        lines.pop()
    if not lines or lines[0] != "start\tend":
        raise ValueError(f"{path}: bad header {lines[0] if lines else ''!r}")
    out: list[tuple[int, int]] = []
    for no, ln in enumerate(lines[1:], 2):
        cells = ln.split("\t")
        if len(cells) != 2 or not all(PLAIN_ADDR.fullmatch(c) for c in cells):
            raise ValueError(f"{path}:{no}: not two addresses of the default space: {ln!r}")
        a, b = (int(c, 16) for c in cells)
        if a > b or (out and a <= out[-1][1]):
            raise ValueError(f"{path}:{no}: range out of order: {ln!r}")
        out.append((a, b))
    return out


def ghidra_scope(kind: str, where: str, code: list[tuple[int, int]]) -> str:
    """code for the text of a function (its variables and tags, and every comment, symbol name
    and bookmark on an address that an instruction covers), data for the rest: types, fields,
    enum members, categories, equates, memory blocks, program trees, and the comments, names and
    bookmarks on the other addresses (overlay addresses hold no instruction)."""
    if kind in FUNCTION_KINDS:
        return "code"
    if ADDRESSED.fullmatch(kind):
        addr = where.split(" ", 1)[0]
        if PLAIN_ADDR.fullmatch(addr):
            a = int(addr, 16)
            k = bisect.bisect_right(code, (a, 0xFFFFFFFF)) - 1
            if k >= 0 and code[k][0] <= a <= code[k][1]:
                return "code"
    return "data"


def scan_ghidra(texts: list[tuple[str, str, str]], code: list[tuple[int, int]] | None = None) -> list[Segment]:
    """code: the instruction ranges (read_code_ranges); without them every address is a data address."""
    segs = []
    for kind, where, text in texts:
        scope = ghidra_scope(kind, where, code or [])
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        for no, line in enumerate(text.split("\n"), 1):
            for _, _, run in runs(line):
                segs.append(Segment("ghidra", where, kind, no, run, line.strip(), scope))
    return segs


# ---------------------------------------------------------------------------------------------
# Function scope (--only)

def collect_bodies(path: Path) -> str:
    """Writes the body ranges of every game function (tools/worklist/BodyRanges.java) to path."""
    resp = post_script(path.as_posix(), script=BODY_SCRIPT)
    console = resp.get("console_output", resp.get("error", ""))
    if not resp.get("success") or not re.search(r"^funcs=\d+ ranges=\d+\r?$", console, re.M) \
            or not path.is_file():
        raise RuntimeError(f"BodyRanges.java did not complete: {console[-1500:]}")
    return console


def read_bodies(path: Path) -> dict[str, tuple[str, list[tuple[int, int]]]]:
    """Game function -> (entry, body ranges both ends inclusive) from BodyRanges.java output."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines[-1] == "":
        lines.pop()
    if not lines or lines[0] != "func\tentry\tstart\tend":
        raise ValueError(f"{path}: bad header {lines[0] if lines else ''!r}")
    out: dict[str, tuple[str, list[tuple[int, int]]]] = {}
    for no, ln in enumerate(lines[1:], 2):
        cells = ln.split("\t")
        if len(cells) != 4 or not all(PLAIN_ADDR.fullmatch(c) for c in cells[1:]):
            raise ValueError(f"{path}:{no}: bad row {ln!r}")
        entry, ranges = out.setdefault(cells[0], (cells[1], []))
        if entry != cells[1]:
            raise ValueError(f"{path}:{no}: {cells[0]} has two entries")
        ranges.append((int(cells[2], 16), int(cells[3], 16)))
    return out


@dataclass
class FunctionScope:
    """The text of some game functions: src/ lines of their headers and definitions (every
    definition, e.g. both the inline-assembly and the portable C one), and in Ghidra the
    comments and symbol names on their body addresses and their parameters and local
    variables."""
    src_lines: dict[str, set[int]]                  # src/ file (repo relative) -> line numbers
    bodies: list[tuple[int, int]]                   # Ghidra body ranges
    entries: set[str]                               # Ghidra entries (8 hex digits)

    def has(self, s: Segment) -> bool:
        return self.has_row(s.side, s.where, s.kind, s.line)

    def has_row(self, side: str, where: str, kind: str, line: int) -> bool:
        """side src: where is file:line:col and line the file line; side ghidra: where and kind of
        a texts.tsv row (tools/proper_noun_occurrences/ writes its rows the same way)."""
        if side == "src":
            return line in self.src_lines.get(where.split(":")[0], ())
        if kind in ("param", "local", "param-comment", "local-comment"):
            return where.split(" ", 1)[0] in self.entries
        if ADDRESSED.fullmatch(kind):
            addr = where.split(" ", 1)[0]
            if PLAIN_ADDR.fullmatch(addr):
                a = int(addr, 16)
                return any(lo <= a <= hi for lo, hi in self.bodies)
        return False


def function_scope(names: list[str], bodies: dict[str, tuple[str, list[tuple[int, int]]]],
                   src: Path = SRC) -> FunctionScope:
    """The scope of the named game functions; raises when a name is not a game function of
    Ghidra (the same rule as tools/ghidra_align/ghidra_align.py --only). src must be inside the
    repo: both scanners write src/ paths relative to it."""
    if not names or any(not n or "," in n or " " in n for n in names):
        raise ValueError(f"bad function list: {names}")
    unknown = sorted(set(names) - set(bodies))
    if unknown:
        raise ValueError(f"not game functions in Ghidra: {unknown}")
    defs = ga.parse_src(src).defs
    src_lines: dict[str, set[int]] = collections.defaultdict(set)
    for n in names:
        for d in defs.get(n, []):
            for lo, hi in d.lines:
                src_lines[d.path].update(range(lo, hi + 1))
    return FunctionScope(dict(src_lines), [r for n in names for r in bodies[n][1]],
                         {bodies[n][0] for n in names})


# ---------------------------------------------------------------------------------------------
# Report

COLS = ["side", "where", "kind", "scope", "line", "segment", "status", "match", "inner", "context"]

# CJK punctuation: the parts of a run that are never part of a name when looking for the names
# inside a pending run (CJK symbols and punctuation, compatibility forms, and the full-width
# forms that are neither letters nor digits).
CJK_PUNCT = re.compile("[\u3000-\u303f\ufe30-\ufe4f\uff01-\uff0f\uff1a-\uff20\uff3b-\uff40"
                       "\uff5b-\uff65]+")


def is_comment(side: str, kind: str) -> bool:
    """Whether the text is a comment, the only place the rule lets a game noun stay Chinese."""
    if side == "src":
        return kind == "comment"
    return (kind.startswith("comment:") or kind.endswith("-comment")
            or kind in ("type-description", "bookmark"))


def status(s: Segment, match: list[str] | None) -> str:
    if s.side == "src" and s.kind in ("string", "char"):
        return "literal"
    return "ok" if match and is_comment(s.side, s.kind) else "pending"


def inner_names(run: str, names: dict[str, list[str]]) -> str:
    """The pieces of run between CJK punctuation that are table names, as
    "name (entry; entry)" joined by " / "."""
    parts = [p for p in CJK_PUNCT.split(run) if p in names]
    return " / ".join(f"{p} ({'; '.join(names[p])})" for p in parts)


def judge(segs: list[Segment], names: dict[str, list[str]]) -> list[dict]:
    """One row per segment. status: ok when the segment is in a comment and the whole run is a
    Chinese name of the table; literal for src string and char literals (game data, outside
    the rule); pending otherwise. match: the table entries of the whole run; inner (pending
    only): the names between CJK punctuation."""
    rows = []
    for s in segs:
        match = names.get(s.text)
        st = status(s, match)
        rows.append({"side": s.side, "where": s.where, "kind": s.kind, "scope": s.scope, "line": str(s.line),
                     "segment": s.text, "status": st, "match": "; ".join(match or []),
                     "inner": inner_names(s.text, names) if st == "pending" else "",
                     "context": s.context})
    return rows


def tsv_cell(v: str) -> str:
    return v.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")


def write_tsv(path: Path, rows: list[dict]) -> None:
    lines = ["\t".join(COLS)] + ["\t".join(tsv_cell(r[c]) for c in COLS) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def summary(rows: list[dict]) -> list[str]:
    out = []
    for side in ("src", "ghidra"):
        mine = [r for r in rows if r["side"] == side]
        n = collections.Counter(r["status"] for r in mine)
        pend = [r for r in mine if r["status"] == "pending"]
        by_scope = collections.Counter(r["scope"] for r in pend)
        out.append(f"{side}: {len(mine)} segments, {n['ok']} ok, {n['literal']} literal,"
                   f" {n['pending']} pending ({len({r['segment'] for r in pend})} distinct; "
                   + ", ".join(f"{s} {by_scope[s]}" for s in SCOPES) + ")")
        for k, c in sorted(collections.Counter((r["scope"], r["kind"]) for r in pend).items()):
            out.append(f"  pending {k[0]} {k[1]}: {c}")
    return out


def run(out_dir: Path, list_pending: bool = False, src: Path = SRC, names_path: Path = NAMES,
        texts: Path | None = None, scope: str | None = None, code: Path | None = None,
        only: list[str] | None = None, bodies: Path | None = None) -> int:
    """Writes segments.tsv and pending.tsv to out_dir (inside workspace/) and returns the exit
    status. texts, code: an existing texts.tsv and code.tsv to read instead of running
    TextFacts.java (tests; without code every Ghidra address is a data address). scope: data or
    code limits the summary, pending.tsv, the listing and the exit status to the segments of that
    scope; only (game function names) limits them to the text of those functions
    (FunctionScope), with the body ranges of BodyRanges.java (bodies: an existing output to read
    instead, tests); segments.tsv always holds every segment."""
    if scope is not None and scope not in SCOPES:
        raise ValueError(f"unknown scope {scope!r}: {', '.join(SCOPES)}")
    out_dir = prepare_out(out_dir)
    names = load_names(names_path)
    src_segs, errs = scan_src(src)
    if texts is None:
        collect(out_dir / "ghidra")
        texts = out_dir / "ghidra" / "texts.tsv"
        code = out_dir / "ghidra" / "code.tsv"
    fscope = None
    if only is not None:
        if bodies is None:
            bodies = out_dir / "ghidra" / "bodies.tsv"
            collect_bodies(bodies)
        fscope = function_scope(only, read_bodies(bodies), src)
    gh_segs = scan_ghidra(read_texts(texts), read_code_ranges(code) if code else None)
    segs = src_segs + gh_segs
    every = judge(segs, names)                     # one row per segment, in order
    rows = [r for r, s in zip(every, segs)
            if (scope is None or r["scope"] == scope) and (fscope is None or fscope.has(s))]
    pending = [r for r in rows if r["status"] == "pending"]
    write_tsv(out_dir / "segments.tsv", every)
    write_tsv(out_dir / "pending.tsv", pending)
    if scope is not None:
        print(f"scope: {scope}")
    if only is not None:
        print(f"only: {','.join(only)}")
    for line in summary(rows):
        print(line)
    for e in errs:
        print(f"error: {e}")
    if list_pending:
        for r in pending:
            print("\t".join(r[c] for c in ("side", "where", "kind", "scope", "line", "segment", "inner", "context")))
    print(f"output: {out_dir}")
    return 1 if pending or errs else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=WORK,
                    help="output directory under workspace/ (relative paths are relative to the repo)")
    ap.add_argument("--list", action="store_true", help="print every pending segment")
    ap.add_argument("--scope", choices=SCOPES,
                    help="check one scope only: data (the headers and the data) or code (the functions)")
    ap.add_argument("--only", help="comma separated game functions: check only their text")
    a = ap.parse_args()
    return run(a.out, a.list, scope=a.scope, only=a.only.split(",") if a.only else None)


if __name__ == "__main__":
    sys.exit(main())
