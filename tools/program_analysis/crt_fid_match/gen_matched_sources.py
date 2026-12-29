#!/usr/bin/env python3
"""matched_function_sources.md 產生器。

從 rebuild_info/crt/lookup_9.5a.json 的 by_address 生成
rebuild_info/crt/matched_function_sources.md 的 generated view：一張逐列表
（每個 FD2.LE CRT function 對應到含 matching obj 的 Watcom lib 與版本）加一張
依程式庫與版本的彙總表。表格由 JSON 產生，說明文字在本檔的 HEAD、UNLISTED_TEXT、NOTES，勿手改產生的文件。

沒有列入上表的程式庫函式取自 data/unlisted_functions.json，它們的位址與名稱每次都與
ghidra_snapshot/functions.txt 核對；不一致，或已經列在 lookup_9.5a.json 時，印出不一致的
項目並 exit 1，不產生內容。

正典計數以 lookup_9.5a.json 的 by_address 條目數為準。

用法:
    python gen_matched_sources.py           # 寫回 rebuild_info/crt/matched_function_sources.md
    python gen_matched_sources.py --stdout   # 印到 stdout（供 diff）
    python gen_matched_sources.py --check     # 只核對資料並比對現檔是否與重生結果一致
"""
import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
LOOKUP = REPO_ROOT / "rebuild_info" / "crt" / "lookup_9.5a.json"
OUT = REPO_ROOT / "rebuild_info" / "crt" / "matched_function_sources.md"
UNLISTED = Path(__file__).resolve().parent / "data" / "unlisted_functions.json"
SNAPSHOT = REPO_ROOT / "ghidra_snapshot" / "functions.txt"


def addr_key(k: str) -> int:
    return int(k, 16)


def load_entries():
    d = json.loads(LOOKUP.read_text(encoding="utf-8"))
    ba = d["by_address"]
    # 逐列表依 FD2 位址遞增排序（by_address 檔內順序非遞增）。
    return [(k, ba[k]) for k in sorted(ba.keys(), key=addr_key)], ba


def render_rows(entries) -> list:
    lines = []
    lines.append("| FD2 addr | lib symbol | body | verified | source obj | source lib(s) / versions |")
    lines.append("|---|---|---:|---|---|---|")
    for k, e in entries:
        addr = "0x%08x" % addr_key(k)
        # 名稱欄用 `name`；Ghidra 的現用名另記在 `current_name`。
        name = e["name"]
        body = e.get("body_size", "")
        verified = e.get("verified", "")
        obj = e.get("source_obj", "")
        summary = e.get("source_summary", "")
        lines.append(f"| `{addr}` | `{name}` | {body} | {verified} | `{obj}` | {summary} |")
    return lines


def render_aggregate(entries) -> list:
    # 每個 function 依其 source_libs 內每個唯一 (lib, version) 計一次；example 取
    # 該群組內位址最小的前 5 個 name。entries 已依位址遞增，故 append 順序即位址序。
    groups = {}  # (lib, version) -> [name, ...]
    for k, e in entries:
        seen = set()
        for L in e.get("source_libs", []):
            key = (L.get("lib"), L.get("version"))
            if key in seen:
                continue
            seen.add(key)
            groups.setdefault(key, []).append(e["name"])

    lines = []
    lines.append("## 依程式庫與版本彙總")
    lines.append("")
    lines.append("每一列是一個程式庫的一個版本，數字是目的檔出現在其中的函式數，後面列出位址最小的幾個。")
    lines.append("")
    lines.append("| lib | version | function count | examples |")
    lines.append("|---|---|---:|---|")
    for (lib, ver) in sorted(groups.keys()):
        names = groups[(lib, ver)]
        cnt = len(names)
        shown = names[:5]
        ex = ", ".join(f"`{n}`" for n in shown)
        if cnt > 5:
            ex += f" (+{cnt - 5} more)"
        lines.append(f"| {lib} | {ver} | {cnt} | {ex} |")
    return lines


HEAD = """\
# Watcom 程式庫函式的來源模組

這張表列出 `FD2.LE` 中的 Watcom 程式庫函式（沒有列入的見後面一節），以及它來自哪一個程式庫的哪一個目的檔、哪些 Watcom 9.5 系列版本
有位元組完全相同的目的檔。它用來查一個位址屬於哪個模組，以及判斷原版連結的是哪一版程式庫。
建置重建版時不讀這張表，連結的程式庫由連結設定決定，見
[`wlink_settings.md`](../link/wlink_settings.md)。

全文由 `tools/program_analysis/crt_fid_match/gen_matched_sources.py` 從
[`lookup_9.5a.json`](lookup_9.5a.json) 產生，不要手改；重新產生的指令見該資料夾的
[`_index.md`](../../tools/program_analysis/crt_fid_match/_index.md)。命名規則見
[`symbol_inventory.md`](symbol_inventory.md)。

共 {total} 個函式，依位址排列。

| 欄 | 內容 |
| --- | --- |
| lib symbol | 目的檔中的公開名稱（PUBDEF）。`L$` 開頭的與 `__FpAbort` 在目的檔中沒有公開名稱，名稱不是取自目的檔 |
| body | 從這個函式到同一模組下一個公開名稱（或模組結尾）的位元組數，包含夾在中間的 static 常式，所以可能比 Ghidra 的函式本體大。例外是後面緊接 static 常式的 `fcloseall`、`L$1_chk8087_save_fpu_env`，以及後面有 3 byte 對齊填充的 `__int7_pl3`，這三個只算到函式結尾 |
| verified | 這一筆怎麼確認的，見 [`fid_match.md`](fid_match.md) |
| source obj | 目的檔內容的 SHA-256 前 12 位數，加上模組名稱 |
| source lib(s) / versions | 含有這個目的檔的程式庫與版本，例如 `CLIB3S:9.5+9.5a`；`MATH387R+S` 是 `MATH387R` 與 `MATH387S` 的簡寫 |
"""

UNLISTED_TEXT = """\
## 沒有列入的程式庫函式

下列{count}個函式也來自程式庫模組，但 `lookup_9.5a.json` 沒有收錄，所以不在上表。它們的本體只有 1～7 byte，是以引用它們的程式碼與資料辨識的。
目的檔中沒有公開名稱的，在 Ghidra 中用 `crt_` 開頭的自訂名稱。四個版本的程式碼都相同，其中
`exit.obj` 的內容 9.5 與 9.5a 相同、9.5b 與 9.5c 相同。

| 位址 | Ghidra 的名稱 | 目的檔 | 在目的檔中 |
| --- | --- | --- | --- |
{rows}

模組內沒有公開名稱的 static 常式（Ghidra 中多以 `crt_` 開頭）也不在表中，它們隨所屬模組連結，見
[`symbol_inventory.md`](symbol_inventory.md)。`{static[inside]}` 內部的 `{static[name]} @ {static[address]}` 也是這一類。
"""
CHINESE_DIGITS = "零一二三四五六七八九"


def ghidra_names() -> dict:
    """{位址: 函式名}，取自 Ghidra 快照的 functions.txt。"""
    names = {}
    for line in SNAPSHOT.read_text(encoding="utf-8").splitlines():
        if line[:1] not in ("#", " "):
            fields = line.split(" | ")
            names[int(fields[0], 16)] = re.search(r"(\S+)\(", fields[-1]).group(1)
    return names


def unlisted_problems(unlisted, names, ba) -> list:
    """沒有列入上表的函式的資料與 Ghidra 快照、對照資料檔不一致的地方。"""
    listed = {addr_key(k) for k in ba}
    out = []
    for f in unlisted["functions"] + [unlisted["static_example"]]:
        addr = addr_key(f["address"])
        if names.get(addr) != f["name"]:
            out.append(f"{f['address']} {f['name']}：Ghidra 快照中這個位址是 {names.get(addr, '（不是函式起點）')}")
        if addr in listed:
            out.append(f"{f['address']} {f['name']}：已經列在 {LOOKUP.name}")
    return out


def render_unlisted(unlisted) -> str:
    rows = [f"| {f['address']} | `{f['name']}` | {f['obj']} | {f['in_obj']} |" for f in unlisted["functions"]]
    return UNLISTED_TEXT.format(count=CHINESE_DIGITS[len(rows)], rows="\n".join(rows), static=unlisted["static_example"])


NOTES = """\
## 讀表說明

- 一個函式列出好幾個版本，表示目的檔在這些版本之間沒有改變。
- 同一個目的檔可能出現在好幾個程式庫，例如 `i64tos.obj` 在 `MATH387R`、`MATH387S`、`MATH3R`、`MATH3S` 中都相同。
- 比對的範圍不含 `CLIB3R`，所以 `CLIB3R` 也有相同目的檔時（例如 `memalloc.obj`）表中不會列出。
- 只有 9.5a 才有的目的檔是判斷程式庫版本最直接的證據：`fread.obj`、`mktime.obj`、`grownear.obj`、`cvt.obj`。版本判定的結論見
  [`fid_match.md`](fid_match.md)。
- 有些目的檔的程式碼相同，只看位元組分不出來，要看呼叫者或它引用的位址。例如 `__nmemneed` 與 `matherr` 的 7 byte 完全相同；
  `abs` 與 `labs` 的 14 byte 也完全相同，兩者的行為沒有差別，表中記為 `abs`。
"""


def build(entries, ba, unlisted) -> str:
    return "\n".join([HEAD.format(total=len(ba)), *render_rows(entries), "", render_unlisted(unlisted),
                      *render_aggregate(entries), "", NOTES])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stdout", action="store_true", help="印到 stdout 不寫檔")
    ap.add_argument("--check", action="store_true", help="比對現檔是否與重生結果一致")
    args = ap.parse_args()

    entries, ba = load_entries()
    unlisted = json.loads(UNLISTED.read_text(encoding="utf-8"))
    problems = unlisted_problems(unlisted, ghidra_names(), ba)
    if problems:
        print(f"{UNLISTED.name} 的內容不一致：", *problems, sep="\n  ", file=sys.stderr)
        return 1
    text = build(entries, ba, unlisted)

    if args.check:
        cur = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if cur == text:
            print("OK: matched_function_sources.md 與重生結果一致")
            return 0
        print("DRIFT: matched_function_sources.md 與重生結果不一致，請跑 gen_matched_sources.py 重生", file=sys.stderr)
        return 1

    if args.stdout:
        sys.stdout.write(text)
        return 0

    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(entries)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
