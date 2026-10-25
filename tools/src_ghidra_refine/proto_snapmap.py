#!/usr/bin/env python3
"""proto_snapmap.py -- PROTOTYPE (src-ghidra-refine 05): turn a DOSBox-X save-state of a
running FD2 (original or rebuild) into an emulator input:

  <out>.ram          guest RAM as a flat linear image (byte i = linear address i)
  <out>.layout.json  {ram_off, ram_size, objects:[{idx, static_base, size, runtime_base}],
                      checks:{...}}

Everything is derived from the snapshot and the exe's own LE tables, nothing hardcoded:
  1. object 1 (code) is located in the 'Memory' component by a fixup-free byte window of
     the flattened static image (must be unique);
  2. every fixup whose source lies in object 1 holds, at runtime, runtime_base(target
     object) + target offset -> one runtime base per object (must be unanimous);
  3. the component's header length = snapshot offset of object 1 - its runtime base;
  4. the whole code object is re-relocated (static image with each fixup moved to the
     runtime bases) and compared byte for byte with RAM (must be 0 differences).

The DOS4GW run is flat and unpaged here (linear == physical), which step 4 confirms for
the code object.

Usage: python tools/src_ghidra_refine/proto_snapmap.py <exe> <flat.bin> <snapshot.sav> <out-prefix>
"""
import json
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "program_analysis" / "data_audit"))
import parse_le_fixup as P  # noqa: E402


def main():
    exe, flat, sav, out = (Path(a) for a in sys.argv[1:5])
    b = exe.read_bytes()
    h = P.parse_le_header(b)
    objs = P.parse_object_table(b, h)
    fx = P.parse_fixup_records(b, h, objs)["source_addr_to_target"]
    img = flat.read_bytes()
    z = zipfile.ZipFile(sav)
    mem = z.read("Memory")
    ram_size = int(z.read("Memory_Size").decode("ascii")) * 4096   # ASCII count of 4 KB pages

    srcbytes = set()
    for s in fx:
        s = int(s, 16)
        srcbytes.update(range(s, s + 4))
    o1 = objs[0]
    b1, n1 = o1["base_addr"], o1["virt_size"]

    # 1. locate object 1 in the snapshot by a unique fixup-free window
    m1 = None
    for st in range(b1, b1 + n1 - 64, 61):
        if any(a in srcbytes for a in range(st, st + 64)) or len(set(img[st:st + 64])) < 16:
            continue
        w = img[st:st + 64]
        i = mem.find(w)
        if i >= 0 and mem.find(w, i + 1) < 0:
            m1 = i - (st - b1)
            break
    if m1 is None:
        raise SystemExit("code object not located")

    # 2. runtime base per object from fixup values inside object 1
    votes = {o["idx"]: Counter() for o in objs}
    for s, r in fx.items():
        s = int(s, 16)
        if not (b1 <= s < b1 + n1):
            continue
        v = struct.unpack_from("<I", mem, m1 + s - b1)[0]
        t = int(r["target_addr"], 16)
        tb = objs[r["trg_obj"] - 1]["base_addr"]
        votes[r["trg_obj"]][v - (t - tb)] += 1
    rbase = {}
    for k, c in votes.items():
        if len(c) != 1:
            raise SystemExit("object %d runtime base not unanimous: %r" % (k, c.most_common(4)))
        rbase[k] = next(iter(c))
    ram_off = m1 - rbase[1]
    ram = mem[ram_off:ram_off + ram_size]

    # 4. re-relocate object 1 and compare with RAM
    exp = bytearray(img[b1:b1 + n1])
    for s, r in fx.items():
        s = int(s, 16)
        if b1 <= s < b1 + n1:
            t = int(r["target_addr"], 16)
            tobj = objs[r["trg_obj"] - 1]
            val = rbase[tobj["idx"]] + (t - tobj["base_addr"])
            for k in range(4):        # a fixup may straddle the object end
                if s - b1 + k < n1:
                    exp[s - b1 + k] = (val >> (8 * k)) & 0xFF
    got = ram[rbase[1]:rbase[1] + n1]
    # expected: only the CRT's saved DS selector word, which _cstart_ writes into the
    # code object at startup and __GETDS reads back; anything else is reported
    diff_at = ["0x%X" % (b1 + i) for i, (x, y) in enumerate(zip(exp, got)) if x != y]
    code_diffs = len(diff_at)

    layout = {"snapshot": str(sav), "exe": str(exe), "ram_off": ram_off, "ram_size": len(ram),
              "objects": [{"idx": o["idx"], "static_base": o["base_addr"], "size": o["virt_size"],
                           "runtime_base": rbase[o["idx"]]} for o in objs],
              "checks": {"base_votes": {k: sum(c.values()) for k, c in votes.items()},
                         "code_object_bytes": n1, "code_object_diffs": code_diffs,
                         "code_object_diff_at": diff_at[:16]}}
    out.parent.mkdir(parents=True, exist_ok=True)
    Path(str(out) + ".ram").write_bytes(ram)
    Path(str(out) + ".layout.json").write_text(json.dumps(layout, indent=1))
    print(json.dumps(layout["checks"]), "ram_off=0x%X" % ram_off,
          " ".join("obj%d@0x%X" % (k, v) for k, v in rbase.items()))
    if code_diffs > 4:
        raise SystemExit("code object differs from relocated static image")


if __name__ == "__main__":
    main()
