"""Who speaks at each speaker marker of FDTXT.DAT, read from the judges' records.

The records are rebuild_info/records/dialog_speakers/ (format in rebuild_info/records/_index.md).
This module only looks names up and checks that every marker is covered; it never decides one.

    python tools/dialog_speakers/speakers.py [--entry N ...]      roll call; exit 1 on any problem
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "decoders"))
from fdtxt_parser import OPCODES, FdtxtArchive, tokenize  # noqa: E402

RECORDS = REPO / "rebuild_info" / "records" / "dialog_speakers"
STATUSES = ("確定", "待確認")
CHAR_COLUMNS = ["char_id", "name", "status", "picture", "basis", "judge", "note"]
PLACE_COLUMNS = ["entry", "page", "n", "op", "operand", "name", "status", "basis", "judge", "note"]
ENTRY_COLUMNS = ["entry", "by_char_id", "by_slot", "judge", "note"]
OPS = {
    "PORTRAIT_LEFT_BY_ID": "TOP_BY_CHAR_ID",
    "PORTRAIT_RIGHT_BY_ID": "BOTTOM_BY_CHAR_ID",
    "PORTRAIT_LEFT_BY_CHAR": "TOP_BY_SLOT",
    "PORTRAIT_RIGHT_BY_CHAR": "BOTTOM_BY_SLOT",
}
CONTROLS = {name for name, _ in OPCODES.values()}
HEX2 = re.compile(r"0x[0-9A-F]{2}")


class RecordError(Exception):
    """The records do not say who speaks here, or contradict the game file."""


@dataclass(frozen=True)
class Marker:
    entry: int
    page: int
    n: int              # counted from 1 within the page
    op: str
    operand: int

    @property
    def key(self) -> tuple[int, int, int]:
        return self.entry, self.page, self.n

    @property
    def by_slot(self) -> bool:
        return self.op.endswith("_BY_SLOT")

    def __str__(self) -> str:
        return f"第 {self.entry} 筆第 {self.page} 頁第 {self.n} 個標記（{self.op} 0x{self.operand:02X}）"


def page_markers(archive: FdtxtArchive, entry: int, page: int) -> list[Marker]:
    found = [t for t in tokenize(archive.page_bytes(entry, page)) if t.name in OPS]
    return [Marker(entry, page, n, OPS[t.name], t.args[0]) for n, t in enumerate(found, 1)]


def entry_markers(archive: FdtxtArchive, entry: int) -> list[Marker]:
    return [m for p in range(archive.page_count(entry)) for m in page_markers(archive, entry, p)]


def rows(path: Path, columns: list[str]) -> list[tuple[int, dict[str, str]]]:
    with open(path, encoding="utf-8", newline="") as f:
        table = list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    if not table or table[0] != columns:
        raise RecordError(f"{path.name}: 第一行要是欄名 {' '.join(columns)}")
    out = []
    for line, cells in enumerate(table[1:], 2):
        if len(cells) != len(columns):
            raise RecordError(f"{path.name}:{line}: 有 {len(cells)} 欄，應該是 {len(columns)} 欄")
        out.append((line, dict(zip(columns, cells))))
    return out


def row_problems(row: dict[str, str]) -> list[str]:
    bad = []
    if not row["name"] or re.search(r"[\[\]\s]|0x|\d", row["name"]):
        bad.append(f"名稱 {row['name']!r} 不能是空的，也不能有方括號、空白或編號")
    if row["name"] in CONTROLS:
        bad.append(f"名稱 {row['name']!r} 和控制碼同名")
    if row["status"] not in STATUSES:
        bad.append(f"status 要是 {'、'.join(STATUSES)}")
    if not row["basis"]:
        bad.append("沒有寫依據")
    if row["judge"] in ("", "script"):
        bad.append("判斷者不能是空的或 script")
    if row["status"] == "待確認" and not row["note"]:
        bad.append("待確認的要在 note 寫原因")
    return bad


class Speakers:
    """The records under one folder. `problems` lists everything wrong with them."""

    def __init__(self, archive: FdtxtArchive, records: Path = RECORDS):
        self.archive, self.records = archive, records
        self.problems: list[str] = []
        self.chars: dict[int, str] = {}
        self.places: dict[tuple[int, int, int], str] = {}
        self.read_through: set[int] = set()     # entries a judge has read whole
        self._read_chars()
        for path in sorted(records.glob("entry_*.tsv")):
            self._read_places(path)
        self._read_entries()

    def _read_chars(self) -> None:
        path = self.records / "characters.tsv"
        for line, row in rows(path, CHAR_COLUMNS):
            bad = row_problems(row)
            if not HEX2.fullmatch(row["char_id"]):
                bad.append(f"char_id {row['char_id']!r} 要寫成 0xNN")
            elif int(row["char_id"], 16) in self.chars:
                bad.append(f"{row['char_id']} 出現兩次")
            else:
                self.chars[int(row["char_id"], 16)] = row["name"]
            if not row["picture"]:
                bad.append("picture 沒有寫看到的頭像")
            self.problems += [f"{path.name}:{line}: {b}" for b in bad]

    def _read_places(self, path: Path) -> None:
        number = path.stem[len("entry_"):]
        if not re.fullmatch(r"\d\d", number) or int(number) >= self.archive.entry_count:
            self.problems.append(f"{path.name}: 檔名不是 entry_NN.tsv")
            return
        entry = int(number)
        real = {m.key: m for m in entry_markers(self.archive, entry)}
        for line, row in rows(path, PLACE_COLUMNS):
            bad = row_problems(row)
            try:
                key = tuple(int(row[c]) for c in ("entry", "page", "n"))
            except ValueError:
                key = None
            m = real.get(key)
            if m is None:
                bad.append("遊戲檔的這一筆沒有這個標記")
            elif (row["op"], row["operand"]) != (m.op, f"0x{m.operand:02X}"):
                bad.append(f"遊戲檔是 {m.op} 0x{m.operand:02X}")
            elif key in self.places:
                bad.append("同一個標記出現兩次")
            elif not m.by_slot and row["status"] == "確定" and self.chars.get(m.operand) == row["name"]:
                bad.append("說話者與對照表相同，不必另寫一列")
            else:
                self.places[key] = row["name"]
            self.problems += [f"{path.name}:{line}: {b}" for b in bad]

    def _read_entries(self) -> None:
        """entries.tsv: which entries a judge has read through, and how many markers that was."""
        path = self.records / "entries.tsv"
        for line, row in rows(path, ENTRY_COLUMNS):
            where = f"{path.name}:{line}"
            entry = int(row["entry"]) if row["entry"].isdigit() else -1
            if not 0 <= entry < self.archive.entry_count or entry in self.read_through:
                self.problems.append(f"{where}: 筆號 {row['entry']!r} 不存在或出現兩次")
                continue
            self.read_through.add(entry)
            real = entry_markers(self.archive, entry)
            slots = sum(m.by_slot for m in real)
            if (row["by_char_id"], row["by_slot"]) != (str(len(real) - slots), str(slots)):
                self.problems.append(f"{where}: 遊戲檔有 {len(real) - slots} 個角色編號標記、{slots} 個欄位標記")
            if row["judge"] in ("", "script"):
                self.problems.append(f"{where}: 判斷者不能是空的或 script")

    def name(self, marker: Marker) -> str:
        """The place's own row first; a marker by char_id falls back to the character table."""
        found = self.places.get(marker.key)
        if found is None and not marker.by_slot:
            found = self.chars.get(marker.operand)
        if found is None:
            raise RecordError(f"{marker} 沒有紀錄")
        return found

    def missing(self, entries) -> list[str]:
        out = []
        for entry in entries:
            if entry not in self.read_through and entry_markers(self.archive, entry):
                out.append(f"第 {entry} 筆沒有列在 entries.tsv：還沒有判斷者讀過整筆")
            for m in entry_markers(self.archive, entry):
                try:
                    self.name(m)
                except RecordError as e:
                    out.append(str(e))
        return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="說話者紀錄的點名")
    ap.add_argument("--entry", type=int, action="append", help="只檢查這幾筆有沒有缺漏（預設全部）")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    archive = FdtxtArchive.from_default()
    entries = args.entry or range(archive.entry_count)
    if bad := [e for e in entries if not 0 <= e < archive.entry_count]:
        ap.error(f"沒有第 {bad[0]} 筆")
    try:
        s = Speakers(archive)
    except (RecordError, UnicodeDecodeError, OSError) as e:
        print(f"FAIL {e}")
        return 1
    problems = s.problems + s.missing(entries)
    for p in problems:
        print(f"FAIL {p}")
    total = sum(len(entry_markers(archive, e)) for e in entries)
    print(f"{total} 個標記，{len(problems)} 個問題")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
