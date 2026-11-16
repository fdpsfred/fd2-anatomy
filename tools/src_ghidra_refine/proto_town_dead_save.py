#!/usr/bin/env python3
"""proto_town_dead_save.py -- PROTOTYPE (src-ghidra-refine 22): derive a town save in which
chosen members are dead, so the church revive menu has someone to revive.

The dead state is written the way the game itself carries a battle death into the town:
fd2_save_runtime_char_to_template (src/save/save.c) keeps only bit 0 (CHARFLAG_DEAD) of the
flags byte +0x05 and leaves hp_current +0x40 as it was at death (0); the revive menu lists
members whose flags & CHARFLAG_DEAD is set (fd2_build_dead_chars_list_for_revive). The hero
(char_id +0x08 == 0) is refused: the game never writes his death into the template.

Which members die is the caller's choice (--kill, member indices in the slot); nothing is
picked automatically. Crypt / checksum come from tools/fd2_play/gen_scenario.py; the result
is re-read and its checksum verified.

Usage:
  python tools/src_ghidra_refine/proto_town_dead_save.py --sav tests/saves/town/ch06-09.sav \
      --slot 1 --kill 3,8 --out workspace/src_ghidra_refine/ng/dead_c6.sav
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_play"))
import gen_scenario as gs            # noqa: E402

RUNTIME_CHAR_SIZE = 0x50             # src/include/common.h runtime_char
OFF_FLAGS, OFF_CHAR_ID, OFF_HP = 0x05, 0x08, 0x40
CHARFLAG_DEAD = 0x01                 # src/include/common.h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sav", required=True)
    ap.add_argument("--slot", type=int, required=True)
    ap.add_argument("--kill", required=True, help="comma-separated member indices")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    enc = Path(args.sav).read_bytes()
    ok, msg = gs.validate(enc)
    if not ok:
        raise SystemExit(msg)
    plain = bytearray(gs.crypt(enc))
    base = gs.OFF_SLOTS + args.slot * gs.SLOT_SIZE
    count = plain[base + gs.SLOT_CHAPTER + 1]
    for i in (int(x) for x in args.kill.split(",")):
        if not 0 <= i < count:
            raise SystemExit("member %d out of range (slot has %d)" % (i, count))
        m = base + i * RUNTIME_CHAR_SIZE
        if plain[m + OFF_CHAR_ID] == 0:
            raise SystemExit("member %d is the hero (char_id 0)" % i)
        plain[m + OFF_FLAGS] = CHARFLAG_DEAD     # the template keeps only this bit
        plain[m + OFF_HP:m + OFF_HP + 2] = b"\0\0"
        print("member %d char_id %d: flags %02x hp 0" % (i, plain[m + OFF_CHAR_ID], plain[m + OFF_FLAGS]))
    plain[gs.OFF_CKSUM:gs.OFF_CKSUM + 4] = gs.checksum(plain).to_bytes(4, "little")
    out = gs.crypt(bytes(plain))
    ok, msg = gs.validate(out)
    if not ok:
        raise SystemExit("re-read failed: " + msg)
    Path(args.out).write_bytes(out)
    print("wrote %s (%s)" % (args.out, msg))
    return 0


if __name__ == "__main__":
    sys.exit(main())
