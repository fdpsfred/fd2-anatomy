"""Format per-chapter section-3 markdown (敵人配置 / 寶物) for chapters/chapter_NN.md,
from the encounter JSON of gen_ch_encounters.py (workspace/kb_overhaul/encounters/chNN.json) and
the enemy / item / character names of FDTXT.DAT entry 0 (tools/proper_noun_inventory/extract_names.py).

Any enemy index or item id with a blank name page is reported to stderr. Run --check first.

CLI:
    python tools/kb_overhaul/gen_ch_section3.py --check          # coverage report
    python tools/kb_overhaul/gen_ch_section3.py --chapter 5      # print blocks
    python tools/kb_overhaul/gen_ch_section3.py --all --write    # write md blocks
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proper_noun_inventory"))
import extract_names  # noqa: E402  (the name tables of FDTXT.DAT)

REPO_ROOT = Path(__file__).resolve().parents[2]
ENC_DIR = REPO_ROOT / "workspace" / "kb_overhaul" / "encounters"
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


def enemy_label(idx: int, enemy_names: dict[int, str]) -> tuple[str, bool]:
    name = enemy_names.get(idx)
    if name is None:
        return f"enemy_data[{idx}]（未命名）", False
    return f"{name}", True


def item_label(item_id: int, item_names: dict[int, str]) -> tuple[str, bool]:
    name = item_names.get(item_id)
    if name is None:
        return f"item 0x{item_id:02X}（未命名）", False
    return f"{name} (0x{item_id:02X})", True


def fmt_chapter(d: dict, enemy_names, item_names, char_names,
                missing: dict) -> str:
    n = d["chapter_n"]
    lines: list[str] = []
    # --- 敵人配置 ---
    lines.append("## 敵人配置")
    lines.append("")
    reserved = d["reserved_record_count"]
    note = (f"本章 FDFIELD entry {d['fdfield_idx']} 共 {d['spawning_record_count']} "
            f"個會生成的 spawn 記錄")
    if reserved:
        note += f"（另有 {reserved} 筆出場群組 0xFF 的紀錄不生成）"
    note += "。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。"
    lines.append(note)
    lines.append("")
    lines.append("| enemy_data | 敵人 | 等級 | 數量 | AI |")
    lines.append("|---|---|---|---|---|")
    for u in d["enemy_units"]:
        if u["enemy_data_idx"] is not None:
            lbl, ok = enemy_label(u["enemy_data_idx"], enemy_names)
            idx_s = str(u["enemy_data_idx"])
            if not ok:
                missing["enemy"].add(u["enemy_data_idx"])
        else:
            cid = u["player_char_id"]
            cname = char_names.get(cid, f"char 0x{cid:02X}")
            lbl = f"{cname}（玩家職模板）"
            idx_s = f"char 0x{cid:02X}"
        ai = " / ".join(u["ai_classes"])
        lines.append(f"| {idx_s} | {lbl} | LV{u['level']} | ×{u['count']} | {ai} |")
    if d["npc_units"]:
        lines.append("")
        lines.append("友軍 NPC（team 1，戰場自走）：")
        lines.append("")
        lines.append("| enemy_data | 單位 | 等級 | 數量 |")
        lines.append("|---|---|---|---|")
        for u in d["npc_units"]:
            if u["enemy_data_idx"] is not None:
                lbl, ok = enemy_label(u["enemy_data_idx"], enemy_names)
                idx_s = str(u["enemy_data_idx"])
                if not ok:
                    missing["enemy"].add(u["enemy_data_idx"])
            else:
                cid = u["player_char_id"]
                lbl = char_names.get(cid, f"char 0x{cid:02X}")
                idx_s = f"char 0x{cid:02X}"
            lines.append(f"| {idx_s} | {lbl} | LV{u['level']} | ×{u['count']} |")

    # --- 寶物 ---
    lines.append("")
    lines.append("## 寶物")
    lines.append("")
    items = [t for t in d["map_treasures"] if t["type"] == "item"]
    golds = [t for t in d["map_treasures"] if t["type"] == "gold"]
    decoys = [t for t in d["map_treasures"] if t["type"] == "gold_decoy"]
    if not (items or golds):
        lines.append("本章 tile_pickup 表無道具 / 金錢寶物。")
    else:
        lines.append("地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：")
        lines.append("")
        if items:
            labs = []
            for t in items:
                lbl, ok = item_label(t["item_id"], item_names)
                if not ok:
                    missing["item"].add(t["item_id"])
                labs.append(lbl)
            lines.append(f"- 道具：{'、'.join(labs)}")
        if golds:
            lines.append(f"- 金錢：{'、'.join(str(t['gold']) for t in golds)}")
    if decoys:
        lines.append(f"- 空寶箱（0 金錢誘餌）×{len(decoys)}")
    if d["map_events"]:
        ev = "、".join(f"tile[{e['tile_event_id']}]" for e in d["map_events"])
        lines.append("")
        lines.append(f"（tile_pickup 另有 {len(d['map_events'])} 筆 kind≥2 = 劇情事件觸發點"
                     f"（{ev}），非寶物，見 §FDFIELD event script。）")
    drops_item = [dr for dr in d["enemy_drops"] if dr["type"] == "item"]
    drops_gold = [dr for dr in d["enemy_drops"] if dr["type"] == "gold"]
    if drops_item or drops_gold:
        lines.append("")
        lines.append("敵人掉落（擊殺帶有掉落的敵人可得）：")
        lines.append("")
        if drops_item:
            ids = sorted({dr["item_id"] for dr in drops_item})
            labs = []
            for i in ids:
                lbl, ok = item_label(i, item_names)
                if not ok:
                    missing["item"].add(i)
                labs.append(lbl)
            lines.append(f"- 道具：{'、'.join(labs)}")
        if drops_gold:
            amts = sorted({dr["gold"] for dr in drops_gold})
            lines.append(f"- 金錢：{'、'.join(str(a) for a in amts)}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true", help="coverage report only")
    ap.add_argument("--write", action="store_true", help="write per-chapter md")
    args = ap.parse_args()

    enemy_names = load_enemy_names()
    item_names = load_item_names()
    char_names = load_char_names()
    sys.stderr.write(f"# name maps: {len(enemy_names)} enemy, {len(item_names)} item, "
                     f"{len(char_names)} char\n")

    chapters = ([args.chapter] if args.chapter else list(range(1, 31)))
    missing = {"enemy": set(), "item": set()}
    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
    for nn in chapters:
        d = json.loads((ENC_DIR / f"ch{nn:02d}.json").read_text(encoding="utf-8"))
        block = fmt_chapter(d, enemy_names, item_names, char_names, missing)
        if args.write:
            (OUT_DIR / f"ch{nn:02d}.md").write_text(block + "\n", encoding="utf-8")
        elif not args.check:
            print(f"===== chapter {nn} =====")
            print(block)
            print()
    if missing["enemy"] or missing["item"]:
        sys.stderr.write(f"# UNMAPPED enemy idx: {sorted(missing['enemy'])}\n")
        sys.stderr.write(f"# UNMAPPED item id: {sorted(hex(i) for i in missing['item'])}\n")
    else:
        sys.stderr.write("# coverage OK: every referenced enemy idx + item id has a name\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
