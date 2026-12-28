"""Format per-chapter 商店 markdown for chapters/chapter_NN.md from the shop lists of
data_fd2_chapter_town_metadata_table (chapter_town_metadata_entry in src/include/table.h);
data_fd2_chapter_no_town_flag_table says which chapters have no town.

Both tables are read from the original FD2.LE; item names are the pages of FDTXT.DAT entry 0.
Which entry belongs to which chapter, and the hidden hotkey of the mystery shop, are explained in
assets/tables/chapter_town_metadata.md.

CLI:
    python tools/kb_overhaul/gen_ch_shops.py --check
    python tools/kb_overhaul/gen_ch_shops.py --chapter 5
    python tools/kb_overhaul/gen_ch_shops.py --all --write
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
OUT_DIR = REPO_ROOT / "workspace" / "kb_overhaul" / "shops"

sys.path[:0] = [str(HERE), str(HERE.parent / "fd2_play")]
import expect  # noqa: E402  (FD2.LE vaddr -> bytes)
import gen_ch_section3 as s3  # noqa: E402  (item names)

TOWN_METADATA_TABLE = 0x6238D
NO_TOWN_FLAG_TABLE = 0x526B9
ENTRY_STRIDE = 31
WEAPONS_OFF, WEAPONS_N = 3, 12
ITEMS_OFF, ITEMS_N = 15, 8
MYSTERY_OFF, MYSTERY_N = 23, 8

OPTIONS = ("酒店", "武器店", "出口", "道具店", "教會")        # the town menu, by cursor value


def hotkey_text(entry: bytes) -> str:
    """The key of the mystery shop: BIOS scan codes 0x54.. are F1-F10 with Shift, Ctrl, then Alt."""
    modifier, key = divmod(entry[2] - 0x54, 10)
    return f"游標停在{OPTIONS[entry[1]]}時按 {('Shift', 'Ctrl', 'Alt')[modifier]}+F{key + 1}"


def items_text(entry: bytes, off: int, n: int, names: dict[int, str]) -> str:
    return "、".join(f"{names[b]} (0x{b:02X})" for b in entry[off:off + n] if b != 0xFF)


def chapter_section(n: int) -> str:
    """The 商店 section of chapter n (1-30)."""
    image = expect.LEImage(expect.LE_FILE)
    if n == 1 or image.u8(NO_TOWN_FLAG_TABLE + n - 1):
        return "## 商店\n\n本章出戰前沒有城鎮，沒有商店。"
    idx = n - 2
    entry = image.read(TOWN_METADATA_TABLE + idx * ENTRY_STRIDE, ENTRY_STRIDE)
    names = s3.load_item_names()
    return "\n".join([
        "## 商店", "",
        f"出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 {idx} 筆）：", "",
        f"- **武器店**：{items_text(entry, WEAPONS_OFF, WEAPONS_N, names)}",
        f"- **道具店**：{items_text(entry, ITEMS_OFF, ITEMS_N, names)}",
        f"- **神秘商店**（{hotkey_text(entry)}）：{items_text(entry, MYSTERY_OFF, MYSTERY_N, names)}"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true", help="only see that every section can be made")
    ap.add_argument("--write", action="store_true")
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
