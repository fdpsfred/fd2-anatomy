#!/usr/bin/env python3
"""proto_le_flatten.py -- PROTOTYPE (src-ghidra-refine 05): turn an LE executable
(FD2.EXE with its MZ bind stub, or a bare LE module) into a flat "as loaded" image:
every object's pages copied to its preferred base address, BSS / tail zero-filled,
and every internal 32-bit fixup applied (dword at source = target object base +
target offset).  Ghidra has no LE loader in this install, so the image is imported
as a raw binary at address 0 (gaps between objects are zero).

All layout facts (object bases, sizes, page map, fixups) are read from the file's
own LE header; nothing is hardcoded.  Parser = tools/program_analysis/data_audit/
parse_le_fixup.py (internal refs, src_type 7 only -- it raises on anything else).

Also writes <out>.objects.json: [{idx, base, size}] for block splitting in Ghidra.

Usage: python tools/src_ghidra_refine/proto_le_flatten.py <in.exe|in.le> <out.bin>
"""
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "program_analysis" / "data_audit"))
import parse_le_fixup as P  # noqa: E402


def flatten(blob):
    hdr = P.parse_le_header(blob)
    objs = P.parse_object_table(blob, hdr)
    le = hdr["new_hdr_off"]
    page_size = hdr["page_size"]
    last_page_bytes = struct.unpack_from("<I", blob, le + 0x2C)[0]   # LE: bytes on last page
    num_pages = hdr["num_pages"]
    # LE object page map: 4-byte entries (high 3 bytes big-endian page number, flags byte)
    pm = le + hdr["object_pagemap_off"]
    top = max(o["base_addr"] + o["virt_size"] for o in objs)
    img = bytearray(top)
    for o in objs:
        for k in range(o["pg_count"]):
            e = blob[pm + (o["pg_first"] - 1 + k) * 4: pm + (o["pg_first"] - 1 + k) * 4 + 4]
            pno = (e[0] << 16) | (e[1] << 8) | e[2]
            if e[3] != 0:
                raise SystemExit("unexpected page flags %r (object %d page %d)" % (e, o["idx"], k))
            fofs = hdr["data_pages_off"] + (pno - 1) * page_size
            n = last_page_bytes if pno == num_pages else page_size
            dst = o["base_addr"] + k * page_size
            n = min(n, o["base_addr"] + o["virt_size"] - dst)
            img[dst:dst + n] = blob[fofs:fofs + n]
    fx = P.parse_fixup_records(blob, hdr, objs)
    for src_hex, rec in fx["source_addr_to_target"].items():
        s = int(src_hex, 16)
        struct.pack_into("<I", img, s, int(rec["target_addr"], 16))
    return img, objs, fx["stats"]


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    img, objs, stats = flatten(src.read_bytes())
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(img)
    meta = [{"idx": o["idx"], "base": o["base_addr"], "size": o["virt_size"]} for o in objs]
    Path(str(out) + ".objects.json").write_text(json.dumps(meta, indent=1))
    print("[flatten] %s -> %s  (%d bytes, %d objects, %d fixups)"
          % (src.name, out, len(img), len(objs), stats["records"]))
    for o in meta:
        print("   object%d  0x%08X..0x%08X" % (o["idx"], o["base"], o["base"] + o["size"]))


if __name__ == "__main__":
    main()
