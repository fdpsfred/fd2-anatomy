#!/usr/bin/env python3
"""blockcov.py -- the block-coverage build: which basic blocks of the game functions a run executed.

The production build of the same src/ with the same compiler flags (no -ep), linked with one more
generated object, fd2bb.obj, after the src objects. Through the CRT's XI init table it runs before
main: it hooks exception 3 (DPMI 0202h / 0203h) and writes INT 3 (0xCC) over the first byte of
every basic block of every game function (fd2_*, main), keeping the original bytes. The first
time a block runs, the handler sets the block's bit in a hit bitmap, writes the original byte
back and resumes at the block; an INT 3 that is not a planted one goes to the previous handler.
The bitmap lives in the running image, so every whole-game differential snapshot holds the
blocks run so far.

Block starts come from the production build (the reference build) and are its addresses; the
coverage build's _TEXT is that build's, byte for byte but for the fixups that point to data
(check_build). Every game function is walked from its entry by code_compare.Build.walk_from (the
walk of tools/code_compare/: it follows branches and calls to unnamed code, stops at other
entries); the targets of every jump table a walked instruction refers to are walked as well. A
block starts at the entry, at a jump-table target, at a followed branch or call target, after a
conditional branch and after a call. Other fixup targets inside a function's window are not
starts, and check_unreached allows only two kinds: a CRT init routine (it lies in a game
function's window and is reached only through XI) and data in the code segment that instructions
read or write in place (the C compiler puts the initial values of local arrays in front of a
module's first function when it compiles for the flat memory model).

fd2bb.obj has one code segment COVT (class CODE, placed after _TEXT) with the init routine, the
handler, the variables, the start table (offsets from the lowest start), a start bitmap, the hit
bitmap and the backup of the original bytes; they must not go to DGROUP (the larger data object
could move from below the code object to above it, away from where the production build has it). It declares XIB, XI, XIE in this order (it is read before the
library's cstart, and wlink orders segments as it first sees them) and one XI entry (near,
priority XI_PRIORITY, after the library's entries). Exception 3 needs the DPMI exception handler
(0203h): the protected-mode interrupt vector (0205h) does not receive INT 3.

Differences from the production build: the XI entry (6 bytes) moves YI and _BSS (and STACK when
they cross its alignment); at run time the objects are placed as the production build's are
(check_placement: the data object at the same physical address, or on the first page after the code
object in both builds, the code object on the first page after the loader's copy of the LE tables,
which begins at the same address; the coverage build's tables are longer, so its code object is one
page higher whenever the production build's tables end within that difference of a page's end); the
traps make a run a little longer in game time (one BIOS tick on ch20_end_turn) and about a fifth
longer in wall time. No asm_align gate: the coverage build's code pages are written at run time,
and its _TEXT is checked against the reference build of the same src/ instead.

Output: workspace/wgd/blockcov/ref/out/ (the reference build), workspace/wgd/blockcov/cov/out/
FD2.EXE, fd2.map and blockcov.json (the starts and the layout the reader needs, and every game
function's code_compare fingerprint in the reference build).

Changed blocks (changed_blocks, changed_report; cases.py run --cov --changes): a code_compare
result whose newer build is the reference build (checked by the EXE's sha256) names changed
instructions by that build's addresses, which are the coverage build's too; each lies in one
block (block_members), and whether the block ran is read from this differential's bitmaps.

Usage:
  python tools/wgd/blockcov.py build
  python tools/wgd/blockcov.py read RUN_DIR       # a wgd run of the coverage build -> blocks.json
  python tools/wgd/blockcov.py verify CASE... [--jobs N]
  python tools/wgd/blockcov.py timing CASE [--rounds N]
"""
from __future__ import annotations

import argparse
import bisect
import concurrent.futures
import hashlib
import json
import re
import shutil
import struct
import sys
import traceback
from pathlib import Path

import keystone as ks

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
for _d in ("code_compare", "fd2_build", "ail_extract", "asm_align", "shared_cache", "dosbox_slots"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import asm_align as AA  # noqa: E402
import build_fd2  # noqa: E402
import code_compare as CC  # noqa: E402
import decode as D  # noqa: E402
import dosbox_slots  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import omf_writer as O  # noqa: E402
import shared_cache  # noqa: E402
import snapshot as S  # noqa: E402

WS = REPO / "workspace" / "wgd" / "blockcov"
REF_DIR = WS / "ref"
COV_DIR = WS / "cov"
REF_EXE, REF_MAP = REF_DIR / "out" / "FD2.EXE", REF_DIR / "out" / "fd2.map"
EXE, MAP = COV_DIR / "out" / "FD2.EXE", COV_DIR / "out" / "fd2.map"
INFO = COV_DIR / "out" / "blockcov.json"
OBJ_NAME = "fd2bb.obj"
RUN_OUT = "blocks.json"
CODE_OBJ = 1

# Watcom CRT init-table entry (XI), the layout __InitRtns reads (the C library's struct rt_init,
# packed: rtn_type, priority, routine; check_xi checks that XI is whole entries of this size and
# that the library's own entries fit it): rtn_type (0 = near), priority, 32-bit routine offset; the
# library's entries have priorities 0x00..0x3F here (check_build checks it), so 0x40 runs after
# them, before main
XI_ENTRY = 6
XI_PRIORITY = 0x40
XI_NEAR = 0
# DPMI 0.9 (int 31h): 0202h get / 0203h set processor exception handler (BL = exception, CX:EDX)
STATUS = {0: "init routine did not run", 1: "planted", 2: "DPMI 0202h failed",
          3: "DPMI 0203h failed"}
PLANTED = 1

# Placeholders for the COVT offsets the code refers to: each becomes a 32-bit fixup to COVT
PH_NAMES = ("DSSEL", "BASE", "OLDOFF", "OLDSEL", "STATUS", "TABLE", "LEADER", "HIT", "SHADOW",
            "HANDLER")
PH = {n: 0x5A5A0010 + 0x100 * i for i, n in enumerate(PH_NAMES)}

# 06 / 07 / 1E / 1F: push es, pop es, push ds, pop ds in 32-bit form (keystone would add 66h).
# The handler is entered on the DPMI exception frame: [esp] return EIP, +4 return CS, +8 error
# code, +12 EIP, +16 CS, +20 EFLAGS, ... (DPMI 0.9, function 0203h); four pushes (16 bytes) come
# first, so the faulting EIP is [esp+28] and its CS [esp+32]. INT 3 is a trap: EIP is past it.
ASM = """
start:
  pushfd
  pushad
  .byte 0x06
  mov word ptr [{DSSEL}], ds
  mov dword ptr [{STATUS}], 2
  mov ax, 0x0202
  mov bl, 3
  int 0x31
  jc done
  mov dword ptr [{OLDOFF}], edx
  mov word ptr [{OLDSEL}], cx
  .byte 0x1e
  .byte 0x07
  mov edi, {HIT}
  mov ecx, {HITDW}
  xor eax, eax
  cld
  rep stosd
  mov dword ptr [{STATUS}], 3
  mov ax, 0x0203
  mov bl, 3
  mov cx, cs
  mov edx, {HANDLER}
  int 0x31
  jc done
  mov esi, {TABLE}
  mov ecx, {N}
  mov ebx, dword ptr [{BASE}]
  mov edi, {SHADOW}
plant:
  lodsd
  mov dl, byte ptr [ebx+eax]
  mov byte ptr [edi+eax], dl
  mov byte ptr [ebx+eax], 0xcc
  dec ecx
  jnz plant
  mov dword ptr [{STATUS}], 1
done:
  .byte 0x07
  popad
  popfd
  ret
handler:
  .byte 0x1e
  push eax
  push ebx
  push edx
  mov ds, word ptr cs:[{DSSEL}]
  mov eax, dword ptr [esp+32]
  mov bx, cs
  cmp ax, bx
  jne notours
  mov eax, dword ptr [esp+28]
  dec eax
  mov ebx, eax
  sub ebx, dword ptr [{BASE}]
  cmp ebx, {SPAN}
  jae notours
  bt dword ptr [{LEADER}], ebx
  jnc notours
  bts dword ptr [{HIT}], ebx
  jc notours
  mov dl, byte ptr [{SHADOW} + ebx]
  mov byte ptr [eax], dl
  mov dword ptr [esp+28], eax
  pop edx
  pop ebx
  pop eax
  .byte 0x1f
  retf
notours:
  pop edx
  pop ebx
  pop eax
  .byte 0x1f
  ljmp cs:[{OLDOFF}]
"""
VAR_BYTES = 4 + 4 + 6 + 2 + 4       # DSSEL, BASE, OLDOFF (offset + selector), pad, STATUS


class BlockError(Exception):
    """The build, the starts or a run's bitmap break a rule of the block-coverage build."""


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# --- block starts ----------------------------------------------------------------------------

def function_blocks(B: CC.Build, fn: str) -> tuple[list[int], list[int]]:
    """(block starts in walk order, walked instruction addresses in walk order) of fn."""
    entry, _ = B.functions[fn]
    seen, order, leaders, pending = set(), [], {entry}, [entry]
    while pending:
        new = B.walk_from(entry, pending, seen)
        order += new
        pending = []
        for a in new:
            d = B.decode(a)
            for s in B.fixups_in(a, a + d.size):
                t = B.fix[s]
                if t == s:
                    continue
                for ts in B.table_at(t):            # a jump table this instruction indexes
                    c = B.fix[ts]
                    if B.follows(c, entry):
                        leaders.add(c)
                        if c not in seen:
                            pending.append(c)
    for a in order:
        d = B.decode(a)
        if d.kind == "bad":
            raise BlockError("%s: undecodable instruction at 0x%X" % (fn, a))
        op = d.bytes[AA.strip_prefix(d.bytes):]
        if op[:1] == b"\xcc" or op[:2] == b"\xcd\x03":
            raise BlockError("%s: INT 3 already in game code at 0x%X" % (fn, a))
        if d.kind in ("jmp", "jcc", "call") and B.follows(d.target, entry):
            leaders.add(d.target)
        if d.kind == "jcc" or d.call:
            leaders.add(a + d.size)
    # a start no walk reached (the instruction after a call at the end of the code object) is
    # not a start
    return [a for a in order if a in leaders], order


def is_game_function(name: str) -> bool:
    return name.startswith("fd2_") or name == "main"


def block_starts(B: CC.Build) -> dict:
    """{"functions": {fn: [starts in walk order]}, "entries": {fn: entry}, "owners": {start:
    [fn]}, "instructions": n, "unreached": [(address, window function, fixup sites)]}."""
    functions, entries, owners, sizes = {}, {}, {}, {}
    for fn in sorted(n for n in B.functions if is_game_function(n)):
        leaders, order = function_blocks(B, fn)
        functions[fn] = leaders
        entries[fn] = B.functions[fn][0]
        for a in leaders:
            owners.setdefault(a, []).append(fn)
        for a in order:
            sizes[a] = B.decode(a).size
    if not functions:
        raise BlockError("no game function in the map")
    # every start is an instruction boundary in every walk that covers its bytes
    for p, n in sizes.items():
        for q in range(p + 1, p + n):
            if q in owners or q in sizes:
                raise BlockError("0x%X lies inside the walked instruction at 0x%X" % (q, p))
    sites = {}
    for s, t in B.fix.items():
        sites.setdefault(t, []).append(s)
    unreached = []
    for fn in functions:
        entry, wend = B.functions[fn]
        for t in B.code_targets:        # code_compare's extra starts and its data alike
            if entry <= t < wend and t not in sizes:
                unreached.append((t, fn, sorted(sites[t])))
    return {"functions": functions, "entries": entries, "owners": owners,
            "instructions": len(sizes), "unreached": sorted(unreached)}


# --- fd2bb.obj -------------------------------------------------------------------------------

def assemble(n: int, span: int, hitdw: int) -> tuple[bytearray, int, list]:
    """(code, handler offset, [(offset, placeholder name)]) of the init routine and handler."""
    src = ASM.format(N=n, HITDW=hitdw, SPAN=span, **{k: hex(v) for k, v in PH.items()})
    K = ks.Ks(ks.KS_ARCH_X86, ks.KS_MODE_32)
    code = bytearray(K.asm(src, 0)[0])
    hoff = len(K.asm(src.split("handler:")[0], 0)[0])
    if code[hoff] != 0x1E:
        raise BlockError("handler offset 0x%X does not hold push ds" % hoff)
    refs = []
    for name, val in PH.items():
        want = len(re.findall(r"\{%s\}" % name, ASM))
        pat = val.to_bytes(4, "little")
        found = [m.start() for m in re.finditer(re.escape(pat), bytes(code))]
        if len(found) != want:
            raise BlockError("placeholder %s found %d times, used %d" % (name, len(found), want))
        refs += [(k, name) for k in found]
    return code, hoff, sorted(refs)


def plan(starts: dict) -> dict:
    """COVT for these starts: {"lay": offsets of its parts and the numbers fd2bb needs, "refs":
    [(offset, part)] the 32-bit fields that hold COVT + lay[part] once linked, "head": its first
    lay["HIT"] bytes with those fields zero (code, variables, start table, start bitmap; the
    hit bitmap and the backup that follow are zero)}."""
    leaders = sorted(starts["owners"])
    entries = starts["entries"]
    base_fn = min(entries, key=lambda f: (entries[f], f))
    base = entries[base_fn]
    if leaders[0] != base:
        raise BlockError("the lowest start 0x%X is not the lowest game entry 0x%X (%s)"
                         % (leaders[0], base, base_fn))
    deltas = [a - base for a in leaders]
    span = deltas[-1] + 1
    hitdw = (span + 31) // 32
    code, hoff, refs = assemble(len(deltas), span, hitdw)
    lay = {"handler": hoff}
    lay["vars"] = (len(code) + 3) & ~3
    lay["DSSEL"], lay["BASE"] = lay["vars"], lay["vars"] + 4
    lay["OLDOFF"], lay["OLDSEL"] = lay["vars"] + 8, lay["vars"] + 12
    lay["STATUS"] = lay["vars"] + 16
    lay["TABLE"] = lay["vars"] + VAR_BYTES
    lay["LEADER"] = lay["TABLE"] + 4 * len(deltas)
    lay["HIT"] = lay["LEADER"] + 4 * hitdw
    lay["SHADOW"] = lay["HIT"] + 4 * hitdw
    lay["HANDLER"] = hoff
    lay.update(base_function=base_fn, base=base, span=span, hit_dwords=hitdw,
               starts=len(deltas), size=lay["SHADOW"] + span)
    for k, _ in refs:
        code[k:k + 4] = bytes(4)
    head = bytearray(lay["HIT"])
    head[:len(code)] = code
    for i, dl in enumerate(deltas):
        head[lay["TABLE"] + 4 * i:lay["TABLE"] + 4 * i + 4] = dl.to_bytes(4, "little")
        head[lay["LEADER"] + dl // 8] |= 1 << (dl % 8)
    return {"lay": lay, "refs": refs, "head": bytes(head)}


def make_obj(p: dict) -> bytes:
    """fd2bb.obj of a plan(): COVT, XIB / XI / XIE with the XI entry, the public names."""
    lay, hoff = p["lay"], p["lay"]["handler"]
    m = O.OmfModule("fd2bb", comment_tag=None)
    covt = m.add_segment("COVT", "CODE", length=lay["size"])
    xib = m.add_segment("XIB", "DATA", length=0, dword_align=False)
    xi = m.add_segment("XI", "DATA", length=XI_ENTRY, dword_align=False)
    xie = m.add_segment("XIE", "DATA", length=0, dword_align=False)
    flat = m.add_group("FLAT", [])
    m.add_group("DGROUP", [xib, xi, xie])
    e_base = m.add_extdef(lay["base_function"])

    def covt_fx(disp):
        return lambda o: O.fixupp_subrecord(self_relative=False, location=9,
                                            data_record_offset=o, frame_method=1,
                                            frame_index=flat, target_method=0,
                                            target_index=covt, target_displacement=disp)

    def ext_fx(idx):
        return lambda o: O.fixupp_subrecord(self_relative=False, location=9,
                                            data_record_offset=o, frame_method=1,
                                            frame_index=flat, target_method=2,
                                            target_index=idx, target_displacement=0)
    fx = [(k, covt_fx(lay[name])) for k, name in p["refs"]]
    fx.append((lay["BASE"], ext_fx(e_base)))
    # the hit bitmap and the backup get no LEDATA (zero); the init routine clears the bitmap
    _ledata(m, covt, p["head"], fx)
    _ledata(m, xi, bytes([XI_NEAR, XI_PRIORITY, 0, 0, 0, 0]), [(2, covt_fx(0))])
    for nm, off in (("fd2bb_start", 0), ("fd2bb_handler", hoff), ("fd2bb_vars", lay["vars"]),
                    ("fd2bb_status", lay["STATUS"]), ("fd2bb_table", lay["TABLE"]),
                    ("fd2bb_leader", lay["LEADER"]), ("fd2bb_hit", lay["HIT"]),
                    ("fd2bb_shadow", lay["SHADOW"])):
        m.add_pubdef(covt, nm, off)
    return m.build()


def _ledata(m, seg, data: bytes, fixups):
    """LEDATA records of at most 1024 bytes, never splitting a fixed-up dword."""
    i = 0
    while i < len(data):
        j = min(len(data), i + 1024)
        for off, _ in fixups:
            if i <= off < j < off + 4:
                j = off
        m.add_ledata(seg, i, bytes(data[i:j]), [mk(off - i) for off, mk in fixups if i <= off < j])
        i = j


# --- the build and its checks ----------------------------------------------------------------

SEG_LINE = re.compile(r"^(\S+)\s+(\S+)\s+(?:(\S+)\s+)?([0-9a-fA-F]{4}):([0-9a-fA-F]{8})\s+"
                      r"([0-9a-fA-F]{8})\s*$")


def map_segments(map_text: str) -> list[tuple[str, int, int, int]]:
    """[(segment, object, offset, size)] of the map's Segments table, in its order."""
    out, on = [], False
    for line in map_text.splitlines():
        if "|   Segments   |" in line:
            on = True
            continue
        if on and "|   Memory Map   |" in line:
            break
        m = SEG_LINE.match(line) if on else None
        if m:
            out.append((m.group(1), int(m.group(4), 16), int(m.group(5), 16), int(m.group(6), 16)))
    return out


def check_xi(C: CC.Build, map_text: str) -> None:
    """XIB, XI, XIE are consecutive in this order, fd2bb's entry lies between XIB and XIE (the
    CRT's __InitRtns scans that range) and points to fd2bb_start, near, priority XI_PRIORITY,
    and every other XI entry has a lower priority."""
    segs = map_segments(map_text)
    names = [s[0] for s in segs]
    if not all(n in names for n in ("XIB", "XI", "XIE")):
        raise BlockError("the map lacks XIB / XI / XIE")
    i = names.index("XIB")
    if names[i:i + 3] != ["XIB", "XI", "XIE"]:
        raise BlockError("XIB, XI, XIE are not consecutive: %s" % names[i:i + 3])
    (_, ob, xb, zb), (_, ox, xx, zx), (_, oe, xe, _) = segs[i:i + 3]
    if not (ob == ox == oe and xb + zb == xx and xx + zx == xe):
        raise BlockError("XIB, XI, XIE do not follow each other")
    base = C.objs[ox - 1]["base_addr"]
    lo, hi = base + xx, base + xe
    if (hi - lo) % XI_ENTRY:
        raise BlockError("XI is not a whole number of entries")
    # fd2bb's entry has no symbol of its own: a name at the start of XI would change how the
    # CRT's fixups to XIB are written, which check_text compares
    img, mine = C.image.img, []
    for a in range(lo, hi, XI_ENTRY):
        if C.fix.get(a + 2) == C.addr["fd2bb_start"]:
            mine.append(a)
            if img[a] != XI_NEAR or img[a + 1] != XI_PRIORITY:
                raise BlockError("fd2bb's XI entry is not (near, 0x%X)" % XI_PRIORITY)
        elif img[a + 1] >= XI_PRIORITY:
            raise BlockError("the XI entry at 0x%X has priority 0x%X, not below fd2bb's"
                             % (a, img[a + 1]))
    if len(mine) != 1:
        raise BlockError("%d XI entries between XIB and XIE point to fd2bb_start" % len(mine))


def check_unreached(B: CC.Build, starts: dict, map_text: str) -> None:
    """A fixup target in a game function's window that no walk reaches is allowed only when
      - every fixup to it lies in the CRT's init or exit table (XIB..XIE, YIB..YIE): a routine
        the CRT runs around main, not game code; or
      - every fixup to it is the displacement of a memory operand of an instruction other than
        LEA, one that the block walk of the function around the fixup reaches (a referring
        function that is no game function is walked for this): data that code reads or writes
        in place. Code is entered by falling into it, by a branch or call (the walks cover
        these) or through an address value, and an address value is a fixup of another kind (an
        immediate, LEA, a pointer in data); the displacement of an accessed operand yields none.
    Any other would be game code without block starts."""
    segs = {sg[0]: sg for sg in map_segments(map_text)}
    tables = []
    for first, last in (("XIB", "XIE"), ("YIB", "YIE")):
        if first not in segs or last not in segs:
            raise BlockError("the map lacks %s / %s" % (first, last))
        _, ob, xb, _ = segs[first]
        _, oe, xe, ze = segs[last]
        base = B.objs[ob - 1]["base_addr"]
        tables.append((base + xb, B.objs[oe - 1]["base_addr"] + xe + ze))
    at_entry = {e: fn for fn, (e, _) in sorted(B.functions.items(), reverse=True)}
    entries = sorted(at_entry)
    walked = {}

    def accessed(s: int) -> bool:
        i = bisect.bisect_right(entries, s) - 1
        if i < 0 or not B.code_lo <= s < B.code_hi:
            return False
        fn = at_entry[entries[i]]
        if fn not in walked:
            walked[fn] = set(function_blocks(B, fn)[1])
        return B.accessed_at(s, walked[fn])

    for a, fn, sites in starts["unreached"]:
        if sites and all(any(lo <= s < hi for lo, hi in tables) for s in sites):
            continue
        if sites and all(accessed(s) for s in sites):
            continue
        raise BlockError("0x%X in the window of %s is reached by no walk but referred to from "
                         "%s" % (a, fn, ", ".join("0x%X" % x for x in sites)))


def check_text(R: CC.Build, C: CC.Build, r_map: str, c_map: str) -> dict:
    """BEGTEXT and _TEXT of the coverage build C are those of the reference R: same place and
    size, every byte that is no fixup the same, fixups at the same positions, a fixup to code
    with the same target, a fixup to data to the same place in the same map segment (XI is one
    entry longer, so the symbols after it move). -> counts."""
    r_segs, c_segs = map_segments(r_map), map_segments(c_map)
    rs = {s[0]: s for s in r_segs}
    cs_ = {s[0]: s for s in c_segs}
    for seg in ("BEGTEXT", "_TEXT"):
        if seg not in rs or rs[seg] != cs_.get(seg):
            raise BlockError("%s differs: %s / %s" % (seg, rs.get(seg), cs_.get(seg)))
    _, obj, off, size = rs["_TEXT"]
    if obj != CODE_OBJ or rs["BEGTEXT"][1] != CODE_OBJ or rs["BEGTEXT"][2] != 0:
        raise BlockError("BEGTEXT / _TEXT are not at the start of object %d" % CODE_OBJ)
    lo = R.code_lo
    hi = lo + off + size
    if C.code_lo != lo:
        raise BlockError("object %d is at 0x%X, the reference's at 0x%X" % (CODE_OBJ, C.code_lo, lo))
    rf, cf = R.fixups_in(lo, hi), C.fixups_in(lo, hi)
    if rf != cf:
        only = sorted(set(rf) ^ set(cf))
        raise BlockError("fixup positions differ in _TEXT, first at 0x%X" % only[0])
    mask = set()
    for s in rf:
        mask.update(range(s, s + CC.FIXUP_SIZE))
    ri, ci = R.image.img, C.image.img
    for a in range(lo, hi):
        if a not in mask and ri[a] != ci[a]:
            raise BlockError("_TEXT byte 0x%X differs: %02X / %02X" % (a, ri[a], ci[a]))
    moved = {}
    for s in rf:
        tr, tc = R.fix[s], C.fix[s]
        if R.code_lo <= tr < R.code_hi:
            if tc != tr:
                raise BlockError("the fixup at 0x%X to code 0x%X points to 0x%X" % (s, tr, tc))
            continue
        pr, pc = segment_place(R, r_segs, tr), segment_place(C, c_segs, tc)
        if not pr & pc:
            raise BlockError("the fixup at 0x%X points to %s, the reference's to %s"
                             % (s, pc, pr))
        # object 1 is longer, so the linear addresses of the other objects differ throughout;
        # a moved target is one at another offset in its object
        if tc - C.obj_of(tc)["base_addr"] != tr - R.obj_of(tr)["base_addr"]:
            seg = min(pr & pc)[0]
            moved[seg] = moved.get(seg, 0) + 1
    return {"fixups": len(rf), "moved_data_fixups": moved}


def segment_place(B: CC.Build, segs: list, t: int) -> set:
    """Every way to write an address from the map's Segments table: (the non-empty segment that
    holds it, offset) and ('end of ' + a non-empty segment that ends at it, 0). Two addresses
    are the same place when one way is the same: the CRT's pointer to the end of XI is the end
    of XI and the start of YI in both builds; its pointer to the end of _BSS is also the start of
    STACK only in a build whose _BSS ends on STACK's alignment."""
    out = set()
    for name, obj, off, size in segs:
        lo = B.objs[obj - 1]["base_addr"] + off
        if size and lo <= t < lo + size:
            out.add((name, t - lo))
        if size and lo + size == t:
            out.add(("end of " + name, 0))
    return out


def build(timeout: int = 300) -> int:
    """The reference build, its block starts, fd2bb.obj, the coverage build and its checks;
    0 iff all of them passed."""
    for d in (REF_DIR, COV_DIR):
        shutil.rmtree(d / "out", ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
    if build_fd2.build(REF_DIR, with_map=True, timeout=timeout, gate=False):
        print("blockcov: the reference build failed")
        return 1
    R = CC.Build(REF_EXE, REF_MAP)
    starts = block_starts(R)
    try:
        check_unreached(R, starts, REF_MAP.read_text(encoding="latin-1"))
    except BlockError as e:
        print("blockcov: check failed: %s" % e)
        return 1
    p = plan(starts)
    lay = p["lay"]
    (COV_DIR / OBJ_NAME).write_bytes(make_obj(p))
    if build_fd2.build(COV_DIR, extra_objs=[OBJ_NAME], with_map=True, timeout=timeout,
                       gate=False):
        print("blockcov: the coverage build failed")
        return 1
    try:
        C = CC.Build(EXE, MAP)
        c_map = MAP.read_text(encoding="latin-1")
        check_xi(C, c_map)
        text = check_text(R, C, REF_MAP.read_text(encoding="latin-1"), c_map)
        again = block_starts(C)
        if again["functions"] != starts["functions"]:
            raise BlockError("the coverage build's block starts differ from the reference's")
        covt = C.addr["fd2bb_start"]           # offset 0 of COVT
        for key, nm in (("STATUS", "fd2bb_status"), ("HIT", "fd2bb_hit"),
                        ("LEADER", "fd2bb_leader"), ("SHADOW", "fd2bb_shadow")):
            if C.addr.get(nm) != covt + lay[key]:
                raise BlockError("%s is not at COVT + 0x%X" % (nm, lay[key]))
        if covt < R.code_lo + text_end(REF_MAP):
            raise BlockError("COVT is not placed after _TEXT")
    except BlockError as e:
        print("blockcov: check failed: %s" % e)
        return 1
    info = {"reference": {"exe": str(REF_EXE.relative_to(REPO)), "sha256": sha256(REF_EXE)},
            "sha256": sha256(EXE), "layout": lay, "covt": covt, "code_base": C.code_lo,
            "instructions": starts["instructions"],
            "entries": {f: a for f, a in starts["entries"].items()},
            "functions": starts["functions"],
            "fingerprints": fingerprints(R, starts["functions"]),
            "unreached": [[a, f, s] for a, f, s in starts["unreached"]], "text": text}
    INFO.write_text(json.dumps(info, indent=0), encoding="utf-8")
    print("blockcov: %d game functions, %d instructions, %d block starts, span 0x%X, COVT %d "
          "bytes; _TEXT fixups %d, moved to data %s; unreached window targets %d"
          % (len(starts["functions"]), starts["instructions"], lay["starts"], lay["span"],
             lay["size"], text["fixups"], text["moved_data_fixups"], len(starts["unreached"])))
    return 0


def fingerprints(B: CC.Build, functions) -> dict:
    """{fn: code_compare's fingerprint of fn in B} (compare.json's fingerprints of that build)."""
    return {fn: CC.fingerprint(B.function_tokens(fn)[0]) for fn in functions}


def text_end(map_path: Path) -> int:
    seg = {s[0]: s for s in map_segments(map_path.read_text(encoding="latin-1"))}["_TEXT"]
    return seg[2] + seg[3]


def load_info(path: Path = INFO) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


# --- reading a run ---------------------------------------------------------------------------

class BlockReader:
    """The hit bitmap of one coverage-build EXE (described by its blockcov.json) in snapshots of
    one run."""

    def __init__(self, info: dict, objects: list[S.LEObject]):
        self.info, self.objects = info, objects
        self.locator = S.Locator(objects)
        lay = info["layout"]
        self.lay, self.base, self.span = lay, lay["base"], lay["span"]
        self.starts = {a for v in info["functions"].values() for a in v}
        bm = bytearray(4 * lay["hit_dwords"])
        for a in self.starts:
            bm[(a - self.base) // 8] |= 1 << ((a - self.base) % 8)
        self.leader_bytes = bytes(bm)

    def at(self, ram: bytes, linked: int) -> int:
        """Physical address in the snapshot of an address of object 1 as linked."""
        return self.locator.base(ram, CODE_OBJ) + linked - self.info["code_base"]

    def read(self, ram: bytes) -> list[int]:
        """The block starts (addresses as linked) whose first run the bitmap records."""
        lay, covt = self.lay, self.info["covt"]
        p = self.at(ram, covt + lay["STATUS"])
        status = int.from_bytes(ram[p:p + 4], "little")
        if status != PLANTED:
            raise BlockError("fd2bb status %d: %s" % (status, STATUS.get(status, "unknown")))
        p = self.at(ram, covt + lay["LEADER"])
        if ram[p:p + len(self.leader_bytes)] != self.leader_bytes:
            raise BlockError("the start bitmap in the snapshot is not the build's (COVT misplaced)")
        p = self.at(ram, covt + lay["HIT"])
        bm = ram[p:p + 4 * lay["hit_dwords"]]
        hits = []
        for i, byte in enumerate(bm):
            for k in range(8):
                if byte >> k & 1:
                    a = self.base + 8 * i + k
                    if a not in self.starts:
                        raise BlockError("hit bit %d (0x%X) is no block start" % (8 * i + k, a))
                    hits.append(a)
        return hits

    def bases(self, ram: bytes) -> dict:
        return {str(o.number): self.locator.base(ram, o.number) for o in self.objects}


# --- where the loader put the EXE ------------------------------------------------------------
#
# DOS/4GW keeps the LE header's tables in memory for the whole run and places the code object on
# the first page after them (seen in the snapshots: the fixup record table, the last of them,
# stands unchanged right below object 1 from the first snapshot to the last). So the code
# object's physical address is the tables' address plus their length, rounded up to a page: it
# moves by a page when the tables grow across a page boundary, whatever the code is. A data
# object is below both or on the first page after the code object (rebuild_info/link/le_layout.md);
# COVT makes the code object longer, so in the second case it moves the data object.

PAGE = 0x1000


def fixup_records(exe: Path) -> tuple:
    """(offset from the LE header, bytes) of the fixup record table, the last of the LE header's
    tables the loader keeps. Header fields per the IBM LX specification, which LE shares: +0x14
    page count, +0x68 fixup page table offset, +0x6C fixup record table offset, +0x70 import
    module name table offset (all from the LE header). The fixup page table has one entry more
    than there are pages, and its last entry is the length of the record table; what follows
    in the fixup section (the import tables, one zero byte when the EXE imports nothing) is not
    part of it, and the byte after the loader's copy is not the file's."""
    d = exe.read_bytes()
    le = struct.unpack_from("<I", d, 0x3C)[0] if d[:2] == b"MZ" else 0
    if d[le:le + 2] != b"LE":
        raise BlockError("%s is not an LE image" % exe)
    pages, page_table, recs, imports = (struct.unpack_from("<I", d, le + o)[0] for o in (0x14, 0x68, 0x6C, 0x70))
    length = struct.unpack_from("<I", d, le + page_table + 4 * pages)[0]
    if recs + length != imports:
        raise BlockError("%s: the fixup record table ends at 0x%X, the import module name table "
                         "begins at 0x%X" % (exe, recs + length, imports))
    return recs, d[le + recs:le + recs + length]


def placement(exe: Path, ram: bytes, bases: dict) -> dict:
    """Where the loader put this EXE in a snapshot: {"bases": {object number: physical address},
    "le": the address its copy of the LE header's tables is laid out from (the fixup record
    table's address less its offset in the header), "end": the end of that copy, "above": the
    first page after the code object}. The copy must
    be found exactly once and the code object must begin on the first page after it. A copy
    that ends exactly on a page boundary has not been seen, so where the code object then
    begins is not known: such a run is refused."""
    off, recs = fixup_records(exe)
    at = ram.find(recs)
    if at < 0 or ram.find(recs, at + 1) >= 0:
        raise BlockError("the loader's copy of the fixup record table of %s is %s in the snapshot"
                         % (exe, "not" if at < 0 else "more than once"))
    end = at + len(recs)
    code = bases[str(CODE_OBJ)]
    if end % PAGE == 0:
        raise BlockError("the loader's tables end exactly on a page boundary (0x%X): where the "
                         "code object begins in that case has not been seen" % end)
    if code != -(-end // PAGE) * PAGE:
        raise BlockError("the code object is at 0x%X, not on the first page after the loader's "
                         "tables (they end at 0x%X)" % (code, end))
    size = next(o.size for o in S.le_objects(exe) if o.number == CODE_OBJ)
    return {"bases": bases, "le": at - off, "end": end, "above": -(-(code + size) // PAGE) * PAGE}


def check_placement(found: dict, reference: dict) -> None:
    """The coverage build runs where the reference build does: the loader's tables laid out from
    the same address, (by placement) each code object on the first page after its own tables, and
    every other object at the same physical address or, when the reference build has it on the
    first page after the code object, on that page here too. The addresses then differ only by
    what the lengths of the tables and of the code object make of them."""
    show = lambda d: {k: hex(v) for k, v in d.items()}
    fb, rb = found["bases"], reference["bases"]
    code = str(CODE_OBJ)
    want = {k: found["above"] if v == reference["above"] else v for k, v in rb.items()}
    if set(fb) != set(rb) or any(fb[k] != want[k] for k in fb if k != code):
        raise BlockError("physical object addresses %s, the reference build's %s" % (show(fb), show(rb)))
    if found["le"] != reference["le"]:
        raise BlockError("the loader's tables are laid out from 0x%X, the reference build's from 0x%X"
                         % (found["le"], reference["le"]))


# The placement of the reference build: one short run (the CH01 battle-start save, load, one
# Esc), kept in the shared cache under the reference EXE and what the run depends on.
BASES_NAMESPACE = "wgd_blockcov_bases"
BASES_SAV = REPO / "tests" / "saves" / "battle" / "ch01.sav"
BASES_SCHED = "gap=9 rest=100\n+60 esc*6 up enter   # load\n+300 esc\n"
BASES_FILE = "placement.json"


def bases_inputs(ref_exe: Path) -> dict:
    """The map is not an input: line 3 is the time it was made, and the object places depend on
    the EXE alone (the map only names the symbols the run's decoding reads)."""
    import origcache
    ins = {"exe": ref_exe, "game_files": origcache.game_files(dosrun.GAME_DIR),
           "save": BASES_SAV, "schedule": BASES_SCHED.encode(), "toolchain": keyinj.toolchain(),
           "dosbox": dosbox_slots.executable_digest(),
           "keyinj.S": origcache.source_text(keyinj.SOURCE),
           "blockcov.py": origcache.code_part(Path(__file__))}
    for name in ("dosrun.py", "keyinj.py", "snapshot.py", "decode.py"):
        ins[name] = origcache.code_part(HERE / name)
    return ins


def reference_placement(ref_exe: Path = REF_EXE, ref_map: Path = REF_MAP) -> dict:
    """placement() of the reference build at run time."""
    ins = bases_inputs(ref_exe)
    entry = shared_cache.lookup(BASES_NAMESPACE, "objects", ins)
    if entry is not None:
        return json.loads((entry / BASES_FILE).read_text(encoding="utf-8"))
    run_dir = WS / "bases_run"
    shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir(parents=True)
    sched = WS / "bases.sched"
    sched.write_text(BASES_SCHED, encoding="utf-8")
    meta = D.run(run_dir, ref_exe, ref_map, BASES_SAV, sched, "fixed 20000", True,
                 label="blockcov/reference bases")
    if meta["ended"] != "done":
        raise BlockError("the reference run ended '%s'" % meta["ended"])
    ram = S.guest_ram(run_dir / "snap" / "last.sav")
    objects = S.le_objects(ref_exe)
    loc = S.Locator(objects)
    place = placement(ref_exe, ram, {str(o.number): loc.base(ram, o.number) for o in objects})

    def fill(dest: Path) -> None:
        (dest / BASES_FILE).write_text(json.dumps(place), encoding="utf-8")
    shared_cache.store(BASES_NAMESPACE, "objects", ins, fill)
    return place


def reference_bases(ref_exe: Path = REF_EXE, ref_map: Path = REF_MAP) -> dict:
    """{object number: physical address} of the reference build at run time."""
    return reference_placement(ref_exe, ref_map)["bases"]


def read_run(run_dir: Path, info: dict | None = None) -> dict:
    """blocks.json of a wgd run of the coverage build (run_dir = workspace/wgd/<case>/<tag>, the
    EXE that ran in <tag>_exe/): the bitmap of the run's last readable snapshot (last.sav), with
    the placement of the EXE checked against the reference build's (check_placement)."""
    if info is None:
        if not INFO.is_file():
            raise BlockError("%s does not exist: run `blockcov.py build` first" % INFO)
        info = load_info()
    exe = run_dir.parent / (run_dir.name + "_exe") / "FD2.EXE"
    if sha256(exe) != info["sha256"]:
        raise BlockError("%s is not the coverage build blockcov.json describes" % exe)
    ref = REPO / info["reference"]["exe"]
    if sha256(ref) != info["reference"]["sha256"]:
        raise BlockError("%s is no longer the reference build of blockcov.json" % ref)
    meta = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    # decode.decode copies this very snapshot (the last in emulated order) to last.sav
    last = D.in_emulated_order(meta["snapshots"])[-1]
    ram = S.guest_ram(run_dir / "snap" / "last.sav")
    reader = BlockReader(info, S.le_objects(exe))
    hits = reader.read(ram)
    reference = reference_placement(ref, ref.with_name("fd2.map"))
    place = placement(exe, ram, reader.bases(ram))
    check_placement(place, reference)
    found = place["bases"]
    hs = set(hits)
    entered = sorted(f for f, e in info["entries"].items() if e in hs)
    out = {"snap": last["snap"], "keys_read": last["keys_read"], "tick": last["tick"],
           "bases": found, "reference_bases": reference["bases"], "blocks": len(hits),
           "functions": entered,
           "partial": sorted(f for f in entered if not hs.issuperset(info["functions"][f])),
           "hits": sorted(hits)}
    (run_dir / RUN_OUT).write_text(json.dumps(out, indent=0), encoding="utf-8")
    return out


# --- the changed blocks of a rewrite ---------------------------------------------------------

# why a changed instruction or block goes to the static-review list
NOT_RUN = "案例集沒有走到"
NOT_WALKED = "不在區塊涵蓋的走訪內"
NOT_GAME = "不是遊戲函式，沒有區塊涵蓋"
REMOVED_FUNCTION = "只有改寫前的建置有這個函式"
REMOVED_DATA = "只有改寫前的建置有這個資料區段"
UNREFERENCED_DATA = "改變的資料區段沒有被任何受影響的函式引用"
HEADER = "LE 標頭改變"


def block_members(B: CC.Build, fn: str) -> dict:
    """{walked instruction of fn: the start of its block}. A block runs from its start through
    the instructions that follow it in address order, up to the next start, an instruction that
    ends the path or jumps, or an address the walk did not reach; every walked instruction lies
    in exactly one block of the function."""
    leaders, order = function_blocks(B, fn)
    walked, ls = set(order), set(leaders)
    out = {}
    for s in leaders:
        a = s
        while True:
            if a in out:
                raise BlockError("%s: 0x%X lies in the blocks of 0x%X and 0x%X" % (fn, a, out[a], s))
            out[a] = s
            d = B.decode(a)
            if d.kind in ("end", "bad", "jmp"):
                break
            a += d.size
            if a in ls or a not in walked:
                break
    if set(out) != walked:
        raise BlockError("%s: walked instructions in no block, first 0x%X"
                         % (fn, min(walked - set(out))))
    return out


def changed_blocks(compare: dict, info: dict, B: CC.Build) -> dict:
    """The blocks of the reference build B (described by `info`, blockcov.json) that a
    code_compare result (`compare`, compare.json, whose newer build has B's machine code) marks
    changed: {"functions": {fn: {"why", "blocks": [starts], "outside": [addresses]}},
    "not_game": [functions], "other": [{"item", "reason"}]}.
      why "changed": a function of both builds whose code differs; its blocks are those holding
        an instruction of changed_instructions, and for a deletion also the instruction before
        it in code_compare's walk order (the deleted instructions sat between the two; outside:
        such an instruction no block walk reaches, e.g. one walked only from a fixup target of
        the function's window)
      why "new": a function only the newer build has; every block
      why "data": a function whose code is the same but that refers to a differing data
        segment; the blocks holding an instruction that refers to one (every block when none is
        found: the reference was in the older build only)
    A function of `compare` that is no game function (CRT, vendor) has no blocks: not_game.
    What no block can stand for goes to `other`: functions and data segments only the older
    build has, differing or new data segments no function of the lists above refers to (only
    data refers to them), and LE header differences."""
    want_sha = info["reference"]["sha256"]
    got_sha = compare.get("new", {}).get("sha256")
    if got_sha != want_sha:
        raise BlockError("the newer build of the code_compare result (sha256 %s) is not the "
                         "reference build of blockcov.json (%s)" % (got_sha, want_sha))
    funcs = compare["functions"]
    data = set(compare["data"]["different"]) | set(compare["data"]["only_new"])
    want = [(fn, "changed") for fn in funcs["different"]] + \
        [(fn, "new") for fn in funcs["only_new"]] + \
        [(fn, "data") for fn in funcs["affected_by_data"]]
    out, not_game, referenced = {}, [], set()
    for fn, why in want:
        if fn not in B.functions:
            raise BlockError("%s is not a function of the reference build" % fn)
        toks, order = B.function_tokens(fn)
        for t in toks:
            referenced |= CC.ref_names(t[1])
        if fn not in info["functions"]:
            not_game.append(fn)
            continue
        members = block_members(B, fn)
        starts = info["functions"][fn]
        if sorted(set(members.values())) != sorted(starts):
            raise BlockError("%s: the block walk differs from blockcov.json" % fn)
        if why == "changed":
            addrs = []
            for c in compare["changed_instructions"][fn]:
                a = int(c["addr"], 16) if c["addr"] is not None else starts[0]
                addrs.append(a)
                if c["kind"] == "delete" and a in order and order.index(a) > 0:
                    addrs.append(order[order.index(a) - 1])
        elif why == "new":
            addrs = list(starts)
        else:
            addrs = [a for t, a in zip(toks, order) if CC.ref_names(t[1]) & data] or list(starts)
        blocks = sorted({members[a] for a in addrs if a in members})
        outside = sorted({a for a in addrs if a not in members})
        out[fn] = {"why": why, "blocks": blocks, "outside": outside}
    other = [{"item": fn, "reason": REMOVED_FUNCTION} for fn in funcs["only_old"]]
    other += [{"item": d, "reason": REMOVED_DATA} for d in compare["data"]["only_old"]]
    other += [{"item": d, "reason": UNREFERENCED_DATA} for d in sorted(data - referenced)]
    other += [{"item": h, "reason": HEADER} for h in compare.get("header", [])]
    return {"functions": out, "not_game": sorted(not_game), "other": other}


def changed_report(changed: dict, info: dict, hits_by_case: dict) -> dict:
    """Whether the changed blocks ran in this differential. hits_by_case: {case: block starts
    the run of that case executed (blocks.json "hits")}. -> {"functions": {fn: {"status": "all"
    (every changed block ran) | "partial" (some did not) | "not entered" (no case ran its entry
    block), "why", "blocks": [{"start", "ordinal", "cases"}]}}, "static_review": [{"function",
    "start" or "address", "ordinal", "reason"} or, for what has no block (changed_blocks
    "other"), {"item", "reason"}]}; ordinal = the block's place in the function's
    walk order (its index in blockcov.json functions[fn])."""
    by_block = {}
    for case, hs in sorted(hits_by_case.items()):
        for a in hs:
            by_block.setdefault(a, []).append(case)
    funcs, review = {}, []
    for fn, c in sorted(changed["functions"].items()):
        starts = info["functions"][fn]
        rows = [{"start": "%08x" % b, "ordinal": starts.index(b), "cases": by_block.get(b, [])}
                for b in c["blocks"]]
        if starts[0] not in by_block:
            status = "not entered"
        else:
            status = "partial" if any(not r["cases"] for r in rows) else "all"
        funcs[fn] = {"status": status, "why": c["why"], "blocks": rows,
                     "outside": ["%08x" % a for a in c["outside"]]}
        review += [{"function": fn, "start": r["start"], "ordinal": r["ordinal"],
                    "reason": NOT_RUN} for r in rows if not r["cases"]]
        review += [{"function": fn, "address": "%08x" % a, "reason": NOT_WALKED}
                   for a in c["outside"]]
    review += [{"function": fn, "reason": NOT_GAME} for fn in changed["not_game"]]
    review += [{"item": o["item"], "reason": o["reason"]} for o in changed["other"]]
    return {"functions": funcs, "static_review": review}


def report_lines(rep: dict) -> list[str]:
    """The report of changed_report, one line per function and per static-review item."""
    out = []
    for fn, r in rep["functions"].items():
        missed = [b for b in r["blocks"] if not b["cases"]]
        out.append("%-44s %-11s %-7s %d changed blocks%s" % (
            fn, r["status"], r["why"], len(r["blocks"]),
            ", not run: " + " ".join("#%d@%s" % (b["ordinal"], b["start"]) for b in missed)
            if missed and r["status"] == "partial" else ""))
    for s in rep["static_review"]:
        out.append("static review: %s %s (%s)" % (
            s.get("function", s.get("item")), "#%d@%s" % (s["ordinal"], s["start"])
            if "start" in s else s.get("address", ""), s["reason"]))
    return out


# --- verification on real cases --------------------------------------------------------------

TAG = "blockcov"


def verify(names: list[str], jobs: int) -> int:
    """Build, then for every case: the original from its cache, the coverage build run, its
    bitmap read (the start and address checks), compared with the original, and the functions
    whose entry block ran and the case's length set against the case's block list in
    tests/wgd/blocks/ (cases.read_block_lists). Nothing is written to the block lists."""
    import cases as CS
    import origcache
    import wgd
    table = CS.read_cases()
    unknown = [n for n in names if n not in table]
    if unknown:
        raise SystemExit("unknown cases: %s" % ", ".join(unknown))
    if build():
        return 1
    info = load_info()
    reference_bases()           # once, before the runs (the cache is filled by one process)
    lists = CS.read_block_lists()
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        futs = {}
        for n in names:
            c = table[n]
            sav = c.save_for_run()
            futs[(n, "orig")] = pool.submit(origcache.original, n, sav, c.sched,
                                            wgd.DEFAULT_CYCLES, True)
            futs[(n, TAG)] = pool.submit(wgd.run_side, n, TAG, sav, c.sched, EXE, MAP,
                                         wgd.DEFAULT_CYCLES, True)
        meta, errors = {}, {}
        for k, f in futs.items():
            try:
                meta[k] = f.result()
            except Exception:
                errors[k] = traceback.format_exc(limit=3)
    bad = 0
    rows = []
    for n in names:
        row = {"case": n}
        if any(k[0] == n for k in errors):
            row["error"] = {k[1]: e for k, e in errors.items() if k[0] == n}
            bad += 1
            rows.append(row)
            print("%-20s RUN FAILED %s" % (n, row["error"]))
            continue
        try:
            blocks = read_run(wgd.WORK / n / TAG, info)
        except (BlockError, LookupError, ValueError) as e:
            row["error"] = {"read": str(e)}
            bad += 1
            rows.append(row)
            print("%-20s READ FAILED %s" % (n, e))
            continue
        code = wgd.compare(n, "orig", TAG, prune=False)
        res = json.loads((wgd.WORK / n / ("compare_orig_%s.json" % TAG)).read_text(
            encoding="utf-8"))
        orig, how = meta[(n, "orig")]
        row.update(agree=code == 0, judged=res["judged"], checkpoints=res["checkpoints"],
                   first_inconsistency=res["first_inconsistency"], original=how,
                   orig_ticks=orig.get("done_tick"), cov_ticks=meta[(n, TAG)].get("done_tick"),
                   blocks=blocks["blocks"], functions=len(blocks["functions"]),
                   partial=len(blocks["partial"]), keys_read=blocks["keys_read"],
                   keys=orig.get("keys"))
        if n in lists:
            want = set(lists[n].entered())
            got = set(blocks["functions"])
            row["list_only"], row["run_only"] = sorted(want - got), sorted(got - want)
            row["list_same"] = want == got and lists[n].ticks == row["orig_ticks"]
        else:
            row["list_same"] = None
        ok = row["agree"] and row["list_same"] is not False
        bad += not ok
        rows.append(row)
        print("%-20s %s %d/%d  original %s ticks %s/%s  blocks %d  functions %d (partial %d)  "
              "block list %s" % (
                  n, "agree" if row["agree"] else "DIFFER", row["judged"], row["checkpoints"],
                  how, row["orig_ticks"], row["cov_ticks"], row["blocks"], row["functions"],
                  row["partial"], {None: "none", True: "same"}.get(
                      row["list_same"], "DIFFERENT list-only %s run-only %s"
                      % (row.get("list_only"), row.get("run_only")))), flush=True)
    (WS / "verify.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return 1 if bad else 0


def timing(name: str, rounds: int) -> int:
    """Wall seconds of the production build and of the coverage build on one case, one run at a
    time, `rounds` times each (both built afresh first)."""
    import cases as CS
    import wgd
    if build():
        return 1
    c = CS.read_cases()[name]
    sav = c.save_for_run()
    walls = {"reference": [], TAG: []}
    for _ in range(rounds):
        for tag, exe, mp in (("reference", REF_EXE, REF_MAP), (TAG, EXE, MAP)):
            meta = wgd.run_side(name, "time_" + tag, sav, c.sched, exe, mp, wgd.DEFAULT_CYCLES,
                                True)
            walls[tag].append((meta["wall"], meta.get("done_tick")))
    for tag, v in walls.items():
        print("%-10s %s" % (tag, "  ".join("%ss (tick %s)" % w for w in v)))
    (WS / ("timing_%s.json" % name)).write_text(json.dumps(walls, indent=1), encoding="utf-8")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build", help="the reference and the coverage build, with their checks")
    p = sub.add_parser("read", help="blocks.json of a wgd run of the coverage build")
    p.add_argument("run_dir", type=Path)
    p = sub.add_parser("verify", help="build, run cases on the coverage build, check them")
    p.add_argument("cases", nargs="+")
    p.add_argument("--jobs", type=int, default=3)
    p = sub.add_parser("timing", help="wall time of the production and the coverage build")
    p.add_argument("case")
    p.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args(argv)
    if a.cmd == "build":
        return build()
    if a.cmd == "read":
        out = read_run(a.run_dir)
        print("%s: %d blocks, %d functions entered (%d partly), objects at %s"
              % (a.run_dir, out["blocks"], len(out["functions"]), len(out["partial"]),
                 {k: hex(v) for k, v in out["bases"].items()}))
        return 0
    if a.cmd == "verify":
        return verify(a.cases, a.jobs)
    return timing(a.case, a.rounds)


if __name__ == "__main__":
    sys.exit(main())
