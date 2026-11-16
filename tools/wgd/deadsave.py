#!/usr/bin/env python3
"""deadsave.py -- derive a town save in which chosen members of one slot are dead, so that the
church's revive menu has someone to revive. The derived save is made at run time from a real town
save in tests/saves/town/ and is never kept in the repo.

A death is written the way the game itself carries a battle death into the town:
fd2_save_runtime_char_to_template (src/save/save.c) copies the runtime_char over the roster entry,
keeps only bit 0 (CHARFLAG_DEAD) of the flags byte +0x05, and gives full HP back only to the living,
so a dead member keeps the HP of his death, 0. The hero (char_id 0) is skipped there when dead, so
the game never writes the hero's death into the roster; asking for it is refused. The revive menu
lists the members whose flags have CHARFLAG_DEAD (fd2_build_dead_chars_list_for_revive).

Which members die is written in the case table (tests/wgd/cases.tsv), not picked here. A save cell
there names the derivation after the real save:

    tests/saves/town/ch06-09.sav#dead=1:3,8     slot 1, members 3 and 8 (0-based) dead

The checksum and the cipher come from tools/fd2_play/gen_scenario.py; the result is decrypted
again and its checksum checked before it is written.

Usage:
  python tools/wgd/deadsave.py "tests/saves/town/ch06-09.sav#dead=1:3,8" -o OUT.SAV
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
import gen_scenario as gs  # noqa: E402  (cipher, checksum, slot layout)

RUNTIME_CHAR_SIZE = 0x50        # sizeof(runtime_char), src/include/common.h
OFF_FLAGS = 0x05                # runtime_char.flags
OFF_CHAR_ID = 0x08              # runtime_char.char_id
OFF_HP = 0x40                   # runtime_char.hp_current
CHARFLAG_DEAD = 0x01            # src/include/common.h
SLOTS = 4                       # town-save slots (resource_info/save_format.md)
SPEC = re.compile(r"^(?P<path>[^#]+)#dead=(?P<slot>\d+):(?P<members>\d+(?:,\d+)*)$")


@dataclass(frozen=True)
class Dead:
    """A derived save: `members` of `slot` of the real save `path` are dead."""
    path: Path
    slot: int
    members: tuple

    def cell(self) -> str:
        return "%s#dead=%d:%s" % (self.path.relative_to(REPO).as_posix(), self.slot,
                                  ",".join(str(m) for m in self.members))


def parse(cell: str) -> Dead | None:
    """The derivation a save cell names, or None for a plain save path."""
    if "#" not in cell:
        return None
    m = SPEC.match(cell)
    if not m:
        raise ValueError("bad derived save %r (want PATH#dead=SLOT:M,M,...)" % cell)
    members = tuple(int(x) for x in m.group("members").split(","))
    if len(set(members)) != len(members):
        raise ValueError("%r: a member is listed twice" % cell)
    return Dead(REPO / m.group("path"), int(m.group("slot")), members)


def slot_base(slot: int) -> int:
    return gs.OFF_SLOTS + slot * gs.SLOT_SIZE


def slot_count(plain: bytes, slot: int) -> int:
    """Members in a slot: the byte after the slot's chapter byte."""
    return plain[slot_base(slot) + gs.SLOT_CHAPTER + 1]


def derive(dead: Dead) -> bytes:
    """The encrypted derived save."""
    enc = dead.path.read_bytes()
    ok, msg = gs.validate(enc)
    if not ok:
        raise ValueError("%s: %s" % (dead.path, msg))
    if not 0 <= dead.slot < SLOTS:
        raise ValueError("slot %d out of range" % dead.slot)
    plain = bytearray(gs.crypt(enc))
    count = slot_count(plain, dead.slot)
    for i in dead.members:
        if not 0 <= i < count:
            raise ValueError("member %d out of range (slot %d has %d)" % (i, dead.slot, count))
        m = slot_base(dead.slot) + i * RUNTIME_CHAR_SIZE
        if plain[m + OFF_CHAR_ID] == 0:
            raise ValueError("member %d is the hero (char_id 0): the game never writes his "
                             "death into the roster" % i)
        plain[m + OFF_FLAGS] = CHARFLAG_DEAD
        plain[m + OFF_HP:m + OFF_HP + 2] = b"\0\0"
    plain[gs.OFF_CKSUM:gs.OFF_CKSUM + 4] = gs.checksum(plain).to_bytes(4, "little")
    out = gs.crypt(bytes(plain))
    ok, msg = gs.validate(out)
    if not ok:
        raise RuntimeError("derived save does not read back: %s" % msg)
    return out


def write(dead: Dead, dst: Path) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(derive(dead))
    return dst


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cell", help="PATH#dead=SLOT:M,M,... (paths from the repo root)")
    ap.add_argument("-o", "--out", type=Path, required=True)
    args = ap.parse_args(argv)
    dead = parse(args.cell)
    if dead is None:
        ap.error("not a derived save: %s" % args.cell)
    write(dead, args.out)
    print("wrote %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
