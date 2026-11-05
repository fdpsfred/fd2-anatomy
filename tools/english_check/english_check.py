"""English check: list every run of CJK text in src/ and Ghidra, and pass only the runs in
comments that are a Chinese name of the proper noun table (assets/proper_nouns.md).

Usage:
    python tools/english_check/english_check.py            # write workspace/english_check/
    python tools/english_check/english_check.py --list     # also print every pending segment
    python tools/english_check/english_check.py --out DIR  # another directory under workspace/

Exits 1 when any segment is pending or any input could not be read. Rules, outputs and tests
are described in tools/english_check/_index.md.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "tools" / "english_check" / "TextFacts.java"
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "english_check"
SRC = REPO / "src"
NAMES = REPO / "assets" / "proper_nouns.md"
GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"

# CJK text: CJK symbols and punctuation, kana, bopomofo, Hangul, the CJK ideograph blocks,
# compatibility ideographs and forms, half- and full-width forms, and the supplementary
# ideograph planes. Other non-ASCII characters (dashes, arrows, x signs) are not CJK.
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
CJK_RUN = re.compile("[" + "".join(
    f"{chr(a)}-{chr(b)}" for a, b in CJK_RANGES) + "]+")

# GLOSSARY.md "空槽": a slot whose name page is blank has the identifier UNUSED_xx and no
# Chinese name; its 中文名 cell holds a marker, not a name.
EMPTY_SLOT_IDENT = re.compile(r"`UNUSED_[0-9A-F]{2}`")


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
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if "中文名" in cells:
            head = cells
            continue
        if head is None or all(set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) != len(head):
            raise ValueError(f"{path.name}:{no}: {len(cells)} cells, header has {len(head)}")
        name = cells[head.index("中文名")]
        if "識別字" in head and EMPTY_SLOT_IDENT.fullmatch(cells[head.index("識別字")]):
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
    where: str     # src: file:line:col; ghidra: the row's where
    kind: str      # src: comment | string | char | code | text; ghidra: the row's kind
    line: int      # src: file line; ghidra: line inside the text (1-based)
    text: str      # the CJK run
    context: str   # the whole line the run is on, stripped


def runs(text: str):
    """(start, end, run) for every maximal run of CJK characters."""
    for m in CJK_RUN.finditer(text):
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


def scan_src(root: Path = SRC, rel_to: Path = REPO) -> tuple[list[Segment], list[str]]:
    """Segments of every file under root, and errors for files that are not UTF-8. .c and .h
    files are split into C regions after joining backslash-newline splices; other files are
    kind "text"."""
    segs: list[Segment] = []
    errs: list[str] = []
    for p in sorted(x for x in root.rglob("*") if x.is_file()):
        rel = p.relative_to(rel_to).as_posix()
        try:
            text = p.read_bytes().decode("utf-8")
        except UnicodeDecodeError as e:
            errs.append(f"{rel}: not UTF-8 ({e})")
            continue
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        is_c = p.suffix.lower() in (".c", ".h")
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
            segs.append(Segment("src", f"{rel}:{ln}:{s - ls + 1}", kind, ln, run,
                                text[ls:len(text) if le < 0 else le].strip()))
    return segs, errs


# ---------------------------------------------------------------------------------------------
# Ghidra

def post_script(args: str, program: str = PROGRAM, timeout: int = 3600) -> dict:
    """Raw JSON response of running TextFacts.java with args on program. The program goes in
    the query string: the server ignores a "program" key in the JSON body."""
    body = json.dumps({"script_name": SCRIPT.as_posix(), "args": args}).encode("utf-8")
    query = urllib.parse.urlencode({"program": program})
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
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
    """Empties out_dir (which must be inside workspace/), then writes texts.tsv of
    TextFacts.java into it. Raises when the script did not run on FD2.LE or did not complete."""
    out_dir = prepare_out(out_dir)
    resp = post_script(out_dir.as_posix())
    console = resp.get("console_output", resp.get("error", ""))
    ran_on = re.search(r"^Program: (\S+)", console, re.M)
    if not (ran_on and ran_on.group(1) == PROGRAM):
        raise RuntimeError(f"script did not run on {PROGRAM}: {console[:400]}")
    done = re.search(r"^texts=(\d+)\r?$", console, re.M)
    if not resp.get("success") or not done:
        raise RuntimeError(f"TextFacts.java did not complete: {console[-1500:]}")
    if not (out_dir / "texts.tsv").is_file():
        raise RuntimeError(f"TextFacts.java wrote no texts.tsv: {console[-1500:]}")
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


def scan_ghidra(texts: list[tuple[str, str, str]]) -> list[Segment]:
    segs = []
    for kind, where, text in texts:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        for no, line in enumerate(text.split("\n"), 1):
            for _, _, run in runs(line):
                segs.append(Segment("ghidra", where, kind, no, run, line.strip()))
    return segs


# ---------------------------------------------------------------------------------------------
# Report

COLS = ["side", "where", "kind", "line", "segment", "status", "match", "inner", "context"]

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
        rows.append({"side": s.side, "where": s.where, "kind": s.kind, "line": str(s.line),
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
        out.append(f"{side}: {len(mine)} segments, {n['ok']} ok, {n['literal']} literal,"
                   f" {n['pending']} pending ({len({r['segment'] for r in pend})} distinct)")
        for k, c in sorted(collections.Counter(r["kind"] for r in pend).items()):
            out.append(f"  pending {k}: {c}")
    return out


def run(out_dir: Path, list_pending: bool = False, src: Path = SRC, names_path: Path = NAMES,
        texts: Path | None = None) -> int:
    """Writes segments.tsv and pending.tsv to out_dir (inside workspace/) and returns the exit
    status. texts: an existing texts.tsv to read instead of running TextFacts.java (tests)."""
    out_dir = prepare_out(out_dir)
    names = load_names(names_path)
    src_segs, errs = scan_src(src)
    if texts is None:
        collect(out_dir / "ghidra")
        texts = out_dir / "ghidra" / "texts.tsv"
    gh_segs = scan_ghidra(read_texts(texts))
    rows = judge(src_segs + gh_segs, names)
    pending = [r for r in rows if r["status"] == "pending"]
    write_tsv(out_dir / "segments.tsv", rows)
    write_tsv(out_dir / "pending.tsv", pending)
    for line in summary(rows):
        print(line)
    for e in errs:
        print(f"error: {e}")
    if list_pending:
        for r in pending:
            print("\t".join(r[c] for c in ("side", "where", "kind", "line", "segment", "inner", "context")))
    print(f"output: {out_dir}")
    return 1 if pending or errs else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=WORK,
                    help="output directory under workspace/ (relative paths are relative to the repo)")
    ap.add_argument("--list", action="store_true", help="print every pending segment")
    a = ap.parse_args()
    return run(a.out, a.list)


if __name__ == "__main__":
    sys.exit(main())
