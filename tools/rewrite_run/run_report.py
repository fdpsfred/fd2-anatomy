"""Tokens, work and waits of one run of rewrite.wf.js, per agent and per unit, from the run's transcript.

    python tools/rewrite_run/run_report.py <transcript dir> [--out DIR] [--times TSV] [--waits TSV] [--ghidra-waits TSV]

The workflow script cannot read the clock, so everything is measured afterwards: each agent's start, end
and tokens come from its transcript (agent-<id>.jsonl), its role and unit from its label (journal.jsonl,
the labels rewrite.wf.js gives), its outcome from its result. Within the agent's time, the DOSBox-X slot
waits (tools/dosbox_slots/ waits.tsv; the worktree names the unit, the main checkout is the merge queue; overlapping waits count
once, and not while the same checkout holds a slot: slot_waits),
the waits for the Ghidra script slot (tools/ghidra_slot/ waits.tsv, by checkout in the same way; the main
checkout's go to the merge agent when the tool is one the merge runs, else to the agent of the Ghidra
queue; time already counted as a DOSBox-X wait is not counted again: ghidra_waits)
and the lock waits of the queue tools (times.tsv, kind wait) are wait; the rest is work. Between two
agents of one unit the unit waits, for the reason the pair names (WAITS). Writes agents.tsv, units.tsv
and steps.tsv (the queue tools' steps in the run's time) to workspace/rewrite_run/report/ (or --out) and
prints the per-unit table; a unit is slow when it waited longer than it worked.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402
import merge_queue as Q  # noqa: E402

sys.path.insert(0, str(C.REPO / "tools" / "dosbox_slots"))
import dosbox_slots  # noqa: E402
sys.path.insert(0, str(C.REPO / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

MERGE_GHIDRA_TOOLS = {"asm_align", "code_compare"}     # the scripts merge_queue.py merge posts (build gate, comparison)
GHIDRA_QUEUE_ROLES = {"align", "review", "milestone"}     # one at a time; a verify agent runs no Ghidra script

OUT = C.WORKSPACE / "rewrite_run" / "report"
# label prefixes of rewrite.wf.js (its LABEL), longest first so "Ghidra 對齊" is not read as another role
ROLES = [("Ghidra 檢查／重啟", "restart"), ("Ghidra 對齊", "align"), ("審核請求", "review"),
         ("改寫", "rewrite"), ("合併", "merge"), ("重看確認", "verify"), ("里程碑", "milestone")]
UNITLESS = {"restart", "milestone"}
# (role and outcome of a unit's agent, role of its next agent) -> what the unit waited for in between
WAITS = {
    ("rewrite", "submitted", "merge"): "merge_queue",
    ("merge", "merged", "align"): "ghidra_queue",
    ("rewrite", "request", "review"): "review_queue",
    ("review", "*", "rewrite"): "resume",
    ("merge", "*", "rewrite"): "resume",
    ("rewrite", "*", "rewrite"): "resume",
    ("align", "*", "align"): "restart",
}
TOKENS = ("input", "cache_write", "cache_read", "output")


def parse_label(label: str) -> tuple[str, str]:
    """(role, unit) of a label rewrite.wf.js gives; unit is '' for the unitless roles."""
    for prefix, role in ROLES:
        if label == prefix or label.startswith(prefix + " "):
            rest = label[len(prefix):].split()
            if role in UNITLESS:
                return role, ""
            if not rest:
                break
            return role, rest[-1]          # "改寫 n/N unit": the unit is the last word
    raise ValueError(f"not a rewrite.wf.js label: {label!r}")


def ts(s: str) -> datetime:
    """A transcript timestamp (UTC, Z) or a local ISO time of the tools' logs, as an aware datetime."""
    if s.endswith("Z"):
        return datetime.fromisoformat(s[:-1]).replace(tzinfo=timezone.utc)
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.astimezone()


def read_agent(path: Path) -> dict:
    """Start, end and tokens of one agent transcript; an API answer repeated over several lines counts once
    (its last usage)."""
    start = end = None
    usage: dict[str, dict] = {}
    for n, ln in enumerate(path.read_text(encoding="utf-8").splitlines()):
        if not ln.strip():
            continue
        o = json.loads(ln)
        t = o.get("timestamp")
        if t:
            d = ts(t)
            start = d if start is None or d < start else start
            end = d if end is None or d > end else end
        m = o.get("message")
        if o.get("type") == "assistant" and isinstance(m, dict) and m.get("usage"):
            usage[m.get("id") or f"line{n}"] = m["usage"]
    tok = dict.fromkeys(TOKENS, 0)
    for u in usage.values():
        tok["input"] += u.get("input_tokens", 0)
        tok["cache_write"] += u.get("cache_creation_input_tokens", 0)
        tok["cache_read"] += u.get("cache_read_input_tokens", 0)
        tok["output"] += u.get("output_tokens", 0)
    if start is None:
        raise ValueError(f"{path}: no timestamp")
    return {"start": start, "end": end, "calls": len(usage), **tok}


def read_run(tdir: Path) -> tuple[list[dict], list[str]]:
    """The run's agents in start order, and the transcripts the journal does not name (e.g. an agent's own
    subagents): their tokens are not attributed to a unit, so they are listed, never dropped."""
    started, results = {}, {}
    for ln in (tdir / "journal.jsonl").read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        o = json.loads(ln)
        if o.get("type") == "started":
            started[o["agentId"]] = o
        elif o.get("type") == "result":
            results[o["agentId"]] = o.get("result")
    agents, empty = [], []
    for aid, s in started.items():
        p = tdir / f"agent-{aid}.jsonl"
        if not p.is_file():
            raise ValueError(f"{tdir}: journal names agent {aid} without a transcript")
        if p.stat().st_size == 0:           # nothing was written (a full disk): no time, no tokens to report
            empty.append(f"{p.name} {s['label']}: empty transcript")
            continue
        role, unit = parse_label(s["label"])
        r = results.get(aid)
        if isinstance(r, str):
            try:
                r = json.loads(r)
            except ValueError:
                r = {"status": r}
        status = (r or {}).get("status", "none") if isinstance(r, dict) else "none"
        agents.append({"agent": aid, "label": s["label"], "role": role, "unit": unit, "status": status,
                       **read_agent(p)})
    agents.sort(key=lambda a: a["start"])
    named = {f"agent-{a}.jsonl" for a in started}
    others = empty
    for p in sorted(tdir.rglob("agent-*.jsonl")):
        if p.name not in named and p.stat().st_size:
            x = read_agent(p)
            others.append(f"{p.relative_to(tdir)} {sum(x[k] for k in TOKENS)} tokens")
    return agents, others


def unit_of_worktree(path: str) -> str | None:
    """The unit whose worktree this checkout is; '' for the main checkout; None for anything else."""
    p = Path(path).resolve()
    if str(p).lower() == str(C.REPO.resolve()).lower():
        return ""
    if str(p.parent).lower() == str(Q.wt_root().resolve()).lower():
        return p.name
    return None


def union(spans: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for a, b in sorted(s for s in spans if s[1] > s[0]):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def minus(spans: list[tuple[float, float]], cut: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """union(spans) without union(cut)."""
    out = []
    cut = union(cut)
    for a, b in union(spans):
        for c, d in cut:
            if d <= a or c >= b:
                continue
            if c > a:
                out.append((a, c))
            a = max(a, d)
            if a >= b:
                break
        if a < b:
            out.append((a, b))
    return out


def clip(spans: list[tuple[float, float]], lo: float, hi: float) -> list[tuple[float, float]]:
    return [(max(a, lo), min(b, hi)) for a, b in spans if min(b, hi) > max(a, lo)]


def length(spans: list[tuple[float, float]]) -> float:
    return sum(b - a for a, b in spans)


def slot_waits(waits: list[dict]) -> dict[str, list[tuple[float, float]]]:
    """checkout (a unit, '' for the main checkout) -> the spans in which it waited for a DOSBox-X slot while
    holding none.

    A tool runs several DOSBox-X at once, so a checkout's jobs wait at the same time and behind each other:
    the waits of its rows overlap and are counted once, and a job waiting while another job of the same
    checkout runs is the checkout's own work, not a wait. waits.tsv logs no release, but when anyone waits
    a freed slot is taken within a poll: a slot is held from its acquisition to the next acquisition of the
    same slot, the last one without end (longer than the truth only while nobody waits, where it changes
    nothing). A row without a slot column holds nothing."""
    by_slot: dict[str, list[tuple[float, str | None]]] = {}
    waiting: dict[str, list[tuple[float, float]]] = {}
    for w in waits:
        t = ts(w["acquired"]).timestamp()
        u = unit_of_worktree(w["worktree"])
        if w.get("slot") not in (None, ""):
            by_slot.setdefault(w["slot"], []).append((t, u))
        if u is not None:
            waiting.setdefault(u, []).append((t - float(w["wait_s"]), t))
    holding: dict[str, list[tuple[float, float]]] = {}
    for rows in by_slot.values():
        rows.sort(key=lambda x: x[0])
        for (t, u), nxt in zip(rows, rows[1:] + [(float("inf"), None)]):
            if u is not None:
                holding.setdefault(u, []).append((t, nxt[0]))
    return {u: minus(spans, holding.get(u, [])) for u, spans in waiting.items()}


def ghidra_waits(rows: list[dict]) -> dict[tuple[str, bool], list[tuple[float, float]]]:
    """(checkout, for the merge agent) -> the spans in which the checkout waited for the Ghidra script slot
    while not holding it itself (rows of tools/ghidra_slot/ waits.tsv: acquired, wait_s, held_s). The main
    checkout ('') is split by tool: the scripts a merge posts, and everything else (the Ghidra queue)."""
    waiting: dict[tuple[str, bool], list[tuple[float, float]]] = {}
    holding: dict[str, list[tuple[float, float]]] = {}
    for w in rows:
        t = ts(w["acquired"]).timestamp()
        u = unit_of_worktree(w["worktree"])
        if u is None:
            continue
        holding.setdefault(u, []).append((t, t + float(w["held_s"])))
        waiting.setdefault((u, not u and w["tool"] in MERGE_GHIDRA_TOOLS), []).append((t - float(w["wait_s"]), t))
    return {k: minus(spans, holding.get(k[0], [])) for k, spans in waiting.items()}


def within(t: datetime, a: dict) -> bool:
    return a["start"] <= t <= a["end"]


def report(agents: list[dict], times: list[dict], waits: list[dict],
           ghidra: list[dict] = ()) -> tuple[list[dict], list[dict], list[dict]]:
    """(agents, units, steps): every agent with its waits and work; every unit with its tokens, work and
    waits by kind; the queue tools' steps logged in the run's time."""
    if not agents:
        return [], [], []
    t0, t1 = min(a["start"] for a in agents), max(a["end"] for a in agents)
    for a in agents:
        a["seconds"] = round((a["end"] - a["start"]).total_seconds(), 1)
        a["dosbox_wait"] = a["lock_wait"] = a["ghidra_wait"] = 0.0
    # DOSBox-X slot waits: a worktree's to its unit's agents; the main checkout's to the merge agents (the
    # Ghidra queue does not start DOSBox-X)
    by_checkout = slot_waits(waits)
    for a in agents:
        for u, spans in by_checkout.items():
            if (u and a["unit"] == u and a["role"] != "merge") or (not u and a["role"] == "merge"):
                a["dosbox_wait"] += length(clip(spans, a["start"].timestamp(), a["end"].timestamp()))
        a["dosbox_wait"] = round(a["dosbox_wait"], 1)
    # Ghidra script slot waits, without what is already a DOSBox-X wait of the same checkout
    for (u, for_merge), spans in ghidra_waits(list(ghidra)).items():
        spans = minus(spans, by_checkout.get(u, []))
        for a in agents:
            if ((u and a["unit"] == u and a["role"] != "merge") or (not u and for_merge and a["role"] == "merge")
                    or (not u and not for_merge and a["role"] in GHIDRA_QUEUE_ROLES)):
                a["ghidra_wait"] += length(clip(spans, a["start"].timestamp(), a["end"].timestamp()))
    for a in agents:
        a["ghidra_wait"] = round(a["ghidra_wait"], 1)
    steps: dict[tuple, list] = {}
    for r in times:
        t = ts(r["time"])
        if not t0 <= t <= t1:
            continue
        s = steps.setdefault((r["unit"], r["step"], r["kind"]), [0, 0.0])
        s[0] += 1
        s[1] += float(r["seconds"])
        if r["kind"] == "wait":
            for a in agents:
                if a["unit"] == r["unit"] and within(t, a):
                    a["lock_wait"] += float(r["seconds"])
                    break
    for a in agents:
        a["work"] = round(max(0.0, a["seconds"] - a["dosbox_wait"] - a["ghidra_wait"] - a["lock_wait"]), 1)
        a["tokens"] = sum(a[k] for k in TOKENS)
    units: dict[str, dict] = {}
    by_unit: dict[str, list] = {}
    for a in agents:
        if a["unit"]:
            by_unit.setdefault(a["unit"], []).append(a)
    for u, xs in by_unit.items():
        row = {"unit": u, "agents": len(xs), "tokens": 0, "output": 0, "work": 0.0,
               "wait_dosbox": 0.0, "wait_ghidra": 0.0, "wait_lock": 0.0}
        for a in xs:
            row["tokens"] += a["tokens"]
            row["output"] += a["output"]
            row["work"] += a["work"]
            row[f"work_{a['role']}"] = row.get(f"work_{a['role']}", 0.0) + a["work"]
            row[f"tokens_{a['role']}"] = row.get(f"tokens_{a['role']}", 0) + a["tokens"]
            row["wait_dosbox"] += a["dosbox_wait"]
            row["wait_ghidra"] += a["ghidra_wait"]
            row["wait_lock"] += a["lock_wait"]
        for prev, nxt in zip(xs, xs[1:]):
            kind = (WAITS.get((prev["role"], prev["status"], nxt["role"]))
                    or WAITS.get((prev["role"], "*", nxt["role"]))
                    or f"{prev['role']}_{prev['status']}_to_{nxt['role']}")
            row[f"wait_{kind}"] = row.get(f"wait_{kind}", 0.0) + max(0.0, (nxt["start"] - prev["end"]).total_seconds())
        row["wait"] = sum(v for k, v in row.items() if k.startswith("wait_"))
        row["slow"] = row["wait"] > row["work"]
        units[u] = row
    steps_rows = [{"unit": k[0], "step": k[1], "kind": k[2], "count": v[0], "seconds": round(v[1], 1)}
                  for k, v in sorted(steps.items())]
    return agents, sorted(units.values(), key=lambda r: min(a["start"] for a in by_unit[r["unit"]])), steps_rows


def write_tsv(path: Path, rows: list[dict], cols: list[str]) -> None:
    def cell(v):
        if isinstance(v, float):
            return f"{v:.1f}"
        if isinstance(v, datetime):
            return v.astimezone().strftime("%Y-%m-%dT%H:%M:%S")
        return str(v)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(cell(r.get(c, 0)) for c in cols) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("transcript", type=Path, help="the run's transcript dir (journal.jsonl, agent-*.jsonl)")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--times", type=Path, help="times.tsv of the queue tools (default: the shared cache's)")
    ap.add_argument("--waits", type=Path, help="waits.tsv of the DOSBox-X slots (default: the shared cache's)")
    ap.add_argument("--ghidra-waits", type=Path, help="waits.tsv of the Ghidra script slot (default: the shared cache's)")
    a = ap.parse_args()
    agents, others = read_run(a.transcript)
    times = C.read_times(a.times)
    def tsv(path: Path) -> list[dict]:
        import csv
        with open(path, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f, delimiter="\t"))

    waits = tsv(a.waits) if a.waits else dosbox_slots.read_waits()
    ghidra = tsv(a.ghidra_waits) if a.ghidra_waits else ghidra_slot.read_waits()
    agents, units, steps = report(agents, times, waits, ghidra)
    a.out.mkdir(parents=True, exist_ok=True)
    write_tsv(a.out / "agents.tsv", agents, ["agent", "role", "unit", "status", "start", "end", "seconds",
                                             "work", "dosbox_wait", "ghidra_wait", "lock_wait", "tokens", *TOKENS, "calls", "label"])
    keys = sorted({k for r in units for k in r} - {"unit", "agents", "tokens", "output", "work", "wait", "slow"})
    write_tsv(a.out / "units.tsv", units, ["unit", "agents", "tokens", "output", "work", "wait", "slow", *keys])
    write_tsv(a.out / "steps.tsv", steps, ["unit", "step", "kind", "count", "seconds"])
    print(f"{'unit':44} {'agents':>6} {'tokens':>10} {'work_s':>8} {'wait_s':>8}  slow")
    for r in units:
        print(f"{r['unit']:44} {r['agents']:6d} {r['tokens']:10d} {r['work']:8.0f} {r['wait']:8.0f}  {'SLOW' if r['slow'] else ''}")
    if agents:
        wall = (max(x["end"] for x in agents) - min(x["start"] for x in agents)).total_seconds()
        print(f"run: {len(agents)} agents, {sum(x['tokens'] for x in agents)} tokens, wall {wall:.0f} s")
    for o in others:
        print(f"not attributed (no journal entry): {o}")
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
