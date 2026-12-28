"""Rebuild the white-pillar test files for 86Box in workspace/t108_86box/.

The game sources are those of the commit before the fix of the white-pillar crash, whose sqrt
goes through IF@DSQRT. Each of the two flavours, A without and B with the 387 emulator, gives
GAMEx.EXE (the game) and CHECKx.EXE (check.c linked with the same objects).

    python tools/t108_86box/build.py
"""
import importlib.util
import io
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "workspace" / "t108_86box"
WORK = OUT / "build"
PRE_FIX = "395221d7c"  # parent of 15d32073d
FLAVOURS = {"A": ("-fpi87", "no 387 emulator"), "B": ("-fpi", "387 emulator linked")}
sys.path[:0] = [str(HERE.parent / "dosbox_slots"), str(HERE.parent / "fd2_build")]
import build_fd2  # noqa: E402  (this checkout's: the Watcom path)
import dosbox_slots  # noqa: E402

REDIRECTOR = "[dos]\nnetwork redirector=false\n[autoexec]"  # with it on, WLINK stops with Error(2010): stdaux


def load_old_build(tree):
    """The build script of the exported commit as a module."""
    spec = importlib.util.spec_from_file_location("old_build_fd2", tree / "tools/fd2_build/build_fd2.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_game(tree, key, option):
    """Run the old build script; only the compiler's place, the output folder and the
    floating-point option differ from what it did at the time."""
    old = load_old_build(tree)
    old.WATCOM = build_fd2.WATCOM
    old.EXE_DIR = WORK / ("game" + key)
    old.OUT, old.OBJ = old.EXE_DIR / "out", old.EXE_DIR / "out" / "obj"
    if old.CF.count("-fpi87") != 1:
        raise SystemExit("unexpected options in the old build script: " + old.CF)
    old.CF = old.CF.replace("-fpi87", option)
    conf = old.gen_conf
    old.gen_conf = lambda: conf().replace("[autoexec]", REDIRECTOR)
    argv, sys.argv = sys.argv, ["build_fd2.py", "--map", "--timeout", "400"]
    try:
        with dosbox_slots.slot("t108_86box") as slot:
            old.subprocess = type("Slot", (), {"Popen": staticmethod(lambda a: slot.popen(a[1:]))})
            if old.main():
                raise SystemExit("the game build %s failed" % key)
    finally:
        sys.argv = argv
    shutil.copy(old.OUT / "FD2.EXE", OUT / ("GAME%s.EXE" % key))
    shutil.copy(old.OUT / "fd2.map", WORK / ("GAME%s.MAP" % key))
    return old


def build_check(tree, old, key, what):
    """Compile check.c and its two sqrt callers with the options of the game build, and link
    them with the game's objects; the game's main is renamed."""
    work = WORK / ("check" + key)
    work.mkdir()
    for name in ("check_i.c", "check_n.c"):
        shutil.copy(HERE / name, work)
    (work / "check.c").write_text('#define CHECK_NAME "CHECK%s: %s"\n' % (key, what)
                                  + (HERE / "check.c").read_text(encoding="ascii"), encoding="ascii")
    lnk = (old.EXE_DIR / "fd2.lnk").read_text()
    main = "E:\\out\\obj\\lifemain.obj"
    if lnk.count(main) != 1:
        raise SystemExit("the old link directive does not name %s once" % main)
    lnk = lnk.replace(main, "\nfile ".join("E:\\%s.obj" % n for n in ("lifemain", "check", "check_i", "check_n")))
    lnk = lnk.replace("E:\\out\\obj", "G:\\out\\obj").replace("E:\\out\\FD2.EXE", "E:\\CHECK%s.EXE" % key)
    (work / "check.lnk").write_text(lnk.replace("E:\\out\\fd2.map", "E:\\CHECK%s.MAP" % key))
    cc = "D:\\BIN\\WCC386.EXE %s -fo=E:\\%s.obj >> E:\\build.out"
    bat = ["C:", cc % ("life\\main.c -Dmain=fd2_main", "lifemain")]
    bat += [cc % ("E:\\%s.c" % n, n) for n in ("check", "check_i", "check_n")]
    bat += ["D:\\BIN\\WLINK.EXE @E:\\check.lnk >> E:\\build.out", "echo x > E:\\DONE", "exit"]
    (work / "build.bat").write_text("\n".join(bat) + "\n")
    mounts = [("C", tree / "src"), ("E", work), ("D", build_fd2.WATCOM), ("F", tree / "libs"), ("G", old.EXE_DIR)]
    (work / "build.conf").write_text("\n".join(
        ["[sdl]", "output=surface", "[cpu]", "cycles=max", REDIRECTOR]
        + ['mount %s "%s"' % m for m in mounts]
        + ["set WATCOM=D:\\", "set PATH=Z:\\;D:\\BIN;D:\\BINB", "set INCLUDE=D:\\H",
           "set WCC386=" + old.CF, "E:\\build.bat"]) + "\n")
    with dosbox_slots.slot("t108_86box") as slot:
        p, end = slot.popen(["-silent", "-conf", str(work / "build.conf")]), time.time() + 200
        while time.time() < end and p.poll() is None and not (work / "DONE").exists():
            time.sleep(0.5)
    said = (work / "build.out").read_text(errors="replace") if (work / "build.out").exists() else ""
    exe = work / ("CHECK%s.EXE" % key)
    if not exe.is_file() or re.search(r"Error|undefined", said):
        raise SystemExit("CHECK%s failed:\n%s" % (key, said[-3000:]))
    shutil.copy(exe, OUT)


def main():
    if WORK.exists():
        shutil.rmtree(WORK)
    tree = WORK / "tree"
    tree.mkdir(parents=True)
    tar = subprocess.run(["git", "-C", str(ROOT), "archive", PRE_FIX, "src", "libs", "tools/fd2_build"],
                         capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        t.extractall(tree, filter="data")
    for key, (option, what) in FLAVOURS.items():
        old = build_game(tree, key, option)
        build_check(tree, old, key, what)
    (OUT / "RUN.BAT").write_bytes(b"if exist CHECK.TXT del CHECK.TXT\r\n"
                                  + b"".join(b"CHECK%s.EXE\r\n" % k.encode() for k in FLAVOURS))
    print("written:", ", ".join(sorted(p.name for p in OUT.iterdir() if p.is_file())), "in", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
