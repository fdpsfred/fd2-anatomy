"""origcache.py -- the original's side of a whole-game differential case, produced once and kept
in the shared cache (tools/shared_cache/), so a comparison runs only the rebuild.

The original's settled states are determined by the inputs: what can vary between two runs of
the original is whether a checkpoint can be judged (snapshot sampling), and decode.judge only
judges a checkpoint whose snapshots span its rest window. What a comparison reads of a side is
checkpoints.json and the way the run ended in run.json, so those two are kept; the snapshots are
not (run the case with both sides to get them).

Saved under namespace NAMESPACE, key = case name, fingerprint = inputs(): the original FD2.EXE,
the game files a run is staged with, the save (a derived save by its derived content), the
schedule (the key stream and rest=, which give the checkpoints), the key injector (keyinj.S,
keyinj.py and the LLVM toolchain that assembles it), dosrun.py (the DOSBox-X settings) and the
DOSBox-X executable, cycles and turbo, the decoding and judging code (decode.py, snapshot.py),
and what the decoding takes from src/: every symbol's resolved place and width and the heap
block lengths, not the src/ files, so a src/ change that moves none of them keeps the result.
Python code is taken as its statements (code_part): comments, docstrings and the top-level
definitions an original's run does not use (NOT_RUN) are left out.
The exception records only apply at comparison time and are not an input.

An original is produced only while the DOSBox-X cap (tools/dosbox_slots/) is at most MAX_SLOTS:
more DOSBox-X at once make every run slower and the snapshots sparser. A run that hit the
wall-clock limit, or ended any other way than reading every key, is used for the comparison at
hand but not saved.
"""
from __future__ import annotations

import ast
import json
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "shared_cache"))
sys.path.insert(0, str(HERE.parent / "dosbox_slots"))
import decode as D  # noqa: E402
import dosbox_slots  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import shared_cache  # noqa: E402
import snapshot as S  # noqa: E402
import srcsize  # noqa: E402
import wgd  # noqa: E402

NAMESPACE = "wgd_original"
MAX_SLOTS = 4
PAYLOAD = ("checkpoints.json", "run.json")
TAG = "orig"


# Top-level definitions of the Python code inputs that an original's result does not run: the
# rebuild's map reading, the screen and PNG helpers, the key-log decoding.
NOT_RUN = {"snapshot.py": ("VRAM_SIZE", "screen", "write_png", "MAP_SYM", "MAP_GROUP",
                           "layout_rebuild"),
           "keyinj.py": ("deliveries",)}


@dataclass(frozen=True)
class Sources:
    """Where the inputs of an original run are read from (tests point them at altered copies);
    toolchain / dosbox None = ask keyinj / dosbox_slots."""
    exe: Path = dosrun.ORIGINAL_EXE
    game_dir: Path = dosrun.GAME_DIR
    code: dict = field(default_factory=lambda: {
        "keyinj.S": keyinj.SOURCE, "keyinj.py": HERE / "keyinj.py",
        "dosrun.py": HERE / "dosrun.py", "decode.py": HERE / "decode.py",
        "snapshot.py": HERE / "snapshot.py"})
    include: Path = S.INCLUDE
    src: Path = S.SRC
    toolchain: str | None = None
    dosbox: str | None = None


def code_part(path: Path, not_run=()) -> str:
    """The statements of a Python file without its docstrings and comments, and without the
    top-level definitions named in not_run (each must exist): what of the file runs."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set(not_run)
    body = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined = {node.name}
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            defined = {n.id for t in targets for n in ast.walk(t) if isinstance(n, ast.Name)}
        else:
            defined = set()
        if defined & names:
            if not defined <= names:
                raise ValueError("%s: %s is defined together with code that runs"
                                 % (path.name, sorted(defined & names)))
            names -= defined
            continue
        body.append(node)
    if names:
        raise ValueError("%s has no top-level %s" % (path.name, sorted(names)))
    for node in ast.walk(ast.Module(body=body, type_ignores=[])):
        b = getattr(node, "body", None)
        if (isinstance(b, list) and b and isinstance(b[0], ast.Expr)
                and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str)):
            b.pop(0)            # a docstring; an emptied body takes `pass`
            if not b:
                b.append(ast.Pass())
    return ast.unparse(ast.Module(body=body, type_ignores=[]))


def source_text(path: Path) -> bytes:
    """A non-Python source file (keyinj.S) as an input: its bytes with CRLF written as LF, since a
    checkout's line endings (core.autocrlf in a worktree) are no change of what it assembles to."""
    return path.read_bytes().replace(b"\r\n", b"\n")


def game_files(game_dir: Path) -> str:
    """{file name: sha256} of the game files dosrun.stage copies into a run, but FD2.EXE and
    FD2.SAV, which it replaces."""
    skip = set(dosrun.GAME_SCRATCH) | {"FD2.EXE", "FD2.SAV"}
    return json.dumps({f.name: shared_cache.digest(f) for f in sorted(game_dir.iterdir())
                       if f.is_file() and f.name.upper() not in skip}, sort_keys=True)


def layout(exe: Path, include: Path, src: Path) -> str:
    """What the original's decoding takes from src/: (object, offset, width, signedness) of every
    symbol read, from the src/include/ address comments, and the malloc lengths of the blocks
    read through pointers."""
    lay = S.layout_original(S.le_objects(exe), S.NAMES, include)
    return json.dumps({"symbols": {n: [s.obj, s.offset, s.width, s.signed]
                                   for n, s in sorted(lay.items())},
                       "malloc": {p: srcsize.malloc_len(p, src) for p in sorted(
                           (S.POINTERS["ROSTER"], S.POINTERS["CONSUMED"]))}}, sort_keys=True)


def schedule(sched_path: Path | keyinj.Schedule) -> bytes:
    """The key stream and rest=: they make KEYINJ.COM and the checkpoints (comments do not).
    sched_path: the schedule file, or a schedule already parsed."""
    sched = sched_path if isinstance(sched_path, keyinj.Schedule) else \
        keyinj.parse(sched_path.read_text(encoding="utf-8"))
    return b"rest=%d\n" % sched.rest + sched.payload()


def check_cap(what: str) -> None:
    """An original's result is produced only while the DOSBox-X cap is at most MAX_SLOTS."""
    cap = dosbox_slots.limit()
    if cap > MAX_SLOTS:
        raise RuntimeError("the DOSBox-X cap is %d; %s produced only with at most %d DOSBox-X at "
                           "once (python tools/dosbox_slots/dosbox_slots.py limit %d)"
                           % (cap, what, MAX_SLOTS, MAX_SLOTS))


def inputs(sav: Path, sched_path: Path | keyinj.Schedule, cycles: str, turbo: bool,
           sources: Sources | None = None) -> dict:
    src = sources or Sources()
    out = {"exe": src.exe, "game_files": game_files(src.game_dir), "save": sav,
           "schedule": schedule(sched_path),
           "toolchain": src.toolchain if src.toolchain is not None else keyinj.toolchain(),
           "dosbox": src.dosbox if src.dosbox is not None else dosbox_slots.executable_digest(),
           "settings": json.dumps({"cycles": cycles, "turbo": turbo}, sort_keys=True),
           "layout": layout(src.exe, src.include, src.src)}
    for name, path in src.code.items():
        out[name] = (code_part(path, NOT_RUN.get(name, ())) if name.endswith(".py")
                     else source_text(path))
    return out


def fetch(case: str, run_dir: Path, ins: dict, namespace: str = NAMESPACE) -> dict | None:
    """Put the saved result for these inputs into a fresh run_dir (with wgd.CACHED_MARKER);
    its run.json, or None when there is none."""
    entry = shared_cache.lookup(namespace, case, ins)
    if entry is None:
        return None
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    for name in PAYLOAD:
        shutil.copyfile(entry / name, run_dir / name)
    (run_dir / wgd.CACHED_MARKER).write_text(json.dumps(
        {"namespace": namespace, "key": case, "entry": str(entry)}, indent=1), encoding="utf-8")
    return json.loads((run_dir / "run.json").read_text(encoding="utf-8"))


def produce(case: str, sav: Path, sched_path: Path, cycles: str, turbo: bool, run_dir: Path,
            ins: dict, timeout: int | None = None, namespace: str = NAMESPACE,
            recheck=None) -> dict:
    """Run the original into run_dir and save its result under `ins`, the inputs as they were
    before the run; its run.json. Saved only when the run read every key ('done': a timeout
    depends on the machine's load, and DOSBox-X exiting on its own is not told apart from a
    crash) and the inputs are still `ins` after it (src/, for one, is read again to decode)."""
    check_cap("the original's result is")
    meta = D.run(run_dir, dosrun.ORIGINAL_EXE, None, sav, sched_path, cycles, turbo, timeout,
                 label="%s/%s" % (case, TAG))
    if meta["ended"] != "done":
        print("%s/%s: ended '%s', not saved to the cache" % (case, TAG, meta["ended"]),
              flush=True)
        return meta
    if recheck is None:
        def recheck():
            return inputs(sav, sched_path, cycles, turbo)
    if shared_cache.fingerprint(recheck()) != shared_cache.fingerprint(ins):
        print("%s/%s: an input changed during the run, not saved to the cache" % (case, TAG),
              flush=True)
        return meta

    def fill(dest: Path) -> None:
        for name in PAYLOAD:
            shutil.copyfile(run_dir / name, dest / name)
    shared_cache.store(namespace, case, ins, fill)
    return meta


def original(case: str, sav: Path, sched_path: Path, cycles: str, turbo: bool = True,
             timeout: int | None = None, namespace: str = NAMESPACE) -> tuple[dict, str]:
    """The original's side of a case in wgd.WORK/<case>/orig/: from the cache, or run and saved.
    -> (its run.json, 'cached' or 'produced')."""
    run_dir = wgd.WORK / case / TAG
    ins = inputs(sav, sched_path, cycles, turbo)
    meta = fetch(case, run_dir, ins, namespace)
    if meta is not None:
        print("%s/%s: from the original-result cache" % (case, TAG), flush=True)
        return meta, "cached"
    return produce(case, sav, sched_path, cycles, turbo, run_dir, ins, timeout,
                   namespace), "produced"
