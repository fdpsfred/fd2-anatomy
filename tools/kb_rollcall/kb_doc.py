"""Reading a knowledge-base document and its check record (rebuild_info/records/kb/<document>.md).

Nothing here judges anything: a document is split into lines, headings, code fences and tables, a
record into the segments, claims, exemptions and comparison rules a judge wrote. The format of a
record is defined in rebuild_info/records/_index.md, section `kb/`.
"""
from __future__ import annotations

import hashlib
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
SEPARATOR = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")


class KbError(Exception):
    """Something a judge has to correct in a record or a rule; the message says what."""


@dataclass
class Heading:
    line: int          # 1-based
    level: int
    text: str
    end: int = 0       # last line of its section (the line before the next heading of its level or above)


@dataclass
class Table:
    first: int         # line of the header row
    last: int          # last row
    header: list[str]
    rows: list[tuple[int, list[str]]]


@dataclass
class Fence:
    first: int         # the opening fence line
    last: int          # the closing fence line
    body: list[str]


def split_row(line: str) -> list[str]:
    """The cells of a table row; `\\|` is a literal pipe."""
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]
    return cells[:-1] if cells and cells[-1] == "" and re.search(r"(?<!\\)\|$", s) else cells


class Doc:
    """One Markdown document. Lines are 1-based everywhere."""

    def __init__(self, text: str):
        self.text = text.replace("\r\n", "\n")
        self.lines = self.text.split("\n")
        if self.lines and self.lines[-1] == "":
            self.lines.pop()
        self.headings: list[Heading] = []
        self.fences: list[Fence] = []
        self.tables: list[Table] = []
        self._parse()

    @classmethod
    def read(cls, path: Path) -> "Doc":
        return cls(path.read_text(encoding="utf-8-sig"))

    def line(self, n: int) -> str:
        return self.lines[n - 1]

    def _parse(self) -> None:
        fence, i, n = None, 0, len(self.lines)
        in_fence = set()
        for i, l in enumerate(self.lines, 1):
            m = FENCE.match(l)
            if fence is None and m:
                fence = (i, m.group(1))
            elif fence and m and m.group(1).startswith(fence[1]) and not m.group(2).strip():
                self.fences.append(Fence(fence[0], i, self.lines[fence[0]:i - 1]))
                in_fence.update(range(fence[0], i + 1))
                fence = None
            elif fence is None and (h := HEADING.match(l)):
                self.headings.append(Heading(i, len(h.group(1)), h.group(2)))
        if fence:
            self.fences.append(Fence(fence[0], n, self.lines[fence[0]:]))
            in_fence.update(range(fence[0], n + 1))
        for k, h in enumerate(self.headings):
            h.end = next((x.line - 1 for x in self.headings[k + 1:] if x.level <= h.level), n)
        i = 1
        while i < n:
            if (i not in in_fence and i + 1 not in in_fence and "|" in self.line(i)
                    and SEPARATOR.match(self.line(i + 1)) and "|" in self.line(i + 1)):
                j = i + 2
                rows = []
                while j <= n and j not in in_fence and "|" in self.line(j):
                    rows.append((j, split_row(self.line(j))))
                    j += 1
                self.tables.append(Table(i, j - 1, split_row(self.line(i)), rows))
                i = j
            else:
                i += 1
        self._heading_lines = {h.line for h in self.headings}

    def content_lines(self) -> list[int]:
        """Every line that must be covered by a segment: not blank, not a heading."""
        return [i for i, l in enumerate(self.lines, 1) if l.strip() and i not in self._heading_lines]

    def section(self, heading: str, nth: int | None = None) -> Heading:
        """The nth section with exactly this heading text; without nth there must be only one."""
        hits = [h for h in self.headings if h.text == heading]
        if not hits:
            raise KbError(f"文件沒有標題 {heading!r}")
        if nth is None and len(hits) > 1:
            raise KbError(f"標題 {heading!r} 有 {len(hits)} 個，要以 nth 指定第幾個")
        nth = 1 if nth is None else nth
        if not isinstance(nth, int) or not 1 <= nth <= len(hits):
            raise KbError(f"標題 {heading!r} 只有 {len(hits)} 個，沒有第 {nth} 個")
        return hits[nth - 1]

    def heading_of(self, line: int) -> Heading | None:
        """The nearest heading above a line."""
        return next((h for h in reversed(self.headings) if h.line < line), None)

    def fingerprint(self, first: int, last: int) -> str:
        """<number of non-blank lines>:<hash of them>. Blank lines and trailing blanks do not count,
        so only a change of the text invalidates a segment."""
        return fingerprint(self.lines[first - 1:last])


def fingerprint(lines: list[str]) -> str:
    body = [l.rstrip() for l in lines if l.strip()]
    return f"{len(body)}:{hashlib.sha256(chr(10).join(body).encode('utf-8')).hexdigest()[:12]}"


# ---------------------------------------------------------------- records ---------------------
CLAIM_COLUMNS = ["說法", "證據", "結論", "說明"]
EXEMPT_COLUMNS = ["引用", "理由"]
VERDICTS = ("保留", "修改", "改成連結")
DELETED = "刪除"
SEGMENT = re.compile(r"^L(\d+)(?:-(\d+))?(?:\s+(\S+))?$")
FINGERPRINT = re.compile(r"^\d+:[0-9a-f]{12}$")
EVIDENCE = re.compile(r"^(\S+)\s+(.+)$", re.S)


@dataclass
class Claim:
    line: int                          # in the record file
    text: str
    evidence: list[tuple[str, str]]    # (kind, location)
    verdict: str
    note: str


@dataclass
class Segment:
    line: int                          # line of its heading in the record file
    first: int
    last: int
    fingerprint: str | None            # None: not stamped yet
    claims: list[Claim] = field(default_factory=list)
    commit: str | None = None

    @property
    def where(self) -> str:
        return f"L{self.first}-{self.last}"


@dataclass
class Rule:
    name: str
    line: int
    spec: dict


@dataclass
class Outcome:
    """What running one comparison rule gave."""
    diffs: list[str]                                   # empty: the document says what the data says
    lines: set[int] = field(default_factory=set)       # the lines of the document that were compared
    summary: str = ""
    by_hand: list[str] = field(default_factory=list)   # what in those lines a judge still has to check


@dataclass
class Record:
    path: Path
    title: str = ""
    judge: str = ""
    commit: str = ""
    segments: list[Segment] = field(default_factory=list)
    deleted: list[Claim] = field(default_factory=list)
    exempt: dict[str, str] = field(default_factory=dict)
    rules: dict[str, Rule] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


def parse_evidence(cell: str) -> list[tuple[str, str]]:
    out = []
    for part in (p.strip() for p in cell.split("；")):
        if part:
            m = EVIDENCE.match(part)
            out.append((m.group(1), m.group(2).strip().strip("`")) if m else (part, ""))
    return out


def read_record(path: Path) -> Record:
    """Parse a record; everything that does not have the documented form becomes an entry of errors."""
    r = Record(path)
    doc = Doc.read(path)
    bad = lambda n, msg: r.errors.append(f"{path.name}:{n}: {msg}")  # noqa: E731
    tops = [h for h in doc.headings if h.level == 1]
    if len(tops) != 1:
        bad(1, "要恰好有一個一級標題，內容是文件路徑")
    r.title = tops[0].text if tops else ""
    seconds = [h for h in doc.headings if h.level == 2]
    head_end = seconds[0].line - 1 if seconds else len(doc.lines)
    for l in doc.lines[:head_end]:
        if m := re.match(r"^(判斷者|commit)：\s*(\S.*?)\s*$", l):
            setattr(r, {"判斷者": "judge", "commit": "commit"}[m.group(1)], m.group(2))
    if not r.judge or r.judge == "script":
        bad(1, "缺「判斷者：」一行，或寫成 script")
    if not re.fullmatch(r"[0-9a-f]{7,40}", r.commit):
        bad(1, "缺「commit：」一行（7～40 位十六進位）")
    seen = set()
    for h in seconds:
        tables = [t for t in doc.tables if h.line < t.first <= h.end]
        if m := SEGMENT.match(h.text):
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            fp = m.group(3)
            if fp in (None, "-"):
                fp = None
            elif not FINGERPRINT.match(fp):
                bad(h.line, f"段落標題的指紋格式錯：{fp}")
            if a < 1 or b < a:
                bad(h.line, f"行範圍錯：{h.text}")
            s = Segment(h.line, a, b, fp)
            for l in doc.lines[h.line:h.end]:
                if c := re.match(r"^commit：\s*([0-9a-f]{7,40})\s*$", l):
                    s.commit = c.group(1)
                elif re.match(r"^\s*commit\s*[:：]", l):
                    bad(h.line, f"段落的 commit 要自成一行，寫成「commit：」加 7～40 位十六進位：{l}")
            s.claims = _claims(tables, h, bad)
            r.segments.append(s)
        elif h.text == DELETED:
            r.deleted += _claims(tables, h, bad)
        elif h.text == "引用例外":
            for n, cells in _rows(tables, h, EXEMPT_COLUMNS, bad):
                ref = cells[0].strip("`").strip()
                if not ref or not cells[1]:
                    bad(n, "引用例外的引用與理由都不能空白")
                elif ref in r.exempt:
                    bad(n, f"引用例外重複：{ref}")
                else:
                    r.exempt[ref] = cells[1]
        elif m := re.match(r"^比對\s+(\S+)$", h.text):
            name = m.group(1)
            fences = [f for f in doc.fences if h.line < f.first <= h.end]
            if name in r.rules:
                bad(h.line, f"比對名稱重複：{name}")
            if len(fences) != 1:
                bad(h.line, f"比對 {name} 要恰好有一個 toml 區塊")
                continue
            try:
                r.rules[name] = Rule(name, h.line, tomllib.loads("\n".join(fences[0].body)))
            except tomllib.TOMLDecodeError as e:
                bad(h.line, f"比對 {name} 的 toml 讀不出來：{e}")
        else:
            bad(h.line, f"不認得的二級標題：{h.text}")
        if h.text in seen:
            bad(h.line, f"二級標題重複：{h.text}")
        seen.add(h.text)
    return r


def _rows(tables: list[Table], h: Heading, columns: list[str], bad) -> list[tuple[int, list[str]]]:
    if len(tables) != 1 or tables[0].header != columns:
        bad(h.line, f"「{h.text}」要恰好有一張表，欄名是 {'、'.join(columns)}")
        return []
    if not tables[0].rows:
        bad(h.line, f"「{h.text}」的表沒有任何一列")
    out = []
    for n, cells in tables[0].rows:
        if len(cells) != len(columns):
            bad(n, f"這一列有 {len(cells)} 欄，應為 {len(columns)} 欄（內容中的 | 要寫成 \\|）")
        else:
            out.append((n, cells))
    return out


def _claims(tables: list[Table], h: Heading, bad) -> list[Claim]:
    out = []
    allowed = (DELETED,) if h.text == DELETED else VERDICTS
    for n, (text, ev, verdict, note) in _rows(tables, h, CLAIM_COLUMNS, bad):
        c = Claim(n, text, parse_evidence(ev), verdict, note)
        if not text:
            bad(n, "說法空白")
        if not c.evidence:
            bad(n, "證據空白")
        if verdict not in allowed:
            bad(n, f"結論 {verdict!r} 不是 {'、'.join(allowed)}")
        elif verdict != "保留" and not note:
            bad(n, f"結論是「{verdict}」時，說明要寫原來的說法與理由")
        out.append(c)
    return out


def runs(ns: list[int]) -> list[tuple[int, int]]:
    """Ascending numbers as (first, last) of each unbroken run."""
    out: list[list[int]] = []
    for n in ns:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return [(a, b) for a, b in out]


# ---------------------------------------------------------------- moving ranges ----------------
def relocate(doc: Doc, segments: list[Segment]) -> tuple[dict[int, tuple[int, int]], list[int]]:
    """Where the text of each stamped segment is now: ({index: (first, last)}, [indexes not placed]).

    A segment is placed when its text is found unchanged. Texts that occur several times are
    assigned in order when the document has exactly as many free places as there are segments with
    that text, or stay where they are when all of them still match; anything else is left to the judge.
    """
    body = [(i, l.rstrip()) for i, l in enumerate(doc.lines, 1) if l.strip()]
    groups: dict[str, list[int]] = {}
    for k, s in enumerate(segments):
        if s.fingerprint:
            groups.setdefault(s.fingerprint, []).append(k)
    taken: set[int] = set()
    placed: dict[int, tuple[int, int]] = {}
    lost: list[int] = []
    for fp, ks in sorted(groups.items(), key=lambda g: (-int(g[0].split(":")[0]), g[0])):
        n = int(fp.split(":")[0])
        spots = []
        for i in range(len(body) - n + 1 if n else 0):
            span = body[i:i + n]
            if taken.isdisjoint(x for x, _ in span) and fingerprint([l for _, l in span]) == fp:
                spots.append((span[0][0], span[-1][0]))
        ks.sort(key=lambda k: segments[k].first)
        kept = [spot for k in ks for spot in spots
                if segments[k].first <= spot[0] and spot[1] <= segments[k].last
                and doc.fingerprint(segments[k].first, segments[k].last) == fp]
        if len(spots) != len(ks) and len(kept) == len(ks) == len(set(kept)):
            spots = kept
        if len(spots) != len(ks) or any(a[1] >= b[0] for a, b in zip(spots, spots[1:])):
            lost += ks
            continue
        for k, spot in zip(ks, spots):
            s = segments[k]
            same = s.first <= spot[0] and spot[1] <= s.last and doc.fingerprint(s.first, s.last) == fp
            placed[k] = (s.first, s.last) if same else spot
            taken.update(range(spot[0], spot[1] + 1))
    return placed, lost
