"""Occurrences of the existing proper-noun writings: every place in src/, Ghidra and the
knowledge base where a writing listed in the "src／知識庫既有寫法" column of the given name table
appears. The caller supplies the table: assets/proper_nouns.md has no such column.

Usage:
    python tools/proper_noun_occurrences/proper_noun_occurrences.py --names FILE            # workspace/proper_noun_occurrences/
    python tools/proper_noun_occurrences/proper_noun_occurrences.py --names FILE --out DIR  # another directory under workspace/

The output is evidence only: judges decide place by place, those of the src/ and Ghidra rewrite
(stage 3 in the output) and those of the knowledge-base check (stage 4). Exits 1 when a file is not
UTF-8. The rules and outputs are
described in tools/proper_noun_occurrences/rules.md.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import functools
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "english_check"))
import english_check as ec  # noqa: E402

WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "proper_noun_occurrences"
SRC = REPO / "src"
COLUMN = "src／知識庫既有寫法"

# The knowledge base searched here: the .md files of these folders and of the repo root. Every
# other folder is outside (.scratch/, workspace/, legacy/, .claude/, the rest of docs/).
# ADRs are checked only for whether the decision still holds; their history is not edited, so
# their places get their own kind.
ADR_DIR = "docs/adr"
KB_DIRS = ("program_info", "resource_info", "rebuild_info", "chapters", "assets", "tools",
           "tests", "cut_content", "docs/agents", ADR_DIR)


# ---------------------------------------------------------------------------------------------
# The existing-writing column

@dataclass(frozen=True)
class Entry:
    label: str      # "<section> <id> `IDENT`", or "<section> <中文名> `IDENT`" without an id column
    ident: str      # the identifier, without backquotes
    existing: str   # the cell text
    line: int       # line in the table file


@dataclass(frozen=True)
class Part:
    label: str | None   # "src", "KB", a path; None continues the previous segment
    forms: tuple[str, ...]
    loc: str | None     # the text inside the parentheses after the forms
    note: str           # text after the parentheses, starting with "，"; or ""


def table_rows(path: Path):
    """(line number, section, header cells, cells, cell spans) for every body row of every
    Markdown table whose header has the existing-writing column. A span is the (start, end)
    character range of a cell's text inside the raw line, before stripping."""
    section, head = "", None
    for no, raw in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        line = raw.rstrip("\r")
        if line.startswith("## "):
            section, head = line[3:].split("（")[0].strip(), None
            continue
        if not line.startswith("|"):
            head = None
            continue
        pipes = [i for i, c in enumerate(line) if c == "|"]
        if len(pipes) < 2 or pipes[-1] != len(line.rstrip()) - 1:
            raise ValueError(f"{path.name}:{no}: not a table row")
        spans = list(zip([p + 1 for p in pipes[:-1]], pipes[1:]))
        cells = [line[a:b].strip() for a, b in spans]
        if COLUMN in cells:
            head = cells
            continue
        if head is None or all(set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) != len(head):
            raise ValueError(f"{path.name}:{no}: {len(cells)} cells, header has {len(head)}")
        yield no, section, head, cells, spans


def load_entries(path: Path) -> list[Entry]:
    """Every row of the table whose existing-writing cell is not empty. Raises when the file has
    no table with the column or a row has the wrong number of cells."""
    out, rows = [], 0
    for no, section, head, cells, _ in table_rows(path):
        rows += 1
        cell = cells[head.index(COLUMN)]
        if not cell:
            continue
        key = cells[head.index("id")] if "id" in head else cells[head.index("中文名")]
        ident = cells[head.index("識別字")]
        if not re.fullmatch(r"`[A-Z0-9_]+`", ident):
            raise ValueError(f"{path.name}:{no}: bad identifier cell {ident!r}")
        out.append(Entry(f"{section} {key} {ident}", ident.strip("`"), cell, no))
    if not rows:
        raise ValueError(f"{path.name}: no body row in a table with a {COLUMN} column")
    return out


# The source of a segment: src, KB, or a repo file path.
LABEL = re.compile(r"(src|KB|[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*\.[A-Za-z0-9]+): ")


def split_top(text: str, sep: str) -> list[str]:
    """text split at sep outside parentheses and double quotes."""
    out, depth, quote, start, i = [], 0, False, 0, 0
    while i < len(text):
        c = text[i]
        if c == '"':
            quote = not quote
        elif not quote and c == "(":
            depth += 1
        elif not quote and c == ")":
            depth -= 1
            if depth < 0:
                raise ValueError(f"unbalanced ')' in {text!r}")
        elif not quote and depth == 0 and text.startswith(sep, i):
            out.append(text[start:i])
            i = start = i + len(sep)
            continue
        i += 1
    if depth or quote:
        raise ValueError(f"unbalanced '(' or '\"' in {text!r}")
    return out + [text[start:]]


def parse_segment(seg: str) -> Part:
    m = LABEL.match(seg)
    label, rest = (m.group(1), seg[m.end():]) if m else (None, seg)
    loc, note = None, ""
    open_at = rest.find(" (")
    if open_at >= 0:
        body = rest[open_at + 2:]
        depth, quote, end = 1, False, None
        for i, c in enumerate(body):
            if c == '"':
                quote = not quote
            elif not quote and c == "(":
                depth += 1
            elif not quote and c == ")":
                depth -= 1
                if depth == 0:
                    end = i
                    break
        if end is None:
            raise ValueError(f"unclosed '(' in {seg!r}")
        loc, note = body[:end], body[end + 1:]
        rest = rest[:open_at]
        if note and not note.startswith("，"):
            raise ValueError(f"text after ')' must start with '，' in {seg!r}")
    elif "，" in rest:
        rest, note = rest[:rest.index("，")], rest[rest.index("，"):]
    forms = tuple(rest.split(" / "))
    for f in forms:
        if (not f or f != f.strip() or f[0] == "/" or f[-1] == "/"
                or any(c in f for c in "();:\"，")):
            raise ValueError(f"bad writing {f!r} in {seg!r}")
    return Part(label, forms, loc, note)


def parse_existing(cell: str) -> list[Part]:
    """The segments of an existing-writing cell. Grammar: segments joined by "; "; a segment is
    an optional "label: ", writings joined by " / ", an optional " (location)" (may nest
    parentheses and quotes) and an optional note starting with "，". Raises on anything else."""
    if not cell:
        raise ValueError("empty cell")
    return [parse_segment(s) for s in split_top(cell, "; ")]


def render_existing(parts: list[Part]) -> str:
    return "; ".join((f"{p.label}: " if p.label else "") + " / ".join(p.forms)
                     + (f" ({p.loc})" if p.loc is not None else "") + p.note for p in parts)


def forms_of(parts: list[Part]) -> list[str]:
    """The distinct writings, in order of first appearance."""
    return list(dict.fromkeys(f for p in parts for f in p.forms))


# ---------------------------------------------------------------------------------------------
# Matching

def word_char(c: str) -> bool:
    return c.isascii() and c.isalnum()


def lower_or_digit(c: str) -> bool:
    return c.isascii() and (c.islower() or c.isdigit())


def at_boundary(line: str, s: int, e: int) -> bool:
    """Whether line[s:e] sits at word boundaries. An end that is an ASCII letter or digit needs a
    neighbour that is not an ASCII letter or digit, or a camel-case step between the two (a
    lower-case letter or digit, then an upper-case letter). Other ends (CJK) need nothing."""
    if word_char(line[s]) and s > 0 and word_char(line[s - 1]):
        if not (line[s].isupper() and lower_or_digit(line[s - 1])):
            return False
    if word_char(line[e - 1]) and e < len(line) and word_char(line[e]):
        if not (lower_or_digit(line[e - 1]) and line[e].isupper()):
            return False
    return True


def find_form(form: str, line: str) -> list[int]:
    """Start offsets of every exact occurrence of form in line: case-sensitive and literal
    (spaces, hyphens), at word boundaries. A CJK writing therefore matches as a substring.
    Overlapping occurrences are all reported."""
    out, i = [], line.find(form)
    while i >= 0:
        if at_boundary(line, i, i + len(form)):
            out.append(i)
        i = line.find(form, i + 1)
    return out


# The words of a Latin writing: split at spaces, underscores and hyphens, then at camel-case
# steps and between letters and digits (an upper-case run before a capitalised word stays one word).
WORD = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|[0-9]+")


def words(form: str) -> list[str] | None:
    """The words of form, or None when form has characters other than ASCII letters, digits,
    spaces, underscores and hyphens (a CJK writing has no variants)."""
    if not re.fullmatch(r"[A-Za-z0-9 _-]+", form):
        return None
    return [w for part in re.split(r"[ _-]+", form) for w in WORD.findall(part)]


@functools.lru_cache(maxsize=None)
def variant_pattern(form: str) -> re.Pattern | None:
    """Case-insensitive pattern of the variants of form: its words in order, joined by one
    space, underscore, hyphen or nothing. None for a writing without variants."""
    ws = words(form)
    if ws is None:
        return None
    return re.compile("(?=(" + "[ _-]?".join(re.escape(w) for w in ws) + "))", re.I)


def find_variants(form: str, line: str) -> list[tuple[int, int]]:
    """(start, end) of every variant occurrence of form in line, at word boundaries."""
    pat = variant_pattern(form)
    if pat is None:
        return []
    return [(m.start(), m.start() + len(m.group(1))) for m in pat.finditer(line)
            if at_boundary(line, m.start(), m.start() + len(m.group(1)))]


MATCH_CLASSES = ("exact", "ident", "variant")


class Matcher:
    """Finds every writing of the list in a line. A place matched by several writings of the
    same words (e.g. two spellings differing in case) is reported once."""

    def __init__(self, forms: list[str], idents: dict[str, list[str]] | None = None):
        self.forms = forms
        self.idents = idents or {}

    def hits(self, line: str) -> list[tuple[int, str, str]]:
        """(offset, form, match class) by offset, end and form order. Class: exact when the text
        is the writing itself (find_form); ident when the text is the identifier of a table row
        that lists the writing (the correct writing); variant for the other case or separator
        variants."""
        spans: dict[tuple[int, int], list[tuple[int, str, str]]] = collections.defaultdict(list)
        for n, f in enumerate(self.forms):
            for i in find_form(f, line):
                spans[(i, i + len(f))].append((0, n, "exact"))
            for s, e in find_variants(f, line):
                cls = "ident" if line[s:e] in self.idents.get(f, ()) else "variant"
                spans[(s, e)].append((1 if cls == "ident" else 2, n, cls))
        out = []
        for (s, e), cands in sorted(spans.items()):
            _, n, cls = min(cands)
            out.append((s, self.forms[n], cls))
        return out


# ---------------------------------------------------------------------------------------------
# Scanning

@dataclass(frozen=True)
class Hit:
    form: str
    match: str     # exact | ident | variant (Matcher.hits)
    side: str      # src | ghidra | kb
    where: str     # src, kb: file:line:col (col in characters, 1-based); ghidra: the text's where
    kind: str      # src: comment | string | char | code | text; ghidra: the text's kind; kb: md | adr
    line: int      # src, kb: file line; ghidra: line inside the text (1-based)
    context: str   # the whole line, stripped


def read_utf8(p: Path, rel: str, errs: list[str]) -> str | None:
    try:
        text = p.read_bytes().decode("utf-8")
    except UnicodeDecodeError as e:
        errs.append(f"{rel}: not UTF-8 ({e})")
        return None
    return text.replace("\r\n", "\n").replace("\r", "\n")


def scan_src(m: Matcher, root: Path = SRC, rel_to: Path = REPO) -> tuple[list[Hit], list[str]]:
    """Occurrences in every file under root, and errors for files that are not UTF-8. In .c and
    .h files the kind is the C region (english_check's lexer, after joining backslash-newline
    splices); other files are kind "text"."""
    out: list[Hit] = []
    errs: list[str] = []
    files = sorted((x for x in root.rglob("*") if x.is_file()),
                   key=lambda x: x.relative_to(rel_to).as_posix())
    for p in files:
        rel = p.relative_to(rel_to).as_posix()
        text = read_utf8(p, rel, errs)
        if text is None:
            continue
        is_c = p.suffix.lower() in (".c", ".h")
        splices = [m.start() for m in re.finditer(re.escape(ec.SPLICE), text)] if is_c else []
        regions = ec.c_regions(text.replace(ec.SPLICE, "")) if is_c else [(0, "text")]
        starts = [r[0] for r in regions]
        pos = 0
        for no, line in enumerate(text.split("\n"), 1):
            for col, form, cls in m.hits(line):
                s = pos + col
                joined = s - 2 * bisect.bisect_left(splices, s)
                kind = regions[bisect.bisect_right(starts, joined) - 1][1]
                out.append(Hit(form, cls, "src", f"{rel}:{no}:{col + 1}", kind, no, line.strip()))
            pos += len(line) + 1
    return out, errs


def kb_files(repo: Path = REPO) -> list[Path]:
    """The .md files of the knowledge base: the repo root and every folder of KB_DIRS."""
    files = set(repo.glob("*.md"))
    for d in KB_DIRS:
        files |= set((repo / d).rglob("*.md"))
    return sorted((p for p in files if p.is_file()), key=lambda p: p.relative_to(repo).as_posix())


def existing_cell_spans(table: Path) -> dict[int, tuple[int, int]]:
    """Line number -> character span of the existing-writing cell, for every body row of the
    table file: the column lists the writings themselves and goes away once they are fixed."""
    return {no: spans[head.index(COLUMN)] for no, _, head, _, spans in table_rows(table)}


def scan_kb(m: Matcher, files: list[Path], table: Path,
            rel_to: Path = REPO) -> tuple[list[Hit], list[str]]:
    """Occurrences in the knowledge-base files, skipping the existing-writing cells of the table
    file; errors for files that are not UTF-8."""
    out: list[Hit] = []
    errs: list[str] = []
    for p in files:
        rel = p.relative_to(rel_to).as_posix()
        text = read_utf8(p, rel, errs)
        if text is None:
            continue
        masked = existing_cell_spans(table) if p.resolve() == table.resolve() else {}
        kind = "adr" if rel.startswith(ADR_DIR + "/") else "md"
        for no, line in enumerate(text.split("\n"), 1):
            seen = line
            if no in masked:
                a, b = masked[no]
                seen = line[:a] + " " * (b - a) + line[b:]
            for col, form, cls in m.hits(seen):
                out.append(Hit(form, cls, "kb", f"{rel}:{no}:{col + 1}", kind, no, line.strip()))
    return out, errs


def scan_ghidra(m: Matcher, texts: list[tuple[str, str, str]]) -> list[Hit]:
    """Occurrences in the Ghidra texts (kind, where, text) of english_check's TextFacts.java,
    line by line."""
    out = []
    for kind, where, text in texts:
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        for no, line in enumerate(text.split("\n"), 1):
            for _, form, cls in m.hits(line):
                out.append(Hit(form, cls, "ghidra", where, kind, no, line.strip()))
    return out


# ---------------------------------------------------------------------------------------------
# Report

STAGE = {"src": "3", "ghidra": "3", "kb": "4"}
SIDES = ("src", "ghidra", "kb")
OCC_COLS = ["form", "match", "entries", "side", "stage", "where", "kind", "line", "context"]
FORM_COLS = ["form", "entries", *SIDES, *MATCH_CLASSES]


def owners(entries: list[Entry]) -> dict[str, list[Entry]]:
    """Writing -> the rows that list it, both in table order."""
    out: dict[str, list[Entry]] = {}
    for e in entries:
        for f in forms_of(parse_existing(e.existing)):
            out.setdefault(f, []).append(e)
    return out


def write_tsv(path: Path, cols: list[str], rows: list[list[str]]) -> None:
    lines = ["\t".join(cols)] + ["\t".join(ec.tsv_cell(c) for c in r) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def run(out_dir: Path, names: Path, src: Path = SRC, kb: list[Path] | None = None,
        texts: Path | None = None, rel_to: Path = REPO) -> int:
    """Writes occurrences.tsv and forms.tsv to out_dir (inside workspace/) and returns the exit
    status. kb: the knowledge-base files (default kb_files()); texts: an existing texts.tsv to
    read instead of running english_check's TextFacts.java (tests)."""
    out_dir = ec.prepare_out(out_dir)
    own = owners(load_entries(names))
    forms = list(own)
    labels = {f: "; ".join(e.label for e in es) for f, es in own.items()}
    m = Matcher(forms, {f: [e.ident for e in es] for f, es in own.items()})
    src_hits, errs = scan_src(m, src, rel_to)
    kb_hits, kb_errs = scan_kb(m, kb_files(rel_to) if kb is None else kb, names, rel_to)
    errs += kb_errs
    if texts is None:
        ec.collect(out_dir / "ghidra")
        texts = out_dir / "ghidra" / "texts.tsv"
    hits = src_hits + scan_ghidra(m, ec.read_texts(texts)) + kb_hits
    write_tsv(out_dir / "occurrences.tsv", OCC_COLS,
              [[h.form, h.match, labels[h.form], h.side, STAGE[h.side], h.where, h.kind,
                str(h.line), h.context] for h in hits])
    n = collections.Counter((h.form, h.side) for h in hits)
    n.update((h.form, h.match) for h in hits)
    write_tsv(out_dir / "forms.tsv", FORM_COLS,
              [[f, labels[f]] + [str(n[(f, c)]) for c in FORM_COLS[2:]] for f in forms])
    rows = {e.line for es in own.values() for e in es}
    print(f"{len(forms)} writings from {len(rows)} table rows;"
          f" {sum(1 for f in forms if not any(n[(f, s)] for s in SIDES))} found nowhere")
    for s in SIDES:
        mine = [h for h in hits if h.side == s]
        by = collections.Counter(h.match for h in mine)
        print(f"{s} (stage {STAGE[s]}): {len(mine)} places of {len({h.form for h in mine})}"
              f" writings (" + ", ".join(f"{c} {by[c]}" for c in MATCH_CLASSES) + ")")
    for e in errs:
        print(f"error: {e}")
    print(f"output: {out_dir}")
    return 1 if errs else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=WORK,
                    help="output directory under workspace/ (relative paths are relative to the repo)")
    ap.add_argument("--names", type=Path, required=True,
                    help="Markdown name table with the column of the writings to look for")
    args = ap.parse_args()
    return run(args.out, args.names)


if __name__ == "__main__":
    sys.exit(main())
