#!/usr/bin/env python3
"""hsplit.py -- move the declarations of src/include/globals.h and protos.h into the
subsystem headers, one decision per unit.

  evidence           build src/ with a map, then list every unit of the two headers with
                     its declaration, the module that defines each name (from the wlink
                     map) and the src/ and tests/ files that use each name, grouped by
                     subsystem. Writes workspace/header_split/evidence.tsv. Makes no
                     decision.
  apply DECISIONS    DECISIONS is a TSV written by the judge: `unit <TAB> header <TAB> group
                     [<TAB> basis]`, one row per unit listed by `evidence`; header is a
                     subsystem header file name in src/include/, or `-` to drop the unit
                     (only allowed for a standalone comment); group is `include` (placed
                     right after the header's #include "common.h"), `globals`, or the file
                     that defines the prototypes (e.g. src/anim/anicine.c). Before the
                     header's closing #endif, appends a `globals` section and then one
                     section per group in sorted order, each under a `/* ---- group ---- */`
                     banner, with the units in their original order (the globals keep the
                     original blank lines between their comment groups). The old section
                     banners are not copied. Rewrites
                     globals.h / protos.h to only #include the headers that received their
                     units. Refuses to run if any unit lacks a decision, a decision names an
                     unknown unit or header, or the two headers were already rewritten.
  check REV          every declaration statement and preprocessor line of globals.h and
                     protos.h at git revision REV appears, character for character, the
                     same number of times in the src/include/ headers now (whitespace
                     normalised), and no declaration appears in two headers.

A unit is one declaration (with the comment directly above it, and the #define / #pragma
lines directly below it), one #ifdef...#endif block, one #include with its comment, or one
standalone comment. Section banners (`/* ---- ... ---- */`) are not units.
"""
import collections
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
INC = SRC / "include"
WS = ROOT / "workspace" / "header_split"
OLD = ("globals.h", "protos.h")
# headers that are not subsystem headers and never receive units
NOT_TARGET = {"globals.h", "protos.h", "types.h", "consts.h", "fd2.h"}


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", lambda m: " " + "\n" * m.group(0).count("\n"), text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def decl_names(stmt):
    """Identifiers declared by one statement (comments already stripped)."""
    s = " ".join(stmt.split())
    m = re.search(r"\(\s*\*\s*(?:const\s+)?(\w+)\s*[\[)]", s)  # function-pointer object
    if m:
        return [m.group(1)]
    m = re.search(r"(\w+)\s*\(", s)  # function prototype
    if m and not s.startswith("extern"):
        return [m.group(1)]
    m = re.search(r"(\w+)\s*(?:\[[^\]]*\]\s*)*;$", s)  # object
    if m:
        return [m.group(1)]
    raise ValueError("cannot name declaration: %r" % s)


def parse(path):
    """Items of a header: dicts with kind, lines (1-based start), text."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    items, i, n = [], 0, len(lines)
    guard_seen = False
    while i < n:
        ln = lines[i]
        st = ln.strip()
        if st == "":
            items.append(dict(kind="blank", start=i + 1, text=[ln]))
            i += 1
        elif st.startswith("/*"):
            j = i
            while "*/" not in lines[j]:
                j += 1
            kind = "section" if st.startswith("/* ----") else "comment"
            items.append(dict(kind=kind, start=i + 1, text=lines[i:j + 1]))
            i = j + 1
        elif st.startswith("#"):
            if not guard_seen and st.startswith("#ifndef"):
                items.append(dict(kind="guard", start=i + 1, text=lines[i:i + 2]))
                guard_seen = True
                i += 2
            elif st.startswith("#if"):
                j, depth = i + 1, 1
                while True:
                    s2 = lines[j].strip()
                    if s2.startswith("#if"):
                        depth += 1
                    elif s2.startswith("#endif"):
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                body = strip_comments("\n".join(lines[i + 1:j]))
                names = [nm for stmt in body.split(";") if stmt.strip() for nm in decl_names(stmt + ";")]
                items.append(dict(kind="block", start=i + 1, text=lines[i:j + 1], names=names))
                i = j + 1
            elif st.startswith("#endif") and i == n - 1:
                items.append(dict(kind="guard_end", start=i + 1, text=[ln]))
                i += 1
            else:
                items.append(dict(kind="preproc", start=i + 1, text=[ln]))
                i += 1
        else:
            j, acc = i, ""
            while True:
                if lines[j].count("/*") != lines[j].count("*/"):
                    raise SystemExit("%s:%d: comment spans lines inside a declaration" % (path.name, j + 1))
                acc += strip_comments(lines[j]) + "\n"
                if acc.count("(") == acc.count(")") and acc.rstrip().endswith(";"):
                    break
                j += 1
            items.append(dict(kind="decl", start=i + 1, text=lines[i:j + 1], names=decl_names(acc.strip())))
            i = j + 1
    return items


def units_of(fname):
    """Group a header's items into decision units, keeping sections as separators."""
    items = parse(INC / fname)
    out = []  # ("section", item) | ("unit", dict(name, names, text, kind)) | ("skip", item)
    k = 0
    while k < len(items):
        it = items[k]
        kind = it["kind"]
        if kind in ("blank", "guard", "guard_end", "section"):
            out.append((kind, it))
            k += 1
            continue
        lead = []
        if kind == "comment" and k + 1 < len(items) and items[k + 1]["kind"] in ("decl", "block", "preproc"):
            lead = it["text"]
            k += 1
            it = items[k]
            kind = it["kind"]
        if kind == "comment":
            out.append(("unit", dict(name="comment:%s:%d" % (fname, it["start"]), names=[], text=it["text"],
                                     kind="comment", line=it["start"])))
            k += 1
            continue
        if kind == "preproc":
            st = it["text"][0].strip()
            m = re.match(r'#include\s+[<"]([^>"]+)[>"]', st)
            if m and m.group(1) in ("types.h",):
                out.append(("skip", it))
                k += 1
                continue
            pa = re.match(r"#pragma\s+aux\s+(\w+)", st)
            if pa:  # a pragma (and its comment) belongs to the unit declaring that function
                owner = [u for tag, u in out if tag == "unit" and pa.group(1) in u["names"]]
                if len(owner) != 1:
                    raise SystemExit("%s:%d: no single declaration of %s above its pragma"
                                     % (fname, it["start"], pa.group(1)))
                owner[0]["text"] = owner[0]["text"] + lead + it["text"]
                k += 1
                continue
            if not m:
                raise SystemExit("%s:%d: preprocessor line not attached to a declaration: %s"
                                 % (fname, it["start"], st))
            out.append(("unit", dict(name="include:%s" % m.group(1), names=[], text=lead + it["text"],
                                     kind="include", line=it["start"])))
            k += 1
            continue
        text = lead + it["text"]
        names = list(it["names"])
        k += 1
        while k < len(items) and items[k]["kind"] == "preproc" and re.match(
                r"#(define|pragma)\b", items[k]["text"][0].strip()):
            text += items[k]["text"]
            k += 1
        name = names[0] if kind == "decl" else "block:" + names[0]
        out.append(("unit", dict(name=name, names=names, text=text, kind=kind, line=it["start"])))
    return out


def all_units():
    res = []
    for f in OLD:
        for tag, u in units_of(f):
            if tag == "unit":
                u["file"] = f
                res.append(u)
    seen = collections.Counter(u["name"] for u in res)
    dup = [n for n, c in seen.items() if c > 1]
    if dup:
        raise SystemExit("unit names declared more than once: %s" % ", ".join(dup))
    return res


def subsystem(rel):
    return rel.split("/", 1)[0]


def identifier_uses(root, pattern):
    uses = {}
    for p in sorted(root.rglob(pattern)):
        if "OUT" in p.parts:
            continue
        rel = p.relative_to(root).as_posix()
        toks = collections.Counter(re.findall(r"\b\w+\b", strip_comments(p.read_text(encoding="utf-8", errors="replace"))))
        uses[rel] = toks
    return uses


def map_modules(mp):
    mod, res = None, {}
    for ln in mp.read_text(encoding="latin-1").split("\n"):
        m = re.match(r"Module: .*\((.*)\)\s*$", ln)
        if m:
            mod = m.group(1).replace("\\", "/")
            continue
        if ln.startswith("Module:"):
            mod = ln.split(":", 1)[1].strip()
            continue
        m = re.match(r"[0-9a-f]{4}:[0-9a-f]{8}[+s* ]*\s+(\S+)\s*$", ln)
        if m and mod:
            res.setdefault(m.group(1), set()).add(mod)
    return res


def cmd_evidence():
    sys.path.insert(0, str(ROOT / "tools" / "fd2_build"))
    import build_fd2  # noqa: E402
    WS.mkdir(parents=True, exist_ok=True)
    rc = build_fd2.build(WS / "build", with_map=True, gate=False)
    mp = WS / "build" / "out" / "fd2.map"
    if rc != 0 or not mp.is_file():
        raise SystemExit("build failed; no map")
    mods = map_modules(mp)
    src_uses = identifier_uses(SRC, "*.c")
    test_uses = identifier_uses(ROOT / "tests", "*.c")
    rows = ["unit\tfile\tline\tkind\tdefined_in\tsrc_users\ttests_users\tdecl"]
    for u in all_units():
        defs, su, tu = [], collections.Counter(), collections.Counter()
        for nm in u["names"]:
            defs += sorted(mods.get(nm, ["-"]))
            for rel, toks in src_uses.items():
                if toks[nm]:
                    su["%s" % rel] += toks[nm]
            for rel, toks in test_uses.items():
                if toks[nm]:
                    tu[rel] += toks[nm]
        by_sub = collections.OrderedDict()
        for rel in sorted(su):
            by_sub.setdefault(subsystem(rel), []).append("%s:%d" % (rel.split("/", 1)[1], su[rel]))
        su_s = "; ".join("%s(%s)" % (s, ",".join(v)) for s, v in by_sub.items()) or "-"
        tu_s = ",".join("%s:%d" % (r, tu[r]) for r in sorted(tu)) or "-"
        decl = " ".join(" ".join(t.split()) for t in u["text"]).replace("\t", " ")
        rows.append("\t".join([u["name"], u["file"], str(u["line"]), u["kind"], ",".join(defs) or "-",
                               su_s, tu_s, decl]))
    out = WS / "evidence.tsv"
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("%d units -> %s" % (len(rows) - 1, out))


def read_decisions(path):
    dec = {}
    for n, ln in enumerate(Path(path).read_text(encoding="utf-8").split("\n"), 1):
        if not ln.strip() or ln.startswith("#"):
            continue
        parts = ln.split("\t")
        if len(parts) < 3 or not parts[2].strip():
            raise SystemExit("%s:%d: expected `unit<TAB>header<TAB>group`" % (path, n))
        if parts[0] in dec:
            raise SystemExit("%s:%d: %s decided twice" % (path, n, parts[0]))
        dec[parts[0]] = (parts[1].strip(), parts[2].strip())
    return dec


def cmd_apply(path):
    for f in OLD:
        txt = (INC / f).read_text(encoding="utf-8")
        if not re.search(r"^(extern |void |int |uint)", txt, flags=re.M):
            raise SystemExit("%s has no declarations left; already applied" % f)
    dec = read_decisions(path)
    targets = {p.name for p in INC.glob("*.h")} - NOT_TARGET
    units = all_units()
    names = {u["name"] for u in units}
    bad = [n for n in dec if n not in names]
    missing = [n for n in sorted(names) if n not in dec]
    if bad or missing:
        raise SystemExit("unknown units: %s\nundecided units: %s" % (bad, missing))
    for u in units:
        h, g = dec[u["name"]]
        if h == "-" and u["kind"] != "comment":
            raise SystemExit("%s: only a standalone comment may be dropped" % u["name"])
        if h != "-" and h not in targets:
            raise SystemExit("%s: %s is not a subsystem header in src/include/" % (u["name"], h))
        if (g == "include") != (u["kind"] == "include"):
            raise SystemExit("%s: group `include` is for #include units only" % u["name"])
    # (header, group) -> list of line lists, in source order; a blank line or banner in the
    # source between two units of the same (header, group) is kept as one blank line
    parts = collections.defaultdict(list)
    last_sep = {}
    received = {f: set() for f in OLD}
    sep = 0
    for f in OLD:
        sep += 1
        for tag, it in units_of(f):
            if tag in ("blank", "section"):
                sep += 1
                continue
            if tag != "unit":
                continue
            h, g = dec[it["name"]]
            if h == "-":
                continue
            received[f].add(h)
            key = (h, g)
            if g == "globals" and key in last_sep and last_sep[key] != sep:
                parts[key].append([""])
            last_sep[key] = sep
            parts[key].append(it["text"])
    done = 0
    for h in sorted(targets):
        groups = sorted(g for hh, g in parts if hh == h)
        if not groups:
            continue
        done += 1
        p = INC / h
        lines = p.read_text(encoding="utf-8").split("\n")
        if "include" in groups:
            at = lines.index('#include "common.h"') + 1
            lines[at:at] = [ln for c in parts[(h, "include")] for ln in c if ln != ""]
        guard_end = max(i for i, ln in enumerate(lines) if ln.startswith("#endif"))
        end = guard_end
        while lines[end - 1] == "":
            end -= 1
        body = []
        for g in ["globals"] + [g for g in groups if g not in ("globals", "include")]:
            if (h, g) not in parts:
                continue
            body += ["", "/* ---- %s ---- */" % g]
            for c in parts[(h, g)]:
                body += c
        lines = lines[:end] + body + [""] + lines[guard_end:]
        p.write_text("\n".join(lines), encoding="utf-8")
    for f in OLD:
        guard = f.replace(".", "_").upper()
        inc = "".join('#include "%s"\n' % h for h in sorted(received[f]))
        (INC / f).write_text("#ifndef %s\n#define %s\n\n%s\n#endif /* %s */\n" % (guard, guard, inc, guard),
                             encoding="utf-8")
    print("applied %d units into %d headers" % (len(units), done))


def statements(text):
    """Declaration statements and preprocessor lines of a header, whitespace-normalised."""
    body = strip_comments(text)
    pre, rest = [], []
    for ln in body.split("\n"):
        if ln.strip().startswith("#"):
            pre.append(" ".join(ln.split()))
        else:
            rest.append(ln)
    stmts = [" ".join(s.split()) + ";" for s in "\n".join(rest).split(";") if s.strip()]
    return pre, stmts


def cmd_check(rev):
    old_pre, old_st = [], []
    for f in OLD:
        txt = subprocess.run(["git", "show", "%s:src/include/%s" % (rev, f)], cwd=ROOT, check=True,
                             capture_output=True).stdout.decode("utf-8")
        p, s = statements(txt)
        old_pre += [x for x in p if not re.match(r"#(ifndef|define|endif)\s+\w*_H\b|#endif\s*$|#include \"types.h\"", x)]
        old_st += s
    now_st, now_pre, where = [], [], collections.defaultdict(set)
    for p in sorted(INC.glob("*.h")):
        if p.name in OLD:
            continue
        pr, st = statements(p.read_text(encoding="utf-8"))
        now_pre += pr
        now_st += st
        for s in st:
            where[s].add(p.name)
    bad = 0
    c_now = collections.Counter(now_st)
    for s, c in collections.Counter(old_st).items():
        if c_now[s] != c:
            print("COUNT %d -> %d: %s" % (c, c_now[s], s))
            bad += 1
        if len(where[s]) > 1:
            print("IN %s: %s" % (",".join(sorted(where[s])), s))
            bad += 1
    c_pre = collections.Counter(now_pre)
    for s, c in collections.Counter(old_pre).items():
        if c_pre[s] < c:
            print("PREPROC missing: %s" % s)
            bad += 1
    print("%d statements, %d preprocessor lines checked: %s" % (len(old_st), len(old_pre),
                                                                "PASS" if not bad else "FAIL %d" % bad))
    return 1 if bad else 0


def main(argv):
    if len(argv) == 2 and argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    if len(argv) == 2 and argv[1] == "evidence":
        cmd_evidence()
        return 0
    if len(argv) == 3 and argv[1] == "apply":
        cmd_apply(argv[2])
        return 0
    if len(argv) == 3 and argv[1] == "check":
        return cmd_check(argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
