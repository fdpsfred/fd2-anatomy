"""Units, evidence, checks and Ghidra application for rewriting the comments on data.

    python tools/data_comments/data_comments.py plan            units.json and the evidence files
    python tools/data_comments/data_comments.py show UNIT       path of the evidence of a unit
    python tools/data_comments/data_comments.py check UNIT      check what the judges wrote
    python tools/data_comments/data_comments.py done UNIT       check, then commit the src/ files
                                                [--line TEXT]  a line at the end of the commit message, repeatable
    python tools/data_comments/data_comments.py status          units and their state
    python tools/data_comments/data_comments.py apply [--trial] write the finished units to Ghidra

The rules are in rebuild_info/src_conventions.md, "資料的註解"; see _index.md.
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "ghidra_align"))
sys.path.insert(0, str(REPO / "tools" / "ghidra_slot"))
import ghidra_align as ga  # noqa: E402
import ghidra_slot  # noqa: E402

HERE = Path(__file__).resolve().parent
WORK = REPO / "workspace" / "data_comments"
SRC_UNIT = 20        # globals per src/ unit (a file is never split)
GHIDRA_UNIT = 32     # items that may get a plate, per Ghidra-only unit
ENUM = ga.ENUM_COMMENT


# ------------------------------------------------------------------------------------- facts

def script(name: str, args: str) -> str:
    body = json.dumps({"script_name": (HERE / name).as_posix(), "args": args}).encode()
    req = urllib.request.Request(
        f"{ga.GHIDRA}/run_ghidra_script?" + urllib.parse.urlencode({"program": ga.PROGRAM}),
        data=body, headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("data_comments"), urllib.request.urlopen(req, timeout=600) as r:
        resp = json.loads(r.read().decode("utf-8"))
    out = resp.get("console_output", resp.get("error", ""))
    if not resp.get("success") or not re.search(r"^Program: FD2\.LE\b", out, re.M):
        raise RuntimeError(f"{name}: {out[-1500:]}")
    return out


def snapshot_sizes() -> dict[str, int]:
    out = {}
    for ln in (REPO / "ghidra_snapshot" / "data.txt").read_text(encoding="utf-8").split("\n"):
        m = re.match(r"((?:\.image::)?[0-9a-f]{8}) \| 0x([0-9a-f]+) \|", ln)
        if m:
            out[m.group(1)] = int(m.group(2), 16)
    return out


def no_plate(name: str) -> bool:
    """A string literal or alignment padding: the rules give it no comment."""
    return bool(ga.STRING_LABEL.fullmatch(name) or ga.ALIGN_LABEL.fullmatch(name))


def items(facts: Path, st) -> tuple[list[dict], list[dict]]:
    """(src/ globals, Ghidra-only items). A Ghidra-only item is a label on the start of a defined
    data item, any other address outside instructions with a comment, or an instruction address
    that is no function entry and whose comment holds words the rules forbid."""
    comments = collections.defaultdict(list)
    for r in ga.read_facts_tsv(facts / "data_comments.tsv"):
        comments[r["addr"]].append(r)
    labels = ga.read_facts_tsv(facts / "labels.tsv")
    known = {r["name"] for r in labels} | ga.src_identifiers(ga.SRC)
    heads = ga.global_headers(st)
    src, other, seen = [], [], set()
    for r in labels:
        if r["kind"] != "label" or r["data"] != "top" or r["addr"] in seen:
            continue
        seen.add(r["addr"])
        it = {"addr": r["addr"], "name": r["name"], "type": r["type"], "where": "data",
              "old": [[c["ctype"], c["text"]] for c in comments[r["addr"]]]}
        if r["name"] in heads:
            it["path"] = heads[r["name"]].path
            src.append(it)
        else:
            other.append(it)
    for a, cs in comments.items():
        if a in seen:
            continue
        code = cs[0]["data"] == "code"
        if code and not any(ga.bad_words(c["text"], known) for c in cs):
            continue
        other.append({"addr": a, "name": cs[0]["label"], "type": cs[0]["type"],
                      "where": "code" if code else "stray" if cs[0]["data"] != "top" or not cs[0]["label"]
                      else "data", "old": [[c["ctype"], c["text"]] for c in cs]})
    missing = set(heads) - {i["name"] for i in src}
    if missing:
        raise RuntimeError(f"src/ globals without a Ghidra label: {sorted(missing)}")
    other.sort(key=lambda i: (i["where"] == "code", i["addr"]))
    return src, other


def make_units(src: list[dict], other: list[dict]) -> dict[str, dict]:
    units: dict[str, dict] = {}
    by_file = collections.defaultdict(list)
    for i in src:
        by_file[i["path"]].append(i)
    cur: list[dict] = []

    def flush():
        nonlocal cur
        if cur:
            units[f"s{sum(u.startswith('s') for u in units) + 1:02d}"] = {"kind": "src", "items": cur}
        cur = []

    for path in sorted(by_file):
        if cur and len(cur) + len(by_file[path]) > SRC_UNIT:
            flush()
        cur += by_file[path]
    flush()
    n = 0
    for i in other:
        if n == GHIDRA_UNIT:
            flush_g(units, cur)
            cur, n = [], 0
        cur.append(i)
        n += not no_plate(i["name"])
    flush_g(units, cur)
    return units


def flush_g(units: dict, cur: list[dict]) -> None:
    if cur:
        units[f"g{sum(u.startswith('g') for u in units) + 1:02d}"] = {"kind": "ghidra", "items": cur}


def records_naming(all_items: list[dict]) -> dict[str, list[str]]:
    """item address -> data object records that name the label or the address."""
    texts = {p.relative_to(REPO).as_posix(): p.read_text(encoding="utf-8")
             for p in sorted((REPO / "rebuild_info" / "records" / "data").glob("*.md"))}
    words = {p: set(re.findall(r"\w+", t)) for p, t in texts.items()}
    return {i["addr"]: [p for p, w in words.items()
                        if i["name"] in w or f"0x{i['addr'].lstrip('0').upper()}" in w
                        or i["addr"] in w] for i in all_items}


def extern_lines(st) -> dict[str, str]:
    out = {}
    for n, gs in st.globals.items():
        for g in gs:
            if g.extern:
                out[n] = f"{g.path}:{g.line}: " + (REPO / g.path).read_text(
                    encoding="utf-8").split("\n")[g.line - 1].strip()
    return out


def plan() -> int:
    if (WORK / "units.json").exists():
        raise SystemExit("units.json exists: the units of a run are fixed; ask before removing it")
    facts = REPO / "workspace" / "ghidra_align_data"
    ga.collect(facts, data_only=True)
    st = ga.parse_src().types
    src, other = items(facts, st)
    units = make_units(src, other)
    sizes, recs, ext = snapshot_sizes(), records_naming(src + other), extern_lines(st)
    plain = [i for i in src + other if "::" not in i["addr"] and i["where"] != "code"]
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "ranges.txt").write_text("".join(
        f"{i['addr']} {int(i['addr'], 16) + max(sizes.get(i['addr'], 1), 1) - 1:08x}\n" for i in plain),
        encoding="utf-8")
    print(script("DataRefs.java", f"{(WORK / 'ranges.txt').as_posix()} {(WORK / 'refs.tsv').as_posix()}")
          .strip().split("\n")[-1])
    refs = collections.defaultdict(list)
    for r in ga.read_facts_tsv(WORK / "refs.tsv"):
        refs[r["item"]].append(r)
    (WORK / "evidence").mkdir(exist_ok=True)
    for u, d in units.items():
        with (WORK / "evidence" / f"{u}.md").open("w", encoding="utf-8", newline="\n") as f:
            for i in d["items"]:
                a = i["addr"]
                f.write(f"## {i['name'] or '(no label)'} @ {a}\n\n")
                if "path" not in i and no_plate(i["name"]):
                    f.write("string literal or padding: gets no comment\n\n")
                    continue
                f.write(f"- where: {i['where']}; type: {i['type']}; size: {sizes.get(a, '?')}\n")
                if "path" in i:
                    f.write(f"- defined in {i['path']}; extern: {ext.get(i['name'], '(none)')}\n")
                f.write(f"- records: {', '.join(recs[a]) or '(none)'}\n")
                rs = refs[a]
                f.write(f"- references: {len(rs)}\n")
                for r in rs[:60]:
                    at = "" if r["to"] == a else f" (+0x{int(r['to'], 16) - int(a, 16):X})"
                    f.write(f"  - {r['from']} {r['func'] or '-'}: {r['instr'] or r['type']}{at}\n")
                if len(rs) > 60:
                    f.write(f"  - ... {len(rs) - 60} more in workspace/data_comments/refs.tsv\n")
                for t, text in i["old"]:
                    f.write(f"\nPresent Ghidra {t} (unverified, may be wrong):\n\n```\n{text}\n```\n")
                f.write("\n")
    for d in units.values():
        for i in d["items"]:
            i.pop("old")
    (WORK / "units.json").write_text(json.dumps(units, indent=1), encoding="utf-8")
    for u, d in units.items():
        print(u, len(d["items"]), "items,", sum(not no_plate(i["name"]) or d["kind"] == "src"
                                                for i in d["items"]), "to judge")
    return 0


# ------------------------------------------------------------------------------------- checks

def load_units() -> dict[str, dict]:
    return json.loads((WORK / "units.json").read_text(encoding="utf-8"))


def answer(u: str) -> dict:
    """What the judges wrote for a unit: workspace/data_comments/answers/<unit>.json."""
    p = WORK / "answers" / f"{u}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def code_tokens(text: str) -> list[str]:
    return [t.text for t in ga.tokenize(text.replace("\r\n", "\n")) if t.kind not in ("comment", "lcomment")]


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=REPO, check=True, capture_output=True,
                          encoding="utf-8").stdout


def known_names() -> set[str]:
    return {r["name"] for r in ga.read_facts_tsv(REPO / "workspace" / "ghidra_align_data" / "labels.tsv")} \
        | ga.src_identifiers(ga.SRC)


def check_text(name: str, addr: str, text: str, known: set[str]) -> list[str]:
    title = f"{name} @ 0x{int(addr.split('::')[-1], 16):X}"
    out = []
    lines = text.split("\n")
    if lines[0] != title:
        out.append(f"{name}: first line {lines[0]!r}, expected {title!r}")
    if len(lines) < 3 or lines[1] or not lines[2]:
        out.append(f"{name}: the title must be followed by an empty line and a description")
    out += [f"{name}: line of {len(ln)} characters (at most 100): {ln[:40]!r}" for ln in lines[1:]
            if len(ln) > 100]
    return out + [f"{name}: {k} {w}" for k, w in ga.bad_words(text, known)]


def check(u: str) -> list[str]:
    d, ans, known = load_units()[u], answer(u), known_names()
    out: list[str] = []
    if d["kind"] == "src":
        st = ga.parse_src().types
        heads = ga.global_headers(st)
        for i in d["items"]:
            h = heads[i["name"]].header
            out += check_text(i["name"], i["addr"], h, known) if h else [f"{i['name']}: no header"]
        for path in sorted({i["path"] for i in d["items"]}):
            if code_tokens((REPO / path).read_text(encoding="utf-8")) != code_tokens(git("show", f"HEAD:{path}")):
                out.append(f"{path}: the code changed; only comments may")
        names = {i["name"]: i["addr"] for i in d["items"]}
        for n, c in ans.get("extern", {}).items():
            if n not in names:
                out.append(f"extern {n}: not in this unit")
            elif not re.fullmatch(rf"0x{int(names[n], 16):X}(?:  \S[^\n]*)?", c) or "*/" in c:
                out.append(f"extern {n}: must be '0x<address>' or '0x<address>  <short text>': {c!r}")
            else:
                out += [f"extern {n}: {k} {w}" for k, w in ga.bad_words(c, known)]
                try:
                    path = next(g.path for g in st.globals[n] if g.extern)
                    set_extern((REPO / path).read_text(encoding="utf-8"), n, c)
                except ValueError as e:
                    out.append(f"extern {e}")
        return out
    plates = ans.get("plates", {})
    for i in d["items"]:
        a, n = i["addr"], i["name"]
        if a not in plates:
            if i["where"] == "data" and no_plate(n):
                continue             # the rules alone decide
            out.append(f"{a} {n}: no answer (use null for no comment)")
            continue
        p = plates[a]
        if p is None:
            continue
        if not p.strip():
            out.append(f"{a} {n}: empty text; use null")
        elif i["where"] == "code":
            out += [f"{a}: {k} {w}" for k, w in ga.bad_words(p, known)]
        elif i["where"] == "stray" or no_plate(n):
            out.append(f"{a} {n}: gets no comment by the rules")
        else:
            out += check_text(n, a, p, known)
    extra = set(plates) - {i["addr"] for i in d["items"]}
    return out + [f"{a}: not in this unit" for a in sorted(extra)]


def set_extern(text: str, name: str, comment: str) -> str:
    """text of a header with the address comment behind the extern declaration of name replaced;
    an enum comment there stays."""
    m = re.search(rf"^extern\b[^;\n]*\b{name}\b[^;\n]*;[^\n]*$", text, re.M)
    if not m:
        raise ValueError(f"no one-line extern declaration of {name}")
    line = m.group(0)
    semi = line.index(";") + 1
    tail = line[semi:]
    keep = [c for c in re.findall(r"/\*.*?\*/", tail) if ENUM.fullmatch(c)]
    if re.sub(r"/\*.*?\*/", "", tail).strip():
        raise ValueError(f"{name}: unexpected text after the declaration: {tail!r}")
    gap = re.match(r"[ \t]*", tail).group(0) or " "
    return text[:m.start()] + line[:semi] + gap + " ".join(keep + [f"/* {comment} */"]) + text[m.end():]


@contextlib.contextmanager
def lock():
    p = WORK / "done.lock"
    t = time.time()
    while True:
        try:
            os.mkdir(p)
            break
        except FileExistsError:
            if time.time() - t > 120:
                raise SystemExit(f"{p} is held for more than 2 minutes")
            time.sleep(0.5)
    try:
        yield
    finally:
        os.rmdir(p)


def done(u: str, trailer: list[str]) -> int:
    d = load_units()[u]
    with lock():
        errs = check(u)
        if errs:
            print("\n".join(errs))
            return 1
        if d["kind"] == "src":
            files = {i["path"] for i in d["items"]}
            headers = {n: g.path for n, gs in ga.parse_src().types.globals.items() for g in gs if g.extern}
            for n, c in answer(u).get("extern", {}).items():
                p = REPO / headers[n]
                raw = p.read_bytes().decode("utf-8")
                new = set_extern(raw.replace("\r\n", "\n"), n, c)
                p.write_bytes((new.replace("\n", "\r\n") if "\r\n" in raw else new).encode("utf-8"))
                files.add(headers[n])
            changed = git("status", "--porcelain", "--", *sorted(files)).strip()
            if changed:
                msg = (f"src: 全域標頭依資料註解的規則改寫（單位 {u}，{len(d['items'])} 個全域）\n\n"
                       + "\n".join(trailer))
                git("commit", "-q", "-m", msg, "--", *sorted(files))
        (WORK / "done").mkdir(exist_ok=True)
        (WORK / "done" / u).write_text("", encoding="utf-8")
    print(f"{u} done")
    return 0


def status() -> int:
    units = load_units()
    fin = [u for u in units if (WORK / "done" / u).exists()]
    print(f"done {len(fin)}/{len(units)}; left: {' '.join(u for u in units if u not in fin)}")
    return 0


# ------------------------------------------------------------------------------------- Ghidra

def operations(units: dict[str, dict], finished: list[str]) -> list[tuple[str, str, str]]:
    heads = ga.global_headers(ga.parse_src().types)
    ops = []
    for u in finished:
        plates = answer(u).get("plates", {})
        for i in units[u]["items"]:
            text = heads[i["name"]].header if units[u]["kind"] == "src" else plates.get(i["addr"])
            ops.append(("code" if i["where"] == "code" else "data", i["addr"], text or ""))
    return ops


def apply(trial: bool) -> int:
    units = load_units()
    finished = [u for u in units if (WORK / "done" / u).exists()]
    for u in finished:
        errs = check(u)
        if errs:
            raise SystemExit(f"{u}:\n" + "\n".join(errs))
    lines = ["\t".join((k, a, t.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n")))
             for k, a, t in operations(units, finished)]
    (WORK / "ops.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(script("DataCommentApply.java",
                 f"{(WORK / 'ops.tsv').as_posix()} {'trial' if trial else 'apply'}").strip().split("\n")[-1])
    print(f"units {len(finished)}/{len(units)}, addresses {len(lines)}")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("status")
    for c in ("show", "check", "done"):
        sub.add_parser(c).add_argument("unit")
    sub.choices["done"].add_argument("--line", action="append", default=[], help="commit trailer line")
    sub.add_parser("apply").add_argument("--trial", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        return plan()
    if a.cmd == "status":
        return status()
    if a.cmd == "apply":
        return apply(a.trial)
    if a.cmd == "show":
        print(WORK / "evidence" / f"{a.unit}.md")
        return 0
    if a.cmd == "done":
        return done(a.unit, a.line)
    errs = check(a.unit)
    print("\n".join(errs) or f"{a.unit}: ok")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
