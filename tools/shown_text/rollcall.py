"""The roll call of the records that say whether each game text is ever shown (rebuild_info/records/shown_text/).
It checks that every text has a judge's record and that the records are well formed; it never decides a verdict.

    python tools/shown_text/rollcall.py
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools" / d) for d in ("decoders", "kb_rollcall")]
from facts import Facts  # noqa: E402
from fdtxt_parser import FdtxtArchive, glyphs  # noqa: E402
from kb_doc import parse_evidence  # noqa: E402
from kb_rollcall import check_evidence  # noqa: E402

SHOWN, PARTLY, HIDDEN, EMPTY = "會顯示", "部分不顯示", "不會顯示", "空白"
INTERNAL = "不是給玩家的文字"
PROGRAM = "exe"                                       # the group of the strings inside FD2.EXE
RECORDS = REPO / "rebuild_info" / "records" / "shown_text"
CUT = REPO / "rebuild_info" / "records" / "cut_content"
COLUMNS = ["key", "verdict", "where", "condition", "case", "evidence", "cut", "judge", "commit", "note"]
FIRST_HAND = ("src", "ghidra", "data", "run")
VERDICTS = (SHOWN, PARTLY, HIDDEN, EMPTY)
PROGRAM_VERDICTS = (SHOWN, PARTLY, HIDDEN, INTERNAL)


@lru_cache(maxsize=None)
def facts() -> Facts:
    return Facts()


def strings_of_the_program():
    """What Ghidra types as text, and the sentences it does not (a copyright between two instructions)."""
    typed = {a for a, (_, kind, _) in facts().ghidra.items.items() if re.fullmatch(r"/string|/char\[\d+\]", kind)}
    image = bytes(facts().image.img)
    sentences = [m.span() for m in re.finditer(rb"[\t\r\n\x20-\x7e]{16,}", image)
                 if re.search(rb"[A-Za-z]{3,}[ ,.]+[A-Za-z]{3,}", m.group())]
    return (f"{a:#x}" for a in sorted(typed | {a for a, end in sentences if not typed & set(range(a, end))}))


def strings_of_the_stub():
    """The loader in front of the LE header that FD2.LE starts with."""
    exe = facts().game_bytes("FD2.EXE")
    stub = exe[:exe.index(facts().game_bytes("FD2.LE")[:0x40])]
    return (f"FD2.EXE+{m.start():#x}" for m in re.finditer(rb"[\t\r\n\x20-\x7e]{6,}", stub)
            if re.search(rb"[A-Za-z]{3}.*[a-z ]", m.group()))


@lru_cache(maxsize=None)
def texts(group: str) -> dict[str, bool]:
    """Key of every text of the group, in order -> whether it holds any words."""
    if group == PROGRAM:
        return dict.fromkeys([*strings_of_the_program(), *strings_of_the_stub()], True)
    archive = FdtxtArchive.from_default()
    return {str(p): any(t.name == "GLYPH" and glyphs()[t.value].strip() for t in archive.tokenize_page(int(group), p))
            for p in range(archive.page_count(int(group)))}


def file_name(group: str) -> str:
    return "exe.tsv" if group == PROGRAM else f"entry_{group}.tsv"


@lru_cache(maxsize=None)
def cut_entries() -> set[str]:
    return {m for f in CUT.glob("C*.md") for m in re.findall(r"(?m)^## 條目 (C\d{3}[a-z]?)$", f.read_text(encoding="utf-8"))}


def read(path: Path) -> tuple[list[str], list[list[str]]]:
    """The column names and the other lines of a file of records."""
    with path.open(encoding="utf-8", newline="") as f:
        lines = list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    return (lines[0], lines[1:]) if lines else ([], [])


def row_problems(r: dict[str, str], known: tuple[str, ...], words: bool):
    yield from (f"沒有寫 {c}" for c in ("where", "condition", "case", "evidence", "commit") if not r[c].strip())
    if r["judge"] in ("", "script"):
        yield "judge 是空的或 script"
    evidence = parse_evidence(r["evidence"])
    yield from filter(None, (check_evidence(kind, where, r["commit"], facts(), {}) for kind, where in evidence))
    if evidence and not {kind for kind, _ in evidence} & set(FIRST_HAND):
        yield f"沒有第一手證據（{'、'.join(FIRST_HAND)}）"
    if r["verdict"] not in known:
        yield f"verdict 不是{'、'.join(known)}"
    elif words and r["verdict"] == EMPTY:
        yield "這一頁有字，不是空白"
    elif not words and r["verdict"] != EMPTY:
        yield "這一頁沒有字，要寫空白"
    cut = [c for c in r["cut"].split("、") if c]
    if r["verdict"] in (HIDDEN, PARTLY) and not cut:
        yield "沒有寫收在 cut_content/ 的哪一條"
    if r["verdict"] not in (HIDDEN, PARTLY) and cut:
        yield "會顯示、空白或不是給玩家的文字不寫 cut"
    yield from (f"cut_content/ 沒有 {c} 的紀錄" for c in cut if c not in cut_entries())


def problems(records: Path, groups) -> list[str]:
    out = []
    for g in groups:
        name = file_name(g)
        if not (records / name).exists():
            out.append(f"{name}：沒有這個檔")
            continue
        head, table = read(records / name)
        if head != COLUMNS:
            out.append(f"{name}：第一行要是欄名 {' '.join(COLUMNS)}")
            continue
        if short := [line for line, cells in enumerate(table, 2) if len(cells) != len(COLUMNS)]:
            out += [f"{name}:{line}：要有 {len(COLUMNS)} 欄" for line in short]
            continue
        rows = [dict(zip(COLUMNS, cells)) for cells in table]
        known = PROGRAM_VERDICTS if g == PROGRAM else VERDICTS
        seen = set()
        for line, r in enumerate(rows, 2):
            if r["key"] not in texts(g):
                out.append(f"{name}:{line}：遊戲沒有 {r['key']}")
            elif r["key"] in seen:
                out.append(f"{name}:{line}：{r['key']} 出現兩次")
            seen.add(r["key"])
            out += [f"{name}:{line}：{p}" for p in row_problems(r, known, texts(g).get(r["key"], True))]
        out += [f"{name}：沒有 {k} 的判定" for k in texts(g) if k not in seen]
    return out


def main(argv=None) -> int:
    archive = FdtxtArchive.from_default()
    every = [f"{e:02}" for e in range(archive.entry_count)] + [PROGRAM]
    ap = argparse.ArgumentParser(description="文字會不會顯示的紀錄的點名")
    ap.add_argument("--group", action="append", choices=every, help="FDTXT.DAT 的筆號（兩位數）或 exe；預設全部")
    groups = ap.parse_args(argv).group or every
    sys.stdout.reconfigure(encoding="utf-8")
    found = problems(RECORDS, groups)
    verdicts = Counter(dict(zip(COLUMNS, row)).get("verdict", "") for g in groups if (RECORDS / file_name(g)).exists()
                       for row in read(RECORDS / file_name(g))[1])
    print("\n".join(f"FAIL {p}" for p in found) + ("\n" if found else "")
          + f"{sum(len(texts(g)) for g in groups)} 個文字，{len(found)} 個問題："
          + "、".join(f"{v} {n}" for v, n in verdicts.most_common()))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
