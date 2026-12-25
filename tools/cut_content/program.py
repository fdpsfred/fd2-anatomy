"""The program side of the survey: instructions, call arguments, reachability and tables of FD2.LE.

Everything comes from Ghidra's current state and the bytes of FD2.LE when the tool runs
(tools/kb_rollcall/facts.py); no address, table size or count is written here.
"""
from __future__ import annotations

import re
import struct
import sys
from bisect import bisect_right
from dataclasses import dataclass
from functools import cached_property, lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "kb_rollcall"))
import capstone  # noqa: E402
from facts import Facts  # noqa: E402

OUT = REPO / "workspace" / "cut_content"
MAX_BACK = 60          # instructions followed backwards from a call to its pushes
STOP = {"ret", "retf", "iret", "iretd", "jmp"}


@dataclass(frozen=True)
class Insn:
    addr: int
    op: str
    args: str
    size: int
    text: str          # "op args" with every relocated address replaced by its symbol


@dataclass(frozen=True)
class Arg:
    """One argument value reaching a call: value is None when it is not an immediate."""
    func: str
    call: int
    push: int
    value: int | None
    text: str


class Program:
    def __init__(self, facts: Facts | None = None):
        self.facts = facts or Facts(out=OUT)
        self.ghidra = self.facts.ghidra
        self.img = self.facts.image.img
        self.fix = self.facts.image.fix
        self._starts = sorted((a, size, n) for n, s in self.ghidra.functions.items() for a, size in s)
        self._start_list = [a for a, _, _ in self._starts]

    # ------------------------------------------------------------ names
    @cached_property
    def names(self) -> dict[int, str]:
        out: dict[int, str] = {}
        for n, addrs in self.ghidra.addresses.items():
            for a in addrs:
                if a not in out or out[a].startswith(("L_", "LAB_", "DAT_", "switch")):
                    out[a] = n
        out.update({a: n for a, _, n in self._starts})
        return out

    @cached_property
    def _data_starts(self) -> list[int]:
        return sorted(self.ghidra.items)

    def symbol(self, a: int) -> str:
        if a in self.names:
            return self.names[a]
        i = bisect_right(self._data_starts, a) - 1
        if i >= 0:
            lo = self._data_starts[i]
            if a < lo + max(self.ghidra.items[lo][0], 1) and lo in self.names:
                return f"{self.names[lo]}+{a - lo:#x}"
        return f"{a:#x}"

    def func_at(self, a: int) -> str | None:
        i = bisect_right(self._start_list, a) - 1
        while i >= 0 and self._starts[i][0] > a - 0x10000:
            lo, size, n = self._starts[i]
            if lo <= a < lo + size:
                return n
            i -= 1
        return None

    def addr(self, name: str) -> int:
        addrs = self.ghidra.addresses.get(name) or set()
        if len(addrs) != 1:
            raise LookupError(f"Ghidra 裡 {name} 有 {len(addrs)} 個位址")
        return next(iter(addrs))

    # ------------------------------------------------------------ code
    @cached_property
    def code(self) -> dict[str, list[Insn]]:
        md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
        out: dict[str, list[Insn]] = {}
        for a, size, n in self._starts:
            rows = out.setdefault(n, [])
            for i in md.disasm(bytes(self.img[a:a + size]), a):
                text = f"{i.mnemonic} {i.op_str}".strip()
                known = {self.fix[k] for k in range(i.address, i.address + i.size) if k in self.fix}
                if i.mnemonic == "call" or i.mnemonic[0] == "j":
                    known |= {int(h, 16) for h in re.findall(r"^0x([0-9a-f]+)$", i.op_str)}
                for v in known:
                    text = re.sub(rf"(?<![\w]){v:#x}\b", lambda _m, v=v: self.symbol(v), text)
                rows.append(Insn(i.address, i.mnemonic, i.op_str, i.size, text))
        return out

    def find(self, func: str, pattern: str) -> int:
        """Address of the first instruction of func whose text matches; the asm basis of a rule."""
        rx = re.compile(pattern)
        for i in self.code[func]:
            if rx.search(i.text):
                return i.addr
        raise LookupError(f"{func} 裡找不到 {pattern!r}：規則的 asm 依據已經不成立")

    @cached_property
    def _flow(self):
        """All instructions, and for each address the addresses control comes from."""
        insn: dict[int, Insn] = {}
        preds: dict[int, list[int]] = {}
        for rows in self.code.values():
            for prev, cur in zip([None] + rows, rows):
                insn[cur.addr] = cur
                if prev and prev.op not in STOP:
                    preds.setdefault(cur.addr, []).append(prev.addr)
        firsts = {rows[0].addr for rows in self.code.values() if rows}
        for i in list(insn.values()):                  # a function without a RET runs into the next one
            after = i.addr + i.size
            if i.op not in STOP and after in firsts and i.addr not in preds.get(after, ()):
                preds.setdefault(after, []).append(i.addr)
        for i in list(insn.values()):
            if i.op[0] == "j" and re.fullmatch(r"0x[0-9a-f]+", i.args):
                preds.setdefault(int(i.args, 16), []).append(i.addr)
        for slot, target in self.fix.items():          # switch tables
            f = self.func_at(target)
            if f and target in insn and target != self.addr_of_func(f) and self.func_at(slot) is None:
                for i in self.code[f]:
                    if i.op == "jmp" and "[" in i.args:
                        preds.setdefault(target, []).append(i.addr)
        return insn, preds

    def addr_of_func(self, name: str) -> int:
        return min(a for a, _ in self.ghidra.functions[name])

    @cached_property
    def calls(self) -> dict[str, list[tuple[str, int]]]:
        """Callee -> (caller, address) of each direct call or tail jump."""
        out: dict[str, list[tuple[str, int]]] = {}
        entry = {a: n for a, _, n in self._starts}
        for f, rows in self.code.items():
            for i in rows:
                if (i.op == "call" or i.op[0] == "j") and re.fullmatch(r"0x[0-9a-f]+", i.args):
                    t = entry.get(int(i.args, 16))
                    if t and (i.op == "call" or t != f):
                        out.setdefault(t, []).append((f, i.addr))
        return out

    @lru_cache(maxsize=None)
    def flow_from(self, func: str) -> tuple[frozenset[str], dict[int, int]]:
        """What runs when func is called: the functions it calls or jumps to, and the address and size of
        each instruction. The compiler shares code between functions, so the walk follows jumps into others."""
        insn, _ = self._flow
        entry = {a: n for a, _, n in self._starts}
        body: dict[int, int] = {}
        callees: set[str] = set()
        todo = [a for a, _ in self.ghidra.functions[func]]
        while todo:
            a = todo.pop()
            if a in body or a not in insn:
                continue
            i = insn[a]
            body[a] = i.size
            if entry.get(a, func) != func:
                callees.add(entry[a])
            if i.op == "call" and re.fullmatch(r"0x[0-9a-f]+", i.args) and int(i.args, 16) in entry:
                callees.add(entry[int(i.args, 16)])
            todo += self._succs.get(a, ())
        return frozenset(callees), body

    @cached_property
    def _succs(self) -> dict[int, list[int]]:
        out: dict[int, list[int]] = {}
        for a, froms in self._flow[1].items():
            for f in froms:
                out.setdefault(f, []).append(a)
        return out

    def closure(self, roots, stop=()) -> frozenset[str]:
        """The functions roots can run through calls and jumps, roots included; stop is not entered."""
        out, todo = set(roots), list(roots)
        while todo:
            for f in self.flow_from(todo.pop())[0]:
                if f not in out and f not in stop:
                    out.add(f)
                    todo.append(f)
        return frozenset(out)

    def call_args(self, callee: str, k: int) -> list[Arg]:
        """What is pushed as argument k (0 = first) at every call of callee, on every path into it."""
        insn, preds = self._flow
        out: set[Arg] = set()
        for func, call in self.calls.get(callee, []):
            todo, seen = [(call, 0, 0)], set()
            while todo:
                at, pushes, depth = todo.pop()
                froms = preds.get(at, [])
                if not froms or depth > MAX_BACK:
                    out.add(Arg(func, call, at, None, "?"))
                for p in froms:
                    i, n = insn[p], pushes
                    if (p, n) in seen:
                        continue
                    seen.add((p, n))
                    if i.op == "push":
                        if n == k:
                            num = re.fullmatch(r"-?(0x)?[0-9a-f]+", i.args)
                            out.add(Arg(self.func_at(p) or func, call, p, int(i.args, 0) if num else None,
                                        i.text))
                            continue
                        n += 1
                    elif i.op == "call" or (i.op == "add" and i.args.startswith("esp")):
                        out.add(Arg(func, call, p, None, "?" + i.text))
                        continue
                    todo.append((p, n, depth + 1))
        return sorted(out, key=lambda a: (a.call, a.push))

    def arg_symbols(self, callee: str, k: int) -> dict[int, set[str]]:
        """Call address -> the symbols pushed there as argument k."""
        out: dict[int, set[str]] = {}
        for a in self.call_args(callee, k):
            out.setdefault(a.call, set()).add(a.text.split()[-1].strip("[]"))
        return out

    def entries_reaching(self, addr: int) -> set[str]:
        """Functions whose entry leads to addr without a call; compilers share tails between functions."""
        entry = {self.addr_of_func(n): n for n in self.ghidra.functions}
        _, preds = self._flow
        out, seen, todo = set(), {addr}, [addr]
        while todo:
            a = todo.pop()
            if a in entry:
                out.add(entry[a])
            for p in preds.get(a, ()):
                if p not in seen:
                    seen.add(p)
                    todo.append(p)
        return out

    # ------------------------------------------------------------ reachability
    def reachable(self, tables: dict[str, set[int]]) -> set[str]:
        """Functions reached from the entry point through calls, jumps and function pointers.

        `tables` narrows dispatch tables: only the listed entries count as taken."""
        entry = {a: n for a, _, n in self._starts}
        ptrs: dict[int, list[int]] = {}
        spans = {}
        for a, (size, _, _) in self.ghidra.items.items():
            spans[a] = max(size, 1)
        slots = sorted(s for s in self.fix if self.func_at(s) is None)
        for a, size in spans.items():
            lo = bisect_right(slots, a - 1)
            ptrs[a] = slots[lo:bisect_right(slots, a + size - 1)]
        done: set[str] = set()
        seen_data: set[int] = set()
        root = self._entry_function()
        todo: list[str] = [root]
        todo.append("main")

        def data(a: int) -> None:
            i = bisect_right(self._data_starts, a) - 1
            if i < 0:
                return
            lo = self._data_starts[i]
            if a >= lo + spans[lo] or lo in seen_data:
                return
            seen_data.add(lo)
            only = tables.get(self.names.get(lo, ""))
            for s in ptrs[lo]:
                if only is not None and (s - lo) // 4 not in only:
                    continue
                visit(self.fix[s])

        def visit(t: int) -> None:
            if t in entry:
                todo.append(entry[t])
            elif self.func_at(t) is None:
                data(t)

        while todo:
            f = todo.pop()
            if f in done:
                continue
            done.add(f)
            callees, body = self.flow_from(f)
            todo += callees
            for t in {self.fix[s] for a, size in body.items() for s in range(a, a + size) if s in self.fix}:
                visit(t)
        return done

    def _entry_function(self) -> str:
        blob = self.facts.game_bytes("FD2.LE")
        le = struct.unpack_from("<I", blob, 0x3C)[0] if blob[:2] == b"MZ" else 0
        if blob[le:le + 2] != b"LE":
            raise ValueError("FD2.LE 沒有 LE 檔頭")
        obj, eip = struct.unpack_from("<II", blob, le + 0x18)      # entry point: object number, offset
        at = self.facts.image.objs[obj - 1]["base_addr"] + eip
        f = self.func_at(at)
        if f is None:
            raise LookupError(f"進入點 {at:#x} 不在任何函式裡")
        return f

    def users(self, data: str) -> dict[str, int]:
        """Function -> first address where it touches the data item (any byte of it)."""
        a = self.addr(data)
        size = max(self.ghidra.items.get(a, (1,))[0], 1)
        out: dict[str, int] = {}
        for slot in sorted(s for s, t in self.fix.items() if a <= t < a + size):
            f = self.func_at(slot)
            if f:
                out.setdefault(f, slot)
        return out

    # ------------------------------------------------------------ tables
    def size(self, name: str) -> int:
        return self.ghidra.items[self.addr(name)][0]

    def table(self, name: str, fmt: str = "<B") -> list:
        """The whole data item as records of struct format fmt (scalars when it has one field)."""
        a = self.addr(name)
        raw = bytes(self.img[a:a + self.size(name)])
        if len(raw) % struct.calcsize(fmt):
            raise ValueError(f"{name} 的大小 {len(raw)} 不是 {fmt} 的倍數")
        rows = list(struct.iter_unpack(fmt, raw))
        return [r[0] for r in rows] if rows and len(rows[0]) == 1 else rows

    def enum(self, name: str) -> dict[str, int]:
        for path, t in self.ghidra.types.items():
            if path.rsplit("/", 1)[-1] == name:
                return t["values"]
        raise LookupError(f"Ghidra 沒有 enum {name}")
