"""Compares a table of a document, cell by cell, with a table of the program or of a game file.

    python tools/kb_rollcall/table_compare/table_compare.py assets/spells.md [--name NAME]

The judge writes, in the check record of the document, which table it is, where its data is and how
each column follows from the data (section `## 比對 <name>`, kind = "table"; format in _index.md next
to this file). Addresses, entry counts and field offsets of program data come from Ghidra when the
script runs, the bytes from the original FD2.LE or the game file. Exit code 1 when a cell differs, a
row is missing, extra or repeated, a rule cannot be applied, or no rule is found.
"""
from __future__ import annotations

import ast
import re
import struct
import sys
from functools import cache
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from facts import Facts, Ghidra  # noqa: E402
from kb_doc import Doc, KbError, Outcome, Rule  # noqa: E402

KEYS = {"kind", "basis", "heading", "nth", "table", "source", "index", "indexes", "columns", "skip", "values"}
SOURCE_KEYS = {"symbol", "file", "entry", "offset", "type", "fields", "stride", "count"}
DATA = {"e", "table", "dat", "file", "text", "read", "u8", "i8", "u16", "i16", "u32", "i32"}
JUDGE = {"v", "cell", "cells"}         # what comes from the judge or the document, not from the game
SCALARS = {
    **dict.fromkeys(("byte", "uchar", "undefined1", "undefined", "uint8", "bool", "u8"), "B"),
    **dict.fromkeys(("char", "sbyte", "int8", "i8"), "b"),
    **dict.fromkeys(("ushort", "word", "undefined2", "uint16", "u16"), "H"),
    **dict.fromkeys(("short", "int16", "i16"), "h"),
    **dict.fromkeys(("uint", "dword", "ulong", "undefined4", "uint32", "u32", "pointer"), "I"),
    **dict.fromkeys(("int", "long", "int32", "i32"), "i"),
    "float": "f", "double": "d",
}
ARRAY = re.compile(r"^(.*?)\[(\d+)\](.*)$")


class Types:
    """Sizes and decoding of Ghidra types (and of the scalar names above)."""

    def __init__(self, ghidra: Ghidra):
        self.g = ghidra

    def size(self, t: str) -> int:
        t = t.strip()
        if m := re.fullmatch(r"(.*?)((?:\[\d+\])+)", t):
            n = 1
            for d in re.findall(r"\d+", m.group(2)):
                n *= int(d)
            return n * self.size(m.group(1))
        if t.endswith("*"):
            return 4
        if t in self.g.types:
            return self.g.types[t]["size"]
        return struct.calcsize("<" + self.scalar(t))

    @staticmethod
    def scalar(t: str) -> str:
        if t.rsplit("/", 1)[-1] not in SCALARS:
            raise KbError(f"不會讀的型別 {t}")
        return SCALARS[t.rsplit("/", 1)[-1]]

    def read(self, t: str, b: bytes, at: int = 0):
        """A scalar or enum as int, an array as list, a structure as an object with its fields."""
        t = t.strip()
        if m := ARRAY.match(t):
            element = m.group(1) + m.group(3)
            step = self.size(element)
            return [self.read(element, b, at + k * step) for k in range(int(m.group(2)))]
        if t.endswith("*"):
            return struct.unpack_from("<I", b, at)[0]
        if t in self.g.types:
            d = self.g.types[t]
            if at + d["size"] > len(b):
                raise KbError(f"{t} 在位移 0x{at:X} 超出資料的結尾 0x{len(b):X}")
            if d["kind"] == "enum":
                return int.from_bytes(b[at:at + d["size"]], "little", signed=min(d["values"].values(), default=0) < 0)
            if d["kind"] != "struct":
                raise KbError(f"不會讀的型別 {t}（{d['kind']}）")
            return SimpleNamespace(raw=b[at:at + d["size"]],
                                   **{name: self.read(ft, b, at + off) for off, ft, name in d["fields"]})
        return struct.unpack_from("<" + self.scalar(t), b, at)[0]


class Library:
    """The names a rule's expressions can use; the list is in _index.md."""

    def __init__(self, facts: Facts):
        self.facts, self.types = facts, Types(facts.ghidra)

    def names(self) -> dict:
        safe = ("abs", "all", "any", "bool", "chr", "dict", "divmod", "enumerate", "filter", "float", "int", "len",
                "list", "map", "max", "min", "ord", "range", "repr", "reversed", "round", "set", "sorted", "str",
                "sum", "tuple", "zip")
        builtin = __builtins__ if isinstance(__builtins__, dict) else vars(__builtins__)
        return {"__builtins__": {k: builtin[k] for k in safe}, "re": re,
                "table": self.table, "dat": self.dat, "file": self.facts.game_bytes, "text": self.text,
                "enum": self.enum, "read": lambda t, b, at=0: self.types.read(t, b, at),
                "u8": lambda b, at: self.types.read("u8", b, at), "i8": lambda b, at: self.types.read("i8", b, at),
                "u16": lambda b, at: self.types.read("u16", b, at), "i16": lambda b, at: self.types.read("i16", b, at),
                "u32": lambda b, at: self.types.read("u32", b, at), "i32": lambda b, at: self.types.read("i32", b, at)}

    def locate(self, symbol: str) -> tuple[int, str, int]:
        """(address, element type, number of elements) of a data symbol, as Ghidra has them now."""
        g = self.facts.ghidra
        at = [a for a in g.addresses.get(symbol, ()) if a in g.items]
        if len(at) != 1:
            raise KbError(f"Ghidra 沒有定義過型別的資料 {symbol}")
        t = g.items[at[0]][1]
        m = ARRAY.match(t)
        return (at[0], m.group(1) + m.group(3), int(m.group(2))) if m else (at[0], t, 1)

    @cache
    def table(self, symbol: str) -> list:
        """Every element of a data symbol of FD2.LE."""
        a, t, n = self.locate(symbol)
        img, step = self.facts.image.img, self.types.size(t)
        return [self.types.read(t, bytes(img[a + k * step:a + (k + 1) * step])) for k in range(n)]

    @cache
    def dat(self, name: str, entry: int) -> bytes:
        """The bytes of one entry of an LLLLLL archive."""
        if name.upper() not in self.facts.game_files:
            raise KbError(f"遊戲檔資料夾沒有 {name}")
        entries = self.facts.dat_entries(name)
        if not 0 <= entry < len(entries):
            raise KbError(f"{name} 沒有第 {entry} 筆")
        a, b = entries[entry]
        return self.facts.game_bytes(name)[a:b]

    @cache
    def text(self, page: int, entry: int = 0) -> str:
        """The characters of one FDTXT.DAT page, without control codes."""
        folder = str(Path(__file__).resolve().parents[1] / "text_compare")
        if folder not in sys.path:
            sys.path.insert(0, folder)
        import text_compare as tc
        archive = tc.fdtxt_parser.FdtxtArchive(self.facts.game_bytes("FDTXT.DAT"))
        return "".join(l for l in tc.decode(archive.page_bytes(entry, page))
                       if l != tc.SPEAKER and l.strip("[]") not in tc.OWN_LINE)

    def enum(self, name: str, value: int) -> str:
        """The member of a Ghidra enum with this value; the name may leave out the category."""
        hits = [d for k, d in self.facts.ghidra.types.items()
                if d["kind"] == "enum" and (k == name or k.endswith("/" + name))]
        if len(hits) != 1:
            raise KbError(f"Ghidra 有 {len(hits)} 個列舉叫 {name}")
        members = [n for n, v in hits[0]["values"].items() if v == value]
        if len(members) != 1:
            raise KbError(f"列舉 {name} 的值 {value} 有 {len(members)} 個成員")
        return members[0]


def evaluate(expr, names: dict, what: str):
    if not isinstance(expr, str):
        return expr
    try:
        return eval(compile(expr, what, "eval"), names)
    except KbError as e:
        raise KbError(f"{what}：{e}") from e
    except Exception as e:  # noqa: BLE001  (whatever a judge's expression raises is a mistake in the rule)
        raise KbError(f"{what} 算不出來：{type(e).__name__}: {e}") from e


def names_in(expr: str) -> set[str]:
    try:
        return {n.id for n in ast.walk(ast.parse(expr.strip(), mode="eval")) if isinstance(n, ast.Name)}
    except SyntaxError as e:
        raise KbError(f"算式寫錯：{expr!r}：{e.msg}") from e


class Source:
    """Where row i of the table is read from: e = source.element(i)."""

    def __init__(self, spec: dict, lib: Library, names: dict):
        if extra := set(spec) - SOURCE_KEYS:
            raise KbError(f"source 有不認得的欄位：{'、'.join(sorted(extra))}")
        if spec and ("symbol" in spec) == ("file" in spec):
            raise KbError("source 要恰好有 symbol 或 file 其中一個")
        if str(spec.get("file", "")).upper() in ("FD2.LE", "FD2.EXE"):
            raise KbError("執行檔中的資料要寫 symbol，位址由 Ghidra 取得，不寫死在規則中")
        if "file" in spec and str(spec["file"]).upper() not in lib.facts.game_files:
            raise KbError(f"遊戲檔資料夾沒有 {spec['file']}")
        if "symbol" in spec and len(spec) > 1:
            raise KbError("source 有 symbol 時，位址、型別與筆數都來自 Ghidra，不寫其他欄位")
        self.spec, self.lib, self.names = spec, lib, names
        self.count = len(lib.table(spec["symbol"])) if "symbol" in spec else None
        if "count" in spec:
            self.count = evaluate(spec["count"], names, "source.count")
        self.fields = {}
        for name, d in spec.get("fields", {}).items():
            m = re.fullmatch(r"\+(0[xX][0-9A-Fa-f]+|\d+)\s+(\S.*)", d)
            if not m:
                raise KbError(f'source.fields.{name} 要寫成 "+位移 型別"')
            self.fields[name] = (int(m.group(1), 0), m.group(2))

    def element(self, i):
        s = self.spec
        if "symbol" in s:
            t = self.lib.table(s["symbol"])
            if not isinstance(i, int) or not 0 <= i < len(t):
                raise KbError(f"{s['symbol']} 沒有第 {i} 筆")
            return t[i]
        if "file" not in s:
            return None
        here = {**self.names, "i": i}
        data = (self.lib.dat(s["file"], evaluate(s["entry"], here, "source.entry")) if "entry" in s
                else self.lib.facts.game_bytes(s["file"]))
        at = evaluate(s.get("offset", 0), here, "source.offset")
        if "stride" in s:
            at += i * evaluate(s["stride"], here, "source.stride")
        try:
            if "type" in s:
                return self.lib.types.read(s["type"], data, at)
            return SimpleNamespace(raw=data[at:], **{n: self.lib.types.read(t, data, at + off)
                                                     for n, (off, t) in self.fields.items()})
        except struct.error as e:
            raise KbError(f"第 {i} 筆超出 {s['file']} 的範圍：{e}") from e


def squeeze(s: str) -> str:
    return re.sub(r"[ \t]+", " ", s).strip()


def same(value, cell: str) -> bool:
    """An int equals a cell that writes that number (decimal or 0x); text must be the same text."""
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise KbError(f"算出來的是 {value!r}，要是整數或文字")
    if isinstance(value, str):
        return squeeze(value) == squeeze(cell)
    m = re.fullmatch(r"([+-]?)(0[xX][0-9A-Fa-f]+|\d+)", cell.strip("`* "))
    return bool(m) and int(m.group(1) + m.group(2), 16 if "x" in m.group(2).lower() else 10) == value


def compare(doc: Doc, rule: Rule, facts: Facts) -> Outcome:
    s = rule.spec
    if extra := set(s) - KEYS:
        raise KbError(f"不認得的欄位：{'、'.join(sorted(extra))}")
    for k, kind in (("basis", str), ("heading", str), ("columns", dict)):
        if not s.get(k) or not isinstance(s[k], kind):
            raise KbError(f"缺欄位 {k}，或型別不對")
    lib = Library(facts)
    names = lib.names()
    names["v"] = s.get("values", {})
    source = Source(s.get("source", {}), lib, names)
    names["count"] = source.count

    top = doc.section(s["heading"], s.get("nth"))
    tables = [t for t in doc.tables if top.line < t.first <= top.end]
    which = s.get("table", 1)
    if which == "all":
        if any(t.header != tables[0].header for t in tables):
            raise KbError('table = "all" 時，這一節的每張表欄名要相同')
    elif not isinstance(which, int) or not 1 <= which <= len(tables):
        raise KbError(f"標題 {s['heading']!r} 底下有 {len(tables)} 張表，沒有第 {which} 張")
    else:
        tables = [tables[which - 1]]
    if not tables:
        raise KbError(f"標題 {s['heading']!r} 底下沒有表")

    header = tables[0].header
    column: dict[int, list] = {}      # position -> [(pattern or None, expression)], empty when skipped
    for skip, part in ((False, s["columns"]), (True, s.get("skip", {}))):
        for key, x in part.items():
            key, tilde, pattern = key.partition(" ~ ")
            m = re.fullmatch(r"#(\d+)", key)
            at = [int(m.group(1)) - 1] if m else [k for k, h in enumerate(header) if h == key]
            if len(at) != 1 or not 0 <= at[0] < len(header):
                raise KbError(f"欄 {key!r} 在表中有 {len(at)} 個（重複或空白的欄名以 #欄序 指定）；欄名是 {header}")
            if at[0] in column and (skip or not tilde or any(p is None for p, _ in column[at[0]])
                                    or not column[at[0]]):
                raise KbError(f"欄 {key!r} 寫了兩次")
            try:
                rx = re.compile(pattern) if tilde else None
            except re.error as err:
                raise KbError(f"欄 {key!r} 的樣式不是正規表示式：{err}") from err
            if tilde and (skip or rx.groups != 1):
                raise KbError(f"欄 {key!r} 的樣式要恰好有一個群組，而且不能寫在 skip")
            if not x or not isinstance(x, str):
                raise KbError(f"欄 {key!r} 的算法或略過的理由空白")
            column.setdefault(at[0], [])
            if not skip:
                column[at[0]].append((rx, x))
    if rest := [f"#{k + 1} {h!r}" for k, h in enumerate(header) if k not in column]:
        raise KbError(f"這些欄沒有算法也沒有略過的理由：{'、'.join(rest)}")

    used = {k: set().union(*(names_in(x) for _, x in xs)) for k, xs in column.items() if xs}
    for k, words in used.items():
        if not words & (DATA | {"i", "enum"}):
            raise KbError(f"欄 {header[k]!r} 的算法沒有用到遊戲資料（e、i 或讀資料的函式）")
    if not set().union(*used.values(), *(names_in(s[k]) for k in ("index", "indexes") if isinstance(s.get(k), str))) & DATA:
        raise KbError("整條規則都沒有用到遊戲資料")

    diffs: list[str] = []
    lines: set[int] = set()
    done: dict = {}
    cells_compared = position = 0
    for t in tables:
        lines.update(range(t.first, t.last + 1))
        for n, cells in t.rows:
            row, position = position, position + 1
            if len(cells) != len(header):
                diffs.append(f"L{n}: 這一列有 {len(cells)} 欄，標題列有 {len(header)} 欄")
                continue
            here = {**names, "row": row, "cells": cells,
                    "cell": {h: c for h, c in zip(header, cells) if header.count(h) == 1}}
            try:
                i = evaluate(s.get("index", "row"), here, "index")
                if i in done:
                    diffs.append(f"L{n}: 第 {i!r} 筆已在 L{done[i]} 出現")
                    continue
                done[i] = n
                here.update(i=i, e=source.element(i))
            except KbError as e:
                diffs.append(f"L{n}: {e}")
                continue
            for k, rx, expr in [(k, rx, expr) for k, xs in sorted(column.items()) for rx, expr in xs]:
                cells_compared += 1
                part = cells[k] if rx is None else (m.group(1) or "" if (m := rx.search(cells[k])) else "")
                what = repr(header[k]) + (f" 的 {rx.pattern!r}" if rx else "")
                try:
                    value = evaluate(expr, here, f"欄 {what} 的算法")
                    if not same(value, part):
                        diffs.append(f"L{n}: 第 {i!r} 筆欄 {what}：文件 {part!r}，資料 {value!r}")
                except KbError as e:
                    diffs.append(f"L{n}: {e}")
    if "indexes" not in s and source.count is None:
        raise KbError("沒有 source.symbol 或 source.count 時要寫 indexes（表應有哪些筆）")
    want = list(evaluate(s.get("indexes", "range(count)"), names, "indexes"))
    for i in want:
        if i not in done:
            diffs.append(f"L{tables[0].first}: 缺第 {i!r} 筆")
    for i, n in done.items():
        if i not in want:
            diffs.append(f"L{n}: 第 {i!r} 筆不在 indexes 之內")
    by_hand = [f"欄 {header[k] or f'#{k + 1}'}" + ("中樣式以外的文字" if xs else "")
               for k, xs in sorted(column.items()) if not xs or xs[0][0] is not None]
    by_hand += [f"欄 {header[k] or f'#{k + 1}'}中由 {'、'.join(sorted(words & JUDGE))} 來的部分"
                for k, words in sorted(used.items()) if words & JUDGE]
    return Outcome(diffs, lines, f"{len(done)} 筆 {cells_compared} 格逐格比對", by_hand)


if __name__ == "__main__":
    from compare_cli import main
    sys.exit(main("table", __doc__))
