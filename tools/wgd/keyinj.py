"""keyinj.py -- key schedules for the in-guest key injector (keyinj.S): parse, checkpoints,
build KEYINJ.COM, decode the injector's buffer log.

Schedule text (whitespace separated, `#` starts a comment that runs to the end of the line):

  gap=N      default delay of every key, in BIOS ticks (required, before the first key)
  rest=N     a key whose delay is at least N ticks opens a rest checkpoint (required)
  +N         the next key alone waits N ticks instead of the gap
  NAME       one key; NAME*K repeats it K times (only the first copy takes a pending +N)
  sc_XX      scan code XX (hex) with ASCII 0, e.g. for function-key combinations

Delays are logical-stream delays: ticks after the previous key was read (keyinj.S).

Checkpoints are counted in keys read: checkpoint k is the moment k keys have been read and the
game rests before key k (0-based) is typed. They are every k whose key waits at least `rest`
ticks, plus k = len(keys), the end of the schedule.
"""
from __future__ import annotations

import shutil
import struct
import subprocess
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "keyinj.S"
LOGMAX = 6000           # buffer-log capacity in entries, as `.set LOGMAX` in keyinj.S
COM_LIMIT = 0xFF00      # a .COM image (loaded at 0x100) must leave room for its stack

# BIOS keyboard-buffer words (high = scan code, low = ASCII) as INT 09h stores them for a US
# keyboard; the gray cursor keys carry ASCII 0xE0 like DOSBox-X's own BIOS (the game acts on
# the scan byte for these). Public PC/AT keyboard facts, not knowledge-base data.
KEYS = {"enter": 0x1C0D, "esc": 0x011B, "space": 0x3920,
        "up": 0x48E0, "down": 0x50E0, "left": 0x4BE0, "right": 0x4DE0,
        "g": 0x2267, "j": 0x246A, "y": 0x1579, "n": 0x316E}


class ScheduleError(ValueError):
    pass


@dataclass(frozen=True)
class Schedule:
    keys: tuple            # ((delay, bios_word), ...)
    gap: int
    rest: int

    def checkpoints(self) -> list[int]:
        return [k for k in range(len(self.keys) + 1)
                if k == len(self.keys) or self.keys[k][0] >= self.rest]

    def payload(self) -> bytes:
        """The bytes keyinj.S expects after its `sched` label."""
        return struct.pack("<H", len(self.keys)) + b"".join(
            struct.pack("<HH", d, w) for d, w in self.keys)


def _u16(text: str, what: str) -> int:
    try:
        v = int(text, 0)
    except ValueError:
        raise ScheduleError("bad %s: %r" % (what, text)) from None
    if not 0 <= v <= 0xFFFF:
        raise ScheduleError("%s out of range: %r" % (what, text))
    return v


def parse(text: str) -> Schedule:
    gap = rest = pending = None
    keys = []
    for line in text.splitlines():
        for tok in line.split("#", 1)[0].split():
            low = tok.lower()
            if low.startswith("gap="):
                if keys:
                    raise ScheduleError("gap= must come before the first key")
                gap = _u16(tok[4:], "gap")
                continue
            if low.startswith("rest="):
                rest = _u16(tok[5:], "rest")
                continue
            if tok.startswith("+"):
                if pending is not None:
                    raise ScheduleError("two delays in a row: +%d %s" % (pending, tok))
                pending = _u16(tok[1:], "delay")
                continue
            if gap is None:
                raise ScheduleError("the schedule must set gap= before the first key")
            name, _, count = low.partition("*")
            n = _u16(count, "repeat count") if count else 1
            if n < 1:
                raise ScheduleError("repeat count must be at least 1: %r" % tok)
            if name.startswith("sc_"):
                word = _u16("0x" + name[3:], "scan code")
                if word > 0xFF:
                    raise ScheduleError("scan code out of range: %r" % tok)
                word <<= 8
            elif name in KEYS:
                word = KEYS[name]
            else:
                raise ScheduleError("unknown key %r" % tok)
            for i in range(n):
                keys.append((pending if (i == 0 and pending is not None) else gap, word))
            pending = None
    if pending is not None:
        raise ScheduleError("a +delay must be followed by a key")
    if rest is None:
        raise ScheduleError("the schedule must set rest=")
    if not keys:
        raise ScheduleError("the schedule has no key")
    return Schedule(tuple(keys), gap, rest)


def _llvm_tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    fallback = Path(r"C:\Program Files\LLVM\bin") / (name + ".exe")
    if fallback.is_file():
        return str(fallback)
    raise SystemExit("%s not found (LLVM)" % name)


def toolchain() -> str:
    """The `--version` output of the clang and ld.lld that assemble() runs: what makes KEYINJ.COM
    besides keyinj.S and this file."""
    out = []
    for name in ("clang", "ld.lld"):
        r = subprocess.run([_llvm_tool(name), "--version"], capture_output=True, text=True,
                           check=True)
        out.append("%s: %s" % (name, r.stdout.strip()))
    return "\n".join(out)


def assemble(dst: Path) -> None:
    """keyinj.S -> flat 16-bit binary loaded at 0x100 (a .COM image without schedule)."""
    obj, script = dst.with_suffix(".o"), dst.with_suffix(".ld")
    script.write_text("SECTIONS { . = 0x100; .text : { *(.text) *(.data) *(.bss) } }\n")
    try:
        subprocess.run([_llvm_tool("clang"), "-target", "i386-unknown-none", "-c", str(SOURCE),
                        "-o", str(obj)], check=True)
        subprocess.run([_llvm_tool("ld.lld"), "-T", str(script), "--oformat", "binary",
                        str(obj), "-o", str(dst)], check=True)
    finally:
        for p in (obj, script):
            if p.exists():
                p.unlink()


def build_com(sched: Schedule, dst: Path) -> int:
    """Write KEYINJ.COM with the schedule; return the buffer log's offset in the TSR segment
    (the log follows the schedule, which ends the file; a .COM image is loaded at 0x100)."""
    assemble(dst)
    image = dst.read_bytes() + sched.payload()
    if 0x100 + len(image) + LOGMAX * 4 > COM_LIMIT:
        raise ScheduleError("schedule too long for KEYINJ.COM: %d keys" % len(sched.keys))
    dst.write_bytes(image)
    return 0x100 + len(image)


def deliveries(log: bytes, buf_lo: int, buf_hi: int) -> list[list]:
    """Decode the buffer log into one [typed_tick, fate, fate_tick] per key typed, fate being
    'read', 'discarded' or None (still in the buffer when the log was taken). Ticks are the low
    word of the BIOS tick. buf_lo / buf_hi: the BIOS buffer's slot range (0040:0080 / 0082).

    Between two entries only the game touched the buffer, so going from (head0, tail0) to
    (head1, tail1), where tail1 is the tail before this entry's typing: keys from head0 up to
    head1 were read, and a tail that moved back means the remaining keys were discarded."""
    def nxt(s):
        return s + 2 if s + 2 < buf_hi else buf_lo

    def prv(s):
        return s - 2 if s - 2 >= buf_lo else buf_hi - 2

    out, queue = [], []
    head = tail = None
    for i in range(0, len(log) - len(log) % 4, 4):
        tick, h, t = struct.unpack_from("<HBB", log, i)
        typed = bool(t & 0x80)
        t &= 0x7F
        before = prv(t) if typed else t
        if head is not None:
            while queue and head != h:
                out[queue.pop(0)][1:] = ["read", tick]
                head = nxt(head)
            if before != tail:
                for k in queue:
                    out[k][1:] = ["discarded", tick]
                queue = []
        if typed:
            queue.append(len(out))
            out.append([tick, None, None])
        head, tail = h, t
    return out
