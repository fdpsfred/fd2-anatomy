"""Look for a load of the 3 FDOTHER.DAT entries listed as unused in
resource_info/fdother.md: list every fd2_load_dat_resource(...) call in src/ that
loads FDOTHER.DAT with the entries it can load.

An index written as a number or an enum fdother_resource constant, and the values
of the tables in TABLES, are compared with the candidates. An index that is a
variable or an expression is only printed: read its values at the callers. The
note at the end of the output is what they were found to be.

Usage: python tools/rsrc_unresolved/verify_dead.py   (exit 1 when a candidate is loaded)
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
UNUSED = {0x60, 0x61, 0x62}
FN = "filename_fdother_dat"
CALL = "fd2_load_dat_resource("
# local arrays whose elements are FDOTHER.DAT indices: (source file, array)
TABLES = (("audio/audio.c", "fdother_index"), ("spell/spellcin.c", "sfx_bank_index"),
          ("field/chtrans.c", "town_picture_resource"), ("anim/anispell.c", "player_side_sprites"),
          ("anim/anispell.c", "enemy_sprites"), ("anim/anispell.c", "sfx_banks"))


def split_top(s: str):
    parts, depth, cur = [], 0, ""
    for ch in s:
        if ch == '(':
            depth += 1; cur += ch
        elif ch == ')':
            depth -= 1; cur += ch
        elif ch == ',' and depth == 0:
            parts.append(cur); cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def find_calls(txt: str):
    out, i = [], 0
    while True:
        j = txt.find(CALL, i)
        if j < 0:
            break
        k = j + len(CALL); depth = 1; buf = ""
        while k < len(txt) and depth > 0:
            c = txt[k]
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
            if depth > 0:
                buf += c
            k += 1
        i = k
        out.append(buf)
    return out


def fdother_enum() -> dict:
    """{member name: value} of enum fdother_resource in src/include/rsrc.h. Every
    member must carry an explicit numeric value; anything else raises."""
    txt = (REPO / "src" / "include" / "rsrc.h").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"enum\s+fdother_resource\s*\{(.*?)\}", txt, re.S)
    if not m:
        raise SystemExit("enum fdother_resource not found in src/include/rsrc.h")
    body = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
    out = {}
    for item in body.split(","):
        item = item.strip()
        if not item:
            continue
        mm = re.fullmatch(r"(\w+)\s*=\s*(0x[0-9a-fA-F]+|\d+)", item)
        if not mm:
            raise SystemExit(f"enum fdother_resource: member without a literal value: {item!r}")
        out[mm.group(1)] = int(mm.group(2), 0)
    return out


def read(path: Path) -> str:
    """A source file without its comments."""
    return re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8", errors="replace"), flags=re.S)


def value(text: str, enum: dict):
    """The number a literal or an enum constant stands for, None for anything else."""
    text = re.sub(r"^\(uint32\)\s*", "", text.strip())
    if re.fullmatch(r"0x[0-9a-fA-F]+|\d+", text):
        return int(text, 0)
    return enum.get(text)


def collect():
    """({index: [where it is loaded]}, {(file, index expression with no fixed value)})."""
    enum, loads, exprs = fdother_enum(), {}, set()
    for path in sorted((REPO / "src").rglob("*.c")):
        for call in find_calls(read(path)):
            if FN not in call:
                continue
            expr = " ".join(split_top(call)[2].split())
            idx = value(expr, enum)
            if idx is None:
                exprs.add((path.name, expr))
            else:
                loads.setdefault(idx, []).append("%s: %s" % (path.name, expr))
    for file, name in TABLES:
        m = re.search(r"uint8\s+%s\[\d+\]\s*=\s*\{([^}]*)\}" % name, read(REPO / "src" / file))
        if not m:
            raise SystemExit("table %s not found in src/%s" % (name, file))
        for item in filter(None, (x.strip() for x in m.group(1).split(","))):
            idx = value(item, enum)
            if idx is None:
                raise SystemExit("table %s: element %r is not an enum fdother_resource constant" % (name, item))
            loads.setdefault(idx, []).append("%s: %s[]" % (Path(file).name, name))
    return loads, exprs


def main():
    loads, exprs = collect()
    print("loaded by a constant or a table:")
    for idx in sorted(loads):
        print("   0x%02X  %s" % (idx, "; ".join(sorted(set(loads[idx])))))
    print("\nvariables and expressions (not compared):")
    for file, expr in sorted(exprs):
        print("   %-50s [%s]" % (expr, file))
    print("\nvalues of the variables, from their callers (fixed text):")
    print("      image1_idx={0x64,0x4B}, palette_idx={0x63,0x4C} [anicine.c], {0x00,0x63} [rsrc.c],")
    print("      scratch={0x0C,0x1D,0x3F}, i=the sprite tables [anispell.c], i+0x45=0x45..0x49,")
    print("      spell_id+0x21=0x41..0x44, half_idx={0x10,0x23,0x28,0x2E} and the next one;")
    print("      none reaches 0x60/0x61/0x62.")
    print("\ncandidates:")
    for idx in sorted(UNUSED):
        print("   0x%02X: %s" % (idx, "LOADED by " + "; ".join(loads[idx]) if idx in loads else "no load found"))
    return 1 if UNUSED & set(loads) else 0


if __name__ == "__main__":
    sys.exit(main())
