"""Build the call graph of FD2.LE from the open Ghidra and put every function in its pool.

    python tools/program_analysis/build_call_graph.py [--out DIR]     (default workspace/call_graph/)

Writes call_graph.json (nodes and edges, for scripts), call_graph.dot (Graphviz) and
call_graph.md (how to read the two). Needs Ghidra with FD2.LE open (127.0.0.1:8089); only reads.

Every node carries (category, emit_action), derived from its name by categorise() and
emit_action_for():

- category: ail / crt / fd2 / binary_artifact
- emit_action: link_vendor_lib / emit_fd2_source / skip_artifact

The Watcom library functions are known by the prefixes Ghidra uses for them and by the names in
rebuild_info/crt/lookup_9.5a.json and crt_fid_match/data/unlisted_functions.json. The whole crt pool
is linked from the Watcom libraries, the static routines (crt_*, L_*) included, which have no
public symbol and come with their module.

categorise() raises on a name of no pool, so every function has exactly one.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "workspace" / "call_graph"
GHIDRA = "http://127.0.0.1:8089"

CATEGORY_FILL = {
    "ail":             "#cce4ff",
    "crt":             "#fff5cc",
    "fd2":             "#e8e8e8",
    "binary_artifact": "#f5e8e8",
}


def ghidra(endpoint: str, **args) -> str:
    url = "%s/%s?%s" % (GHIDRA, endpoint, urllib.parse.urlencode(dict(args, program="FD2.LE")))
    with urllib.request.urlopen(url, timeout=600) as r:
        return r.read().decode("utf-8")


def load_functions() -> list[dict]:
    return json.loads(ghidra("list_functions_enhanced", limit=100000))["functions"]


def load_edges() -> list[dict]:
    """The calls as Ghidra lists them, one line per caller: name@address: name@address, ..."""
    edges = set()
    for line in ghidra("get_full_call_graph", format="adjacency", limit=1000000).splitlines():
        if line.strip():
            caller, callees = line.split(": ", 1)
            edges |= {(address(caller), address(c)) for c in callees.split(", ")}
    return [{"from": a, "to": b} for a, b in sorted(edges)]


def address(name_at_address: str) -> str:
    return name_at_address.rsplit("@", 1)[1].strip().lower()


def _load_lookup_names() -> set[str]:
    """The names of the Watcom library functions in rebuild_info/crt/lookup_9.5a.json, and of
    those it leaves out, in crt_fid_match/data/unlisted_functions.json."""
    blob = json.loads((REPO / "rebuild_info" / "crt" / "lookup_9.5a.json").read_text(encoding="utf-8"))
    unlisted = json.loads((Path(__file__).resolve().parent / "crt_fid_match" / "data"
                           / "unlisted_functions.json").read_text(encoding="utf-8"))
    return {e["name"] for e in [*blob["by_address"].values(), *unlisted["functions"]]}


_LOOKUP_NAMES = _load_lookup_names()

# The sound library's support module DLLLOAD.C: vendor (AIL) code under its vendor names, which
# FD2's source compiles (src/ail/dllload.c) instead of linking it from ailv3.lib. The public
# names are the closed list of tools/ail_extract/src_pool.py; DLL_read is the module's static.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ail_extract"))
from src_pool import DLLLOAD_FUNCTIONS  # noqa: E402
DLLLOAD_MODULE = frozenset(DLLLOAD_FUNCTIONS) | {"DLL_read"}


def categorise(name: str) -> str:
    if name.startswith("AIL_") or name in DLLLOAD_MODULE:
        return "ail"
    if name.startswith("binary_artifact_"):
        return "binary_artifact"
    if name.startswith("fd2_") or name == "main":
        return "fd2"
    if (name.startswith("crt_") or name.startswith("L$")
            or name.startswith("L_")
            or name.startswith("__")
            or name.startswith("IF@")
            or name in _LOOKUP_NAMES):
        return "crt"
    raise ValueError(f"unclassifiable name: {name}")


def emit_action_for(name: str, category: str) -> str:
    if category == "ail":
        return "emit_fd2_source" if name in DLLLOAD_MODULE else "link_vendor_lib"
    if category == "binary_artifact":
        return "skip_artifact"
    if category == "fd2":
        return "emit_fd2_source"
    if category == "crt":
        return "link_vendor_lib"
    raise ValueError(f"unknown category: {category}")


def system_for(category: str) -> str | None:
    if category == "ail":
        return "audio"
    return None


def build_nodes(functions: list[dict]) -> tuple[list[dict], dict, dict]:
    nodes = []
    counts = {"ail": 0, "crt": 0, "fd2": 0, "binary_artifact": 0}
    emit_counts = {"link_vendor_lib": 0, "emit_fd2_source": 0, "skip_artifact": 0}
    for f in functions:
        addr = f["address"].lower()
        name = f["name"]
        cat = categorise(name)
        action = emit_action_for(name, cat)
        counts[cat] += 1
        emit_counts[action] += 1
        nodes.append({
            "address": addr,
            "name": name,
            "category": cat,
            "emit_action": action,
            "is_thunk": bool(f.get("isThunk")),
            "system": system_for(cat),
        })
    nodes.sort(key=lambda n: n["address"])
    return nodes, counts, emit_counts


def write_json(out: Path, nodes: list[dict], edges: list[dict],
               counts: dict, emit_counts: dict) -> None:
    payload = {
        "function_count": len(nodes),
        "edge_count": len(edges),
        "category_counts": counts,
        "emit_action_counts": emit_counts,
        "nodes": nodes,
        "edges": edges,
    }
    (out / "call_graph.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def write_dot(out: Path, nodes: list[dict], edges: list[dict]) -> None:
    addr_to_node = {n["address"]: n for n in nodes}
    dot = ["digraph fd2_call_graph {",
           '  rankdir=LR;',
           '  node [shape=box, fontname="Consolas", fontsize=9, style=filled];',
           '  edge [arrowsize=0.5, color="#555555"];']
    for n in nodes:
        fill = CATEGORY_FILL[n["category"]]
        label = n["name"].replace('"', '\\"')
        shape = "ellipse" if n["is_thunk"] else "box"
        dot.append(
            f'  "{n["address"]}" [label="{label}", fillcolor="{fill}", '
            f'shape={shape}];'
        )
    for e in edges:
        if e["from"] in addr_to_node and e["to"] in addr_to_node:
            dot.append(f'  "{e["from"]}" -> "{e["to"]}";')
    dot.append("}")
    (out / "call_graph.dot").write_text("\n".join(dot) + "\n", encoding="utf-8")


MD_TEMPLATE = """# Call graph

FD2.LE 全部函式的呼叫關係，由 `tools/program_analysis/build_call_graph.py` 從開著的 Ghidra 產生。

## call_graph.json

頂層：`{function_count, edge_count, category_counts, emit_action_counts, nodes[], edges[]}`

`nodes[i]`：`address`（8 位小寫十六進位）、`name`、`category`、`emit_action`、`is_thunk`、
`system`（`ail` 是 `"audio"`，其餘是 null）。`edges[i]`：`{from, to}`，兩個都是位址。

`category` 是函式所屬的 pool，意義見 `rebuild_info/equivalence/pool_classification.md`。
`emit_action` 是重建版怎麼取得這個函式：

- `link_vendor_lib`：從程式庫連結。
- `emit_fd2_source`：由 `src/` 編譯。fd2 的函式一律是這個值，即使 `src/` 沒有同名的函式。
- `skip_artifact`：函式之間的對齊填充，不必處理。

經函式指標的間接呼叫，只有 Ghidra 存了流程參考的才會在 `edges` 中。例如各章的初始化函式
都由函式表呼叫，但只有第 1 章的那一個有指向它的 edge。

## call_graph.dot

`dot -Tsvg call_graph.dot -o full.svg`。函式很多，全圖不易讀，建議先從 JSON 取要看的部分。
thunk 是橢圓，其餘是方框；ail 淺藍、crt 淺黃、fd2 淺灰、binary_artifact 淺粉。
"""


def write_md(out: Path) -> None:
    (out / "call_graph.md").write_text(MD_TEMPLATE, encoding="utf-8")


def build(out: Path = OUT) -> None:
    nodes, counts, emit_counts = build_nodes(load_functions())
    edges = load_edges()
    known = {n["address"] for n in nodes}
    strange = sorted({a for e in edges for a in e.values()} - known)
    if strange:
        raise SystemExit("calls of addresses that are no function: %s" % ", ".join(strange))

    out.mkdir(parents=True, exist_ok=True)
    write_json(out, nodes, edges, counts, emit_counts)
    write_dot(out, nodes, edges)
    write_md(out)

    print("functions %d, calls %d" % (len(nodes), len(edges)))
    print("category:    " + "  ".join("%s=%d" % kv for kv in counts.items()))
    print("emit_action: " + "  ".join("%s=%d" % kv for kv in emit_counts.items()))
    print("wrote call_graph.json, .dot, .md to %s" % out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=OUT)
    build(ap.parse_args().out.resolve())
