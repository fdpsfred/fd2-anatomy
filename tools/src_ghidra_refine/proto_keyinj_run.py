#!/usr/bin/env python3
"""proto_keyinj_run.py -- PROTOTYPE (src-ghidra-refine 13): drive a DOSBox-X guest with the
in-guest key injector (proto_keyinj.S -> KEYINJ.COM) instead of autotype, optionally in
turbo, and read every autosave snapshot back.

Keys are typed on BIOS timer ticks (emulated time, emulation thread), so with a fixed cycle
count the guest sees the same input at the same emulated instant whatever the host speed.

Schedule spec (space separated):  +N  -> the next key waits N ticks (else --gap)
                                  key / key*K -> key names below, K repeats
                                  sc_XX -> scan code XX (hex), ASCII 0
Example: "+300 enter +55 down down enter +300 right enter down enter enter"

Guests: hb (proto_kbd_heartbeat.S), orig (original FD2.EXE on --sav), exe:PATH (another
FD2.EXE on --sav). Output: workspace/src_ghidra_refine/stall/<tag>/ (run.conf, game/, snap/,
timeline.json). With --state each FD2 snapshot is decoded with proto_wgd_orig.read_snapshot
(turn, play-active flag, RNG seed, runtime_char digest; runtime_char bytes saved per snap).

Usage:
  python tools/src_ghidra_refine/proto_keyinj_run.py --guest orig \
      --sav tests/saves/battle/ch01.sav --tag ki1 --cycles "fixed 100000" --turbo \
      --sched "+300 enter +55 down down enter" --run 60 --state
"""
import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

ROOT = Path(__file__).resolve().parents[2]
OUT_BASE = ROOT / "workspace" / "src_ghidra_refine" / "stall"
GAME_DIR = shared_cache.game_dir()
LLVM = Path(r"C:\Program Files\LLVM\bin")
SLOTS = 99
LOG_OFF = [0]
PROGRESS = 0x4F0            # BDA 0040:00F0, keys delivered (mode 0) / read (mode 1)


def guest_ram(mem):
    """Guest physical RAM inside a save-state 'Memory' component. DOSBox-X writes a POD
    header, then RAM (pages * 4096), one 4-byte MemHandle per page, then a 0x40000-byte
    page-handler index (SerializeMemory::getBytes, src/hardware/memory.cpp); the header
    size is whatever is left. RAM size from the [dosbox] memsize default (16 MB)."""
    ram = 16 << 20
    off = len(mem) - ram - (ram // 4096) * 4 - 0x40000
    assert off >= 0, "unexpected Memory component size"
    return mem[off:off + ram]

# BIOS keyboard-buffer words (high = scan code, low = ASCII) as INT 09h stores them for a
# US keyboard; gray cursor keys carry ASCII 0xE0 like DOSBox-X's own BIOS (the game only
# acts on the scan byte for these). Public PC/AT keyboard spec, not knowledge-base data.
KEYS = {"enter": 0x1C0D, "esc": 0x011B, "space": 0x3920,
        "up": 0x48E0, "down": 0x50E0, "left": 0x4BE0, "right": 0x4DE0,
        "g": 0x2267, "j": 0x246A, "y": 0x1579, "n": 0x316E}


def parse_sched(spec, gap):
    out, delay = [], gap
    for tok in spec.split():
        if tok.startswith("+"):
            delay = int(tok[1:])
            continue
        k, n = (tok.rsplit("*", 1) + ["1"])[:2] if "*" in tok else (tok, "1")
        # sc_XX: scan code XX with ASCII 0 (function-key combinations such as Shift+F1)
        word = int(k[3:], 16) << 8 if k.lower().startswith("sc_") else KEYS[k.lower()]
        for _ in range(int(n)):
            out.append((delay, word))
            delay = gap
    return out


def assemble(src, dst):
    obj, ld = dst.with_suffix(".o"), dst.with_suffix(".ld")
    ld.write_text("SECTIONS { . = 0x100; .text : { *(.text) *(.data) *(.bss) } }\n")
    subprocess.run([str(LLVM / "clang.exe"), "-target", "i386-unknown-none", "-c", str(src),
                    "-o", str(obj)], check=True)
    subprocess.run([str(LLVM / "ld.lld.exe"), "-T", str(ld), "--oformat", "binary", str(obj),
                    "-o", str(dst)], check=True)
    obj.unlink()
    ld.unlink()


def build_keyinj(dst, sched, mode=0):
    assemble(ROOT / "tools" / "src_ghidra_refine" / "proto_keyinj.S", dst)
    body = struct.pack("<HH", len(sched), mode) + b"".join(struct.pack("<HH", d, w) for d, w in sched)
    dst.write_bytes(dst.read_bytes() + body)
    # the resident image also holds the buffer log (LOGMAX x 4 bytes in proto_keyinj.S)
    assert dst.stat().st_size + 6000 * 4 < 0xFF00, "schedule too long for a .COM"


def resolve_dosbox():
    p = shutil.which("dosbox-x")
    if p:
        return p
    fb = Path(r"C:\DOSBox-X\dosbox-x.exe")
    if fb.exists():
        return str(fb)
    raise SystemExit("dosbox-x not found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--guest", required=True, help="hb | orig | exe:PATH")
    ap.add_argument("--sav")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--sched", required=True)
    ap.add_argument("--stream", action="store_true",
                    help="logical key stream (KEYINJ mode 1): a key goes in when the buffer "
                         "is empty, +N counts from the previous key's read, discarded keys "
                         "are typed again; 'sent' then counts keys read")
    ap.add_argument("--gap", type=int, default=1, help="default ticks between keys")
    ap.add_argument("--interval", type=int, default=3, help="autosave interval (s)")
    ap.add_argument("--run", type=int, default=60, help="wall seconds before kill")
    ap.add_argument("--settle", type=int, default=0,
                    help="kill this many wall seconds after a snapshot shows every key sent")
    ap.add_argument("--cycles", default="fixed 100000")
    ap.add_argument("--turbo", action="store_true")
    ap.add_argument("--state", action="store_true", help="decode FD2 state per snapshot")
    args = ap.parse_args()

    sched = parse_sched(args.sched, args.gap)
    run_dir = OUT_BASE / args.tag
    if run_dir.exists():
        shutil.rmtree(run_dir)
    game = run_dir / "game"
    game.mkdir(parents=True)
    build_keyinj(game / "KEYINJ.COM", sched, 1 if args.stream else 0)
    # log offset inside the TSR segment: .COM loads at 0x100, schedule at the file's end
    LOG_OFF[0] = 0x100 + (game / "KEYINJ.COM").stat().st_size
    if args.guest == "hb":
        assemble(ROOT / "tools" / "src_ghidra_refine" / "proto_kbd_heartbeat.S",
                 game / "HB.COM")
        cmd = "HB.COM"
    else:
        for f in GAME_DIR.iterdir():
            if f.is_file():
                shutil.copyfile(f, game / f.name)
        for nm in ("FD2.TMP", "AUDDBG.TXT"):
            if (game / nm).exists():
                (game / nm).unlink()
        if args.guest.startswith("exe:"):
            shutil.copyfile(args.guest[4:], game / "FD2.EXE")
        else:
            assert args.guest == "orig", args.guest
        shutil.copyfile(args.sav, game / "FD2.SAV")
        cmd = "FD2.EXE"
    conf = run_dir / "run.conf"
    # [cpu] / [sdl] as tools/fd2_diff/run_original.py, except the cycle count
    conf.write_text("\n".join([
        "[sdl]", "output=surface", "",
        "[dosbox]", "captures=%s" % (run_dir / "cap"),
        "autosave=%d 1-%d" % (args.interval, SLOTS), "",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=%s" % args.cycles,
        "turbo=%s" % ("true" if args.turbo else "false"), "stop turbo on key=false", "",
        "[autoexec]",
        "mount c \"%s\"" % game, "c:", "KEYINJ.COM", cmd, ""]), encoding="latin-1")
    (run_dir / "cap").mkdir()
    snap = run_dir / "snap"
    snap.mkdir()
    save_dir = run_dir / "save"

    proc = subprocess.Popen([resolve_dosbox(), "-silent", "-conf", str(conf)],
                            cwd=str(run_dir), stdout=subprocess.DEVNULL,
                            stderr=subprocess.STDOUT)
    start = time.time()
    seen, order = {}, []
    done_at = None
    try:
        while time.time() - start < args.run and proc.poll() is None:
            time.sleep(0.5)
            if not save_dir.exists():
                continue
            # DOSBox-X replaces a slot file while we look at it: a vanished or locked file
            # is simply picked up on the next pass
            found = []
            for f in save_dir.glob("*.sav"):
                try:
                    st = f.stat()
                except OSError:
                    continue
                found.append((st.st_mtime_ns, st.st_size, f))
            for mtime, size, f in sorted(found):
                if seen.get(f.name) == (mtime, size):
                    continue
                time.sleep(0.3)                 # let the writer finish
                dst = snap / ("%03d.sav" % len(order))
                try:
                    shutil.copyfile(f, dst)
                except OSError:
                    continue
                seen[f.name] = (mtime, size)
                ent = {"snap": dst.name, "t": round(time.time() - start, 1)}
                try:
                    mem = guest_ram(zipfile.ZipFile(dst).read("Memory"))
                    ent["sent"] = struct.unpack_from("<H", mem, PROGRESS)[0]
                    ent["bios_tick"] = struct.unpack_from("<I", mem, 0x46C)[0]
                    seg, n = struct.unpack_from("<HH", mem, 0x4F2)
                    if n:
                        (snap / (dst.stem + ".keylog")).write_bytes(
                            mem[seg * 16 + LOG_OFF[0]:seg * 16 + LOG_OFF[0] + n * 4])
                except Exception as e:          # caught mid-write
                    ent["error"] = str(e)
                order.append(ent)
                if done_at is None and ent.get("sent") == len(sched):
                    done_at = time.time()
            if args.settle and done_at and time.time() - done_at > args.settle:
                break
    finally:
        alive = proc.poll() is None
        if alive:
            proc.kill()
            proc.wait()

    if args.state:
        sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
        sys.argv = sys.argv[:1]
        import proto_wgd_orig as wo             # noqa: E402
        from expect import LEImage              # noqa: E402  (path set by proto_wgd_orig)
        le = LEImage(wo.LE)
        for ent in order:
            if "error" in ent:
                continue
            try:
                st = wo.read_snapshot(snap / ent["snap"], le)
            except (SystemExit, Exception) as e:
                ent["state_error"] = str(e)[:80]
                continue
            (snap / (ent["snap"][:3] + ".runchar")).write_bytes(st["runchar"])
            ent.update({k: st[k] for k in ("chapter", "turn", "active", "end", "seed")})
            ent["runchar"] = hashlib.sha1(st["runchar"]).hexdigest()[:10]
    result = {"guest": args.guest, "stream": args.stream, "cycles": args.cycles, "turbo": args.turbo,
              "keys": len(sched), "sched": args.sched, "gap": args.gap,
              "end": round(time.time() - start, 1), "exited_early": not alive,
              "snapshots": order}
    hb = game / "HB.BIN"
    if hb.exists() and hb.stat().st_size == 12:
        it, tick, nkeys = struct.unpack("<III", hb.read_bytes())
        result["heartbeat"] = {"iter": it, "tick": tick, "keys": nkeys}
    (run_dir / "timeline.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    for ent in order:
        print(" ".join("%s=%s" % (k, ("%04x" % v) if k == "seed" else v)
                       for k, v in ent.items()))
    print(json.dumps({k: result.get(k) for k in ("guest", "turbo", "keys", "end",
                                                 "exited_early", "heartbeat")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
