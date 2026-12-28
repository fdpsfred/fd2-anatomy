"""Extract every proper-noun name table from FDTXT.DAT entry 0.

Reads the real game file (fd2_game_files/FDTXT.DAT) and the glyph lookup
(assets/text/glyph_table.md), decodes each page of entry 0 and writes the
name tables to workspace/proper_noun_inventory/names.json.

Page ranges follow the index formulas used by the game code (see
assets/text/global_text.md, "以索引公式定位的名稱表"):
    character  char_id + 1          (char_id 0x00..0x1F)
    unit       char_id + 1          (char_id 0x44..0x87, enemy/NPC units)
    race       race_id + 0x8C       (race_id 1..0x0A)
    job        job_id + 0x96        (job_id 0x00..0x1C)
    item       item_id + 0xB5       (item_id 0x00..0xD6)
    spell      spell_id + 0x1B9     (spell_id 0x00..0x23)
    chapter_title    chapter_id + 0x202   (chapter_id 0x00..0x1D; page 0x202 is the empty-slot label)
    chapter_subtitle chapter_id + 0x226   (chapter_id 0x00..0x1D)
The pages between the first and the last table that belong to no table (e.g. 0x19A..0x1B8)
are written under "gap_pages" when they have text.

FDTXT container layout (resource_info/fdtxt.md): 6-byte magic "LLLLLL",
35 u32 entry offsets at +6 (last = file size), each entry starts with
N u16 entry-relative page offsets, N = first_offset / 2.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

REPO = Path(__file__).resolve().parents[2]
FDTXT = shared_cache.game_dir() / "FDTXT.DAT"
GLYPHS = REPO / "assets" / "text" / "glyph_table.md"
OUT_DIR = REPO / "workspace" / "proper_noun_inventory"

MAGIC = b"LLLLLL"
OFFSET_COUNT = 35
END = 0xFFFF
# Values 0xFFEC..0xFFFE are control codes (opcode table in resource_info/fdtxt.md). Names never
# contain them, so a control code inside a page is reported, not decoded.
CONTROL_MIN = 0xFFEC

TABLES = [
    # (kind, first_page, count, first_id)
    ("character", 0x01, 0x20, 0x00),
    ("unit", 0x45, 0x44, 0x44),
    ("race", 0x8D, 0x0A, 0x01),
    ("job", 0x96, 0x1D, 0x00),
    ("item", 0xB5, 0xD7, 0x00),
    ("spell", 0x1B9, 0x24, 0x00),
    ("chapter_title", 0x202, 0x1E, 0x00),
    ("chapter_subtitle", 0x226, 0x1E, 0x00),
]


def load_glyphs(path):
    table = {}
    for m in re.finditer(r"^\| `0x([0-9A-F]{4})` \| (.*?) \|\s*$",
                         path.read_text(encoding="utf-8"), re.M):
        table[int(m.group(1), 16)] = m.group(2)
    return table


def entry0_pages(raw):
    if raw[:6] != MAGIC:
        sys.exit("FDTXT magic mismatch")
    offs = struct.unpack_from(f"<{OFFSET_COUNT}I", raw, 6)
    if offs[-1] != len(raw):
        sys.exit("FDTXT sentinel offset != file size")
    entry = raw[offs[0]:offs[1]]
    n = struct.unpack_from("<H", entry, 0)[0] // 2
    starts = struct.unpack_from(f"<{n}H", entry, 0)
    pages = []
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < n else len(entry)
        pages.append(entry[s:e])
    return pages


def decode(page, glyphs):
    """Return (text, problems). Text stops at END."""
    out, problems = [], []
    for i in range(0, len(page) - 1, 2):
        v = struct.unpack_from("<H", page, i)[0]
        if v == END:
            return "".join(out), problems
        if v >= CONTROL_MIN:
            problems.append(f"control 0x{v:04X}")
            out.append(f"[0x{v:04X}]")
        elif v in glyphs:
            out.append(glyphs[v])
        else:
            problems.append(f"no glyph 0x{v:04X}")
            out.append(f"<{v:04X}>")
    problems.append("missing END")
    return "".join(out), problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT_DIR / "names.json")
    args = ap.parse_args(argv)

    glyphs = load_glyphs(GLYPHS)
    pages = entry0_pages(FDTXT.read_bytes())
    result = {"source": "fd2_game_files/FDTXT.DAT entry 0",
              "page_count": len(pages), "tables": {}, "gap_pages": []}
    covered = set()
    problems_total = 0
    for kind, first, count, first_id in TABLES:
        rows = []
        for k in range(count):
            p = first + k
            covered.add(p)
            text, probs = decode(pages[p], glyphs)
            problems_total += len(probs)
            rows.append({"id": first_id + k, "page": p, "name": text,
                         "problems": probs})
        result["tables"][kind] = rows
        print(f"{kind}: {count} names (pages 0x{first:X}..0x{first+count-1:X})")
    # gaps between first and last table page
    lo, hi = min(covered), max(covered)
    for p in range(lo, hi + 1):
        if p in covered:
            continue
        text, probs = decode(pages[p], glyphs)
        if text:
            result["gap_pages"].append({"page": p, "text": text,
                                        "problems": probs})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    print(f"non-empty gap pages: {len(result['gap_pages'])}")
    print(f"decode problems: {problems_total}")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
