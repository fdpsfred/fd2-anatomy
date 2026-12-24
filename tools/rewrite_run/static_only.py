"""The "static review only" list against the coverage of the complete case set.

    python tools/rewrite_run/static_only.py check [--out FILE]
    python tools/rewrite_run/static_only.py add FUNCTION=case|nocaller ...
    python tools/rewrite_run/static_only.py drop FUNCTION ...

The list is rebuild_info/records/review/static_only.tsv; the merge queue writes the functions a rewriter
names on submission (merge_queue.py). `check` compares it with the committed block lists
(tests/wgd/blocks/, renewed by the milestone just before) and prints:

- MISSING: a game function of src/ that no case entered, that has no layer 2 spec
  (rebuild_info/records/emulation/) and is not on the list. Which reason applies (`case`: no case gets
  there; `nocaller`: nothing in the original reaches it) is decided by whoever reads the assembly;
  `add` writes it, with `-` as its unit (no submission named the function).
- COVERED: a function listed as "no case gets there" although the cases together ran every one of its
  blocks. `drop` removes it. Only judged when the block walk of the current block-coverage build
  (tools/wgd/blockcov.py) and the fingerprint of the list agree.
- UNKNOWN: a listed name without a review record, or one that src/ does not define.

Exit code 1 when anything is printed. --out also writes one row per listed function with the evidence
there is for it: the cases that entered it, blocks run / all blocks, golden scenarios, layer 2 spec,
timing and input/output specs that name it as traced or called.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "wgd"))
import cases  # noqa: E402  (the reader of the block lists)
import census  # noqa: E402  (which golden lists name a function)
import merge_queue as Q  # noqa: E402  (the list's format and reasons)

RECORDS = Path("rebuild_info") / "records"
NO_SRC = RECORDS / "ghidra" / "no_src.tsv"
NO_UNIT = "-"           # the `unit` of a row this tool adds: no submission named the function
OUT_COLS = ["func", "reason", "unit", "cases", "blocks_run", "blocks", "golden", "layer2", "timing", "func_io"]


def stems(d: Path) -> set[str]:
    return {p.stem for p in d.glob("*.md")} - {"_index"}


def no_src(repo: Path) -> set[str]:
    lines = (repo / NO_SRC).read_text(encoding="utf-8").splitlines()
    return {ln.split("\t")[0] for ln in lines[1:] if ln}


def block_union(lists: dict, starts: dict) -> dict[str, tuple[int, int | None, int | None]]:
    """Per entered function: (cases that entered it, blocks the cases ran together, blocks it has).
    The last two are None when a list's fingerprint is not the one of `starts` (name -> (fingerprint,
    number of blocks)), so their ordinals say nothing about the current build."""
    out: dict = {}
    for lst in lists.values():
        for fn, (fp, ordinals) in lst.functions.items():
            n, run, ok = out.get(fn, (0, frozenset(), True))
            out[fn] = (n + 1, run | ordinals, ok and fn in starts and starts[fn][0] == fp)
    return {fn: (n, len(run), starts[fn][1]) if ok else (n, None, None) for fn, (n, run, ok) in out.items()}


def specs(repo: Path, folder: str, fence: str, words: tuple[str, ...]) -> dict[str, int]:
    """function -> specs under tests/<folder>/ whose ```<fence> block names it after one of `words`."""
    count: dict = {}
    for p in sorted((repo / "tests" / folder).glob("*.md")):
        m = re.search(r"^```" + fence + r"\n(.*?)^```", p.read_text(encoding="utf-8"), re.M | re.S)
        if m:
            for fn in set(re.findall(r"^(?:%s) (\w+)" % "|".join(words), m[1], re.M)):
                count[fn] = count.get(fn, 0) + 1
    return count


def judge(listed: list[dict], records: set[str], nosrc: set[str], union: dict, layer2: set[str]) -> dict:
    names = {r["func"] for r in listed}
    known = records - nosrc
    return {"MISSING": sorted(f for f in known if f not in union and f not in layer2 and f not in names),
            "COVERED": sorted(r["func"] for r in listed if r["reason"] == Q.REASONS["case"]
                              and union.get(r["func"], (0, None, None))[1] is not None
                              and union[r["func"]][1] == union[r["func"]][2]),
            "UNKNOWN": sorted(names - known)}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--out", type=Path)
    a = sub.add_parser("add")
    a.add_argument("rows", nargs="+", metavar="FUNCTION=case|nocaller")
    d = sub.add_parser("drop")
    d.add_argument("functions", nargs="+")
    args = ap.parse_args(argv)
    path = REPO / Q.STATIC_ONLY
    listed = Q.read_static_only(path)
    records, nosrc = stems(REPO / RECORDS / "review"), no_src(REPO)

    if args.cmd == "add":
        new = []
        for row in args.rows:
            fn, _, why = row.partition("=")
            if why not in Q.REASONS or fn not in records - nosrc:
                raise SystemExit(f"{row}: FUNCTION=case|nocaller, a function of src/ with a review record")
            new.append({"func": fn, "reason": Q.REASONS[why]})
        Q.write_static_only(path, NO_UNIT, new)
        print(f"{len(new)} rows written")
        return 0
    if args.cmd == "drop":
        names = {r["func"] for r in listed}
        if set(args.functions) - names:
            raise SystemExit(f"not on the list: {sorted(set(args.functions) - names)}")
        keep = [r for r in listed if r["func"] not in args.functions]
        path.write_text("".join("\t".join(r) + "\n" for r in
                                [Q.STATIC_COLS] + [[r[k] for k in Q.STATIC_COLS] for r in keep]),
                        encoding="utf-8", newline="\n")
        print(f"{len(names) - len(keep)} rows removed")
        return 0

    info = cases.blockcov.load_info()
    starts = {fn: (info["fingerprints"][fn], len(v)) for fn, v in info["functions"].items()}
    union = block_union(cases.read_block_lists(), starts)
    layer2 = stems(REPO / RECORDS / "emulation")
    found = judge(listed, records, nosrc, union, layer2)
    for kind, names in found.items():
        for n in names:
            print(kind, n)
    print(f"listed {len(listed)}; " + ", ".join(f"{k} {len(v)}" for k, v in found.items()))
    if args.out:
        golden = census.entered(census.GOLDEN, False)
        timing = specs(REPO, "timing", "timing", ("track",))
        fio = specs(REPO, "func_io", "funcio", ("call", "returns"))
        rows = []
        for r in listed:
            fn = r["func"]
            n, run, _ = union.get(fn, (0, 0, None))
            rows.append({**r, "cases": n, "blocks_run": "?" if run is None else run,
                         "blocks": starts[fn][1] if fn in starts else "?", "golden": golden.get(fn, 0),
                         "layer2": int(fn in layer2), "timing": timing.get(fn, 0), "func_io": fio.get(fn, 0)})
        census.write_tsv(args.out, OUT_COLS, rows)
    return 1 if any(found.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
