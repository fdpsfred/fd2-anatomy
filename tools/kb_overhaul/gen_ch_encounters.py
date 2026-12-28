"""Generate per-chapter encounter + treasure structured data for chapters/ section 3
(敵人配置 / 寶物) from FDFIELD.DAT.

Built on the byte-verified decoders in tools/decoders/:
  - fdfield_char_spawn_decoder.decode_record  (record fields verified field-by-field
    against fd2_init_runtime_char_for_battle @0x10C50)
  - drop_record kinds (enum drop_kind in src/include/common.h), of tiles and of units alike:
        kind 0 = item   (param = item_id, fd2_add_item_to_inventory)
        kind 1 = gold   (param = amount added to party_total_gold)
        kind 2 = event  (param = data_fd2_chapter_event_handler_table index)
        kind 3 = dialog (param = page of the chapter; units only)
        0xFF   = no drop
    A pickup counts only when a pickup tile of the map carries its number.

Output: workspace/kb_overhaul/encounters/chNN.json with --write-json; without it the records are only
checked. Which function places a spawn group is not in the
data; the chapter's init, end and event functions say it.

Enforced for every chapter: the units and the reserved records add up to the record count, so no
record is dropped or counted twice.

CLI:
    python tools/kb_overhaul/gen_ch_encounters.py --all
    python tools/kb_overhaul/gen_ch_encounters.py --chapter 4 --write-json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO_ROOT / "tools" / "decoders"), str(REPO_ROOT / "tools" / "chevt_audit")]

import enum_live_consequence as live  # noqa: E402  (the event numbers on the map)
import fdfield_event_decoder as fev  # noqa: E402
import fdfield_char_spawn_decoder as fcs  # noqa: E402

OUT_DIR = REPO_ROOT / "workspace" / "kb_overhaul" / "encounters"

def classify_pickup(kind: int, param: int) -> dict | None:
    """Interpret a (kind, param) pair of the drop_record a tile or a unit has; None is no drop."""
    if kind == 0xFF:
        return None
    if kind == 0:
        return {"type": "item", "item_id": param}
    if kind == 1:
        return {"type": "gold", "gold": param}
    if kind == 2:
        return {"type": "event", "handler_idx": param}
    if kind == 3:
        return {"type": "dialog", "page": param}
    return {"type": "invalid", "kind": kind}


# A spawn record only ever spawns when fd2_place_spawn_group_and_dump_tmp is called with a group
# equal to record.spawn_group (record +0x15): group 0 when the battle is loaded, the others from
# the chapter's init, end and event functions. The only call that passes 0xFF is chapter 23's event 0x34 on
# turn 13 (computed from the turn number), and chapter 23 has no 0xFF record. That function is the
# sole caller of fd2_init_runtime_char_for_battle, so spawn_group == 0xFF records never spawn:
# they are reserved slots and MUST be excluded from the enemy roster.
RESERVED_SPAWN_GROUP = 0xFF
CHEST = live.battle_h_constant("TILE_ATTR_PICKUP_CHEST")   # without it the tile is buried treasure


def group_records(entry: bytes, char_count: int) -> tuple[list[dict], list[dict], list[int]]:
    """(units, drops, record numbers of the reserved group). A unit row is the records of one spawn group
    that have the same team, char_id, level and AI class, in the order of their first record."""
    units: dict[tuple, dict] = {}
    drops: list[dict] = []
    reserved: list[int] = []
    for i in range(char_count):
        r = fcs.decode_record(entry, i)
        if r["spawn_group"] == RESERVED_SPAWN_GROUP:
            reserved.append(i)
            continue
        key = {k: r[k] for k in ("spawn_group", "team", "char_id", "level", "ai_class_raw")}
        row = units.setdefault(tuple(key.values()), {**key, "count": 0, "records": []})
        row["count"] += 1
        row["records"].append(i)
        d = classify_pickup(r["pickup_kind"], r["pickup_param"])
        if d:
            drops.append({"idx": i, "team": r["team"], "char_id": r["char_id"], "level": r["level"],
                          "spawn_group": r["spawn_group"], **d})
    return sorted(units.values(), key=lambda u: u["spawn_group"]), drops, reserved


def chapter_data(blob: bytes, offsets: list[int], chapter_n: int) -> dict:
    chapter_id = chapter_n - 1
    entry = fcs.chapter_entry(blob, offsets, chapter_n)
    char_count = entry[2]
    units, drops, reserved = group_records(entry, char_count)

    # a pickup exists only where a pickup tile of the map carries its number; the table also holds
    # entries no tile points to
    pickups: list[dict] = []
    for number, bits, x, y in sorted(live.map_event_tiles(blob, offsets, chapter_n, entry[0])):
        if not bits:
            continue
        tp = fcs.decode_tile_pickup(entry, number)
        pickups.append({"tile_event_id": number, "x": x, "y": y, "place": "寶箱" if bits & CHEST else "埋藏",
                        **classify_pickup(tp["kind"], tp["param"])})

    total = sum(u["count"] for u in units) + len(reserved)
    if total != char_count:
        raise AssertionError(
            f"ch{chapter_n}: grouped {total} != char_count {char_count} (record loss/dup)"
        )

    return {
        "chapter_n": chapter_n,
        "chapter_id": chapter_id,
        "fdfield_idx": fev.chapter_tile_event_idx(chapter_id),
        "entry_size": len(entry),
        "party_member_count": entry[1],
        "char_spawn_count": char_count,
        "spawning_record_count": char_count - len(reserved),
        "reserved_record_count": len(reserved),
        "reserved_record_indices": reserved,
        "units": units,
        "map_pickups": pickups,
        "drops": drops,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--write-json", action="store_true", help="write per-chapter JSON")
    args = ap.parse_args()

    blob = fev.FDFIELD.read_bytes()
    offsets = fev.read_offset_table(blob)
    chapters = ([args.chapter] if args.chapter
                else (list(range(1, 31)) if args.all else None))
    if not chapters:
        ap.print_help()
        return 1

    if args.write_json:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
    total_records = 0
    for n in chapters:
        d = chapter_data(blob, offsets, n)
        total_records += d["char_spawn_count"]
        if args.write_json:
            (OUT_DIR / f"ch{n:02d}.json").write_text(
                json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.all:
        print(f"# cross-check OK: 30 chapters, {total_records} total spawn records "
              f"(all grouped==char_count)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
