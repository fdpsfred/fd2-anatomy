"""Format per-chapter section-3 markdown (敵人配置 / 寶物) for chapters/chapter_NN.md,
from FDFIELD.DAT (gen_ch_encounters.py) and the unit / item / character names of FDTXT.DAT entry 0
(tools/proper_noun_inventory/extract_names.py).

It lists what the data says: the records of each spawn group, the pickups on the map and what each
record drops. When a group is placed, and whether it is placed at all, is in the chapter's functions
and has to be added by whoever writes the chapter.

CLI:
    python tools/kb_overhaul/gen_ch_section3.py --check          # only see that every section can be made
    python tools/kb_overhaul/gen_ch_section3.py --chapter 5      # print blocks
    python tools/kb_overhaul/gen_ch_section3.py --all --write    # write md blocks
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(Path(__file__).resolve().parents[1] / "proper_noun_inventory")]
import extract_names  # noqa: E402  (the name tables of FDTXT.DAT)
import gen_ch_encounters as encounters  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "workspace" / "kb_overhaul" / "section3"

FIRST_UNIT_ID = 0x44            # UNIT_ID_BASE in common.h


def page_names(kind: str) -> dict[int, str]:
    """id -> name of one name table of FDTXT.DAT entry 0; a blank page has no name."""
    pages = extract_names.entry0_pages(extract_names.FDTXT.read_bytes())
    glyphs = extract_names.load_glyphs(extract_names.GLYPHS)
    first, count, first_id = next(t[1:] for t in extract_names.TABLES if t[0] == kind)
    names = {first_id + k: extract_names.decode(pages[first + k], glyphs)[0].strip() for k in range(count)}
    return {i: n for i, n in names.items() if n}


def load_enemy_names() -> dict[int, str]:
    """By enemy_data index, which is the unit id - FIRST_UNIT_ID."""
    return {i - FIRST_UNIT_ID: n for i, n in page_names("unit").items()}


def load_item_names() -> dict[int, str]:
    return page_names("item")


def load_char_names() -> dict[int, str]:
    return page_names("character")


TEAM_TITLES = {0: "敵方", 1: "友軍（由電腦操作）", 2: "我方（由玩家操作）"}


def unit_label(char_id: int) -> str:
    names = load_enemy_names() if char_id >= FIRST_UNIT_ID else load_char_names()
    key = char_id - FIRST_UNIT_ID if char_id >= FIRST_UNIT_ID else char_id
    return f"{names.get(key, '（沒有名稱）')} (0x{char_id:02X})"


def item_label(item_id: int) -> str:
    return f"{load_item_names().get(item_id, '（沒有名稱）')} (0x{item_id:02X})"


def ranges(numbers: list[int]) -> str:
    """[0, 1, 2, 5] -> 0～2、5"""
    runs: list[list[int]] = []
    for n in numbers:
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return "、".join(str(a) if a == b else f"{a}～{b}" for a, b in runs)


def ai_text(raw: int) -> str:
    """The AI class, with its flags apart: 0x42 -> 2 + 0x40"""
    return f"{raw & 0x0F}" + (f" + 0x{raw & 0xF0:02X}" if raw & 0xF0 else "")


def drop_text(d: dict) -> str:
    return {"item": lambda: item_label(d["item_id"]),
            "gold": lambda: f"{d['gold']} 元",
            "event": lambda: f"事件 0x{d['handler_idx']:02X}",
            "dialog": lambda: f"對話第 {d['page']} 頁",
            "invalid": lambda: f"沒有這個種類（0x{d['kind']:02X}），得不到東西"}[d["type"]]()


def chapter_section(n: int) -> str:
    """The 敵人配置 and 寶物 sections of chapter n (1-30)."""
    blob = encounters.fev.FDFIELD.read_bytes()
    d = encounters.chapter_data(blob, encounters.fev.read_offset_table(blob), n)
    lines = ["## 敵人配置", "",
             f"出場紀錄在 FDFIELD.DAT 第 {d['fdfield_idx']} 筆，共 {d['char_spawn_count']} 筆。"]
    if d["reserved_record_indices"]:
        lines[-1] += f"紀錄 {ranges(d['reserved_record_indices'])} 的出場群組是 0xFF，不會出場。"
    for team, title in TEAM_TITLES.items():
        units = [u for u in d["units"] if u["team"] == team]
        if units:
            lines += ["", f"{title}：", "", "| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |", "|---|---|---|---|---|---|"]
            lines += [f"| {u['spawn_group']} | {ranges(u['records'])} | {unit_label(u['char_id'])} "
                      f"| {u['level']} | {u['count']} | {ai_text(u['ai_class_raw'])} |" for u in units]
    lines += ["", "## 寶物", ""]
    if d["map_pickups"]:
        lines += ["| 寶物 | 位置 | 種類 | 內容 |", "|---|---|---|---|"]
        lines += [f"| {t['tile_event_id']} | ({t['x']},{t['y']}) | {t['place']} | {drop_text(t)} |"
                  for t in d["map_pickups"]]
    else:
        lines.append("地圖上沒有寶物。")
    if d["drops"]:
        lines += ["", "擊倒單位：", "", "| 紀錄 | 單位 | 出場群組 | 掉落 |", "|---|---|---|---|"]
        lines += [f"| {r['idx']} | {unit_label(r['char_id'])} | {r['spawn_group']} | {drop_text(r)} |"
                  for r in d["drops"]]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true", help="only see that every section can be made")
    ap.add_argument("--write", action="store_true", help="write per-chapter md")
    args = ap.parse_args()
    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
    for n in ([args.chapter] if args.chapter else range(1, 31)):
        block = chapter_section(n)
        if args.write:
            (OUT_DIR / f"ch{n:02d}.md").write_text(block + "\n", encoding="utf-8")
        elif not args.check:
            print(f"===== chapter {n} =====\n{block}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
