"""The roll call of the cut-content entries: whether every candidate has a judge's record and every record rests
on evidence that exists. It never decides whether an entry is cut content; usage: _index.md.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "kb_rollcall")]
from clue_list import ENTRY_LIST, REPO, OUT, Clue, ClueBook, rows  # noqa: E402
from facts import Facts  # noqa: E402
from kb_doc import Doc, Heading, parse_evidence  # noqa: E402
from kb_rollcall import check_evidence  # noqa: E402

RECORDS = Path("rebuild_info/records/cut_content")
HOLDS, FAILS, OPEN = "成立", "不成立", "判斷不出來"
CLASSES = ("殘留內容", "空殼", "被封住的內容")      # GLOSSARY.md
FIRST_HAND = ("src", "ghidra", "data", "run")
CHECKS = ("過場腳本", "編譯器產物", "第三方呼叫者", "「舊版」推論", "數字與措辭")
ENTRY = re.compile(r"條目 (C\d{3}[a-z]?)")


def fields(doc: Doc, h: Heading | None) -> dict[str, str]:
    """The "name：value" lines and "- **name**：value" points of a section, or of the lines before the first one."""
    first, last = (h.line, h.end) if h else (0, next((x.line - 1 for x in doc.headings if x.level == 2), len(doc.lines)))
    return {m.group(1): m.group(2).strip() for l in doc.lines[first:last]
            if (m := re.match(r"(?:- \*\*)?([^：*|]+)(?:\*\*)?：\s*(\S.*)", l))}


def entry_problems(name: str, got: dict[str, str]):
    if got.get("結論") not in (HOLDS, FAILS, OPEN):
        yield f"{name}：結論不是「{HOLDS}」、「{FAILS}」或「{OPEN}」"
        return
    needed = ["名稱", "白話"]
    if got["結論"] == FAILS:
        needed.append("理由")
    else:
        if got.get("分類") not in CLASSES:
            yield f"{name}：分類不在 GLOSSARY.md 裡"
        needed += ["是什麼", "為什麼沒有內容" if "為什麼沒有內容" in got else "為什麼到不了", "暗示", "素材"]
    yield from (f"{name}：沒有「{n}」" for n in needed if n not in got)


def table(doc: Doc, title: str) -> list[tuple[int, list[str]]]:
    """The rows of the table in the section "## title"."""
    return [r for h in doc.headings if h.text == title for t in doc.tables if h.line < t.first <= h.end for r in t.rows]


def evidence_problems(doc: Doc, commit: str, facts: Facts):
    kinds = set()
    for line, cells in table(doc, "說法與證據"):
        evidence = parse_evidence(cells[1]) if len(cells) == 2 else []
        if not evidence:
            yield f"第 {line} 行：說法沒有證據，或欄數不是 2"
        for kind, where in evidence:
            kinds.add(kind)
            if why := check_evidence(kind, where, commit, facts, {}):
                yield f"第 {line} 行：{why}"
    if not kinds & set(FIRST_HAND):
        yield f"沒有第一手證據（{'、'.join(FIRST_HAND)}）"


def record_problems(path: Path, facts: Facts) -> list[str]:
    """What the record of one candidate lacks; empty when nothing is missing."""
    doc = Doc.read(path)
    entries = {m.group(1): h for h in doc.headings if (m := ENTRY.fullmatch(h.text))}
    out = [] if entries and all(n[:4] == path.stem for n in entries) else [f"{path.stem}：條目的編號與檔名不同，或沒有條目"]
    for n, h in entries.items():
        out += entry_problems(n, fields(doc, h))
    head = fields(doc, None)
    if head.get("判斷者", "script") == "script":
        out.append("沒有「判斷者」，或寫成 script")
    if head.get("信心") not in ("高", "低"):
        out.append("信心不是「高」或「低」")
    elif head["信心"] == "低" and "複審" not in head:
        out.append("信心低，還沒有第二個判斷者複審")
    done = {cells[0] for _, cells in table(doc, "必查清單") if len(cells) == 2 and cells[1]}
    out += [f"必查清單沒有「{c}」" for c in CHECKS if c not in done]
    return out + list(evidence_problems(doc, head.get("commit", ""), facts))


def coverage_problems(root: Path, facts: Facts) -> list[str]:
    """What keeps the records and documents from covering every candidate; empty when nothing is missing."""
    records = {f.stem: f for f in (root / RECORDS).glob("C*.md")}
    listed = {r["編號"] for r in rows(root / ENTRY_LIST)}
    out = [f"{n}：沒有紀錄" for n in sorted(listed - set(records))]
    out += [f"{n}：不在候選清單裡" for n in sorted(set(records) - listed)]
    return out + [f"{n}：{p}" for n, f in sorted(records.items()) for p in record_problems(f, facts)]


def dossier(entry: dict[str, str], clues: list[Clue], verdicts: list[dict[str, str]]) -> str:
    """What is known about a candidate before it is judged: its clues in full and what the first judge said."""
    known = {c.key: c for c in clues}
    out = [f"# {entry['編號']}（初步分類：{entry['初步分類']}）", "", entry["描述"], "", f"起點：{entry['起點']}"]
    for k in entry["線索"].split("、"):
        c = known[k]
        out += ["", f"## 線索 {k}", "", f"{c.source}：{c.where} {c.address}", "", c.text]
        out += [f"\n初判（{v['結論']}）：{v['說明']}（依據 {v['依據']}）" for v in verdicts if v["線索"] == k]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="刪減與未用條目的紀錄（用法見 _index.md）")
    ap.add_argument("command", choices=("dossier", "check"))
    ap.add_argument("entries", nargs="*", help="條目編號；省略就是全部")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    listed = [r for r in rows(REPO / ENTRY_LIST) if not a.entries or r["編號"] in a.entries]
    if unknown := set(a.entries) - {r["編號"] for r in listed}:
        ap.error(f"沒有這個編號：{'、'.join(sorted(unknown))}")
    if a.command == "dossier":
        book = ClueBook()
        clues, verdicts = [c for cs in book.all_buckets().values() for c in cs], book.verdicts()
        (OUT / "dossier").mkdir(parents=True, exist_ok=True)
        for r in listed:
            (OUT / "dossier" / f"{r['編號']}.md").write_text(dossier(r, clues, verdicts), encoding="utf-8")
        print(f"{len(listed)} 份寫到 {OUT / 'dossier'}")
        return 0
    facts = Facts()
    if a.entries:
        found = [f"{n}：{p}" for n in a.entries for p in record_problems(REPO / RECORDS / f"{n}.md", facts)]
    else:
        found = coverage_problems(REPO, facts)
    print("\n".join(found))
    print(f"{len(listed)} 條，{len(found)} 個問題")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
