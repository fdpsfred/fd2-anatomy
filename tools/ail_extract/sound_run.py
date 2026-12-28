"""Run the original FD2.EXE and a rebuild in DOSBox-X with a Sound Blaster 16 and compare what the
AIL library does in them.

    python tools/ail_extract/sound_run.py --exe EXE --map MAP

Four runs per side, in workspace/ail_extract/sound_run/<side>/:
  play   the unmodified EXE through SCHED. Read from the last snapshot: whether the music and the
         sound effect driver were installed, and where the mixer's two jump tables lead.
  lock   a copy whose CALL VMM_lock_range for the mixer is replaced by a jump to itself, so that
         the two addresses passed are still on the stack when the snapshot is taken.
  mix    a copy that stops the same way right after AIL_internal_mix_dispatch_sample has called a
         mixer function through its jump table: which function that was, and the return addresses
         on the stack the timer interrupt switches to.
  flags  a copy that stops the same way at the RET of AIL_internal_disable_interrupts_inner, behind its
         CLI: the return addresses on that stack down to the interrupt code that called it.
Addresses are compared as the block and the offset they fall on. Needs what verify_lib.py needs, and LLVM
(tools/wgd/keyinj.py).
Exit code 0: both sides pass and agree.
"""
from __future__ import annotations

import argparse
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_lib as V  # noqa: E402
for d in ("wgd", "dosbox_slots"):
    sys.path.insert(0, str(V.REPO / "tools" / d))
import dosbox_slots  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot as S  # noqa: E402

OUT = V.WS / "sound_run"
SCHED = V.REPO / "tests" / "wgd" / "ch01_new_game.sched"
SAV = V.REPO / "tests" / "saves" / "battle" / "ch01.sav"
MIXER_LOCK = ("AIL_internal_register_mix_globals", "VMM_lock_range")    # its last such call
FLAGS = ("data_fd2_audio_bgm_driver_available_flag", "data_fd2_audio_sfx_driver_available_flag")
DISPATCH, MIXER_TABLE = "AIL_internal_mix_dispatch_sample", "data_ail_dig_mixer_run_dispatch_table_b"
MIXER_INDEX = "data_ail_mix_format_flags"
MIXER_ISR, TIMER_ISR = "AIL_internal_audio_mix_isr", "AIL_internal_timer_isr_master"
DISABLE, DISABLE_INNER = "AIL_disable_interrupts", "AIL_internal_disable_interrupts_inner"
RET = b"\xc3"
ISR_STACK = "data_ail_isr_private_stack_gap_8b"     # its last bytes; the stack grows down from its end
SOUND_CARD = "[sblaster]\nsbtype=sb16\nsbbase=220\nirq=5\ndma=1\nhdma=5\nmixer=true\n"
BLASTER = "set BLASTER=A220 I5 D1 H5 P330 T6"
JMP_SELF = b"\xeb\xfe"
# Wall seconds between snapshots. A save fails now and then while DOS starts, in the first two
# seconds; without -silent DOSBox-X then opens a message box and stands still until it is closed.
SNAPSHOT_INTERVAL = 10


def write_conf(run_dir: Path) -> Path:
    """dosrun's configuration with the sound card, BLASTER set in front of the first command."""
    conf = dosrun.write_conf(run_dir, "fixed 20000", True, SNAPSHOT_INTERVAL, True)
    text = conf.read_text(encoding="latin-1")
    first = "\nKEYINJ.COM\n"
    if first not in text:
        raise SystemExit("dosrun's configuration does not start with KEYINJ.COM")
    conf.write_text(SOUND_CARD + "\n" + text.replace(first, "\n" + BLASTER + first), encoding="latin-1")
    return conf


def halted_copy(exe: Path, address: int, out: Path) -> None:
    """Copies exe with the instruction at a link address replaced by a jump to itself."""
    d = bytearray(Path(exe).read_bytes())
    le = struct.unpack_from("<I", d, 0x3C)[0] if d[:2] == b"MZ" else 0

    def u32(off):
        return struct.unpack_from("<I", d, le + off)[0]
    page, data = u32(0x28), u32(0x80)
    for i in range(u32(0x44)):
        size, base, _flags, first, pages, _ = struct.unpack_from("<6I", d, le + u32(0x40) + 24 * i)
        if base <= address < base + min(size, pages * page):
            at = data + (first - 1) * page + address - base
            d[at:at + len(JMP_SELF)] = JMP_SELF
            Path(out).write_bytes(d)
            return
    raise SystemExit("%#x is not in the file" % address)


def pushed(ram: bytes, call: int) -> tuple:
    """The two values the PUSHes in front of the CALL at `call` push, in the order they lie on the
    stack: the first argument first."""
    if ram[call - 5] != V.PUSH_IMM32 or ram[call - 10] != V.PUSH_IMM32:
        raise SystemExit("no two PUSHes before %#x" % call)
    return tuple(struct.unpack_from("<I", ram, a)[0] for a in (call - 4, call - 9))


class Side:
    """One EXE: where the library's blocks are in it, and in a snapshot of it."""

    def __init__(self, tag: str, exe: Path, orig: V.Original, linked=None, map_path=None):
        self.tag, self.exe, self.orig = tag, exe, orig
        self.objects = S.le_objects(exe)
        self.where = (linked.where if linked else
                      {b: (orig.image.obj_of(b.start)["idx"], b.start) for b in orig.blocks})
        self.by_name = {b.name: b for b in orig.blocks if b.start == orig.address[b.name]}
        self.game = (S.layout_rebuild(self.objects, Path(map_path).read_text(encoding="latin-1"), FLAGS)
                     if linked else S.layout_original(self.objects, FLAGS))
        self.locator = S.Locator(self.objects)

    def physical(self, ram: bytes, address: int) -> int:
        """Where link address `address` of the original is in this side's memory."""
        b = next(b for b in self.orig.blocks if b.start <= address < b.start + b.size)
        obj, at = self.where[b]
        return self.locator.base(ram, obj) + at - self.locator.objects[obj].base + address - b.start

    def dword(self, ram: bytes, address: int) -> int:
        return struct.unpack_from("<I", ram, self.physical(ram, address))[0]

    def meaning(self, ram: bytes, physical: int) -> str:
        """The block a physical address falls on, and the offset in it."""
        for b in self.orig.blocks:
            at = physical - self.physical(ram, b.start)
            if 0 <= at < b.size:
                return "%s+%#x" % (b.name, b.start + at - self.orig.address[b.name])
        return "%#x" % physical

    def run(self, kind: str, exe: Path, sched: str, seconds: int):
        """Runs exe with the sound card for so many wall seconds; the memory of every readable
        snapshot, one at a time. Not with -silent: DOSBox-X then has no sound card."""
        run_dir = OUT / self.tag / kind
        dosrun.stage(run_dir, exe, SAV, keyinj.parse(sched))
        conf = write_conf(run_dir)
        with dosbox_slots.slot("ail") as slot:
            proc = slot.popen(["-conf", str(conf)], cwd=str(run_dir),
                              stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
            try:
                proc.wait(seconds)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        for sav in sorted((run_dir / "save").glob("*.sav"), key=lambda f: f.stat().st_mtime_ns):
            try:
                ram = S.guest_ram(sav)
            except (ValueError, KeyError, zipfile.BadZipFile):
                ram = None          # cut short by the end of the run
            sav.unlink()
            if ram:
                yield ram


def observe_play(side: Side, rams, lock: V.LockCall) -> dict:
    """The installed drivers, the entries of the jump tables the mixer's lock range holds, and the
    addresses the PUSHes of that lock call give."""
    out = {}
    *_, ram = rams
    print("%s: %d keys read, objects loaded at %s" % (side.tag, S.bda(ram)["keys_read"], ", ".join(
        "%d: %#x" % (n, side.locator.base(ram, n)) for n in sorted(side.locator.objects))))
    for n in FLAGS:
        s = side.game[n]
        out[n] = ram[side.locator.base(ram, s.obj) + s.offset]
    for t in side.orig.blocks:
        if not t.code and lock.original[0] <= t.start <= lock.original[1]:
            for i in range(0, t.size, 4):
                out["%s[%d]" % (t.name, i // 4)] = side.meaning(ram, side.dword(ram, t.start + i))
    out["addresses pushed"] = [side.meaning(ram, p) for p in pushed(ram, side.physical(ram, lock.address))]
    return out


def observe_lock(side: Side, rams, call: int) -> dict:
    """The two arguments on the stack of the copy halted at the call, and how many bytes they lock:
    the same two blocks hold something else between them when they lie in another order or object."""
    *_, ram = rams
    pair = pushed(ram, side.physical(ram, call))
    obj = side.locator.objects[2]
    base = side.locator.base(ram, 2)
    at = ram.find(struct.pack("<II", *pair), base, base + obj.size)
    if at < 0:
        raise SystemExit("%s: the arguments are not on the stack" % side.tag)
    print("%s: VMM_lock_range(%#x, %#x) at stack %#x" % (side.tag, *pair, at))
    return {"addresses on the stack": [side.meaning(ram, p) for p in pair],
            "bytes locked": max(pair) - min(pair) + 1}


def interrupt_chain(side: Side, ram: bytes, ends: set) -> list:
    """The library's functions the interrupt's stack returns to, from the outermost to the first one
    in `ends`."""
    end = side.by_name[ISR_STACK].start + side.by_name[ISR_STACK].size
    chain = []
    for at in range(end - 4, end - 0x200, -4):
        value = side.dword(ram, at)
        name = side.meaning(ram, value).split("+")[0]
        if name.startswith("AIL_") and (ram[value - 5] == 0xE8 or 0xFF in ram[value - 7:value - 1]):
            chain.append(name)
        if name in ends:
            break
    return chain


def observe_flags(side: Side, rams) -> list:
    """The functions on the interrupt's stack, down to the caller of AIL_disable_interrupts, in the
    copy halted at the end of it."""
    *_, ram = rams
    entry = side.orig.address[DISABLE]
    callers = {b.name for b in side.orig.blocks if ("rel", entry) in side.orig.refs[b].values()}
    chain = interrupt_chain(side, ram, callers)
    print("%s: %s runs below %s" % (side.tag, DISABLE_INNER, " > ".join(chain)))
    return chain


def observe_mix(side: Side, rams) -> tuple:
    """(the mixer function that ran, the functions the interrupt's stack returns to from the
    outermost to the mixer's caller) in the copy halted behind the mixer's jump table."""
    *_, ram = rams
    index = side.dword(ram, side.orig.address[MIXER_INDEX])
    ran = side.meaning(ram, side.dword(ram, side.orig.address[MIXER_TABLE] + 4 * index))
    chain = interrupt_chain(side, ram, {MIXER_ISR})
    print("%s: %s, called below %s" % (side.tag, ran, " > ".join(chain)))
    return ran, chain


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--exe", type=Path, required=True)
    ap.add_argument("--map", type=Path, required=True)
    a = ap.parse_args()
    orig = V.Original()
    linked = V.Linked(a.exe, a.map, orig)
    lock = [c for c in V.lock_calls(orig, linked) if (c.caller, c.function) == MIXER_LOCK][-1]
    home = next(b for b in orig.blocks if b.name == lock.caller)
    dispatch = next(b for b in orig.blocks if b.name == DISPATCH)
    disable = next(b for b in orig.blocks if b.name == DISABLE_INNER)
    if orig.body(disable)[-1:] != RET:
        raise SystemExit("%s does not end with RET" % DISABLE_INNER)
    through = next(off for off, ref in orig.refs[dispatch].items() if ref == ("abs", orig.address[MIXER_TABLE]))
    sched = SCHED.read_text(encoding="utf-8")
    results = []
    for side in (Side("original", dosrun.ORIGINAL_EXE, orig), Side("rebuilt", a.exe, orig, linked, a.map)):
        def halted(kind, block, offset, seconds):
            exe = OUT / side.tag / (kind.upper() + ".EXE")
            halted_copy(side.exe, side.where[block][1] + offset, exe)
            return side.run(kind, exe, sched, seconds)
        r = observe_play(side, side.run("play", side.exe, sched, 90), lock)
        r.update(observe_lock(side, halted("lock", home, lock.address - home.start, 30), lock.address))
        r["mixer function"], r["called through"] = observe_mix(side, halted("mix", dispatch, through + 4, 60))
        r["interrupts disabled below"] = observe_flags(side, halted("flags", disable, disable.size - 1, 60))
        results.append(r)
    first, second = results
    bad = [k for k in first if first[k] != second[k]]
    for k in (*FLAGS, "addresses pushed", "addresses on the stack", "bytes locked", "mixer function", "called through",
              "interrupts disabled below"):
        print("%-45s original %s, rebuilt %s" % (k, first[k], second[k]))
    print("%d jump table entries compared; %d differences%s"
          % (sum(k.endswith("]") for k in first), len(bad), "".join("\n  " + k for k in bad)))
    works = all(all(r[n] == 1 for n in FLAGS) and r["mixer function"].startswith("AIL_internal_mix_loop_")
                and r["called through"][:1] == [TIMER_ISR] and r["called through"][-1:] == [MIXER_ISR]
                and r["interrupts disabled below"][:1] == [TIMER_ISR] and len(r["interrupts disabled below"]) > 1 for r in results)
    return 0 if works and not bad else 1


if __name__ == "__main__":
    sys.exit(main())
