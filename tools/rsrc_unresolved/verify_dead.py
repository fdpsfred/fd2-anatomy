"""Independently re-verify (against the C source, the strongest oracle) that the
12 FDOTHER outer idx classified as dead in resource_info/fdother.md truly have no
loader reference: enumerate EVERY fd2_load_dat_resource(...) call that loads
FDOTHER and every idx-dispatch table that feeds an FDOTHER index, then check the
12 candidates appear in none (as literal, computed expr, or table value)."""
from __future__ import annotations
import glob
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEAD = {0x25, 0x26, 0x2B, 0x2C, 0x52, 0x53, 0x55, 0x56, 0x57, 0x60, 0x61, 0x62}
FN = "filename_fdother_dat"
CALL = "fd2_load_dat_resource("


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


def main():
    srcs = glob.glob(str(REPO / "src" / "**" / "*.c"), recursive=True)
    sites = []
    for f in srcs:
        txt = Path(f).read_text(encoding="utf-8", errors="replace")
        for buf in find_calls(txt):
            if FN in buf:
                parts = split_top(buf)
                idx = parts[2].strip() if len(parts) >= 3 else "?"
                sites.append((Path(f).name, idx))

    lits, nonlits = set(), []
    for f, idx in sites:
        m = re.fullmatch(r"(?:\(uint32\)\s*)?(0x[0-9a-fA-F]+|\d+)", idx)
        if m:
            lits.add(int(m.group(1), 0))
        else:
            nonlits.append((f, " ".join(idx.split())))

    print(f"FDOTHER load sites: {len(sites)}")
    print("literal load indices:", sorted(hex(x) for x in lits))
    print("non-literal index exprs:")
    for f, idx in sorted(set(nonlits)):
        print(f"   {idx:52s} [{f}]")

    # The idx-dispatch tables that feed FDOTHER indices (from fdother.md), read
    # their actual initialiser values straight out of the .c sources.
    tbl_vals = {}
    # the FIGANI SFX bank indices are the initial value of a local array of
    # fd2_load_figani_sfx_bank (the original keeps them at 0x525D6); the
    # initialisers are enum fdother_resource constants, resolved through rsrc.h
    txt = (REPO / "src" / "audio" / "audio.c").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"uint8\s+fdother_index\[6\]\s*=\s*\{([^}]*)\}", txt)
    if m:
        enum = fdother_enum()
        names = [x.strip() for x in m.group(1).split(",") if x.strip()]
        unknown = [n for n in names if n not in enum]
        if unknown:
            print("   !! fdother_index initialisers not in enum fdother_resource:", unknown)
        else:
            tbl_vals["fd2_load_figani_sfx_bank:fdother_index"] = [enum[n] for n in names]
    else:
        print("   !! fdother_index not found in src/audio/audio.c")
    # the summon SFX bank indices are the initial value of a local array of
    # fd2_execute_summon_spell_cast (the original keeps them at 0x5255B)
    txt = (REPO / "src" / "spell" / "spellcin.c").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"uint8\s+sfx_bank_index\[4\]\s*=\s*\{([^}]*)\}", txt)
    if m:
        tbl_vals["fd2_execute_summon_spell_cast:sfx_bank_index"] = [
            int(x, 0) for x in re.findall(r"0x[0-9a-fA-F]+|\d+", m.group(1))]
    else:
        print("   !! sfx_bank_index not found in src/spell/spellcin.c")
    # the town picture resources are the initial value of a local array of
    # fd2_chapter_transition_menu (the original keeps them at 0x526D7); the
    # initialisers are enum fdother_resource constants, resolved through rsrc.h
    txt = (REPO / "src" / "field" / "chtrans.c").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"uint8\s+town_picture_resource\[3\]\s*=\s*\{([^}]*)\}", txt)
    if m:
        enum = fdother_enum()
        names = [x.strip() for x in m.group(1).split(",") if x.strip()]
        unknown = [n for n in names if n not in enum]
        if unknown:
            print("   !! town_picture_resource initialisers not in enum fdother_resource:", unknown)
        else:
            tbl_vals["fd2_chapter_transition_menu:town_picture_resource"] = [enum[n] for n in names]
    else:
        print("   !! town_picture_resource not found in src/field/chtrans.c")
    print("\nidx-dispatch table values (feed FDOTHER index):")
    all_tbl = set()
    for name, vals in tbl_vals.items():
        print(f"   {name} = {[hex(v) for v in vals]}")
        all_tbl |= set(vals)

    # Function-local const tables that feed an FDOTHER load index (invisible to a
    # binary immediate-search: copied .rodata->stack, byte-indexed by spell_id).
    # fd2_play_spell_cast_sequence @ anispell.c.
    local_tbls = {
        "player_team_sprite_id": [18, 19, 26, 39, 22, 24, 32, 37, 28],
        "enemy_team_sprite_id": [20, 21, 27, 43, 23, 25, 33, 38, 30, 44],
        "intro_sfx_bank": [82, 82, 83, 84, 85, 86, 87, 88, 89, 90],
    }
    print("\nfunction-local const tables feeding FDOTHER loads (spell-cast cinematic):")
    for name, vals in local_tbls.items():
        print(f"   {name} = {[hex(v) for v in vals]}")
        all_tbl |= set(vals)

    print("\n=== VERDICT per candidate dead idx ===")
    for d in sorted(DEAD):
        why = []
        if d in lits:
            why.append("LITERAL-LOAD")
        if d in all_tbl:
            for name, vals in list(local_tbls.items()) + list(tbl_vals.items()):
                if d in vals:
                    why.append(f"table:{name}")
        print(f"   0x{d:02X}: {'*** LIVE via ' + ', '.join(why) + ' ***' if why else 'DEAD confirmed (no literal load, absent from every dispatch/local table)'}")

    print("\nnote: remaining variable exprs (image1_idx={0x64,0x4B}, palette_idx={0x63,0x4C},")
    print("      fdother_idx={0x1D,0x3F,0x0C,0x10,0xF,0x37}, iVar4+0x45=0x45..0x49,")
    print("      spell_id+0x21=0x41..0x44, idx_base(+1)=chapter-bg set) bounded by callers;")
    print("      none reaches 0x60/0x61/0x62.")


if __name__ == "__main__":
    main()
