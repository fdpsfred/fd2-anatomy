"""What the knowledge base is checked against: Ghidra, src/, the tracked files and the game files.

Everything is read when the tool runs: Ghidra through a fresh export of its state
(tools/ghidra_snapshot/ExportGhidraSnapshot.java and tools/worklist/BodyRanges.java, about 3 s),
table bytes from FD2.LE, the rest from the checkout. No address, size or count of the program is written in this tool.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from functools import cached_property, lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for _d in ("ghidra_slot", "shared_cache", "asm_align", "decoders"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import dat_header_parser  # noqa: E402
import ghidra_slot  # noqa: E402
import shared_cache  # noqa: E402

GHIDRA = "http://127.0.0.1:8089"
PROGRAM = "FD2.LE"
EXPORTER = REPO / "tools" / "ghidra_snapshot" / "ExportGhidraSnapshot.java"
BODY_RANGES = REPO / "tools" / "worklist" / "BodyRanges.java"
OUT = REPO / "workspace" / "kb_rollcall"

COMMENT_OR_LITERAL = re.compile(r"/\*.*?\*/|//[^\n]*|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'", re.S)
C_FUNCTION = re.compile(r"^[A-Za-z_][\w \t*]*?\b(\w+)[ \t]*\((?:[^(){};]|\((?:[^(){};]|\([^(){};]*\))*\))*\)\s*\{", re.M)
C_DATA = re.compile(r"^(?!(?:extern|typedef|return)\b)[A-Za-z_][\w \t*(]*?[ \t*(](\w+)[ \t]*(?:\[[^\]\n]*\][ \t]*)*"
                    r"(?:\)[ \t]*\([^()\n]*\))?[ \t]*[=;]", re.M)
C_POINTER_TABLE = re.compile(r"^(?!extern\b|typedef\b)[A-Za-z_][\w \t*]*\(\*[ \t]*(?:const[ \t]+)?(\w+)(?:\[[^\]\n]*\])+\)[ \t]*\(", re.M)
IDENT = re.compile(r"[A-Za-z_]\w*", re.A)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8")


def code_only(text: str) -> str:
    """C text without comments, strings and character literals; line numbers are kept."""
    return COMMENT_OR_LITERAL.sub(lambda m: " " + "\n" * m.group(0).count("\n"), text)


def run_script(script: Path, args: str, written: Path) -> None:
    """Run a read-only Ghidra script that writes the file `written`."""
    body = json.dumps({"script_name": script.as_posix(), "args": args}).encode("utf-8")
    req = urllib.request.Request(f"{GHIDRA}/run_ghidra_script?" + urllib.parse.urlencode({"program": PROGRAM}),
                                 data=body, headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("kb_rollcall"), urllib.request.urlopen(req, timeout=300) as r:
        console = json.loads(r.read().decode("utf-8"))
    text = console.get("console_output", console.get("error", ""))
    if not written.is_file() or not re.search(r"^Program: FD2\.LE\r?$", text, re.M):
        raise SystemExit(f"Ghidra 匯出失敗：{text[-1000:]}")


def export_ghidra(dst: Path) -> None:
    """The current state of FD2.LE in Ghidra as text (read-only): the snapshot, and the ranges of every body."""
    with ghidra_slot.slot("kb_rollcall"):                  # both from one state, no other tool in between
        run_script(EXPORTER, dst.as_posix(), dst / "program.txt")
        run_script(BODY_RANGES, f"{(dst / 'bodies.tsv').as_posix()} all", dst / "bodies.tsv")


class Ghidra:
    """Functions, labels, data items, types and memory blocks of the export."""

    def __init__(self, folder: Path):
        self.blocks: list[tuple[int, int]] = []       # half-open
        self.functions: dict[str, set[tuple[int, int]]] = {}     # name -> (entry, bytes of the whole body)
        self.bodies: dict[str, list[tuple[int, int]]] = {}       # name -> the ranges of the body, half-open
        self.addresses: dict[str, set[int]] = {}
        self.items: dict[int, tuple[int, str, str]] = {}
        self.types: dict[str, dict] = {}
        for l in self._rows(folder / "program.txt"):
            if m := re.match(r"block \S+ \| ([0-9a-f]{8})-([0-9a-f]{8}) ", l):
                self.blocks.append((int(m.group(1), 16), int(m.group(2), 16) + 1))
            elif m := re.match(r"executableMD5 = (\w+)", l):
                self.md5 = m.group(1)
        for l in self._rows(folder / "functions.txt"):
            if re.match(r"[0-9a-f]{8} \|", l):
                c = [x.strip() for x in l.split(" | ")]
                name = re.search(r"([\w.$?@]+)\(", c[-1], re.A).group(1)
                self.functions.setdefault(name, set()).add((int(c[0], 16), int(c[1], 16)))
                self.addresses.setdefault(name, set()).add(int(c[0], 16))
        for l in self._rows(folder / "bodies.tsv")[1:]:
            name, _, first, last = l.split("\t")
            self.bodies.setdefault(name, []).append((int(first, 16), int(last, 16) + 1))
        for l in self._rows(folder / "labels.txt"):
            c = [x.strip() for x in l.split(" | ")]
            if re.fullmatch(r"[0-9a-f]{8}", c[0]):
                self.addresses.setdefault(c[-1].split("::")[-1], set()).add(int(c[0], 16))
            else:
                self.addresses.setdefault(c[-1].split("::")[-1], set())
        for l in self._rows(folder / "data.txt"):
            c = [x.strip() for x in l.split(" | ")]
            if re.fullmatch(r"[0-9a-f]{8}", c[0]):
                self.items[int(c[0], 16)] = (int(c[1], 16), c[2], c[3])
        cur = None
        for l in self._rows(folder / "data_types.txt"):
            if m := re.match(r"(\w+) (/\S+)(.*)", l):
                size = re.search(r"size=0x([0-9a-f]+)", m.group(3))
                cur = {"kind": m.group(1), "size": int(size.group(1), 16) if size else 0, "fields": [], "values": {}}
                self.types[m.group(2)] = cur
            elif cur and (m := re.match(r"\s+\+0x([0-9a-f]+) \| 0x([0-9a-f]+)\s*\| ([^|]+) \| (\S+)", l)):
                cur["fields"].append((int(m.group(1), 16), m.group(3).strip(), m.group(4)))
            elif cur and (m := re.match(r"\s+(\w+) = (-?)0x([0-9a-f]+)", l)):
                cur["values"][m.group(1)] = int(m.group(3), 16) * (-1 if m.group(2) else 1)

    @staticmethod
    def _rows(path: Path) -> list[str]:
        return [l for l in path.read_text(encoding="utf-8").split("\n") if l and not l.startswith("#")]

    def in_memory(self, a: int) -> bool:
        return any(lo <= a < hi for lo, hi in self.blocks)

    def in_function(self, name: str, a: int) -> bool:
        return any(lo <= a < hi for lo, hi in self.bodies.get(name, ()))

    def in_code(self, a: int) -> bool:
        return any(lo <= a < hi for v in self.bodies.values() for lo, hi in v)

    def looks_like_address(self, a: int) -> bool:
        """Within the 64 KB pages the objects of the program are linked into."""
        return self.blocks[0][0] <= a <= (self.blocks[-1][1] | 0xFFFF)

    def in_item(self, name: str, a: int) -> bool:
        return any(lo <= a < lo + max(self.items.get(lo, (1,))[0], 1) for lo in self.addresses.get(name, ()))


class Facts:
    """All facts of one run. `ghidra` may be given to share one export between several checks."""

    def __init__(self, out: Path = OUT, ghidra: Ghidra | None = None):
        self.out = out
        self._ghidra = ghidra

    @cached_property
    def ghidra(self) -> Ghidra:
        if self._ghidra:
            return self._ghidra
        dst = self.out / f"ghidra-{os.getpid()}"       # agents run this tool side by side
        shutil.rmtree(dst, ignore_errors=True)
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            export_ghidra(dst)
            return Ghidra(dst)
        finally:
            shutil.rmtree(dst, ignore_errors=True)

    # ------------------------------------------------------------ files
    @cached_property
    def files(self) -> set[str]:
        """Tracked files and new files git does not ignore, that exist."""
        names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
        return {n for n in names if n and (REPO / n).is_file()}

    @cached_property
    def dirs(self) -> set[str]:
        return {p.as_posix() for f in self.files for p in Path(f).parents if p.as_posix() != "."}

    @lru_cache(maxsize=None)
    def is_ignored(self, path: str) -> bool:
        """A build product git ignores (tests/OUT/ ...): it need not be there now."""
        return subprocess.run(["git", "check-ignore", "-q", path], cwd=REPO, capture_output=True).returncode == 0

    @cached_property
    def basenames(self) -> set[str]:
        return {f.rsplit("/", 1)[-1].lower() for f in self.files} | {f.lower() for f in self.game_files}

    @cached_property
    def game_files(self) -> dict[str, Path]:
        """Upper-case name -> path, of the files of the real game folder."""
        return {p.name.upper(): p for p in shared_cache.game_dir().iterdir() if p.is_file()}

    @cached_property
    def tool_code(self) -> str:
        """The code of tools/ and tests/ except this tool's own: what output files and test names come from."""
        own = "tools/kb_rollcall/"
        return "\n".join((REPO / f).read_text(encoding="utf-8", errors="replace") for f in sorted(self.files)
                         if f.startswith(("tools/", "tests/")) and not f.startswith(own)
                         and f.endswith((".py", ".java", ".js", ".bat", ".c", ".h", ".cfg", ".conf")))

    @cached_property
    def tool_words(self) -> set[str]:
        return set(re.findall(r"[\w.-]+", self.tool_code, re.A))

    # ------------------------------------------------------------ src/
    @cached_property
    def src_files(self) -> list[str]:
        return sorted(f for f in self.files if f.startswith("src/") and f.endswith((".c", ".h")))

    @cached_property
    def src_code(self) -> dict[str, str]:
        return {f: code_only((REPO / f).read_text(encoding="utf-8", errors="replace")) for f in self.src_files}

    @cached_property
    def src_identifiers(self) -> set[str]:
        return {w for t in self.src_code.values() for w in IDENT.findall(t)}

    @cached_property
    def src_defined(self) -> dict[str, set[str]]:
        """File -> what it defines: functions and data of a .c, every identifier of a .h."""
        return {f: defined(f, t) for f, t in self.src_code.items()}

    @lru_cache(maxsize=None)
    def at_commit(self, commit: str, path: str) -> str | None:
        r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True)
        return None if r.returncode else r.stdout.decode("utf-8", errors="replace")

    @lru_cache(maxsize=None)
    def deleted_since(self, path: str) -> str | None:
        """The last commit that still has a file or folder the repo no longer has; None when it never had it."""
        r = subprocess.run(["git", "log", "-1", "--format=%P", "--diff-filter=D", "--", path], cwd=REPO,
                           capture_output=True, text=True)
        return r.stdout.split()[0] if r.stdout.split() else None

    @lru_cache(maxsize=None)
    def has_commit(self, commit: str) -> bool:
        return subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], cwd=REPO,
                              capture_output=True).returncode == 0

    # ------------------------------------------------------------ the program and the game files
    @cached_property
    def image(self):
        """FD2.LE as loaded (tools/asm_align/): image.img is indexed by the Ghidra address."""
        import asm_align
        path = self.game_files[PROGRAM]
        if hashlib.md5(path.read_bytes()).hexdigest() != self.ghidra.md5:
            raise SystemExit(f"{path} 不是 Ghidra 載入的那一份 FD2.LE")
        return asm_align.Image(path)

    @lru_cache(maxsize=None)
    def game_bytes(self, name: str) -> bytes:
        return self.game_files[name.upper()].read_bytes()

    @lru_cache(maxsize=None)
    def dat_entries(self, name: str) -> tuple[tuple[int, int], ...]:
        """(start, end) of each entry of an LLLLLL archive."""
        h = dat_header_parser.parse_dat_header(self.game_files[name.upper()])
        return tuple((e["start"], e["end"]) for e in h["entries"])


def definition_lines(path: str, code: str, name: str) -> set[int]:
    """The lines a definition takes up in a .c (to the closing brace or semicolon); in a .h, the lines with the name."""
    line = lambda pos: code.count("\n", 0, pos) + 1  # noqa: E731
    if path.endswith(".h"):
        return {line(m.start()) for m in re.finditer(rf"\b{re.escape(name)}\b", code)}
    out: set[int] = set()
    for rx in (C_FUNCTION, C_DATA, C_POINTER_TABLE):
        for m in rx.finditer(code):
            if m.group(1) == name:
                end = re.compile(r"^\}" if rx is C_FUNCTION else ";", re.M).search(code, m.end() - 1)
                out.update(range(line(m.start()), line(end.start() if end else len(code)) + 1))
    return out


def defined(path: str, code: str) -> set[str]:
    if path.endswith(".h"):
        return set(IDENT.findall(code))
    return set(C_FUNCTION.findall(code)) | set(C_DATA.findall(code)) | set(C_POINTER_TABLE.findall(code))
