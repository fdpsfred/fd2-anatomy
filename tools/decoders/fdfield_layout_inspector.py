"""FDFIELD.DAT layout inspector — checks the size of every
chapter_battle_setup (entry chapter_id*3 + 1, src/include/field.h) and counts
its used events, pickups and spawn records.

Per-entry layout (33 entries: 30 chapters, the ending map and 2 prologue maps):
    +0x00     u8       tile_set_id
    +0x01     u8       party_slot_count
    +0x02     u8       spawn_record_count (N)
    +0x03..+0x32  16 x 3 bytes = 48 B  turn_events[16]
    +0x33..+0x52  16 x 2 bytes = 32 B  step_events[16]
    +0x53..+0x82  16 x 3 bytes = 48 B  pickups[16]
    +0x83..       N x 0x1A bytes      spawn_records[N]

Math: 3 + 48 + 32 + 48 = 131 = 0x83.

CLI:
    python tools/decoders/fdfield_layout_inspector.py --all
    python tools/decoders/fdfield_layout_inspector.py --chapter 5
    python tools/decoders/fdfield_layout_inspector.py --all --json --out report.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

# tools/decoders/fdfield_layout_inspector.py -> decoders -> tools -> repo root
REPO_ROOT = Path(__file__).resolve().parents[2]
FDFIELD_PATH = shared_cache.game_dir() / "FDFIELD.DAT"
DEFAULT_OUT_PATH = REPO_ROOT / "workspace" / "decoders" / "fdfield_layout" / "report.json"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dat_header_parser import read_dat_entry  # noqa: E402

HEADER_SIZE = 0x83
RECORD_SIZE = 0x1A
NO_HANDLER = 0xFF


def parse_battle_setup(entry: bytes, ch_id: int) -> dict:
    """Counts of one chapter_battle_setup, under the field names of src/include/field.h."""
    spawn_record_count = entry[2]
    turn_events = [entry[0x03 + i * 3:0x06 + i * 3] for i in range(16)]    # turn, handler_idx, phase
    step_events = [entry[0x33 + i * 2:0x35 + i * 2] for i in range(16)]    # handler_idx, trigger
    pickups = [entry[0x53 + i * 3:0x56 + i * 3] for i in range(16)]        # kind, param

    expected_size = HEADER_SIZE + spawn_record_count * RECORD_SIZE
    actual_size = len(entry)
    size_match = (actual_size == expected_size)
    size_match_with_reserved = (
        not size_match and actual_size == expected_size + RECORD_SIZE
    )

    return {
        "ch_id": ch_id,
        "tile_set_id": entry[0],
        "party_slot_count": entry[1],
        "spawn_record_count": spawn_record_count,
        "expected_size": expected_size,
        "actual_size": actual_size,
        "size_match_exact": size_match,
        "size_match_with_1_reserved_record": size_match_with_reserved,
        "turn_events_used": sum(e[1] != NO_HANDLER for e in turn_events),
        "step_events_used": sum(e[0] != NO_HANDLER for e in step_events),
        "pickups_not_zero": sum(any(e) for e in pickups),
    }


def chapter_label(ch_id: int) -> str:
    return f"ch{ch_id+1}" if ch_id < 30 else ("ending_map", "prologue_map_b", "prologue_map_a")[ch_id - 30]


def cmd_all(want_json: bool, out_path: Path | None) -> int:
    parsed_entries = []
    for ch_id in range(33):
        setup_idx = ch_id * 3 + 1
        try:
            entry = read_dat_entry(FDFIELD_PATH, setup_idx)
            info = parse_battle_setup(entry, ch_id)
            info["fdfield_idx"] = setup_idx
            info["chapter_label"] = chapter_label(ch_id)
            parsed_entries.append(info)
        except Exception as e:
            parsed_entries.append({"ch_id": ch_id, "error": str(e)})

    total_size_match = sum(1 for e in parsed_entries
                           if e.get("size_match_exact"))
    total_size_match_reserved = sum(1 for e in parsed_entries
                                    if e.get("size_match_with_1_reserved_record"))
    total_size_mismatch = sum(
        1 for e in parsed_entries
        if not e.get("size_match_exact")
        and not e.get("size_match_with_1_reserved_record")
        and "error" not in e
    )
    total_turn_events = sum(e.get("turn_events_used", 0)
                           for e in parsed_entries)
    total_step_events = sum(e.get("step_events_used", 0)
                           for e in parsed_entries)
    total_pickups = sum(e.get("pickups_not_zero", 0)
                        for e in parsed_entries)
    total_chars = sum(e.get("spawn_record_count", 0)
                      for e in parsed_entries)

    print(f"FDFIELD battle setups (30 chapters, the ending map and 2 prologue maps):")
    print(f"  Size 0x83 + N*0x1A exact match     : {total_size_match}/33")
    print(f"  Size match with +1 reserved record : {total_size_match_reserved}/33")
    print(f"  Size mismatch                      : {total_size_mismatch}/33")
    print(f"  Total turn_events with handler : {total_turn_events}")
    print(f"  Total step_events with handler : {total_step_events}")
    print(f"  Total pickups not all zero     : {total_pickups}")
    print(f"  Total spawn_records            : {total_chars}")
    print()
    for e in parsed_entries:
        if "error" in e:
            print(f"  {e.get('ch_id')}: ERROR {e['error']}")
            continue
        match_str = ("exact" if e["size_match_exact"]
                     else ("+1reserved" if e["size_match_with_1_reserved_record"]
                           else "MISMATCH"))
        print(f"  {e['chapter_label']:14s} tile_set_id=0x{e['tile_set_id']:02X} "
              f"chars={e['spawn_record_count']:>3d} "
              f"size={e['actual_size']:>5d} (expected {e['expected_size']:>5d}, "
              f"{match_str})  turn_events={e['turn_events_used']:>2d} "
              f"step_events={e['step_events_used']:>2d} "
              f"pickups={e['pickups_not_zero']:>2d}")

    if want_json:
        report = {
            "header_size": HEADER_SIZE,
            "header_size_math": "3 + 16*3 + 16*2 + 16*3 = 131 = 0x83",
            "record_size": RECORD_SIZE,
            "stats": {
                "size_match_exact": total_size_match,
                "size_match_with_reserved": total_size_match_reserved,
                "size_mismatch": total_size_mismatch,
                "total_turn_events_used": total_turn_events,
                "total_step_events_used": total_step_events,
                "total_pickups_not_zero": total_pickups,
                "total_spawn_records": total_chars,
            },
            "entries": parsed_entries,
        }
        if out_path:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False),
                                encoding="utf-8")
            print(f"\nwrote {out_path}")
        else:
            print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def cmd_chapter(chapter_n: int) -> int:
    ch_id = chapter_n - 1
    setup_idx = ch_id * 3 + 1
    entry = read_dat_entry(FDFIELD_PATH, setup_idx)
    info = parse_battle_setup(entry, ch_id)
    info["fdfield_idx"] = setup_idx
    info["chapter_label"] = chapter_label(ch_id)
    print(json.dumps(info, indent=2))
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true",
                   help="inspect all 33 battle setups")
    g.add_argument("--chapter", type=int,
                   help="inspect one chapter (1..30) and print JSON")
    p.add_argument("--json", action="store_true",
                   help="emit JSON report (with --all)")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT_PATH,
                   help="JSON output path (with --json). "
                   f"default: workspace/decoders/fdfield_layout/report.json")
    args = p.parse_args()
    if args.all:
        return cmd_all(args.json, args.out)
    return cmd_chapter(args.chapter)


if __name__ == "__main__":
    sys.exit(main())
