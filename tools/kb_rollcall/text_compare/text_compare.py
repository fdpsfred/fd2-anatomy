"""Compares the dialogue text blocks of a document with the text decoded from the game file.

    python tools/kb_rollcall/text_compare/text_compare.py chapters/chapter_04.md [--name NAME]

The judge writes, in the check record of the document, which blocks hold which pages (section
`## 比對 <name>`, kind = "text"; format in _index.md next to this file). This script decodes those
pages again with tools/decoders/fdtxt_parser.py and compares line by line, character by character.
Who speaks is not part of the comparison: a marker line in brackets that is not a control code only
has to stand where the game sets a portrait. Exit code 1 when anything differs.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from facts import REPO, Facts  # noqa: E402
from kb_doc import Doc, KbError, Outcome, Rule, runs  # noqa: E402
import fdtxt_parser  # noqa: E402  (tools/decoders/, on the path through facts)
from fdtxt_parser import glyphs  # noqa: E402

CONTROLS = {name for name, _ in fdtxt_parser.OPCODES.values() if not name.startswith("SPEAKER_")}
OWN_LINE = {name for name in CONTROLS if not name.startswith("EMBED_")}
SPEAKER = "[說話者]"
KEYS = {"kind", "basis", "file", "entry", "heading", "nth", "block", "pages"}


def decode(page: bytes) -> list[str]:
    """The lines of one page as the documents write them, with every portrait as SPEAKER.

    Written apart from the decoder that writes the documents, which this comparison checks."""
    lines, cur = [], ""
    for t in fdtxt_parser.tokenize(page):
        if t.name == "GLYPH":
            cur += glyphs().get(t.value, f"〈{t.value:04X}〉")
        elif t.name.startswith("EMBED_"):
            cur += f"[{t.name}]"
        else:
            if cur:
                lines.append(cur)
            cur = ""
            lines.append(SPEAKER if t.name.startswith("SPEAKER_") else f"[{t.name}]")
    return lines + ([cur] if cur else [])


def without_advances(lines: list[str]) -> list[str]:
    """The lines as the documents write them: LINE_ADVANCE is left out where it ends a text line and
    text or a speaker follows; anywhere else it stays."""
    out = []
    for i, line in enumerate(lines):
        before, after = lines[i - 1] if i else None, lines[i + 1] if i + 1 < len(lines) else None
        marks = {SPEAKER, None} | {f"[{c}]" for c in OWN_LINE}
        if line == "[LINE_ADVANCE]" and before not in marks and after not in marks - {SPEAKER}:
            continue
        out.append(line)
    return out


def written(line: str) -> str:
    """A line of the document with its speaker marker, however written, as SPEAKER."""
    m = re.fullmatch(r"\[([^\[\]]+)\]\s*", line)
    return SPEAKER if m and m.group(1) not in CONTROLS else line


def pages_of(value, count: int) -> list[int]:
    if value == "all":
        return list(range(count))
    if isinstance(value, list) and value and all(isinstance(v, int) for v in value):
        return value
    raise KbError('pages 要寫 "all" 或頁碼的清單')


def ranges(ns: list[int]) -> str:
    """1, 2, 3, 7 as "1～3、7"."""
    return "、".join(str(a) if a == b else f"{a}～{b}" for a, b in runs(sorted(ns)))


def number(s: str) -> int:
    return int(s, 16 if s.lower().startswith("0x") else 10)


def compare(doc: Doc, rule: Rule, facts: Facts) -> Outcome:
    s = rule.spec
    if extra := set(s) - KEYS:
        raise KbError(f"不認得的欄位：{'、'.join(sorted(extra))}")
    for k, kind in (("basis", str), ("file", str), ("entry", int), ("heading", str), ("block", str)):
        if not isinstance(s.get(k), kind) or s[k] == "":
            raise KbError(f"缺欄位 {k}，或型別不對")
    if s["file"].upper() not in facts.game_files:
        raise KbError(f"遊戲檔資料夾沒有 {s['file']}")
    archive = fdtxt_parser.FdtxtArchive(facts.game_bytes(s["file"]))
    entry = s["entry"]
    if not 0 <= entry < archive.entry_count:
        raise KbError(f"{s['file']} 沒有第 {entry} 筆")
    want = pages_of(s.get("pages", "all"), archive.page_count(entry))
    try:
        block = re.compile(s["block"])
    except re.error as e:
        raise KbError(f"block 不是正規表示式：{e}") from e
    if "page" not in block.groupindex:
        raise KbError("block 要有名為 page 的群組")
    top = doc.section(s["heading"], s.get("nth"))
    diffs: list[str] = []
    lines: set[int] = set()
    seen: list[int] = []
    n_lines = n_speakers = 0
    for f in doc.fences:
        if not top.line < f.first <= top.end:
            continue
        h = doc.heading_of(f.first)
        m = block.fullmatch(h.text) if h else None
        if not m:
            continue                                   # another block; its lines stay uncompared
        page = number(m.group("page"))
        lines.update(range(f.first, f.last + 1))
        if page in seen:
            diffs.append(f"L{f.first}: 第 {page} 頁出現兩次")
            continue
        seen.append(page)
        if page not in want:
            diffs.append(f"L{f.first}: 第 {page} 頁不在 pages 之內")
            continue
        raw = archive.page_bytes(entry, page)
        for group, real in (("offset", archive.page_offsets(entry)[page]), ("span", len(raw))):
            if m.groupdict().get(group) is not None and number(m.group(group)) != real:
                diffs.append(f"L{h.line}: 標題的 {group} 是 {m.group(group)}，遊戲檔是 {real}（0x{real:x}）")
        expect, have = decode(raw), [written(l) for l in f.body]
        if "[LINE_ADVANCE]" not in have:               # a block writes all of them or none
            expect = without_advances(expect)
        n_lines += len(expect)
        n_speakers += expect.count(SPEAKER)
        for k in range(max(len(expect), len(have))):
            a = have[k] if k < len(have) else None
            b = expect[k] if k < len(expect) else None
            if a != b:
                at = min(f.first + 1 + k, f.last)
                diffs.append(f"L{at}: 第 {page} 頁第 {k + 1} 行：文件 {a!r}，遊戲檔 {b!r}")
                if len(expect) != len(have):
                    diffs.append(f"L{f.first}: 第 {page} 頁文件 {len(have)} 行，遊戲檔 {len(expect)} 行（其後不再逐行列出）")
                    break
    if missing := [p for p in want if p not in seen]:
        diffs.append(f"L{top.line}: 缺第 {ranges(missing)} 頁")
    return Outcome(diffs, lines, f"{s['file']} 第 {entry} 筆 {len(seen)} 頁 {n_lines} 行逐字比對；"
                                 f"{n_speakers} 個說話者標記只比對位置",
                   ["說話者標記寫的是誰"] if n_speakers else [])


if __name__ == "__main__":
    from compare_cli import main
    sys.exit(main("text", __doc__))
