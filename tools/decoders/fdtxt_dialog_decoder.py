"""FDTXT.DAT dialogue transcripts: every page as text, with the name of whoever speaks.

Notation:
    [NAME]              a speaker box opens; NAME comes from the judges' records
                        (rebuild_info/records/dialog_speakers/, read by tools/dialog_speakers/)
    [PAGE_BREAK] ...    the other control codes, by their fdtxt_parser.py name; an EMBED_ code
                        stands within the text, and a LINE_ADVANCE after text is only the line
                        break (plain_breaks)
    a character         a glyph, from assets/tables/glyph_id_to_character.csv
    〈NNNN〉            a glyph without a character

CLI:
    python tools/decoders/fdtxt_dialog_decoder.py --list
    python tools/decoders/fdtxt_dialog_decoder.py --idx 1 [--out FILE]
    python tools/decoders/fdtxt_dialog_decoder.py --update chapters/chapter_04.md ...
    python tools/decoders/fdtxt_dialog_decoder.py --check  chapters/chapter_04.md ...

--update rewrites the transcript blocks of a document (chapters/chapter_NN.md and
assets/text/endgame_text.md) and leaves everything else alone; --check only reports the
blocks that differ, exit code 1. --all stands for every document that has transcripts.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO_ROOT / "tools" / "dialog_speakers"))
from fdtxt_parser import OPCODES, FdtxtArchive, glyphs, tokenize  # noqa: E402
from speakers import OPS, RecordError, Speakers, page_markers  # noqa: E402

ENDGAME = "assets/text/endgame_text.md"
DOCUMENTS = [f"chapters/chapter_{n:02d}.md" for n in range(1, 31)] + [ENDGAME]


def render_page(archive: FdtxtArchive, speakers: Speakers, idx: int, page: int) -> str:
    """One page: the text in the lines of the game, and a line per speaker or other control code."""
    lines, text = [], ""
    markers = iter(page_markers(archive, idx, page))
    for tok in tokenize(archive.page_bytes(idx, page)):
        if tok.name == "GLYPH":
            text += glyphs().get(tok.value, f"〈{tok.value:04X}〉")
        elif tok.name.startswith("EMBED_"):
            text += f"[{tok.name}]"
        else:
            if text:
                lines.append(text)
            text = ""
            lines.append(f"[{speakers.name(next(markers)) if tok.name in OPS else tok.name}]")
    return plain_breaks("\n".join(lines))


def plain_breaks(page: str) -> str:
    """The page without each [LINE_ADVANCE] between a text line and a text or speaker line: a line
    break there is nothing else. One standing anywhere else stays written."""
    embeds = {f"[{name}]" for name, _ in OPCODES.values() if name.startswith("EMBED_")}
    codes = {f"[{name}]" for name, _ in OPCODES.values()} - embeds
    lines = page.split("\n")
    return "\n".join(l for i, l in enumerate(lines) if not (
        l == "[LINE_ADVANCE]" and 0 < i < len(lines) - 1
        and (lines[i - 1] in embeds or not re.fullmatch(r"\[[^\[\]]+\]", lines[i - 1])) and lines[i + 1] not in codes))


def render_entry_markdown(archive: FdtxtArchive, speakers: Speakers, idx: int) -> str:
    meta = archive.entry_meta(idx)
    offsets = [*archive.page_offsets(idx), meta.size]
    out = [f"# FDTXT entry {idx} - {meta.purpose}", "",
           f"range [0x{meta.start:x}, 0x{meta.end:x}), size {meta.size} bytes, "
           f"{archive.page_count(idx)} pages.", ""]
    for p in range(archive.page_count(idx)):
        out += [f"### Page {p}  (offset 0x{offsets[p]:x}, span {offsets[p + 1] - offsets[p]} bytes)", "",
                "```text", render_page(archive, speakers, idx, p), "```", ""]
    return "\n".join(out)


def rewrite(archive: FdtxtArchive, speakers: Speakers, doc: str, text: str) -> tuple[str, list[str]]:
    """The document with its transcript blocks decoded again, and where they differed.

    A chapter holds the entry of its own number; endgame_text.md names the entry in a
    `## Entry N` heading. A block belongs to the `### Page N` heading right above it."""
    chapter = re.fullmatch(r"chapters/chapter_(\d\d)\.md", doc)
    if not chapter and doc != ENDGAME:
        raise ValueError(f"{doc}: 不是有對話全文的文件")
    entry = int(chapter.group(1)) if chapter else None
    page, seen, diffs, out = None, set(), [], []
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        if m := re.match(r"## Entry (\d+)\b", line):
            entry, page = int(m.group(1)), None
        elif m := re.match(r"### Page (\d+)\b", line):
            page = int(m.group(1))
        elif line.startswith("#"):
            page = None
        elif line.startswith("```"):
            end = next((k for k in range(i, len(lines)) if lines[k].startswith(("```", "### Page "))), None)
            if end is None or lines[end] != "```":
                raise ValueError(f"{doc}:{i}: 程式碼區塊沒有結尾的 ```")
            body = lines[i:end]
            if line == "```text" and page is not None:
                if (entry, page) in seen:
                    raise ValueError(f"{doc}:{i}: 第 {entry} 筆第 {page} 頁出現兩次")
                seen.add((entry, page))
                new = render_page(archive, speakers, entry, page).split("\n")
                if new != body:
                    diffs.append(f"{doc}:{i}: 第 {entry} 筆第 {page} 頁與解碼結果不同")
                body, page = new, None
            out += [*body, "```"]
            i = end + 1
    want = {(e, p) for e in {e for e, _ in seen} | ({entry} if chapter else {31, 32, 33})
            for p in range(archive.page_count(e))}
    if missing := sorted(want - seen):
        raise ValueError(f"{doc}: 缺 " + "、".join(f"第 {e} 筆第 {p} 頁" for e, p in missing))
    return "\n".join(out), diffs


def documents(archive: FdtxtArchive, speakers: Speakers, docs: list[str], update: bool) -> int:
    changed = 0
    for doc in docs:
        path = REPO_ROOT / doc
        with open(path, encoding="utf-8", newline="") as f:
            raw = f.read()
        new, diffs = rewrite(archive, speakers, doc, raw.replace("\r\n", "\n"))
        changed += len(diffs)
        if update and diffs:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new.replace("\n", "\r\n") if "\r\n" in raw else new)
            print(f"{doc}: 改寫 {len(diffs)} 頁")
        elif not update:
            print("\n".join(diffs) if diffs else f"{doc}: 相同")
    return 0 if update or not changed else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="FDTXT.DAT 對話全文")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true", help="列出每一筆與頁數")
    g.add_argument("--idx", type=int, help="輸出這一筆的全文")
    g.add_argument("--update", nargs="*", metavar="DOC", help="改寫文件中的對話全文區塊")
    g.add_argument("--check", nargs="*", metavar="DOC", help="列出與解碼結果不同的區塊")
    p.add_argument("--all", action="store_true", help="--update、--check 處理全部有對話全文的文件")
    p.add_argument("--out", type=Path, help="--idx 寫到這個檔案（預設 stdout）")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.all and (args.list or args.idx is not None):
        p.error("--all 只用在 --update、--check")
    if args.out and args.idx is None:
        p.error("--out 只用在 --idx")
    archive = FdtxtArchive.from_default()
    if args.idx is not None and not 0 <= args.idx < archive.entry_count:
        p.error(f"沒有第 {args.idx} 筆")
    if args.list:
        print(f"{'idx':>3}  {'pages':>5}  purpose")
        for m in archive.all_metas():
            print(f"{m.idx:>3}  {archive.page_count(m.idx):>5}  {m.purpose}")
        return 0
    try:
        speakers = Speakers(archive)
        if speakers.problems:
            raise RecordError("說話者紀錄有問題，先跑 tools/dialog_speakers/speakers.py：\n"
                              + "\n".join(speakers.problems))
        if args.idx is None:
            docs = args.update if args.update is not None else args.check
            if bool(docs) == args.all:
                p.error("給文件名稱或 --all，二擇一")
            return documents(archive, speakers, DOCUMENTS if args.all else
                             [d.replace("\\", "/") for d in docs], args.update is not None)
        md = render_entry_markdown(archive, speakers, args.idx)
    except (RecordError, ValueError, OSError) as e:
        print(f"FAIL {e}", file=sys.stderr)
        return 1
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md + "\n", encoding="utf-8")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
