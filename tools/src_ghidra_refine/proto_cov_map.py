#!/usr/bin/env python3
"""proto_cov_map.py -- map a coverage-build COV.BIN to function names.

COV.BIN (tests/play/replay.c, build_replay.py --cov) = u32 runtime address of
fd2_advance_rng_state + the __PRO bitmap (bit i set <=> some function entered
with return address in [4i, 4i+3]; return address = function entry + 8, after
`push ebp; mov ebp,esp; call __PRO` -- tools/fd2_diff/make_pro_obj.py). The
link map FD2RP.MAP gives each code symbol's object-1 offset; the reference
symbol's runtime address fixes the load base.

Usage:
  python tools/src_ghidra_refine/proto_cov_map.py RUN_DIR [RUN_DIR ...]
Prints the entered fd2_ functions (union over the runs) and the count of
fd2_ functions never entered.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "workspace" / "fd2_play" / "exe" / "out" / "FD2RP.MAP"
REF = "fd2_advance_rng_state"
HARNESS = {"fd2_play_capture", "fd2_play_heartbeat", "fd2_replay_init",
           "fd2_replay_pump", "fd2_replay_tick"}          # tests/play, not game code


def code_symbols():
    syms = {}
    for line in MAP.read_text(encoding="latin-1").splitlines():
        m = re.match(r"\s*0001:([0-9a-fA-F]{8})[+*]?\s+(\S+)\s*$", line)
        if m:
            syms[m.group(2)] = int(m.group(1), 16)
    return syms


def entered(run_dir, syms, by_off):
    b = (Path(run_dir) / "COV.BIN").read_bytes()
    base = int.from_bytes(b[:4], "little") - syms[REF]
    bits = b[4:]
    hit, unmapped = set(), 0
    for i, byte in enumerate(bits):
        if not byte:
            continue
        for k in range(8):
            if byte >> k & 1:
                ret = (i * 8 + k) * 4                  # runtime ret addr (low 2 bits lost)
                names = [by_off[o] for o in range(ret - 8 - base, ret - 8 - base + 4)
                         if o in by_off]
                if names:
                    hit.update(names)
                else:
                    unmapped += 1
    return hit, unmapped


def main():
    syms = code_symbols()
    by_off = {}
    for n, o in syms.items():
        by_off.setdefault(o, n)
    allhit, unm = set(), 0
    for rd in sys.argv[1:]:
        h, u = entered(rd, syms, by_off)
        allhit |= h
        unm += u
    game = sorted(n for n in syms if (n.startswith("fd2_") or n == "main")
                  and n not in HARNESS)
    hit_game = [n for n in game if n in allhit]
    print("entered game functions: %d / %d  (other entered symbols: %d, unmapped bits: %d)"
          % (len(hit_game), len(game), len(allhit) - len(hit_game), unm))
    for n in hit_game:
        print("  ", n)


if __name__ == "__main__":
    main()
