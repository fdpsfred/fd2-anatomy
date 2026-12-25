"""The references in the text of a document: do they exist, and do name, address and file agree?

check(doc_path, doc, facts, skip) returns (line, reference, problem) for each reference that does not
hold. The rules are listed in _index.md, "正文引用的檢查"; a judge can answer a false alarm with a
row in the record's `## 引用例外`, keyed by the reference text returned here.
"""
from __future__ import annotations

import posixpath
import re
from bisect import bisect_right
from fnmatch import fnmatchcase

from facts import REPO, Facts
from kb_doc import Doc

GAME_DIR = "fd2_game_files"
LINK = re.compile(r"(!?)\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)")
URL = re.compile(r"\b[a-z]+://[^\s)`>）]+", re.A)
PLACE = r"(?:[\w.*~+-]|<[^<>\s|]*>|\{[^{}\s|]*\}|…)"
NAME = re.compile(r"(?<![\w.%$/\\-])(?:fd2|data|crt|AIL)_(?:\w|\*|<[^<>\s|]*>|\{[^{}\s|]*\})*(?:\.\.\.|…)?", re.A)
FILE = re.compile(r"[\w~+-][\w.~+-]*\.(?:c|h|py|java|js|mjs|md|tsv|csv|txt|json|toml|bat|conf|cfg|html|png|asm|lnk|"
                  r"map|lib|exe|le|dat|sav|tmp|b24|mdi|dig|ini|bnk|ad|opl|lst)", re.A | re.I)
HEX = r"(?:0[xX])?[0-9A-Fa-f]{5,8}"
IDENT_ARGS = r"(?P<name>[A-Za-z_]\w*)(?:\([^()\n|]{0,80}\))?(?:\[[^\]\n|]*\])*"
AT = re.compile(r"(?<![\w.])" + IDENT_ARGS + r"\s*[(（]?\s*@\s*(?P<addr>" + HEX + r")(?![\w])", re.A)
GAME_NAME = r"(?P<name>(?:fd2|data|crt|MEM|VMM|DLL)_\w+)"
SAID_AT = re.compile(r"(?<![\w.])" + IDENT_ARGS + r"\s*[，,]?\s*(?:的)?(?:位址|位於|起點|在)\s*(?:是|為|在|：|:)?\s*"
                     r"(?P<addr>0[xX][0-9A-Fa-f]{5,8})(?!\w)", re.A)
BEFORE = re.compile(r"(?<![\w@])(?<!@ )(?P<addr>0[xX][0-9A-Fa-f]{5,8})(?:\s*[(（]\s*|\s*的\s*|[ \t]+)" + GAME_NAME, re.A)
ANY_AT = re.compile(r"@\s*(?P<addr>" + HEX + r")(?!\w)", re.A)
PAREN = re.compile(r"(?<![\w.])" + IDENT_ARGS + r"\s*[(（]\s*(?P<addr>0[xX][0-9A-Fa-f]{5,8})(?!\w)", re.A)
ADDRESS = re.compile(r"(?<![\w.])0[xX](?P<addr>(?:000)?[0-9A-Fa-f]{5})(?!\w)", re.A)
SRC_PATH = r"(?P<file>(?:[\w.-]+/)*\w+\.[ch])"
NAME_IN_FILE = re.compile(IDENT_ARGS + r"\s*[(（]\s*(?:見|在|定義在|位於)?\s*" + SRC_PATH + r"(?!\w)", re.A)
NAME_THEN_FILE = re.compile(IDENT_ARGS + r"\s*(?:定義|實作)?(?:在|於|位於)\s*" + SRC_PATH + r"(?!\w)", re.A)
FILE_THEN_NAME = re.compile(r"(?<![\w./-])" + SRC_PATH + r"(?:\s*(?:中|裡|內)?的\s*|::|\s*[:：]\s*|\s+)(?P<name>(?:fd2|data)_\w+)", re.A)
LINE_REF = re.compile(r"(?<![\w./-])(?P<file>(?:[\w.-]+/)*\w+\.\w+):(?P<first>\d+)(?:(?:-|–|\.\.|~|～)(?P<last>\d+))?", re.A)
OFFSET = re.compile(r"(?P<file>\w+\.\w{2,3})\s*(?:\+|@|(?:檔案|file)?\s*offset)\s*(?P<offset>0[xX][0-9A-Fa-f]+)", re.A | re.I)
ENTRY = re.compile(r"(?P<file>\w+\.DAT)\[(?P<entry>0[xX][0-9A-Fa-f]+|\d+)\]", re.A)


def braces(token: str) -> list[str]:
    """{a,b} written out; a brace without a comma is a placeholder."""
    m = re.search(r"\{([^{}]*)\}", token)
    if not m:
        return [token]
    parts = m.group(1).split(",") if "," in m.group(1) else ["*"]
    return [x for p in parts for x in braces(token[:m.start()] + p.strip() + token[m.end():])]


PLACEHOLDER = re.compile(r"<[^<>]*>|\.\.\.|…|NNN?|XX+|(?<![A-Za-z0-9])(?:nn|xxx?)(?![A-Za-z0-9])", re.A)


def wildcard(token: str) -> list[str] | None:
    """The fnmatch patterns a token with placeholders stands for; None when it has none."""
    if not re.search(r"[*{]|_$", token) and not PLACEHOLDER.search(token):
        return None
    out = [re.sub(r"\*+", "*", PLACEHOLDER.sub("*", p.replace("/**/", "/*"))) for p in braces(token)]
    return [p + "*" if p.endswith("_") else p for p in out]


def heading_anchor(text: str) -> str:
    """GitHub's anchor of a heading."""
    return re.sub(r"[^\w\- ]", "", re.sub(r"`", "", text).strip().lower()).replace(" ", "-")


def anchors(doc: Doc) -> set[str]:
    """The anchors of a document; the second of two equal headings gets "-1"."""
    seen: dict[str, int] = {}
    out = set()
    for h in doc.headings:
        a = heading_anchor(h.text)
        out.add(f"{a}-{seen[a]}" if a in seen else a)
        seen[a] = seen.get(a, 0) + 1
    return out


class Checker:
    def __init__(self, path: str, doc: Doc, facts: Facts, skip: set[int]):
        self.path, self.doc, self.facts = path, doc, facts
        lines = ["" if i in skip else l for i, l in enumerate(doc.lines, 1)]
        self.raw = "\n".join(lines)
        self.starts = [0]
        for l in lines:
            self.starts.append(self.starts[-1] + len(l) + 1)
        blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))  # noqa: E731
        self.no_url = URL.sub(blank, self.raw)
        # link targets are checked as links, not as paths in the text; bold and code marks do not separate
        fenced = {n for f in doc.fences for n in range(f.first, f.last + 1)}
        code = [(m.start(), m.end()) for m in re.finditer(r"`[^`\n]+`", self.raw)]
        is_link = lambda m: (bisect_right(self.starts, m.start()) not in fenced  # noqa: E731
                             and not any(a < m.start() and m.end() < b for a, b in code))
        self.links = [m for m in LINK.finditer(self.raw) if is_link(m)]
        keep_text = lambda m: (m.group(0) if not is_link(m) else  # noqa: E731
                               (m.group(1) + " " + m.group(2)).ljust(len(m.group(0))))
        t = LINK.sub(keep_text, self.no_url)
        self.text = t
        self.flat = t.replace("`", " ").replace("**", "  ")
        self.out: list[tuple[int, str, str]] = []
        self.seen: set[tuple[int, str]] = set()

    def bad(self, pos: int, ref: str, why: str) -> None:
        line = bisect_right(self.starts, pos)
        if (line, ref) not in self.seen:
            self.seen.add((line, ref))
            self.out.append((line, ref, why))

    def run(self) -> list[tuple[int, str, str]]:
        self.check_links()
        self.check_line_refs()
        self.check_paths()
        self.check_names()
        self.check_addresses()
        self.check_name_and_file()
        self.check_data_files()
        return sorted(self.out)

    # ------------------------------------------------------------ files
    def exists(self, path: str) -> bool:
        path = posixpath.normpath(path)
        head, _, rest = path.partition("/")
        if head == GAME_DIR:
            return not rest or rest.upper() in self.facts.game_files
        return path in self.facts.files or path in self.facts.dirs or path == "."

    def link_target(self, target: str) -> tuple[str, str]:
        path, _, anchor = target.partition("#")
        base = posixpath.dirname(self.path)
        return (posixpath.normpath(posixpath.join(base, path)) if path else self.path), anchor

    def check_links(self) -> None:
        for m in self.links:
            target = m.group(3)
            if re.match(r"[a-z]+:", target):
                continue
            path, anchor = self.link_target(target)
            if path.startswith("legacy/"):
                self.bad(m.start(), target, "不能引用 legacy/")
            elif not self.exists(path):
                self.bad(m.start(), target, "連結指向不存在的檔案")
            elif anchor and path.endswith(".md"):
                doc = self.doc if path == self.path else Doc.read(REPO / path)
                if anchor.lower() not in anchors(doc):
                    self.bad(m.start(), target, "連結的標題不存在")

    def check_paths(self) -> None:
        tops = {d for d in self.facts.dirs if "/" not in d} | {GAME_DIR, "legacy", "workspace"}
        paths = re.compile(r"(?<![\w./\\%>*}~-])(?:\.{1,2}/)*(?:" + "|".join(map(re.escape, sorted(tops)))
                           + r")/(?:" + PLACE + r"|/)*", re.A)
        everything = None
        t = self.text
        for m in paths.finditer(t):
            token = re.sub(r"[.:,]+$", "", m.group(0))
            clean = token.lstrip("./") if token.startswith("../") else token
            clean = "." + clean if token.startswith("./.") else clean
            if clean.startswith("legacy/") and clean != "legacy/":
                self.bad(m.start(), token, "不能引用 legacy/")
            elif clean.startswith(("workspace/", "legacy/")):
                continue
            elif pats := wildcard(clean):
                everything = everything or [*self.facts.files, *self.facts.dirs]
                for p in pats:
                    p = p.rstrip("/")
                    if not any(fnmatchcase(f, p) for f in everything) and not self.exists(p) \
                            and not self.facts.is_ignored(p):
                        self.bad(m.start(), token, f"沒有檔案符合 {p}")
            elif not self.exists(clean) and not self.facts.is_ignored(clean):
                self.bad(m.start(), token, "檔案或資料夾不存在")
        # a path relative to the document or to src/, or a bare file name, written as code
        for m in re.finditer(r"`([^`\n]+)`", t):
            for f in re.finditer(r"(?<![\w./\\%>*}<{$:~=-])((?:[\w.-]+/)*)(" + FILE.pattern + r")(?![\w*<{/])", m.group(1),
                                 re.A | re.I):
                folder, name = f.group(1), f.group(2)
                if folder.split("/")[0] in tops:
                    continue                                   # checked above
                pos, token = m.start(1) + f.start(), folder + name
                if folder:
                    here = posixpath.normpath(posixpath.join(posixpath.dirname(self.path), token))
                    if (not self.exists(here) and not any(x.endswith("/" + token) for x in self.facts.files)
                            and not set(token.split("/")) <= self.facts.tool_words):
                        self.bad(pos, token, "檔案不存在")
                elif name.lower() not in self.facts.basenames and name not in self.facts.tool_words:
                    self.bad(pos, token, "repo、遊戲檔資料夾與工具程式中都沒有這個檔名")

    def resolve_src(self, name: str) -> list[str]:
        return [f for f in self.facts.src_files if f == name or f.endswith("/" + name)]

    def check_line_refs(self) -> None:
        for m in LINE_REF.finditer(self.flat):
            f = m.group("file")
            if self.resolve_src(f) or f in self.facts.files:
                self.bad(m.start(), m.group(0), "正文引用寫「檔案 + 函式名」，行號只寫在核對紀錄")

    # ------------------------------------------------------------ names
    def known(self, name: str) -> bool:
        x = self.facts
        about_tools = self.path.startswith(("tools/", "tests/", "rebuild_info/"))
        return (name in x.ghidra.addresses or name in x.src_identifiers or about_tools and name in x.tool_words
                or any(name in d.split("/") for d in x.dirs) or f"{name}.py" in x.basenames)

    def check_names(self) -> None:
        universe = None
        for m in NAME.finditer(self.text):
            token = m.group(0)
            if self.text[m.end():m.end() + 1] == "." and FILE.match(self.text, m.start()):
                continue                                       # a file name
            if pats := wildcard(token):
                universe = universe or [*self.facts.ghidra.addresses, *self.facts.src_identifiers]
                for p in pats:
                    if not any(fnmatchcase(n, p) for n in universe) and not self.known(p.rstrip("*_")):
                        self.bad(m.start(), token, f"src/ 與 Ghidra 都沒有符合 {p} 的名稱")
            elif not self.known(token):
                self.bad(m.start(), token, "src/ 與 Ghidra 都沒有這個名稱")

    # ------------------------------------------------------------ addresses
    def check_addresses(self) -> None:
        g = self.facts.ghidra
        for m in AT.finditer(self.flat):
            want = g.addresses.get(m.group("name"))
            a = int(m.group("addr"), 16)
            if want and a not in want:
                self.bad(m.start(), f"{m.group('name')} @ {m.group('addr')}",
                         "Ghidra 中這個名稱在 " + "、".join(f"0x{w:X}" for w in sorted(want)))
        for m in (m for rx in (PAREN, SAID_AT, BEFORE) for m in rx.finditer(self.flat)):
            name, a = m.group("name"), int(m.group("addr"), 16)
            want = g.addresses.get(name)
            if not want or a in want or g.in_function(name, a) or g.in_item(name, a):
                continue
            if self.flat[m.start("name"):m.end()].startswith(f"{name}("):
                continue                                       # an argument of a call
            if not name.startswith("fd2_") and g.in_code(a):
                continue                                       # where the data or library function is used
            self.bad(m.start(), f"{name}（{m.group('addr')}）", "位址不在這個函式或資料之內；Ghidra 中它在 "
                     + "、".join(f"0x{w:X}" for w in sorted(want)))
        for m in ANY_AT.finditer(self.flat):
            if not g.in_memory(int(m.group("addr"), 16)):
                self.bad(m.start(), f"@ {m.group('addr')}", "Ghidra 沒有這個位址")
        for m in ADDRESS.finditer(self.flat):
            a = int(m.group("addr"), 16)
            if g.looks_like_address(a) and not g.in_memory(a) and a not in {hi for _, hi in g.blocks}:      # the end of a block is named too
                self.bad(m.start(), m.group(0), "Ghidra 沒有這個位址；不是位址（大小、檔案 offset 等）就寫進引用例外")
        for t in self.doc.tables:
            for n, cells in t.rows:
                self.check_row(n, [c.replace("`", "").replace("**", "").strip() for c in cells])

    def check_row(self, line: int, cells: list[str]) -> None:
        """A table row that has exactly one cell that is a name and one that is an address: they belong together."""
        g = self.facts.ghidra
        names = [c for c in cells if re.fullmatch(r"[A-Za-z_]\w*", c, re.A) and g.addresses.get(c)]
        addrs = [c for c in cells if re.fullmatch(r"0[xX][0-9A-Fa-f]{5,8}", c)]
        if len(names) != 1 or len(addrs) != 1:
            return
        a = int(addrs[0], 16)
        if a not in g.addresses[names[0]] and not g.in_function(names[0], a) and not g.in_item(names[0], a):
            self.bad(self.starts[line - 1], f"{names[0]} | {addrs[0]}", "表格同一列的名稱與位址對不上；Ghidra 中它在 "
                     + "、".join(f"0x{w:X}" for w in sorted(g.addresses[names[0]])))

    # ------------------------------------------------------------ name and file, game files
    def check_name_and_file(self) -> None:
        pairs = [(m.start(), m.group("name"), m.group("file"))
                 for rx in (NAME_IN_FILE, NAME_THEN_FILE, FILE_THEN_NAME) for m in rx.finditer(self.flat)]
        for t in self.doc.tables:                              # a row with one cell that is a name, one that is a file
            for n, cells in t.rows:
                cells = [c.replace("`", "").strip() for c in cells]
                names = [c for c in cells if re.fullmatch(r"(?:fd2|data)_\w+", c, re.A)]
                files = [c for c in cells if re.fullmatch(SRC_PATH, c, re.A)]
                if len(names) == len(files) == 1:
                    pairs.append((self.starts[n - 1], names[0], files[0]))
        for pos, name, file in pairs:
            files = self.resolve_src(file)
            if not files or not re.match(r"(?:fd2|data|crt|MEM|VMM|DLL)_", name) or not self.known(name):
                continue                                   # reported by the other checks, or not a src/ pair
            if not any(name in self.facts.src_defined[f] for f in files):
                where = [f for f, names in self.facts.src_defined.items() if f.endswith(".c") and name in names]
                self.bad(pos, f"{file} {name}",
                         "這個檔案沒有定義它；定義在 " + ("、".join(where) or "（src/ 沒有定義）"))

    def check_data_files(self) -> None:
        games = self.facts.game_files
        for m in OFFSET.finditer(self.flat):
            f = m.group("file").upper()
            if f in games and int(m.group("offset"), 16) >= games[f].stat().st_size:
                self.bad(m.start(), f"{m.group('file')} {m.group('offset')}", f"超出檔案大小 0x{games[f].stat().st_size:X}")
        for m in ENTRY.finditer(self.flat):
            f = m.group("file").upper()
            if f in games and int(m.group("entry"), 0) >= len(self.facts.dat_entries(f)):
                self.bad(m.start(), m.group(0), f"這個檔只有 {len(self.facts.dat_entries(f))} 筆")


def check(path: str, doc: Doc, facts: Facts, skip: set[int] = frozenset()) -> list[tuple[int, str, str]]:
    return Checker(path, doc, facts, set(skip)).run()


def linked_files(path: str, lines: list[str], facts: Facts) -> set[str]:
    """The existing files the Markdown links in these lines point to."""
    c = Checker(path, Doc("\n".join(lines)), facts, set())
    targets = {c.link_target(m.group(3))[0] for m in c.links if not re.match(r"[a-z]+:", m.group(3))}
    return {t for t in targets if c.exists(t)}
