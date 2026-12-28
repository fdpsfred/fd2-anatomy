"""Evidence a judge needs to decide who speaks in one FDTXT.DAT entry. Lists facts, decides nothing.

    python tools/dialog_speakers/evidence.py ENTRY [--out FILE]

Lists the chapter's battle setup (party slots, spawn records in placement order), the units in the
chapter's battle-start save (tests/saves/battle/), and every page with its speaker markers.
FDTXT entry N is loaded together with the FDFIELD.DAT setup of chapter_id N - 1
(fd2_load_chapter_battle_data), so that setup says what the runtime_char slots hold.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from speakers import OPS, REPO, FdtxtArchive, tokenize  # noqa: E402

for _d in ("fd2_play", "shared_cache"):
    sys.path.insert(0, str(HERE.parent / _d))
import gen_scenario  # noqa: E402  (the save cipher)
import shared_cache  # noqa: E402
from dat_header_parser import parse_dat_header  # noqa: E402
from fdfield_char_spawn_decoder import decode_record  # noqa: E402
from fdtxt_parser import glyphs  # noqa: E402

TEAMS = {0: "敵", 1: "友軍", 2: "玩家"}
UNIT = 0x50
SAVE_ROSTER, SAVE_UNITS, SAVE_UNIT_COUNT, SAVE_ROSTER_COUNT = 0x8A3, 0x12A3, 0x30C4, 0x30CC


def text_of(tokens) -> str:
    return "".join(glyphs().get(t.value, f"〈{t.value:04X}〉") if t.name == "GLYPH" else
                   "[EMBED_NUMBER]" if t.name == "EMBED_NUMBER" else "/" for t in tokens
                   if t.name in ("GLYPH", "EMBED_NUMBER", "LINE_ADVANCE", "PAGE_BREAK"))


def name_of(archive: FdtxtArchive, char_id: int) -> str:
    """The name-table page of a char_id: page char_id + 1 of entry 0."""
    return text_of(tokenize(archive.page_bytes(0, char_id + 1))).strip("/") or "（空白）"


def setup_lines(archive: FdtxtArchive, chapter_id: int) -> list[str]:
    path = shared_cache.game_dir() / "FDFIELD.DAT"
    e = parse_dat_header(path)["entries"][chapter_id * 3 + 1]
    s = path.read_bytes()[e["start"]:e["end"]]
    party, count = s[1], s[2]
    out = [f"隊伍欄位數 party_slot_count = {party}{f"（欄位 0x00～0x{party - 1:02X}）" if party else ""}；出場紀錄 {count} 筆",
           "出場紀錄（同一群組依紀錄順序放進陣列尾端；群組 0 在載入時就放）："]
    slot = party
    for i in range(count):
        r = decode_record(s, i)
        where = ""
        if r["spawn_group"] == 0:
            where, slot = f"  → 欄位 0x{slot:02X}", slot + 1
        out.append(f"  紀錄 {i:2d} 群組 {r['spawn_group']:3d} {TEAMS.get(r['team'], r['team'])} 0x{r['char_id']:02X} "
                   f"{name_of(archive, r['char_id'])} LV{r['level']}{where}")
    out.append(f"群組 0 放完後單位數 0x{slot:02X}；之後的群組依實際呼叫 fd2_place_spawn_group_and_dump_tmp "
               "的順序接在後面")
    return out


def save_lines(archive: FdtxtArchive, chapter_no: int) -> list[str]:
    path = REPO / "tests" / "saves" / "battle" / f"ch{chapter_no:02d}.sav"
    if not path.exists():
        return ["沒有這一章的戰場存檔"]
    plain = gen_scenario.crypt(path.read_bytes())
    out = [f"{path.relative_to(REPO).as_posix()}（第 1 回合開始時的 runtime_char）："]
    for base, n in ((SAVE_UNITS, plain[SAVE_UNIT_COUNT]), (SAVE_ROSTER, plain[SAVE_ROSTER_COUNT])):
        out.append("  戰場單位：" if base == SAVE_UNITS else "  隊伍名冊：")
        for i in range(n):
            u = plain[base + i * UNIT:][:UNIT]
            out.append(f"    0x{i:02X} {TEAMS.get(u[6], u[6])} char_id 0x{u[8]:02X} {name_of(archive, u[8])} "
                       f"form_id 0x{u[7]:02X} 位置 ({u[0]},{u[1]}) flags 0x{u[5]:02X}")
    return out


def page_lines(archive: FdtxtArchive, entry: int) -> list[str]:
    out = []
    for page in range(archive.page_count(entry)):
        out.append(f"--- 第 {page} 頁")
        n, speech = 0, []
        for t in tokenize(archive.page_bytes(entry, page)):
            if t.name in OPS:
                if speech:
                    out.append("    " + text_of(speech))
                n, speech = n + 1, []
                named = f" {name_of(archive, t.args[0])}" if t.name.endswith("_BY_CHAR_ID") else ""
                out.append(f"  標記 {n}：{OPS[t.name]} 0x{t.args[0]:02X}{named}")
            else:
                speech.append(t)
        out.append("    " + text_of(speech))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("entry", type=int)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    archive = FdtxtArchive.from_default()
    if not 1 <= args.entry < archive.entry_count:
        ap.error("筆號從 1 起；第 0 筆是全域文字，不屬於任何一章")
    lines = [f"FDTXT.DAT 第 {args.entry} 筆，chapter_id 0x{args.entry - 1:02X}"]
    lines += setup_lines(archive, args.entry - 1) + save_lines(archive, args.entry)
    lines += page_lines(archive, args.entry)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
