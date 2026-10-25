"""Compare the knowledge-base name lists against the game's own name tables.

Input: workspace/proper_noun_inventory/names.json (from extract_names.py).
Parses the id -> name tables in assets/{characters,enemies,items,spells,
jobs,races}.md and reports every row whose name differs from FDTXT entry 0,
plus ids missing on either side. Output: workspace/proper_noun_inventory/
kb_compare.json and a summary on stdout.

The enemy table in assets/enemies.md is keyed by address; its base address
is passed on the command line (--enemy-base, read from Ghidra symbol
data_fd2_battle_enemy_data_table) so the script never trusts the KB for it.
Enemy entry size 10 is the size of Ghidra data type `enemy_entry`; unit
char_id = 0x44 + enemy_id is the enemy branch of
fd2_init_runtime_char_for_battle (char_id >= 0x44). Every KB row address is
re-checked against that stride.
"""
import argparse
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "proper_noun_inventory"
ENEMY_ENTRY_SIZE = 10        # Ghidra get_type_size("enemy_entry")
FIRST_UNIT_CHAR_ID = 0x44


def rows(md, section=None):
    text = (REPO / md).read_text(encoding="utf-8")
    if section:
        start = text.index(section)
        nxt = text.find("\n## ", start + 1)
        text = text[start:nxt if nxt > 0 else None]
    for line in text.splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            yield [c.strip() for c in line.strip().strip("|").split("|")]


def clean(name):
    # drop "(0x0A)" id hints and "(Lan)" style annotations
    return re.sub(r"\s*[（(][^）)]*[）)]", "", name).strip()


def kb_tables(enemy_base):
    t = {}
    t["character"] = {int(r[0]): clean(r[1]) for r in rows(
        "assets/characters.md", "## 角色列表") if r[0].isdigit()}
    t["item"] = {int(r[0], 16): clean(r[1]) for r in rows(
        "assets/items.md", "## 完整裝備一覽") if re.fullmatch(r"[0-9A-F]{2}", r[0])}
    t["spell"] = {int(r[0], 16): clean(r[1]) for r in rows(
        "assets/spells.md", "## 法術 ID 對照") if r[0].startswith("0x")}
    t["job"] = {int(r[0], 16): clean(r[1]) for r in rows(
        "assets/jobs.md", "## 職業列表") if r[0].startswith("0x")}
    t["race"] = {int(r[0], 16): clean(r[1]) for r in rows(
        "assets/races.md", "## race_id") if re.fullmatch(r"[0-9A-F]{1,2}", r[0])}
    units, stride_errors = {}, []
    for r in rows("assets/enemies.md"):
        if not re.fullmatch(r"[0-9A-F]{5}", r[0]):
            continue
        off = int(r[0], 16) - enemy_base
        if off % ENEMY_ENTRY_SIZE:
            stride_errors.append(r[0])
            continue
        units[FIRST_UNIT_CHAR_ID + off // ENEMY_ENTRY_SIZE] = clean(r[1])
    t["unit"] = units
    return t, stride_errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--enemy-base", type=lambda s: int(s, 16), required=True,
                    help="address of data_fd2_battle_enemy_data_table (hex)")
    args = ap.parse_args(argv)
    game = json.loads((WS / "names.json").read_text(encoding="utf-8"))["tables"]
    kb, stride_errors = kb_tables(args.enemy_base)
    report = {"stride_errors": stride_errors, "kinds": {}}
    for kind, kbmap in kb.items():
        gmap = {r["id"]: r["name"] for r in game[kind]}
        diffs = []
        for i in sorted(set(gmap) | set(kbmap)):
            g, k = gmap.get(i), kbmap.get(i)
            if g != k:
                diffs.append({"id": i, "game": g, "kb": k})
        report["kinds"][kind] = {"game_count": len(gmap),
                                 "kb_count": len(kbmap), "diffs": diffs}
        print(f"{kind}: game {len(gmap)} / kb {len(kbmap)} / diff {len(diffs)}")
    print(f"enemy stride errors: {len(stride_errors)}")
    (WS / "kb_compare.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
