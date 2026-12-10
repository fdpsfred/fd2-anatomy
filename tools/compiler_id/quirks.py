"""The toolchain's traps of rebuild_info/build_test/toolchain_quirks.md, measured inside
DOSBox-X (-silent) with the build's compilers: one fact per trap, read back from what the tools
wrote. Nothing here decides what a fact means; the expected values are in test_compiler_id.py.

Two sessions: the first with DOSBox-X's network redirector off, as in every build; the second
with it on, running only the tools the redirector is said to stop.

    declarations   micro/mixdecl.c (a declaration after a statement, one in a for statement)
                   under WCC386 and WPP386
    long names     a source file, an object file and a library member whose base name is longer
                   than 8 characters: on the compilers' command line, on WLINK's and WLIB's
                   command line, in a WLINK directive file and a WLIB command file
    batch          a multi-line `if ( ) else ( )` block; the length a line keeps after its
                   %VARIABLES% are expanded (an internal command's line; the command tail that
                   reaches WPP386 and micro/args.c, a DOS/4G program), and a compile whose flags
                   are expanded on the line against the same flags in the compiler's environment
                   variable (micro/flagchk.c); `rename` onto a file that exists
    dos4gw         micro/hello.c linked with `system dos4g`, run with DOS4GW.EXE nowhere, in the
                   current directory only, and on the path
    twice          micro/dupsym.c linked twice into one program
    redirector     WLINK, WLIB and WPP386 with the network redirector on

Work files and output: workspace/compiler_id/quirks/.

CLI:  python quirks.py
"""
from __future__ import annotations

import shutil
import sys

import cid
import compile as cc
import micro
from cid import build_fd2

WORK = cid.WORK / "quirks"
LONG = "longsourcename"          # a base name of more than 8 characters
LONG_OBJ = "longobjectname"
# two halves of a flag list, each short enough for a batch line of its own
HALF = ["-dFD2_M_FLAG_%s%d=%d" % (c, i, i) for c in "AB" for i in range(4)]
FLAGS = [" ".join(HALF[:4]), " ".join(HALF[4:])]
# command tails of these lengths are given to micro/args.c (the tail starts with the blank after
# the program's name)
TAILS = range(108, 120)
# command tails of these lengths are given to WPP386: they end in the last flag micro/flagchk.c asks for
CC_TAILS = range(122, 132)
CC_HEAD = " flagchk.c %s -dP" % FLAGS[0]
CC_LAST = " " + HALF[-1]
ARGS_EXE = r"E:\o\args.exe"
# the tails of the two compiles of micro/flagchk.c: the flags on the line, and in the variable
LINE_TAIL = " flagchk.c %L1% %L2% -fo=E:\\o\\lenline.obj"
ENV_TAIL = " flagchk.c -fo=E:\\o\\lenenv.obj"


def _stage():
    """Fresh work directories: src (C:) with the micro files and the long-named copy, out (E:)
    with the directive files."""
    if WORK.exists():
        shutil.rmtree(WORK)
    src, out = WORK / "src", WORK / "out"
    src.mkdir(parents=True)
    (out / "o").mkdir(parents=True)
    for name in ("mixdecl", "hello", "dupsym", "args", "flagchk"):
        shutil.copyfile(micro.MICRO / (name + ".c"), src / (name + ".c"))
    shutil.copyfile(micro.MICRO / "hello.c", src / (LONG + ".c"))
    crt = "".join("library %s\n" % lib for lib in build_fd2.CRT_LIBS)
    files = {
        "hello.lnk": "system dos4g\nname E:\\o\\hello.exe\nfile E:\\o\\hello.obj\n" + crt,
        "args.lnk": "system dos4g\nname E:\\o\\args.exe\nfile E:\\o\\args.obj\n" + crt,
        "lfn.lnk": "system dos4g\nname E:\\o\\lfnl.exe\nfile E:\\o\\%s.obj\n" % LONG_OBJ + crt,
        "dup.lnk": "system dos4g\nname E:\\o\\dup.exe\nfile E:\\o\\hello.obj\nfile E:\\o\\dup1.obj\n"
                   "file E:\\o\\dup2.obj\n" + crt,
        "rd.lnk": "system dos4g\nname E:\\o\\rd.exe\nfile E:\\o\\hello.obj\n" + crt,
        "lfn.rsp": "+E:\\o\\%s.obj\n" % LONG_OBJ,
        "short.rsp": "+E:\\o\\hello.obj\n",
        "ifblk.bat": "if exist E:\\o\\nosuch.txt (\r\necho yes > E:\\o\\ifyes.txt\r\n) else (\r\n"
                     "echo no > E:\\o\\ifno.txt\r\n)\r\necho after > E:\\o\\ifafter.txt\r\n",
    }
    for name, text in files.items():
        (out / name).write_bytes(text.encode("latin-1"))
    return src, out


def _lines():
    cl = r"D:\BIN\%s.EXE %s -fo=E:\o\%s.obj > E:\o\%s.txt"
    return [
        cl % ("WCC386", "mixdecl.c", "mixc", "mixc"),
        cl % ("WPP386", "mixdecl.c", "mixp", "mixp"),
        cl % ("WCC386", LONG + ".c", "lfnc", "lfnc"),
        cl % ("WPP386", LONG + ".c", "lfnp", "lfnp"),
        r"D:\BIN\WPP386.EXE hello.c -fo=E:\o\%s.obj > E:\o\lfno.txt" % LONG_OBJ,
        cl % ("WPP386", "hello.c", "hello", "hello"),
        cl % ("WPP386", "dupsym.c", "dup1", "dup1"),
        cl % ("WPP386", "dupsym.c", "dup2", "dup2"),
        r"D:\BIN\WLINK.EXE @E:\hello.lnk > E:\o\link.txt",
        r"D:\BIN\WLINK.EXE @E:\lfn.lnk > E:\o\lfnlnk.txt",
        r"D:\BIN\WLINK.EXE system dos4g name E:\o\lfnw.exe file E:\o\%s.obj > E:\o\lfnwl.txt" % LONG_OBJ,
        r"D:\BIN\WLINK.EXE @E:\dup.lnk > E:\o\duplnk.txt",
        r"D:\BINB\WLIB.EXE -n E:\o\libcmd.lib +E:\o\%s.obj > E:\o\libcmd.txt" % LONG_OBJ,
        r"D:\BINB\WLIB.EXE -n E:\o\librsp.lib @E:\lfn.rsp > E:\o\librsp.txt",
        r"D:\BINB\WLIB.EXE -n E:\o\libshort.lib @E:\short.rsp > E:\o\libshort.txt",
        r"call E:\ifblk.bat",
        r"echo first > E:\o\ren_a.txt",
        r"echo second > E:\o\ren_b.txt",
        r"rename E:\o\ren_a.txt ren_b.txt",
        cl % ("WPP386", "args.c", "args", "args"),
        r"D:\BIN\WLINK.EXE @E:\args.lnk > E:\o\argslnk.txt",
        "set L1=" + FLAGS[0],
        "set L2=" + FLAGS[1],
        "set LEN=%L1% %L2% %L1% %L2%",
        r"set > E:\o\env.txt",
        "set LEN=",
        *["%s %%L1%% %s > E:\\o\\tail%d.txt" % (ARGS_EXE, "x" * (n - len(FLAGS[0]) - 3), n) for n in TAILS],
        *[r"D:\BIN\WPP386.EXE flagchk.c %%L1%% -dP%s%s > E:\o\ct%d.txt"
          % ("x" * (n - len(CC_HEAD) - len(CC_LAST)), CC_LAST, n) for n in CC_TAILS],
        "D:\\BIN\\WPP386.EXE" + LINE_TAIL + " > E:\\o\\lenline.txt",
        "set WPP386=%WPP386% %L1% %L2%",
        r"set > E:\o\env2.txt",
        "D:\\BIN\\WPP386.EXE" + ENV_TAIL + " > E:\\o\\lenenv.txt",
        r"dir Z:\BIN\DOS4GW.EXE > E:\o\zdos4gw.txt",
        "E:", r"cd \o",
        "set PATH=E:\\",
        r"hello.exe > E:\o\run_no.txt",
        r"copy D:\BIN\DOS4GW.EXE E:\o\DOS4GW.EXE > E:\o\copy.txt",
        r"hello.exe > E:\o\run_cwd.txt",
        r"del E:\o\DOS4GW.EXE",
        r"set PATH=D:\BIN",
        r"hello.exe > E:\o\run_yes.txt",
        "C:",
    ]


def _lines_redirector():
    return [
        r"D:\BIN\WLINK.EXE @E:\rd.lnk > E:\o\rdlink.txt",
        r"D:\BINB\WLIB.EXE -n E:\o\rd.lib +E:\o\hello.obj > E:\o\rdlib.txt",
        r"D:\BINB\WLIB.EXE -n E:\o\rd2.lib @E:\short.rsp > E:\o\rdlib2.txt",
        r"D:\BIN\WPP386.EXE hello.c -fo=E:\o\rd.obj > E:\o\rdcc.txt",
    ]


def _text(o, name):
    p = o / name
    return p.read_text(encoding="latin-1", errors="replace") if p.exists() else None


def _has(o, name):
    return (o / name).exists()


def _messages(text):
    """The error and warning lines of a Watcom tool's output."""
    return [ln.strip() for ln in (text or "").splitlines() if "Error" in ln or "Warning" in ln]


def _env(text, name):
    for ln in (text or "").splitlines():
        if ln.upper().startswith(name.upper() + "="):
            return ln[len(name) + 1:]
    return None


def _members(lib):
    """The module names (THEADR records) of an OMF library, in file order."""
    if not lib.exists():
        return None
    data, at, names = lib.read_bytes(), 0, []
    page = int.from_bytes(data[1:3], "little") + 3              # the library header's record
    while at < len(data):
        kind, n = data[at], int.from_bytes(data[at + 1:at + 3], "little")
        if kind == 0xF1:                                         # the end of the modules
            break
        if kind == 0x80:
            names.append(data[at + 4:at + 4 + data[at + 3]].decode("latin-1"))
        at += 3 + n
        if kind in (0x8A, 0x8B) or kind == 0xF0:                 # a module's end, the header
            at = (at + page - 1) // page * page
    return names


def collect() -> dict:
    """Run both sessions and return the facts, keyed by trap."""
    src, out = _stage()
    if not cc.batch(_lines(), cc.BUILD_VERSION, src, out, timeout=600):
        raise SystemExit("the first session did not finish")
    o = out / "o"
    expanded = " ".join(FLAGS * 2)
    env = _text(o, "env.txt")
    tails = {}
    for n in TAILS:
        said = (_text(o, "tail%d.txt" % n) or "").strip()
        got = said.split(" ", 1)[0]
        tails[n] = int(got) if got.isdigit() else " / ".join(said.splitlines())
    facts = {
        "declarations": {c: {"object": _has(o, "mix%s.obj" % c.lower()),
                             "messages": _messages(_text(o, "mix%s.txt" % c.lower()))} for c in "CP"},
        "long names": {
            "source on WCC386's command line": _has(o, "lfnc.obj"),
            "WCC386 said": [x.strip() for x in (_text(o, "lfnc.txt") or "").splitlines() if "nable to open" in x],
            "source on WPP386's command line": _has(o, "lfnp.obj"),
            "WPP386 said": _messages(_text(o, "lfnp.txt")),
            "object named by -fo": _has(o, LONG_OBJ + ".obj"),
            "the files -fo wrote": sorted(p.name.lower() for p in o.glob("long*")),
            "object in a WLINK directive file": _has(o, "lfnl.exe"),
            "WLINK directive file messages": _messages(_text(o, "lfnlnk.txt")),
            "object on WLINK's command line": _has(o, "lfnw.exe"),
            "object on WLIB's command line": _members(o / "libcmd.lib"),
            "object in a WLIB command file": _members(o / "librsp.lib"),
            "WLIB command file messages": _messages(_text(o, "librsp.txt")),
            "short object in a WLIB command file": _members(o / "libshort.lib"),
        },
        "batch": {
            "if block wrote": sorted(n for n in ("ifyes.txt", "ifno.txt", "ifafter.txt") if _has(o, n)),
            "line length": {
                "of an internal command: expanded value": len(expanded),
                "of an internal command: kept of it": None if _env(env, "LEN") is None else len(_env(env, "LEN")),
                "program's path": ARGS_EXE,
                "tail given to the program -> tail it got": tails,
                "tail given to WPP386 -> its last flag arrived": {
                    n: not _messages(_text(o, "ct%d.txt" % n)) for n in CC_TAILS},
                "flags on the line: the tail": len(LINE_TAIL.replace("%L1%", FLAGS[0]).replace("%L2%", FLAGS[1])),
                "flags on the line: object": _has(o, "lenline.obj"),
                "flags on the line: messages": _messages(_text(o, "lenline.txt")),
                "flags in the variable: its length": len(_env(_text(o, "env2.txt"), "WPP386") or ""),
                "flags in the variable: object": _has(o, "lenenv.obj"),
                "flags in the variable: messages": _messages(_text(o, "lenenv.txt")),
            },
            "rename onto an existing file": {"source still there": _has(o, "ren_a.txt"),
                                             "target holds": (_text(o, "ren_b.txt") or "").strip()},
        },
        "dos4gw": {"linked": _has(o, "hello.exe"), "link messages": _messages(_text(o, "link.txt")),
                   "DOSBox-X has its own on Z:": "DOS4GW" in (_text(o, "zdos4gw.txt") or "").upper(),
                   "the builds' path": _env(env, "PATH"),
                   "run with no DOS4GW.EXE on the path": " / ".join((_text(o, "run_no.txt") or "").split("\n")).strip(),
                   "run with DOS4GW.EXE only in the current directory": (_text(o, "run_cwd.txt") or "").strip(),
                   "run with Watcom's on the path": (_text(o, "run_yes.txt") or "").strip()},
        "twice": {"linked": _has(o, "dup.exe"), "messages": _messages(_text(o, "duplnk.txt"))},
    }
    obj = o / "hello.obj"
    if not obj.exists():
        raise SystemExit("hello.c did not compile: %s" % _text(o, "hello.txt"))
    if not cc.batch(_lines_redirector(), cc.BUILD_VERSION, src, out, timeout=600, redirector=True):
        raise SystemExit("the session with the redirector did not finish")
    facts["redirector"] = {
        "WLINK": {"program": _has(o, "rd.exe"), "said": (_text(o, "rdlink.txt") or "").strip().splitlines()[-2:]},
        "WLIB": {"library": _members(o / "rd.lib"), "said": _messages(_text(o, "rdlib.txt"))},
        "WLIB with a command file": {"library": _members(o / "rd2.lib"), "said": _messages(_text(o, "rdlib2.txt"))},
        "WPP386": {"object": _has(o, "rd.obj"), "messages": _messages(_text(o, "rdcc.txt"))},
    }
    return facts


def show(facts, indent=0):
    for k, v in facts.items():
        if isinstance(v, dict):
            print("%s%s:" % ("  " * indent, k))
            show(v, indent + 1)
        else:
            print("%s%s: %r" % ("  " * indent, k, v))


def main() -> int:
    show(collect())
    return 0


if __name__ == "__main__":
    sys.exit(main())
