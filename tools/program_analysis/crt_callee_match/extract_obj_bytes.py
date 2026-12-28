"""Extract LEDATA bytes for each function in an .obj, plus FIXUPP positions
that should be wildcarded when comparing against linked binary.

Output: JSON of {obj: {func_name: {offset, size, hex, fixups: [(pos, len)...]}}}
where pos is the offset within the function (0..size) and len the bytes the
linker rewrites there. The format, Easy OMF-386 included, is in
rebuild_info/link/omf_386.md. Bytes of LIDATA records are not extracted.
"""
from __future__ import annotations
import argparse, json, struct, sys
from pathlib import Path

from extract_obj_funcs import next_offsets, read_index

# bytes a fixup rewrites, by location type; Easy OMF-386 gives types 5 and 6 another meaning
WIDTH = {0: 1, 1: 2, 2: 2, 3: 4, 4: 1, 5: 2, 9: 4, 11: 6, 13: 4}
WIDTH_EASY = {**WIDTH, 5: 4, 6: 6}


def is_easy(data: bytes) -> bool:
    """An Easy OMF-386 module: it has a COMENT of class 0xAA saying "80386". omf_patch_segdef.py
    changes the record types of such a module and leaves the comment, and with it the meaning of
    the location types."""
    i = 0
    while i + 3 <= len(data) and data[i] not in (0x8A, 0x8B):
        end = i + 3 + int.from_bytes(data[i + 1:i + 3], "little")
        if data[i] == 0x88 and data[i + 4:end - 1] == b"\xaa80386":
            return True
        i = end
    return False


def parse_obj(data: bytes) -> dict:
    easy = is_easy(data)
    lnames = [""]
    segments = [None]  # 1-based
    pubdefs = []  # list of {name, seg, offset}
    # seg_data[seg_idx] = bytearray
    seg_data: dict[int, bytearray] = {}
    # fixups[seg_idx] = list of (pos_in_seg, len)
    fixups: dict[int, list[tuple[int, int]]] = {}
    # Last LEDATA processed (for FIXUPP record context)
    last_ledata_seg = None
    last_ledata_off = 0

    off = 0
    n = len(data)
    while off + 3 <= n:
        rt = data[off]
        rl = data[off + 1] | (data[off + 2] << 8)
        body = data[off + 3 : off + 3 + rl - 1]

        if rt == 0x96:  # LNAMES
            i = 0
            while i < len(body):
                ln = body[i]
                lnames.append(body[i + 1 : i + 1 + ln].decode("latin-1", errors="replace"))
                i += 1 + ln

        elif rt in (0x98, 0x99):  # SEGDEF / SEGDEF32
            i = 0
            acbp = body[i]; i += 1
            A = (acbp >> 5) & 0x7
            if A == 0:
                i += 3
            seg_len_size = 4 if (rt == 0x99 or easy) else 2
            if seg_len_size == 4:
                seg_len = struct.unpack_from("<I", body, i)[0]; i += 4
            else:
                seg_len = struct.unpack_from("<H", body, i)[0]; i += 2
            name_idx, i = read_index(body, i)
            class_idx, i = read_index(body, i)
            ovl_idx, i = read_index(body, i)
            segments.append({
                "name": lnames[name_idx] if name_idx < len(lnames) else f"<{name_idx}>",
                "class": lnames[class_idx] if class_idx < len(lnames) else f"<{class_idx}>",
                "len": seg_len,
            })
            seg_data[len(segments) - 1] = bytearray(seg_len)
            fixups[len(segments) - 1] = []

        elif rt in (0x90, 0x91):  # PUBDEF / PUBDEF32
            i = 0
            base_grp, i = read_index(body, i)
            base_seg, i = read_index(body, i)
            if base_seg == 0:
                i += 2
            off_size = 4 if (rt == 0x91 or easy) else 2
            while i < len(body):
                ln = body[i]; i += 1
                name = body[i : i + ln].decode("latin-1", errors="replace"); i += ln
                if off_size == 4:
                    pub_off = struct.unpack_from("<I", body, i)[0]; i += 4
                else:
                    pub_off = struct.unpack_from("<H", body, i)[0]; i += 2
                _, i = read_index(body, i)
                pubdefs.append({"name": name, "seg": base_seg, "offset": pub_off})

        elif rt in (0xA0, 0xA1):  # LEDATA / LEDATA32
            i = 0
            seg_idx, i = read_index(body, i)
            data_off_size = 4 if (rt == 0xA1 or easy) else 2
            if data_off_size == 4:
                data_off = struct.unpack_from("<I", body, i)[0]; i += 4
            else:
                data_off = struct.unpack_from("<H", body, i)[0]; i += 2
            payload = bytes(body[i:])
            if seg_idx in seg_data:
                seg_data[seg_idx][data_off : data_off + len(payload)] = payload
            last_ledata_seg = seg_idx
            last_ledata_off = data_off

        elif rt in (0x9C, 0x9D):  # FIXUPP / FIXUPP32
            # Parse FIXUPP records to find positions to wildcard.
            # Each subrecord starts with a leading byte. If high bit set: FIXUP record.
            # Fixup record format:
            #   2 bytes: LOCAT (below)
            #   1 byte:  fix_data
            #   variable: frame index, target index, target displacement
            i = 0
            while i < len(body):
                first = body[i]
                if not (first & 0x80):
                    # THREAD subrecord — skip
                    flags = first
                    i += 1
                    method = (flags >> 2) & 0x7
                    is_frame = (flags >> 6) & 1
                    # Frame methods 4 and up (location, target) have no index
                    if not is_frame or method <= 3:
                        _, i = read_index(body, i)
                    continue
                # FIXUP subrecord. LOCAT field (2 bytes, big-endian):
                #   byte0: 1 M LLLL OO  (bit7=1 fixup, bit6=M mode,
                #                        bits5-2=location, bits1-0=offset hi)
                #   byte1: OOOOOOOO   (offset low 8 bits)
                if i + 2 >= len(body):
                    break
                location_type = (first >> 2) & 0xF
                data_record_offset = ((first & 0x3) << 8) | body[i + 1]
                fix_data = body[i + 2]
                i += 3
                width = (WIDTH_EASY if easy else WIDTH).get(location_type)
                if width is None:
                    raise ValueError(f"FIXUPP location type {location_type}")
                # frame method (top 4 bits of fix_data) and target method (bottom 4 bits ish)
                F = (fix_data >> 7) & 1
                Frame = (fix_data >> 4) & 7
                T = (fix_data >> 3) & 1
                P = (fix_data >> 2) & 1
                Targt = fix_data & 3
                # Skip frame index if not from thread
                if not F:
                    if Frame in (0, 1, 2):  # SI(SEGDEF), GI(GRPDEF), EI(EXTDEF)
                        _, i = read_index(body, i)
                    # Frame=4 (target), 5 (target_segment) — no index
                # Skip target index if not from thread
                if not T:
                    _, i = read_index(body, i)
                # Skip displacement if P=0
                if not P:
                    i += 4 if (rt == 0x9D or easy) else 2
                # Record fixup position in last LEDATA's segment
                if last_ledata_seg is not None:
                    abs_off = last_ledata_off + data_record_offset
                    fixups.setdefault(last_ledata_seg, []).append((abs_off, width))

        off = off + 3 + rl
        if rt in (0x8A, 0x8B):
            break

    # Build per-function output
    by_func: dict[str, dict] = {}
    by_seg = {}
    for p in pubdefs:
        by_seg.setdefault(p["seg"], []).append(p)
    for seg_idx, lst in by_seg.items():
        if seg_idx >= len(segments) or segments[seg_idx] is None:
            continue
        seg = segments[seg_idx]
        cls = seg["class"].upper()
        nm = seg["name"].upper()
        if not (("CODE" in cls) or nm.endswith("_TEXT") or nm == "CODE"):
            continue
        seg_bytes = bytes(seg_data.get(seg_idx, b""))
        seg_fixups = fixups.get(seg_idx, [])
        sorted_lst = sorted(lst, key=lambda x: x["offset"])
        ends = next_offsets(sorted_lst, seg["len"])
        for p in sorted_lst:
            end = ends[p["offset"]]
            sz = end - p["offset"]
            func_bytes = seg_bytes[p["offset"]: end]
            # Filter fixups to those within this function
            func_fixups = [
                (pos - p["offset"], w)
                for pos, w in seg_fixups
                if p["offset"] <= pos < end
            ]
            by_func[p["name"]] = {
                "seg_idx": seg_idx,
                "seg_name": seg["name"],
                "offset": p["offset"],
                "size": sz,
                "hex": func_bytes.hex(),
                "fixups": func_fixups,
            }
        # Also include any "leading static" bytes (offset 0 to first PUBDEF)
        first_pub = sorted_lst[0]["offset"]
        if first_pub > 0:
            by_func["__static_pre_" + sorted_lst[0]["name"]] = {
                "seg_idx": seg_idx,
                "seg_name": seg["name"],
                "offset": 0,
                "size": first_pub,
                "hex": seg_bytes[:first_pub].hex(),
                "fixups": [(pos, w) for pos, w in seg_fixups if pos < first_pub],
            }

    return {
        "by_func": by_func,
        "all_seg_lengths": {i: s["len"] for i, s in enumerate(segments) if s},
    }


def main():
    repo = Path(__file__).resolve().parents[3]
    default_out = repo / "workspace" / "crt_callee_match" / "lib_bytes.json"
    ap = argparse.ArgumentParser()
    ap.add_argument("--objs", nargs="+", required=True, help="Specific .obj basenames to extract")
    ap.add_argument("--in-dir", required=True, type=Path)
    ap.add_argument("--out", type=Path, default=default_out,
                    help=f"output JSON path. default: workspace/crt_callee_match/lib_bytes.json")
    args = ap.parse_args()

    out = {}
    for name in args.objs:
        fp = args.in_dir / name
        if not fp.exists():
            # Try fuzzy match (just suffix)
            cands = list(args.in_dir.glob(f"*_{name}")) + list(args.in_dir.glob(f"*{name}"))
            if cands:
                fp = cands[0]
            else:
                print(f"NOT FOUND: {name}", file=sys.stderr)
                continue
        parsed = parse_obj(fp.read_bytes())
        out[fp.name] = parsed

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2))
    print(f"Wrote {args.out}: {len(out)} obj")


if __name__ == "__main__":
    main()
