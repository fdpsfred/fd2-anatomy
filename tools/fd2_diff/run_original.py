#!/usr/bin/env python3
"""run_original.py -- run the UNMODIFIED original FD2.EXE on a given FD2.SAV
under DOSBox-X (silent), drive it with autotype, and take periodic full-machine
save-state snapshots for extract_state.py.

The original cannot be hooked, so input is open-loop: DOSBox-X `autotype`
types the given key names after WAIT seconds, PACE seconds apart. While it
runs, `autosave` snapshots the whole machine every INTERVAL seconds into
rotating slots; every snapshot is kept (copied out in time order) so the
caller can pick the one taken after the game settled.

Outputs (workspace/fd2_diff/run/<out>/):
  snap/NNN.sav   save-state snapshots in capture order (ZIP; 'Memory' = RAM)
  snap/NNN.png   the VGA mode-13h screen of each snapshot (grayscale indices)
  run.json       keys, timings, snapshot list

Usage:
  python tools/fd2_diff/run_original.py --sav path/FD2.SAV --out ch01 \
      --keys enter enter enter down down enter enter --wait 6 --pace 1.5 --run 40
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAME_DIR = ROOT / "fd2_game_files"
RUN_BASE = ROOT / "workspace" / "fd2_diff" / "run"
SLOTS = 99                               # autosave rotates through 1..SLOTS


VRAM_SIZE = 2 * 1024 * 1024             # DOSBox-X default vmemsize (2 MB)


def snapshot_screen(sav_path):
    """The 320x200 mode-13h frame of a save-state, as palette indices.

    The 'Vga' component ends with the whole video RAM. DOSBox-X keeps VRAM
    planar (4 planes interleaved per byte address); in chain-4 mode pixel x
    lives at plane x&3 of address x&~3, i.e. byte ((x & ~3) << 2) + (x & 3)."""
    import zipfile
    vga = zipfile.ZipFile(sav_path).read("Vga")
    base = len(vga) - VRAM_SIZE
    return bytes(vga[base + ((x & ~3) << 2) + (x & 3)] for x in range(64000))


def save_png(pixels, path):
    from PIL import Image
    Image.frombytes("L", (320, 200), pixels).save(path)


def resolve_dosbox():
    p = shutil.which("dosbox-x")
    if p:
        return p
    fb = Path(r"C:\DOSBox-X\dosbox-x.exe")
    if fb.exists():
        return str(fb)
    raise SystemExit("dosbox-x not found")


def stage(run_dir, sav):
    game = run_dir / "game"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    game.mkdir(parents=True)
    for f in GAME_DIR.iterdir():
        if f.is_file():
            shutil.copyfile(f, game / f.name)
    shutil.copyfile(sav, game / "FD2.SAV")
    # game-generated scratch from earlier sessions must not leak in
    for nm in ("FD2.TMP", "AUDDBG.TXT"):
        p = game / nm
        if p.exists():
            p.unlink()
    return game


def gen_conf(run_dir, game, keys, wait, pace, interval, cycles="max", turbo=False,
             keep=False):
    cap = run_dir / "cap"
    cap.mkdir()
    # [cpu] / [sdl] settings mirror the replay runs (tools/fd2_play/run_play.py)
    return "\n".join([
        "[sdl]", "output=surface", "",
        "[dosbox]", "captures=%s" % cap,
        "autosave=%d 1-%d" % (interval, SLOTS), "",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=%s" % cycles,
        # turbo = fast-forward: emulated time no longer waits for the host clock
        "turbo=%s" % ("true" if turbo else "false"), "stop turbo on key=false", "",
        "[autoexec]",
        "mount c \"%s\"" % game,
        "c:",
        "autotype -w %s -p %s %s" % (wait, pace, " ".join(keys)),
        "FD2.EXE",
        "" if keep else "exit", ""])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sav", required=True, help="FD2.SAV to place in the game dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--keys", nargs="+", required=True, help="autotype key names")
    ap.add_argument("--wait", default="6", help="autotype initial wait (s)")
    ap.add_argument("--pace", default="1.5", help="autotype pace between keys (s)")
    ap.add_argument("--interval", type=int, default=3, help="autosave interval (s)")
    ap.add_argument("--run", type=int, default=40, help="wall seconds before kill")
    ap.add_argument("--cycles", default="max", help="[cpu] cycles (e.g. fixed 200000)")
    ap.add_argument("--turbo", action="store_true", help="run in DOSBox-X turbo mode")
    ap.add_argument("--keep", action="store_true",
                    help="stay at the DOS prompt if FD2.EXE exits (diagnosis)")
    args = ap.parse_args()

    run_dir = RUN_BASE / args.out
    game = stage(run_dir, Path(args.sav))
    conf = run_dir / "run.conf"
    conf.write_text(gen_conf(run_dir, game, args.keys, args.wait, args.pace,
                             args.interval, args.cycles, args.turbo, args.keep), encoding="latin-1")
    snap = run_dir / "snap"
    snap.mkdir()

    proc = subprocess.Popen([resolve_dosbox(), "-silent", "-conf", str(conf)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    start = time.time()
    seen = {}
    order = []
    while time.time() - start < args.run and proc.poll() is None:
        time.sleep(0.5)
        # copy every new / rewritten slot file out in capture order
        for f in run_dir.rglob("*.sav"):
            if snap in f.parents or f.parent == game:
                continue
            st = f.stat()
            key = (f.name, st.st_mtime_ns, st.st_size)
            if seen.get(f.name) != key:
                seen[f.name] = key
                # wait for the writer to finish (size stable)
                time.sleep(0.3)
                dst = snap / ("%03d.sav" % len(order))
                shutil.copyfile(f, dst)
                order.append({"snap": dst.name, "t": round(time.time() - start, 1)})
    if proc.poll() is None:
        proc.kill()
        proc.wait()
    for o in order:
        sp = snap / o["snap"]
        try:
            save_png(snapshot_screen(sp), sp.with_suffix(".png"))
        except Exception as e:          # a snapshot caught mid-write
            o["screen_error"] = str(e)
    result = {"sav": str(args.sav), "keys": args.keys, "wait": args.wait,
              "pace": args.pace, "interval": args.interval, "run": args.run,
              "cycles": args.cycles, "turbo": args.turbo,
              "snapshots": order, "run_dir": str(run_dir)}
    (run_dir / "run.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps({"snapshots": len(order), "run_dir": str(run_dir)}))
    return 0 if order else 2


if __name__ == "__main__":
    sys.exit(main())
