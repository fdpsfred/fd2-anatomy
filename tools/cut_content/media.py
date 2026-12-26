"""The pictures and sounds the entries of cut_content/ show: makes them from the original game files and checks
that the list in cut_content/media/_index.md, the files and the entries agree. Usage: _index.md.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import NamedTuple

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools" / d) for d in ("cut_content", "media_convert")]
import convert  # noqa: E402
from entries import STORY  # noqa: E402
import fdtxt_parser  # noqa: E402  (tools/decoders/, put on the path by convert)
from kb_doc import Doc  # noqa: E402  (tools/kb_rollcall/, put on the path by entries)

FOLDER = Path("cut_content/media")
TEXT = "FDTXT.DAT"
NUMBER_LIST = r"(?:0x[0-9A-Fa-f]+|\d+)(?: *[、～與] *(?:0x[0-9A-Fa-f]+|\d+))*"
NAMED = re.compile(rf"({'|'.join(map(re.escape, (*convert.NUMBERS, TEXT)))})|第 ({NUMBER_LIST}) +(筆|組|格|頁|個取樣)"
                   rf"|(形態|圖磚|圖示) ({NUMBER_LIST})")
ANY_NUMBER = re.compile(r"第 ?(?:0x[0-9A-Fa-f]+|\d+)[^第；。]{0,6}")
OTHER_NUMBERS = re.compile(rf"第 {NUMBER_LIST} (?:章|列|色|回合|關|次|名|幕)")          # numbers of something that is no item
GROUPS = ("筆", "組", "形態")                     # the entry of a file; the other words are items inside it
LINK = re.compile(r"\]\(([^)#\s]+)")


def rows(root: Path) -> list[tuple[str, str]]:
    """Each line of the list: a file and the arguments of convert.py that make it."""
    doc = Doc.read(root / FOLDER / "_index.md")
    return [(cells[0].strip("`"), cells[1].strip("`")) for t in doc.tables if t.header[0] == "檔案" for _, cells in t.rows]


def listed(root: Path) -> dict[str, str]:
    return dict(rows(root))


def made(file: str, arguments: str) -> bytes:
    """What convert.py makes for one line of the list."""
    try:
        got = convert.from_words(arguments.split())
    except SystemExit:
        raise ValueError(f"看不懂產生的參數：{arguments}") from None
    if Path(file).suffix != got.suffix:
        raise ValueError(f"產生的是 {got.suffix}，與檔名不合")
    return got.data


def contents(arguments: str) -> set[tuple[str, tuple[int, ...]]]:
    """The items of the game files in one line of the list; none when it cannot be read."""
    try:
        return convert.items(arguments.split())
    except SystemExit:
        return set()


def stories(root: Path) -> dict[str, tuple[Path, list[str], list[str]]]:
    """Each entry of the theme documents: its document, its lines and those of them outside code blocks."""
    return {m.group(1): (f, doc.lines[h.line:h.end], without_code(doc, h.line, h.end)) for f, doc in documents(root).items()
            for h in doc.headings if (m := STORY.fullmatch(h.text))}


def documents(root: Path) -> dict[Path, Doc]:
    return {f: Doc.read(f) for f in sorted((root / FOLDER.parent).glob("*.md"))}


def without_code(doc: Doc, first: int, last: int) -> list[str]:
    """The lines after line first up to line last; a link in a code block is only an example of one."""
    code = {i for f in doc.fences for i in range(f.first, f.last + 1)}
    return [doc.line(i) for i in range(first + 1, last + 1) if i not in code]


def owner(file: str) -> str:
    """The entry a file is named after: story/c024a-tent.png belongs to C024a."""
    return "C" + Path(file).name.partition("-")[0][1:]


def point(lines: list[str]) -> str:
    """The line of an entry that says which items of the game files belong to it."""
    return next((l for l in lines if l.startswith("- **素材**")), "")


def spread(numbers: str) -> list[int]:
    """Every number of a list with ranges; none when a range runs downwards."""
    out: list[int] = []
    for part in re.split(" *[、與] *", numbers):
        ends = [convert.number(n) for n in re.split(" *～ *", part)]
        if ends[-1] < ends[0]:
            return []
        out += range(ends[0], ends[-1] + 1)
    return out


class Item(NamedTuple):
    """An item of the game files a 素材 point names; an entry of a file without an item inside it has one number."""
    file: str
    numbers: tuple[int, ...]
    clause: str                                # the clause it stands in, brackets included


def named(point: str) -> tuple[list[Item], list[str]]:
    """The items the 素材 point of an entry names, and those that do not say which file or entry they are in or whose
    range runs downwards. What stands in brackets only describes."""
    out: list[Item] = []
    stray: list[str] = []
    plain = without_brackets(point)
    file, groups, used, at = "", [], True, 0

    def add(items):
        first = max(plain.rfind(c, 0, at) for c in "；。")
        last = min((e for c in "；。" if (e := plain.find(c, at)) >= 0), default=len(plain))
        out.extend(Item(file, i, point[first + 1:last]) for i in items)

    def close():
        if not used:
            add((g,) for g in groups)

    for m in NAMED.finditer(plain):
        if m[1]:
            close()
            file, groups, used, at = m[1], [], True, m.start()
            continue
        if not file:
            stray.append(m[0])
            continue
        numbers, what = (m[2], m[3]) if m[2] else (m[5], m[4])
        if not spread(numbers):
            stray.append(m[0])
            used = True
            continue
        if what in GROUPS:
            if used:
                groups = []
            groups, used, at = groups + spread(numbers), False, m.start()
        else:
            if not groups:
                stray.append(m[0])
            at = m.start()
            add((g, i) for g in groups for i in spread(numbers))
            used = True
    close()
    return out, stray


def without_brackets(point: str) -> str:
    """The 素材 point with what stands in brackets blanked out, everything else in its place."""
    return re.sub("（[^（）]*）", lambda m: " " * len(m[0]), point)


def unread(point: str) -> list[str]:
    """The numbers in the 素材 point of an entry that named cannot read."""
    left = OTHER_NUMBERS.sub("", NAMED.sub("", without_brackets(point)))
    return [m.strip() for m in ANY_NUMBER.findall(left)]


def page_text(entry: int, *page: int) -> str | None:
    """The characters of a page of FDTXT.DAT, without speakers, line breaks and spaces; None for no such page."""
    try:
        tokens = fdtxt_parser.FdtxtArchive.from_default().tokenize_page(entry, *page)
    except (IndexError, TypeError):             # past the end, or an entry named without a page
        return None
    return squeezed("".join(fdtxt_parser.glyphs()[t.value] for t in tokens if t.name == "GLYPH"))


def squeezed(text: str) -> str:
    """A text without what only lays it out: control codes and speakers in brackets, page marks and spaces."""
    return re.sub(r"\[[^\[\]]*\]|▼|\s", "", text)


def linked_text(doc: Path, clause: str) -> str:
    """The text of the documents a clause links."""
    links = [(doc.parent / t).resolve() for t in LINK.findall(clause) if t.endswith(".md")]
    return "".join(squeezed(f.read_text(encoding="utf-8")) for f in links if f.is_file())


def shown(lines: list[str]) -> list[str]:
    """The files of the media folder these lines show or link."""
    return [t.removeprefix("media/") for l in lines for t in LINK.findall(l) if t.startswith("media/")]


def file_problems(root: Path, known: dict[str, str]):
    """Where the list and the files differ."""
    files = {f.relative_to(root / FOLDER).as_posix() for f in (root / FOLDER).rglob("*") if f.is_file()} - {"_index.md"}
    names = [f for f, _ in rows(root)]
    yield from (f"{f}：素材清單裡有 {names.count(f)} 列" for f in sorted(set(names)) if names.count(f) > 1)
    yield from (f"{f}：不在素材清單裡" for f in sorted(files - set(known)))
    yield from (f"{f}：檔案不存在" for f in sorted(set(known) - files))
    for f in sorted(files & set(known)):
        try:
            if made(f, known[f]) != (root / FOLDER / f).read_bytes():
                yield f"{f}：與工具產生的不同"
        except ValueError as e:
            yield f"{f}：{e}"


def entry_problems(root: Path, known: dict[str, str]):
    """Where the entries do not show what the list has, or what they name themselves."""
    linked = {t for doc in documents(root).values()
              for t in shown(without_code(doc, 0, len(doc.lines)))} - {"_index.md"}
    yield from (f"{t}：文件引用了它，素材清單裡沒有" for t in sorted(linked - set(known)))
    entries = stories(root)
    told = {n: shown(prose) for n, (_, _, prose) in entries.items()}
    yield from (f"{f}：條目 {n} 沒有引用它" for f in sorted(known) if f not in told.get(n := owner(f), ()))
    for n, (doc, lines, prose) in entries.items():
        items, stray = named(point(prose))
        yield from (f"{n}：素材的「{s}」沒有寫是哪個檔的第幾筆，或範圍寫反了" for s in stray)
        if told[n] and not items and not any(l.lstrip().startswith("|") for l in prose):
            yield f"{n}：附了圖或音效，素材沒有寫是哪一項"
        if items:
            yield from (f"{n}：附了 {f}，素材沒有寫 {file} {' '.join(map(hex, numbers))}" for f in told[n] if f in known
                        for file, numbers in sorted(contents(known[f]) - {i[:2] for i in items}))
        yield from (f"{n}：看不懂素材的「{s}」" for s in unread(point(prose)))
        there = set().union(*(contents(known[f]) for f in told[n] if f in known))
        written = squeezed("\n".join(lines))
        for file, numbers, clause in items:
            if file == TEXT:
                text = page_text(*numbers)
                ok = text is not None and (text in written or text in linked_text(doc, clause))
            else:
                ok = (file, numbers) in there or convert.blank(file, *numbers)
            if not ok:
                yield f"{n}：素材寫了 {file} {' '.join(map(hex, numbers))}，條目沒有附上"


def media_problems(root: Path) -> list[str]:
    """Where the list, the files and the entries disagree; empty when they do not."""
    known = listed(root)
    return [*file_problems(root, known), *entry_problems(root, known)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="cut_content/ 的素材（用法見 _index.md）")
    ap.add_argument("command", choices=("make", "check"))
    ap.add_argument("files", nargs="*", help="make 只產生清單上的這幾個檔，例如 story/c074-fireball.png；省略就是全部")
    ap.add_argument("--root", type=Path, default=REPO, help="另一個含有 cut_content/ 的資料夾，供測試使用")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    known = listed(a.root)
    if a.command == "make":
        if unknown := [f for f in a.files if f not in known]:
            ap.error(f"素材清單裡沒有：{'、'.join(unknown)}")
        for f in a.files or known:
            data, target = made(f, known[f]), a.root / FOLDER / f
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        print(f"{len(a.files or known)} 個檔")
        return 0
    found = media_problems(a.root)
    print("\n".join(found))
    print(f"{len(known)} 個素材，{len(found)} 個問題")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
