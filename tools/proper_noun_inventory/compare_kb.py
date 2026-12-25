"""Compare the knowledge-base name lists against the game's own name tables.

Input: workspace/proper_noun_inventory/names.json (from extract_names.py).
Parses the id -> name tables in assets/{characters,enemies,items,spells,
jobs,races}.md and reports every row whose name differs from FDTXT entry 0,
plus ids missing on either side. Output: workspace/proper_noun_inventory/
kb_compare.json and a summary on stdout.

Each row of assets/enemies.md also has an address; the base address of the table
is passed on the command line (--enemy-base, read from Ghidra symbol
data_fd2_battle_enemy_data_table) so the script never trusts the KB for it.
Entry size 10 is the size of Ghidra data type `enemy_data`; unit char_id =
0x44 + index is the enemy branch of
fd2_init_runtime_char_for_battle (char_id >= 0x44). Every KB row address is
re-checked against that stride.
"""
import argparse
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "proper_noun_inventory"
ENEMY_DATA_SIZE = 10         # Ghidra get_type_size("enemy_data")
FIRST_UNIT_CHAR_ID = 0x44


def table_rows(md):
    """Every row of every Markdown table of a document, as {column title: cell}."""
    header = None
    for line in (REPO / md).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
        elif not line.startswith("|---"):
            yield dict(zip(header, cells))


def clean(name):
    # drop "(0x0A)" id hints and "(Lan)" style annotations
    return re.sub(r"\s*[（(][^）)]*[）)]", "", name).strip()


# kind -> (document, title of the id column, title of the name column); every table of the document
# that has both columns is part of the list
LISTS = {"character": ("assets/characters.md", "編號", "角色"),
         "unit": ("assets/enemies.md", "單位編號", "名稱"),
         "item": ("assets/items.md", "編號", "名稱"),
         "spell": ("assets/spells.md", "ID", "名稱"),
         "job": ("assets/jobs.md", "編號", "職業"),
         "race": ("assets/races.md", "編號", "種族")}


def kb_tables(enemy_base):
    t, stride_errors = {}, []
    for kind, (md, id_col, name_col) in LISTS.items():
        t[kind] = {}
        for r in table_rows(md):
            if id_col not in r or name_col not in r:
                continue
            i, name = int(r[id_col], 16), clean(r[name_col])
            if t[kind].setdefault(i, name) != name:
                raise SystemExit(f"{md}: 0x{i:02X} has two names: {t[kind][i]}, {name}")
            if kind == "unit" and int(r["位址"], 16) != enemy_base + (i - FIRST_UNIT_CHAR_ID) * ENEMY_DATA_SIZE:
                stride_errors.append(r["位址"])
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
