"""The original's game functions that do not open with a stack probe: the evidence a judge reads to
decide, one function at a time, whether the function was written in assembly or is compiler
output (a tail the compiler merged, C compiled with the probe turned off, ...).

The tool only lists and counts. The verdicts are the judge's, in data/no_probe.tsv; `rollcall`
checks that the record names exactly the functions `list` finds.

  list        how each function is entered: CALLs (from probed / unprobed functions), jumps into
              it from other functions, the function before it running into it, data that holds
              its address, and whether it is `PUSH n` + `JMP` to another function's CALL __CHK
  forms TAG.. the instruction forms (mnemonic + operand kinds) of each function that occur in no
              compiler output: neither in the original's probed functions nor in any function of
              the builds TAG.. (compile.py tags; every function of a build, probed or not, except
              the functions that are whole-body inline assembly in that build)
  dir TAG..   reg,reg instructions that have two encodings (the direction bit): how many use the
              r/m,reg opcode (01, 89, ...) and how many the reg,r/m opcode (03, 8B, ...), in the
              original's probed functions, in each build, and in each unprobed function
  dist TAG..  distance (cid.distance) of each unprobed function to the same-named function of
              each build
  dump        every unprobed function's instructions with their bytes, for the judge to read
  live [REG..] for each unprobed function called from probed functions: at how many of those call
              sites the caller keeps a value in EBX / ESI / EDI / EBP / ECX / EDX across the call
              (a part of the register is read after the call before that part is written). The
              first lines are the same count over calls to probed functions (the baseline of an
              ordinary prototype) and to library functions (library_calls: the sound library's
              AIL_ functions, declared cdecl by its header; its DLLLOAD.C module; the CRT without
              the stack probe's own __CHK). REG.. also lists the call sites that keep one of those registers.
  micro       compile micro/noprobe.c (C phrasings of what the unprobed functions do) with both
              compilers under micro.MATRIX and EXTRA_SETS: the direction-bit encodings of compiled
              C and of the inline assembler, the string / LOOP / PUSHAD / rotate forms that
              appear, and which registers a cdecl function and a plain one save on entry
  rollcall    data/no_probe.tsv names exactly the functions of `list`, each with a known verdict

CLI:  python noprobe.py list | forms PAS P15 ... [--micro] | dir PAS ... | dist P15 P16 | dump |
                         live [ebx] | micro [--no-build] | rollcall
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict

from capstone import x86

import cid

RECORD = cid.HERE / "data" / "no_probe.tsv"
VERDICTS = {"asm", "compiler_tail"}
WATCHED = ("ebx", "esi", "edi", "ebp", "ecx", "edx")


# ---------------------------------------------------------------- which functions

def unprobed(orig: cid.Original):
    return [n for n in orig.game_functions() if orig.code(n).probe() is None]


def probed(orig: cid.Original):
    return [n for n in orig.game_functions() if orig.code(n).probe() is not None]


# ---------------------------------------------------------------- instruction forms

def _kind(i, op):
    if op.type == x86.X86_OP_REG:
        name = i.reg_name(op.reg)
        return "sreg" if name in ("cs", "ds", "es", "fs", "gs", "ss") else "r%d" % (op.size * 8)
    if op.type == x86.X86_OP_MEM:
        return "m%d" % (op.size * 8)
    if op.type == x86.X86_OP_IMM:
        return "imm"
    return "?"


def form(i) -> str:
    """Mnemonic (with its REP prefix) and the kind of each operand: r8/r16/r32, m8/m16/m32, imm."""
    return (i.mnemonic + " " + ",".join(_kind(i, op) for op in i.operands)).strip()


def forms(c: cid.Code) -> Counter:
    return Counter(form(i) for i in c.insns())


def direction(i):
    """'store' (opcode with the direction bit clear: 01, 89, ...), 'load' (03, 8B, ...) or None
    when the instruction is not a reg,reg instruction that has both encodings."""
    op = i.opcode[0]
    if op == 0x0F or (i.modrm >> 6) != 3:
        return None
    if (op < 0x40 and (op & 7) < 4) or 0x88 <= op <= 0x8B:
        return "load" if op & 2 else "store"
    return None


def directions(c: cid.Code) -> Counter:
    out = Counter()
    for i in c.insns():
        d = direction(i)
        if d:
            out[d] += 1
    return out


# ---------------------------------------------------------------- how a function is entered

class Xrefs:
    """Relative CALL / JMP / Jcc / LOOP targets of every function of the snapshot, and the fixup
    sites whose value is an address."""

    def __init__(self, orig: cid.Original):
        self.orig = orig
        self.calls = defaultdict(list)      # target -> [(site, owner)]
        self.jumps = defaultdict(list)
        self.ends = {}                       # address after a function's extent -> (name, last mnemonic)
        for n in orig.funcs:
            a, sz = orig._piece(n)
            o = orig.img.obj_of(a)
            if o is None or sz == 0:
                continue
            # the stretch at the entry, then the ones the function has elsewhere
            for k, (lo, size) in enumerate([(a, sz)] + orig.elsewhere(n)):
                last = None
                for i in cid.MD.disasm(bytes(orig.img.img[lo:lo + size]), lo):
                    last = i
                    if not i.operands or i.operands[0].type != x86.X86_OP_IMM:
                        continue
                    t = i.operands[0].imm
                    if i.mnemonic == "call":
                        self.calls[t].append((i.address, n))
                    elif i.mnemonic.startswith(("j", "loop")):
                        self.jumps[t].append((i.address, n))
                if last is not None and k == 0:
                    self.ends[a + sz] = (n, last.mnemonic)
        self.data = defaultdict(list)        # target -> [fixup site]
        for site, target in orig.img.fix.items():
            self.data[target].append(site)


def entry_facts(orig: cid.Original, x: Xrefs, name: str, probe_names: set) -> dict:
    a, sz = orig.extent(name)
    c = orig.code(name)
    ins = c.insns()
    inside = lambda s: orig.holds(name, s)
    calls = [(s, o) for s, o in x.calls.get(a, [])]
    jin = [(s, o, t) for t in range(a, a + sz) for s, o in x.jumps.get(t, []) if not inside(s)]
    prev = x.ends.get(a)
    push_jmp = None
    if len(ins) == 2 and ins[0].mnemonic == "push" and ins[0].operands[0].type == x86.X86_OP_IMM \
            and ins[1].mnemonic == "jmp" and ins[1].operands[0].type == x86.X86_OP_IMM:
        t = ins[1].operands[0].imm
        nxt = next(cid.MD.disasm(bytes(orig.img.img[t:t + 16]), t), None)
        if nxt is not None and nxt.mnemonic == "call" and nxt.operands[0].imm == orig.chk:
            push_jmp = t
    return {
        "address": a, "size": sz, "instructions": len(ins),
        "calls_probed": sorted(s for s, o in calls if o in probe_names),
        "calls_unprobed": sorted(s for s, o in calls if o not in probe_names),
        "jumps_in": sorted(jin),
        "falls_in_from": prev[0] if prev and prev[1] not in ("ret", "retf", "jmp", "iretd") else None,
        "data_refs": sorted(s for s in x.data.get(a, [])),
        "push_jmp_chk": push_jmp,
    }


# ---------------------------------------------------------------- liveness across a call

UNITS = {}       # register name -> the parts of its 32-bit register it covers
for _full, _lo, _hi, _w in (("eax", "al", "ah", "ax"), ("ebx", "bl", "bh", "bx"),
                            ("ecx", "cl", "ch", "cx"), ("edx", "dl", "dh", "dx"),
                            ("esi", "sil", None, "si"), ("edi", "dil", None, "di"),
                            ("ebp", "bpl", None, "bp")):
    UNITS[_full] = {(_full, "lo"), (_full, "hi"), (_full, "up")}
    UNITS[_w] = {(_full, "lo"), (_full, "hi")}
    UNITS[_lo] = {(_full, "lo")}
    if _hi:
        UNITS[_hi] = {(_full, "hi")}


def _regs(i):
    """(parts read, parts written) by one instruction; a part is (32-bit register, 'lo' | 'hi' |
    'up'): the low byte, the second byte and the upper half. ESP is left out."""
    try:
        rd, wr = i.regs_access()
    except Exception:
        rd, wr = [], []
    reads, writes = set(), set()
    for r in rd:
        reads |= UNITS.get(i.reg_name(r), set())
    for r in wr:
        writes |= UNITS.get(i.reg_name(r), set())
    ops = i.operands
    if i.mnemonic in ("xor", "sub") and len(ops) == 2 and ops[0].type == x86.X86_OP_REG             and ops[1].type == x86.X86_OP_REG and ops[0].reg == ops[1].reg:
        reads -= UNITS.get(i.reg_name(ops[0].reg), set())
    if i.mnemonic == "call":
        # stack arguments; the callee returns in EAX. Every other register is passed through:
        # whether the callee may change it is the question, not an assumption.
        direct = bool(ops) and ops[0].type == x86.X86_OP_IMM
        reads = set() if direct else reads
        writes = set(UNITS["eax"])
    if i.mnemonic in ("ret", "retf"):
        reads, writes = set(UNITS["eax"]), set()
    return reads, writes


class Flow:
    """Instructions reachable from one entry of the image, with successors."""

    def __init__(self, orig: cid.Original, entry: int, stop=frozenset(), limit: int = 20000):
        self.ins, self.succ = {}, {}
        img = orig.img.img
        code = orig.img.obj_of(entry)
        lo, hi = code["base_addr"], code["base_addr"] + code["virt_size"]
        work = [entry]
        while work:
            a = work.pop()
            if a in self.ins or not (lo <= a < hi):
                continue
            if len(self.ins) > limit:
                raise SystemExit("flow from %05x does not end" % entry)
            i = next(cid.MD.disasm(bytes(img[a:a + 16]), a), None)
            if i is None:
                self.succ[a] = []
                continue
            self.ins[a] = i
            nxt = a + i.size
            ops = i.operands
            mn = i.mnemonic
            if mn in ("ret", "retf", "iretd", "hlt"):
                s = []
            elif mn == "jmp":
                if ops[0].type == x86.X86_OP_IMM:
                    # a jump to the entry of a compiled function is a tail call: it ends here
                    s = [] if ops[0].imm in stop else [ops[0].imm]
                elif ops[0].type == x86.X86_OP_MEM and ops[0].mem.base == 0 and ops[0].mem.scale == 4:
                    s = self.table(orig, ops[0].mem.disp, lo, hi)
                else:
                    s = []
            elif mn.startswith(("j", "loop")):
                s = [ops[0].imm, nxt]
            else:
                s = [nxt]
            self.succ[a] = s
            work.extend(s)

    @staticmethod
    def table(orig, disp, lo, hi):
        """Entries of a jump table: consecutive fixup sites from disp whose value is code."""
        out = []
        while disp in orig.img.fix and lo <= orig.img.fix[disp] < hi and len(out) < 1024:
            out.append(orig.img.fix[disp])
            disp += 4
        return out

    def live_after_calls(self) -> dict:
        """{address of a CALL: registers read after it before being written}."""
        use, kill = {}, {}
        for a, i in self.ins.items():
            use[a], kill[a] = _regs(i)
        live_in = {a: set() for a in self.ins}
        changed = True
        while changed:
            changed = False
            for a in self.ins:
                out = set()
                for s in self.succ[a]:
                    out |= live_in.get(s, set())
                new = use[a] | (out - kill[a])
                if new != live_in[a]:
                    live_in[a] = new
                    changed = True
        res = {}
        for a, i in self.ins.items():
            if i.mnemonic == "call":
                out = set()
                for s in self.succ[a]:
                    out |= live_in.get(s, set())
                res[a] = out
        return res


def first_read(flow: Flow, site: int, reg: str):
    """(part, the instruction) of the first read after the call at site that makes reg live
    there, or None."""
    for part in sorted(UNITS[reg]):
        seen, work = set(), list(flow.succ[site])
        while work:
            a = work.pop()
            if a in seen or a not in flow.ins:
                continue
            seen.add(a)
            rd, wr = _regs(flow.ins[a])
            if part in rd:
                return part[1], flow.ins[a]
            if part not in wr:
                work.extend(flow.succ[a])
    return None


def call_liveness(orig: cid.Original, callers, why=()) -> dict:
    """{target address: [(call site, caller, registers live after the call, {register of why:
    the first read that makes it live})]} over the given callers' direct calls."""
    out = defaultdict(list)
    keep = {orig.funcs[n][0] for n in unprobed(orig)}
    stop = frozenset(a for a, _sz in orig.funcs.values()) - keep
    for n in callers:
        a, sz = orig.extent(n)
        flow = Flow(orig, a, stop - {a})
        for site, units in flow.live_after_calls().items():
            live = {r for r, _part in units}
            if not orig.holds(n, site):
                continue        # a call in code the function jumps into belongs to that function
            i = flow.ins[site]
            if i.operands[0].type == x86.X86_OP_IMM:
                note = {}
                for r in sorted(live & set(why)):
                    found = first_read(flow, site, r)
                    if found is None:
                        continue
                    part, at = found
                    note[r] = "%s part read at %05x %s %s" % (part, at.address, at.mnemonic, at.op_str)
                out[i.operands[0].imm].append((site, n, live, note))
    return out


def dllload_functions() -> set:
    """The functions src/ail/dllload.c defines, the sound library's DLLLOAD.C module."""
    text = (cid.build_fd2.SRC / "ail" / "dllload.c").read_bytes().decode("latin-1").replace("\r\n", "\n")
    names = set(re.findall(r"^[A-Za-z][^\n;=]*?\b(\w+)\([^\n;]*\)\n\{", text, re.M))
    if not names:
        raise SystemExit("no function definitions found in src/ail/dllload.c")
    return names


def library_calls(orig: cid.Original, live: dict) -> dict:
    """{"AIL" | "DLLLOAD.C" | "CRT": call sites} of call_liveness()'s result, the calls to
    library functions by the module the function belongs to. CALL __CHK is in none of them: the
    registers read after it are the prologue's PUSHes of the caller's values, so it says nothing
    about what a function keeps across a call."""
    dll = dllload_functions()
    out = {"AIL": [], "DLLLOAD.C": [], "CRT": []}
    names = {a: n for n, (a, _sz) in orig.funcs.items()}
    for target, sites in live.items():
        n = names.get(target)
        if n is None or cid.AA.is_game_function(n) or target == orig.chk:
            continue
        out["AIL" if n.startswith("AIL_") else "DLLLOAD.C" if n in dll else "CRT"] += sites
    return out


# ---------------------------------------------------------------- the judge's record

def read_record(path=None):
    """[(function, verdict, basis)] of data/no_probe.tsv."""
    rows = []
    lines = [ln for ln in (path or RECORD).read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    if lines[0].split("\t") != ["func", "verdict", "basis"]:
        raise SystemExit("no_probe.tsv: header must be func, verdict, basis")
    for ln in lines[1:]:
        f = ln.split("\t")
        if len(f) != 3 or not f[2].strip():
            raise SystemExit("no_probe.tsv: bad row %r" % ln[:60])
        if f[1] not in VERDICTS:
            raise SystemExit("no_probe.tsv: %s has verdict %r" % (f[0], f[1]))
        rows.append(tuple(f))
    return rows


def rollcall(orig: cid.Original, rows) -> list:
    """Problems: functions without a row, rows without a function, duplicates."""
    want = unprobed(orig)
    have = [r[0] for r in rows]
    out = ["duplicate %s" % n for n, k in Counter(have).items() if k > 1]
    out += ["missing %s" % n for n in want if n not in set(have)]
    out += ["not an unprobed game function: %s" % n for n in have if n not in set(want)]
    return out


# ---------------------------------------------------------------- the small test file

# option sets compiled in addition to micro.MATRIX: frames, and no stack probe with each
# optimisation goal
EXTRA_SETS = [["-of"], ["-of+"], ["-s", "-os"], ["-s", "-ot"], ["-s", "-ox"], ["-s", "-oi"],
              ["-s", "-otexan"]]
MICRO = "noprobe"
INLINE_ASM = "fd2_m_inline_asm"


def micro_sets():
    import micro
    return list(micro.MATRIX) + EXTRA_SETS


def micro_build():
    import compile as cc
    import micro
    out = cid.WORK / "micro" / MICRO
    jobs = [(micro.tag(c, cc.BUILD_VERSION, k), cc.COMPILERS[c], MICRO + ".c", MICRO, extra)
            for c in "CP" for k, extra in enumerate(micro_sets())]
    if not cc.run(jobs, cc.BUILD_VERSION, micro.MICRO, out, cf=micro.base_flags()):
        raise SystemExit("the batch did not finish")
    return out


def micro_codes(out=None):
    """({(compiler, option-set index): {function: Code}}, cells that did not compile)."""
    import compile as cc
    import micro
    import omf
    out = out or cid.WORK / "micro" / MICRO
    cells, failed = {}, []
    for c in "CP":
        for k, extra in enumerate(micro_sets()):
            obj, text = cc.result(out, micro.tag(c, cc.BUILD_VERSION, k), MICRO)
            if obj is None:
                failed.append((cc.COMPILERS[c], " ".join(extra), cc.errors(text)[:1]))
                continue
            # -3r: register-convention names carry a trailing _; cdecl: a leading _
            try:
                cells[(c, k)] = {fn.rstrip("_"): code for fn, code in object_functions_any(obj).items()}
            except omf.OmfError as e:       # a record omf.py does not read: the cell is not counted
                failed.append((cc.COMPILERS[c], " ".join(extra), [str(e).split(": ", 1)[-1]]))
    return cells, failed


def object_functions_any(path) -> dict:
    """cid.object_functions, plus the functions whose public name has cdecl's leading underscore."""
    import omf
    out = dict(cid.object_functions(path))
    o = omf.parse(path)
    if o.has_seg("_TEXT"):
        for public, stretches in omf.pieces(o).items():
            if public.startswith("_fd2_"):
                out[public[1:]] = cid.object_code(o, stretches)
    return out


def saved_registers(c: cid.Code):
    """Registers the function pushes before its first instruction that is not a PUSH or the
    stack probe."""
    out = []
    for i in c.insns():
        if i.mnemonic == "push" and i.operands[0].type == x86.X86_OP_REG:
            out.append(i.reg_name(i.operands[0].reg))
        elif i.mnemonic == "push" or c.is_chk_call(i):
            continue
        else:
            break
    return out


# ---------------------------------------------------------------- reports

def asm_versions() -> set:
    """Functions whose default build in src/ is whole-body inline assembly (the asm rows of
    tests/asm_align/functions.tsv)."""
    out = set()
    for ln in (cid.REPO / "tests" / "asm_align" / "functions.tsv").read_text(encoding="utf-8").splitlines():
        f = ln.split("	")
        if len(f) >= 2 and f[1] == "asm":
            out.add(f[0])
    return out


def portable(tag: str) -> bool:
    """The build was compiled with FD2_PORTABLE_C: every function is its C version."""
    import compile as cc
    return tag[1:].isdigit() and any("FD2_PORTABLE_C" in o for o in cc.OPTSETS[int(tag[1:])])


def inlines(tag: str) -> bool:
    """The build's option set lets the compiler expand functions in line (-oe, also part of -ox)."""
    import compile as cc
    if not tag[1:].isdigit():
        return False
    return any(o.startswith("-o") and ("e" in o[2:] or "x" in o[2:]) for o in cc.OPTSETS[int(tag[1:])])


def build_codes(tag: str, compiled_only: bool = False):
    """{function: Code} of a build. compiled_only leaves out the functions that are inline
    assembly in this build, so that what remains is what the compiler generated from C."""
    import compile as cc
    import survey
    out = {}
    for rel, fs in survey.build_functions(tag).items():
        if fs is None and tag[0] in cc.COMPILERS and cc.not_its_compiler(tag[0], rel):
            continue                        # a vendor module of the other compiler
        if fs is None:
            raise SystemExit("%s: %s did not compile" % (tag, rel))
        out.update(fs)
    if compiled_only and not portable(tag):
        if inlines(tag):
            raise SystemExit("%s expands functions in line, so the inline-assembly bodies end up in their "
                             "callers: use a build with FD2_PORTABLE_C for this option set" % tag)
        for n in asm_versions():
            out.pop(n, None)
    return out


def cmd_list(orig):
    x = Xrefs(orig)
    pn = set(probed(orig))
    names = unprobed(orig)
    print("%d game functions without a stack probe (%d with)" % (len(names), len(pn)))
    for n in names:
        f = entry_facts(orig, x, n, pn)
        bits = ["calls from probed %d, from unprobed %d" % (len(f["calls_probed"]), len(f["calls_unprobed"]))]
        if f["jumps_in"]:
            bits.append("jumped into %d times (%s)" % (len(f["jumps_in"]), " ".join(
                "%05x>%05x" % (s, t) for s, _o, t in f["jumps_in"][:6])))
        if f["falls_in_from"]:
            bits.append("%s runs into it" % f["falls_in_from"])
        if f["data_refs"]:
            bits.append("address stored at %s" % " ".join("%05x" % s for s in f["data_refs"][:6]))
        if f["push_jmp_chk"] is not None:
            bits.append("PUSH n + JMP to the CALL __CHK at %05x" % f["push_jmp_chk"])
        print("%05x %4d bytes %3d ins  %s\n        %s" % (f["address"], f["size"], f["instructions"], n, "; ".join(bits)))


def cmd_forms(orig, tags, with_micro):
    base = Counter()
    for n in probed(orig):
        base.update(forms(orig.code(n)))
    built = Counter()
    for t in tags:
        for c in build_codes(t, compiled_only=True).values():
            built.update(forms(c))
    if with_micro:
        cells, _failed = micro_codes()
        for fs in cells.values():
            for fn, c in fs.items():
                if fn != INLINE_ASM:
                    built.update(forms(c))
    print("forms in the original's probed functions: %d; in the builds %s%s: %d"
          % (len(base), " ".join(tags), " and the small test file" if with_micro else "", len(built)))
    for n in unprobed(orig):
        own = forms(orig.code(n))
        new = sorted(f for f in own if f not in base and f not in built)
        only_built = sorted(f for f in own if f not in base and f in built)
        print("%05x %s" % (orig.funcs[n][0], n))
        print("        in no compiler output: %s" % (", ".join("%s x%d" % (f, own[f]) for f in new) or "-"))
        if only_built:
            print("        in a build but in no probed function of the original: %s"
                  % ", ".join("%s x%d (builds %d)" % (f, own[f], built[f]) for f in only_built))


def cmd_dir(orig, tags):
    tot = Counter()
    for n in probed(orig):
        tot.update(directions(orig.code(n)))
    print("%-44s store %6d  load %6d" % ("the original's probed functions", tot["store"], tot["load"]))
    kinds = Counter()
    for t in tags:
        tot = Counter()
        for c in build_codes(t, compiled_only=True).values():
            tot.update(directions(c))
            for i in c.insns():
                if direction(i) == "load":
                    kinds[(i.mnemonic, "the same register" if i.operands[0].reg == i.operands[1].reg else "two registers")] += 1
        print("%-44s store %6d  load %6d" % ("build " + t, tot["store"], tot["load"]))
    if tags:
        print("reg,r/m encodings in the builds, by instruction: %s"
              % ", ".join("%s %s x%d" % (m, k, v) for (m, k), v in sorted(kinds.items())))
    for n in unprobed(orig):
        d = directions(orig.code(n))
        print("%05x %-52s store %3d  load %3d" % (orig.funcs[n][0], n, d["store"], d["load"]))


def cmd_micro(build):
    import compile as cc
    out = micro_build() if build else None
    cells, failed = micro_codes(out)
    sets = micro_sets()
    print("%d option sets x 2 compilers: %d cells compiled" % (len(sets), len(cells)))
    for f in failed:
        print("did not compile, or not read:", f)
    for c in "CP":
        tot, inl, allforms = Counter(), Counter(), Counter()
        for (cc_, k), fs in cells.items():
            if cc_ != c:
                continue
            for fn, code in fs.items():
                if fn == INLINE_ASM:
                    inl.update(directions(code))
                else:
                    tot.update(directions(code))
                    allforms.update(forms(code))
        print("%s: reg,reg direction in compiled C  store %d  load %d;  in the inline assembler's body  store %d  load %d"
              % (cc.COMPILERS[c], tot["store"], tot["load"], inl["store"], inl["load"]))
        strs = sorted(f for f in allforms if f.split()[0] in ("rep", "repne", "loop", "pushal", "popal", "rol", "ror", "rcl", "out", "mul")
                      or f.split()[0].startswith(("lods", "stos", "movs", "scas", "cmps")))
        print("    string / LOOP / PUSHAD / rotate / OUT / MUL forms: %s" % (", ".join("%s x%d" % (f, allforms[f]) for f in strs) or "-"))
        for fn in ("fd2_m_cdecl_four", "fd2_m_plain_four"):
            kinds = Counter()
            for (cc_, k), fs in cells.items():
                if cc_ == c and fn in fs:
                    kinds[" ".join(saved_registers(fs[fn])) or "(none)"] += 1
            print("    %s pushes on entry: %s" % (fn, "; ".join("%s in %d sets" % kv for kv in kinds.most_common())))


def cmd_dist(orig, tags):
    built = {t: build_codes(t) for t in tags}
    print("%-58s ins  %s" % ("function", "  ".join("%5s" % t for t in tags)))
    for n in unprobed(orig):
        on = orig.code(n).norm()
        cells = []
        for t in tags:
            c = built[t].get(n)
            cells.append("   NA" if c is None else "%5d" % cid.distance(on, c.norm()))
        print("%05x %-52s %3d  %s" % (orig.funcs[n][0], n, len(on), "  ".join(cells)))


def cmd_dump(orig):
    out = cid.WORK / "noprobe_dump.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    labels = cid.labels()
    lines = []
    for n in unprobed(orig):
        a, sz = orig.extent(n)
        lines.append("\n== %05x %s (%d bytes)" % (a, n, sz))
        for i in orig.code(n).insns():
            fx = [f for f in orig.img.fix if i.address <= f < i.address + i.size]
            note = "".join("   ; -> %05x %s" % (orig.img.fix[f], labels.get(orig.img.fix[f], "")) for f in fx)
            lines.append("  %05x  %-22s %s %s%s" % (i.address, bytes(i.bytes).hex(), i.mnemonic, i.op_str, note))
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote %s (%d lines)" % (out, len(lines)))


def cmd_live(orig, show=()):
    pn = probed(orig)
    live = call_liveness(orig, pn, show)
    pset = {orig.funcs[n][0] for n in pn}

    def row(label, sites, show=()):
        k = Counter()
        for _s, _c, regs, _n in sites:
            for r in WATCHED:
                k[r] += r in regs
        print("%-52s sites %4d  callers %3d  %s" % (label, len(sites), len({c for _s, c, _r, _n in sites}),
                                                    "  ".join("%s %3d" % (r, k[r]) for r in WATCHED)))
        if show:
            for s, c, regs, note in sorted(sites, key=lambda x: x[0]):
                for r in sorted(note):
                    print("        %05x in %s: %s, %s" % (s, c, r, note[r]))
    row("calls to probed game functions", [s for t, ss in live.items() if t in pset for s in ss])
    lib = library_calls(orig, live)
    row("calls to AIL_ functions (the library's cdecl API)", lib["AIL"])
    row("calls to the library's DLLLOAD.C module", lib["DLLLOAD.C"])
    row("calls to CRT functions (without __CHK)", lib["CRT"])
    for n in unprobed(orig):
        a = orig.funcs[n][0]
        if a in live:
            row(n, live[a], show)


def cmd_rollcall(orig):
    rows = read_record()
    bad = rollcall(orig, rows)
    for b in bad:
        print(b)
    k = Counter(r[1] for r in rows)
    print("%d rows: %s" % (len(rows), ", ".join("%s %d" % (v, k[v]) for v in sorted(k))))
    print("failures %d" % len(bad))
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["list", "forms", "dir", "dist", "dump", "live", "micro", "rollcall"])
    ap.add_argument("tags", nargs="*")
    ap.add_argument("--micro", action="store_true", help="forms: also count the small test file's objects")
    ap.add_argument("--no-build", action="store_true", help="micro: read the objects of the last run")
    a = ap.parse_args()
    orig = cid.Original()
    if a.what == "list":
        cmd_list(orig)
    elif a.what == "forms":
        cmd_forms(orig, a.tags, a.micro)
    elif a.what == "dir":
        cmd_dir(orig, a.tags)
    elif a.what == "dist":
        cmd_dist(orig, a.tags)
    elif a.what == "dump":
        cmd_dump(orig)
    elif a.what == "micro":
        cmd_micro(not a.no_build)
    elif a.what == "live":
        show = [r.lower() for r in a.tags]
        if any(r not in WATCHED for r in show):
            ap.error("live takes register names of %s" % " ".join(WATCHED))
        cmd_live(orig, show)
    else:
        return cmd_rollcall(orig)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
