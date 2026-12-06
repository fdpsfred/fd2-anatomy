"""What ailv3.lib references but FD2's own source defines, by name.

The names are closed facts of the build, not addresses: the public functions and the two hook
pointers of the sound library's support module DLLLOAD.C as its header DLL.H declares them
(src/ail/dllload.c, src/include/ail.h), and the two interrupt-flag helpers of src/crt/crt.c.
Their addresses in the original come from the live Ghidra dumps (dump_ghidra_supplements.py).
ailv3.lib holds none of them: bin_to_omf.py emits an external reference wherever the library's
code or data refers to one, and the program that links the library compiles the two C files.
"""

# DLL.H, in the order of the original's addresses. DLL_read is static and is not listed: nothing
# outside the module can refer to it.
DLLLOAD_FUNCTIONS = (
    "MEM_use_malloc", "MEM_use_free", "MEM_alloc_lock", "MEM_free_lock",
    "MEM_alloc_DOS", "MEM_free_DOS",
    "VMM_lock_range", "VMM_unlock_range", "VMM_lock", "VMM_unlock",
    "DLL_size", "DLL_load",
    "FILE_error", "FILE_size", "FILE_read", "FILE_write", "FILE_append",
)
CRT_EQUIVALENT_FUNCTIONS = ("crt_equivalent_get_eflags", "crt_equivalent_get_eflags_thunk")
SRC_FUNCTIONS = DLLLOAD_FUNCTIONS + CRT_EQUIVALENT_FUNCTIONS

# data the module defines and the library reads
SRC_DATA = ("MEM_alloc", "MEM_free")

# the C files that define the pool, as paths under src/
SRC_FILES = ("ail/dllload.c", "crt/crt.c")


def stage(stage_dir, bin_dir=r"C:\BIN"):
    """Puts what a stand-alone program needs to link ailv3.lib into stage_dir: the pool's C files
    (flat, by leaf name) and a copy of src/include/ as inc/. -> (DOS command lines that compile
    them there with the production build's compiler (in bin_dir) and options for each, the
    object file names to link). The
    library's header ailv3.h must be in stage_dir too (the caller stages it with the library)."""
    import shutil
    import sys
    from pathlib import Path

    repo = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(repo / "tools" / "fd2_build"))
    import build_fd2

    stage_dir = Path(stage_dir)
    shutil.copytree(repo / "src" / "include", stage_dir / "inc", dirs_exist_ok=True)
    flags = {}
    for cc, cf in build_fd2.cc_cf().items():
        for production, staged in (("-i=include", "-i=inc"), (r"-i=F:\ailv3", "-i=.")):
            if cf.count(production) != 1:
                raise SystemExit("build_fd2.CC_CF[%s] no longer has %s: %s" % (cc, production, cf))
            cf = cf.replace(production, staged)
        flags[cc] = cf
    lines, objs = [], []
    for rel in SRC_FILES:
        leaf = rel.rsplit("/", 1)[-1]
        shutil.copy2(repo / "src" / rel, stage_dir / leaf)
        obj = leaf[:-2] + ".obj"
        cc, own = build_fd2.file_cc(rel), build_fd2.file_cf(rel)
        lines.append(" ".join(filter(None, (bin_dir + "\\" + cc, flags[cc], own,
                                            "-fo=" + obj, leaf))))
        objs.append(obj)
    return lines, objs
