"""Lists every name and every comment of src/ and Ghidra once, for a reader who judges whether
each is English. Judges nothing itself.

    python tools/english_check/list_text.py            # write workspace/english_check_list/
    python tools/english_check/list_text.py --out DIR  # another directory under workspace/

Needs Ghidra with FD2.LE open. The output is described in tools/english_check/_index.md.
"""
from __future__ import annotations

import argparse
import bisect
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import english_check as ec  # noqa: E402

OUT = ec.WORKSPACE / "english_check_list"
MARKS = re.compile(r"(?m)^[ \t]*(?:/\*+|//+|\*(?!/))|\*+/|[-=]{4,}")   # comment marks, line stars, rules
CALLERS = re.compile(r"\n+Callers:.*\Z", re.S)                     # the caller list of a plate
LOADER = re.compile(r"fix_off32_\w+|fixup to -> \w+")              # written by the LE loader
ESCAPE = re.compile(r"\\(?:x[0-9A-Fa-f]+|[0-7]{1,3}|.)")                    # in a string: \n, \xAB and so on
IDENT = re.compile(r"(?<!\w)[A-Za-z_]\w*")


def collect(src: Path, texts: list[tuple[str, str, str]]) -> tuple[dict[str, str], dict[str, str]]:
    """names: name -> the first place it is used; comments: comment text on one line -> its first
    place. texts: rows of english_check.read_texts. A place is file:line, a src/ path, or the kind
    and where of a Ghidra row. The names inside src/ strings are listed too (inline assembly).
    Left out: the notes and labels of the LE loader, and Ghidra comments equal to a listed one."""
    names: dict[str, str] = {}
    comments: dict[str, str] = {}
    for p in sorted(src.rglob("*")):
        rel = p.relative_to(ec.REPO).as_posix()
        names.setdefault(p.stem, rel)
        if p.suffix.lower() not in (".c", ".h"):
            continue
        raw = p.read_text(encoding="utf-8")
        text = raw.replace(ec.SPLICE, "")
        spliced = [m.start() - 2 * i for i, m in enumerate(re.finditer(re.escape(ec.SPLICE), raw))]

        def at(pos: int) -> str:      # the place in the file: each splice before pos took a line away
            return f"{rel}:{text.count(chr(10), 0, pos) + bisect.bisect_right(spliced, pos) + 1}"

        regions = ec.c_regions(text) + [(len(text), "end")]
        block, place = "", ""      # consecutive // lines are one comment
        for (a, kind), (b, _) in zip(regions, regions[1:]):
            seg = text[a:b]
            if kind == "comment":
                if not (block and seg.startswith("//")):
                    add(comments, block, place)
                    block, place = "", at(a)
                block += seg + "\n"
                if seg.startswith("/*"):
                    add(comments, block, place)
                    block = ""
                continue
            if seg.strip() or seg.count("\n") > 1:
                add(comments, block, place)
                block = ""
            for m in IDENT.finditer(ESCAPE.sub(lambda e: " " * len(e.group()), seg) if kind in ("string", "char") else seg):
                names.setdefault(m.group(), at(a + m.start()))
        add(comments, block, place)
    for kind, where, text in texts:
        if LOADER.fullmatch(text) or where.startswith("/_le"):
            continue
        if ec.is_comment("ghidra", kind):
            add(comments, CALLERS.sub("", text) if kind == "comment:PLATE" else text, f"{kind} {where}")
        else:
            names.setdefault(text, f"{kind} {where}")
    return names, comments


def add(comments: dict[str, str], text: str, place: str) -> None:
    text = " ".join(MARKS.sub(" ", text).split())
    if text:
        comments.setdefault(text, place)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT, help="output directory under workspace/")
    out = ec.prepare_out(ap.parse_args().out)
    ec.collect(out / "ghidra")
    names, comments = collect(ec.SRC, ec.read_texts(out / "ghidra" / "texts.tsv"))
    for name, rows in (("names.tsv", names), ("comments.tsv", comments)):
        (out / name).write_text("".join(f"{ec.tsv_cell(t)}\t{ec.tsv_cell(w)}\n" for t, w in rows.items()),
                                encoding="utf-8", newline="\n")
        print(f"{name}: {len(rows)}")
    print(f"output: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
