"""Run fd2_render_circle_anim_row of the original and of GAMEA/GAMEB (build.py) in unicorn,
first with a correct FPU, then with FTST reporting "unordered" (C0, C2 and C3 set), which is
what the ARM64 recompiler of 86Box before c2d835ede6 gives when its scratch register holds an
infinity or a NaN. Prints one line per executable.

    python tools/t108_86box/ftst_fault.py        (after build.py; needs unicorn and capstone)
"""
import math
import re
import struct
import sys
from pathlib import Path

import capstone
from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32, Uc
from unicorn import x86_const as X

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "workspace" / "t108_86box"
sys.path[:0] = [str(HERE.parent / "asm_align"), str(HERE.parent / "shared_cache")]
import asm_align  # noqa: E402  (the LE image reader)
import shared_cache  # noqa: E402

UNORDERED = 0x4500
WORK_AREA, REMAP, STACK, RETURN = 0x200000, 0x100000, 0x700000, 0x7F0000
# the work area pointer has another name in the pre-fix sources
WORK_AREA_PTR = {"original": "data_fd2_graphics_work_area_ptr"}
NEEDED = ("fd2_render_circle_anim_row", "fd2_apply_palette_remap_run", "__@DSQRT", "fputs", "fputc")
VIEW_WIDTH, VIEW_HEIGHT = 312, 192


def original_symbols():
    """{name: address} of the functions and data of the Ghidra snapshot."""
    out = {}
    for name in ("functions.txt", "data.txt"):
        for ln in (ROOT / "ghidra_snapshot" / name).read_text(encoding="utf-8").splitlines():
            m = re.match(r"([0-9a-f]{8}) \| (.*)", ln)
            if m:
                for word in re.findall(r"[\w@$]+", m[2]):
                    if word in NEEDED or word in WORK_AREA_PTR.values():
                        out.setdefault(word, int(m[1], 16))
    return out


def map_symbols(path, image):
    base = [o["base_addr"] for o in image.objs]
    return {m[3]: base[int(m[1]) - 1] + int(m[2], 16) for m in re.finditer(
        r"^(\d{4}):([0-9a-f]{8})[* +] +(\S+)$", path.read_text(encoding="latin-1"), re.M)}


class Circle:
    def __init__(self, image, sym, work_area_ptr):
        self.uc = uc = Uc(UC_ARCH_X86, UC_MODE_32)
        uc.mem_map(0, 0x800000)
        uc.mem_write(0, bytes(image.img))
        uc.mem_write(sym[work_area_ptr], struct.pack("<I", WORK_AREA))
        for name in ("fputs", "fputc"):     # the DOMAIN message goes nowhere
            uc.mem_write(sym[name], b"\xc3")
        self.entry = sym["fd2_render_circle_anim_row"]
        self.counts, self.fault = [], False
        dsqrt = sym["__@DSQRT"]
        code = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32).disasm(bytes(image.img[dsqrt:dsqrt + 32]), dsqrt)
        after = next(i.address + i.size for i in code if i.mnemonic == "ftst")
        for at, hook in ((sym["fd2_apply_palette_remap_run"], self._remap), (after, self._ftst_done)):
            uc.hook_add(UC_HOOK_CODE, hook, begin=at, end=at)

    def _ftst_done(self, uc, *_):
        if self.fault:
            uc.reg_write(X.UC_X86_REG_FPSW, uc.reg_read(X.UC_X86_REG_FPSW) | UNORDERED)

    def _remap(self, uc, *_):
        count = struct.unpack("<i", uc.mem_read(uc.reg_read(X.UC_X86_REG_ESP) + 8, 4))[0]
        self.counts.append(count)
        if count <= 0:      # the loop would run 2**32 times
            uc.emu_stop()

    def run(self, cx, cy, r, scale, first, last, fault=False):
        uc, self.counts, self.fault = self.uc, [], fault
        frame = struct.pack("<8i", RETURN, cx, cy, r, scale, first, last, REMAP)
        uc.mem_write(STACK, frame)
        for reg, value in ((X.UC_X86_REG_ESP, STACK), (X.UC_X86_REG_FPCW, 0x127F),
                           (X.UC_X86_REG_FPSW, 0), (X.UC_X86_REG_FPTAG, 0xFFFF)):
            uc.reg_write(reg, value)
        uc.emu_start(self.entry, RETURN)
        return self.counts


def computed(cx, cy, r, scale):
    """The run lengths the source describes, clipped to the view."""
    out = []
    for y in range(max(0, cy - r + 1), min(VIEW_HEIGHT, cy + r)):
        half = int(math.sqrt(r * r - (cy - y) ** 2) * scale / 10.0)
        out.append((cx if cx < half else half) + (VIEW_WIDTH - cx if cx + half >= VIEW_WIDTH else half))
    return out


def report(name, circle):
    same, smallest, rows = True, None, 0
    # the centres the game uses: the middle column of a cell of the view
    for scale, radii in ((16, range(1, 95)), (12, range(1, 180, 3))):
        for r in radii:
            for cx, cy in ((12, 16), (156, 112), (300, 184)):
                got = circle.run(cx, cy, r, scale, 0, VIEW_HEIGHT)
                same = same and got == computed(cx, cy, r, scale)
                rows += len(got)
                smallest = min(got + ([smallest] if smallest is not None else []))
    fault = circle.run(156, 111, 11, 16, 112, 113, fault=True)
    print("%-8s correct FTST: %d rows, lengths as computed: %s, smallest %d; wrong FTST: count %s"
          % (name, rows, "yes" if same else "NO", smallest, " ".join(map(str, fault))))


def main():
    image = asm_align.Image(shared_cache.game_dir() / "FD2.LE")
    report("original", Circle(image, original_symbols(), WORK_AREA_PTR["original"]))
    for name in ("GAMEA", "GAMEB"):
        image = asm_align.Image(OUT / (name + ".EXE"))
        sym = map_symbols(OUT / "build" / (name + ".MAP"), image)
        report(name, Circle(image, sym, "data_fd2_large_game_state_buffer_ptr"))


if __name__ == "__main__":
    main()
