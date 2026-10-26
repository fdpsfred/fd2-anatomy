#!/usr/bin/env python3
"""proto_keylog.py -- PROTOTYPE (src-ghidra-refine 04): decode the key injector's BIOS
keyboard-buffer log (proto_keyinj.S) into each key's fate, and compare two runs.

Log entries {u16 tick, u8 head, u8 tail}; tail bit 7 set = the injector just delivered a
key (tail = new tail). Between two entries only the game touched the buffer, so going from
(head0, tail0) to (head1, tail1'), where tail1' is the tail before this entry's delivery:
  head0 -> head1 : those keys were read (INT 16h)
  tail1' != tail0: fd2_clear_keyboard_buffer ran (tail := head); keys head1..tail0 discarded
Each fate is stamped with the tick of the entry that first shows it (within one tick).

Usage:
  python tools/src_ghidra_refine/proto_keylog.py --sched FILE --gap 9 --a m3_o --b m3_r
"""
import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import proto_keyinj_run as kr       # noqa: E402

STALL = kr.OUT_BASE
LO, HI = 0x1E, 0x3E                 # BIOS buffer slot range (BDA 0040:0080/0082 defaults)


def nxt(s):
    return s + 2 if s + 2 < HI else LO


def prv(s):
    return s - 2 if s - 2 >= LO else HI - 2


def fates(tag):
    """[(inject_tick, 'read'|'clear'|None, fate_tick)] per delivered key, from the last log."""
    logs = sorted((STALL / tag / "snap").glob("*.keylog"))
    if not logs:
        raise SystemExit("%s: no keylog" % tag)
    b = logs[-1].read_bytes()
    out, queue = [], []                 # queue: (key index, slot) still in the buffer
    ph = pt = None
    for i in range(0, len(b) - 3, 4):
        t, h, tl = struct.unpack_from("<HBB", b, i)
        inj = bool(tl & 0x80)
        tl &= 0x7F
        pre = prv(tl) if inj else tl    # tail as the game left it
        if ph is not None:
            while queue and ph != h:
                k, _ = queue.pop(0)
                out[k][1:] = ["read", t]
                ph = nxt(ph)
            if pre != pt:               # tail pulled back: the rest was discarded
                for k, _ in queue:
                    out[k][1:] = ["clear", t]
                queue = []
        if inj:
            queue.append((len(out), pre))
            out.append([t, None, None])
        ph, pt = h, tl
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sched", required=True)
    ap.add_argument("--gap", type=int, default=9)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--show", type=int, default=30)
    args = ap.parse_args()
    sched = kr.parse_sched(Path(args.sched).read_text(), args.gap)
    name = {v: n for n, v in kr.KEYS.items()}
    fa, fb = fates(args.a), fates(args.b)
    for tag, f in ((args.a, fa), (args.b, fb)):
        n = {x: sum(1 for e in f if e[1] == x) for x in ("read", "clear", None)}
        print("%s: %d keys logged (sched %d): read %d, cleared %d, pending %d" % (
            tag, len(f), len(sched), n["read"], n["clear"], n[None]))
    shown = 0
    for i in range(min(len(fa), len(fb))):
        if fa[i] != fb[i]:
            print("key %4d %-5s  %s: inj %5d %-5s @%s   %s: inj %5d %-5s @%s" % (
                i + 1, name.get(sched[i][1], "?"), args.a, fa[i][0], fa[i][1], fa[i][2],
                args.b, fb[i][0], fb[i][1], fb[i][2]))
            shown += 1
            if shown >= args.show:
                break
    if not shown:
        print("every key has the same inject tick, fate and fate tick on both sides")


if __name__ == "__main__":
    main()
