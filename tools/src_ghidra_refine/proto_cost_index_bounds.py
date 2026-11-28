"""地形消耗列索引的值域檢查（第 05 張重做第 1 項的證據）。

尋路與洪水填充每走一格，用「地圖格屬性字 & 0x3FF」查主表（每筆 4 byte），
取主表該筆的 byte 1 當索引，去查 20 byte 的職業消耗列。這支腳本只讀真實遊戲檔，
列出每一章實際用到的主表索引與消耗列索引的範圍，不做任何判斷。

資源編號規則取自原版 asm（fd2_load_chapter_battle_data 0x108C9..0x1096F、
fd2_chapter_23_end 0x24A3E..0x24A87）：
  地圖     = FDFIELD.DAT[3*ch]      （word 寬 @+0、word 高 @+2，之後每格 4 byte）
  圖塊集號 = FDFIELD.DAT[3*ch+1] 的 byte 0
  主表     = FDSHAP.DAT[2*圖塊集號+1]
  第 23 章結束另外直接載入 FDSHAP.DAT[0x2F]（地圖 FDFIELD.DAT[0x45]）。
格屬性字位置取自 fd2_flood_fill_neighbor_step 0x4E170（[EBX-3]，EBX = 地圖 + 4*格 + 7）。
主表索引用法取自 0x4E170..0x4E182（AND AH,3 / SHL AX,2 / +1）。

用法：python tools/src_ghidra_refine/proto_cost_index_bounds.py [遊戲目錄]
輸出：workspace/src_ghidra_refine/cost_index_bounds.tsv，摘要印到 stdout。
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "decoders"))
from dat_header_parser import parse_dat_header, read_dat_entry  # noqa: E402

OUT = REPO / "workspace" / "src_ghidra_refine" / "cost_index_bounds.tsv"


def table_cost_indices(table: bytes) -> list[int]:
    if len(table) % 4:
        raise ValueError(f"主表長度 {len(table)} 不是 4 的倍數")
    return [table[4 * i + 1] for i in range(len(table) // 4)]


def map_attr_indices(m: bytes) -> tuple[int, int, list[int]]:
    w, h = struct.unpack_from("<hh", m, 0)
    need = 4 + 4 * w * h
    if len(m) < need:
        raise ValueError(f"地圖 {w}x{h} 需要 {need} byte，實際 {len(m)}")
    idx = [struct.unpack_from("<H", m, 4 + 4 * i)[0] & 0x3FF for i in range(w * h)]
    return w, h, idx


def main() -> int:
    game = Path(sys.argv[1]) if len(sys.argv) > 1 else shared_cache.game_dir()
    field = game / "FDFIELD.DAT"
    shap = game / "FDSHAP.DAT"
    n_field = len(parse_dat_header(field)["entries"])
    n_shap = len(parse_dat_header(shap)["entries"])

    # (說明, 地圖資源號, 主表資源號)
    cases = []
    for ch in range(n_field // 3):
        info = read_dat_entry(field, 3 * ch + 1)
        if not info:
            continue
        tileset = info[0]
        cases.append((f"ch_slot{ch}", 3 * ch, 2 * tileset + 1))
    cases.append(("chapter_23_end", 0x45, 0x2F))

    rows = ["case\tmap_res\tw\th\ttable_res\ttable_entries\tmax_attr_used"
            "\tattr_out_of_table\tmax_costidx_used\tmax_costidx_table"]
    worst_used = 0
    worst_table = 0
    oob_total = 0
    for name, map_res, tab_res in cases:
        if map_res >= n_field or tab_res >= n_shap:
            rows.append(f"{name}\t{map_res}\t-\t-\t{tab_res}\t-\t-\t-\t-\t資源號超出檔案")
            continue
        m = read_dat_entry(field, map_res)
        t = read_dat_entry(shap, tab_res)
        try:
            w, h, attrs = map_attr_indices(m)
            cidx = table_cost_indices(t)
        except ValueError as e:
            rows.append(f"{name}\t{map_res}\t-\t-\t{tab_res}\t-\t-\t-\t-\t{e}")
            continue
        oob = sum(1 for a in attrs if a >= len(cidx))
        used = [cidx[a] for a in attrs if a < len(cidx)]
        mu = max(used) if used else -1
        mt = max(cidx)
        worst_used = max(worst_used, mu)
        worst_table = max(worst_table, mt)
        oob_total += oob
        rows.append(f"{name}\t{map_res}\t{w}\t{h}\t{tab_res}\t{len(cidx)}"
                    f"\t{max(attrs)}\t{oob}\t{mu}\t{mt}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("\n".join(rows))
    print(f"\n案例 {len(cases)}；地圖用到的最大消耗列索引 {worst_used}；"
          f"主表全部筆的最大消耗列索引 {worst_table}；超出主表的格 {oob_total}")
    print(f"-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
