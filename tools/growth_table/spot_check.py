"""Write stats at milestone levels of a few characters to workspace/growth_table/spot_check.md, to
compare by eye with the game.

    python tools/growth_table/spot_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_growth  # noqa: E402

STATS = gen_growth.PAGE_STATS
# Two promotions, three promotions, joins from its base entry, joins from its spawn record, level 99
CHARACTERS = ("索爾", "悠妮", "米亞斯多德", "洛娜", "蓋亞")


def table(form: gen_growth.Form) -> list[str]:
    out = ["| 等級 | " + " | ".join(s.upper() for s in STATS) + " |", "|---|" + "---|" * len(STATS)]
    for r in form.rows:
        if r is form.rows[0] or r is form.rows[-1] or r.level % 10 == 0:
            cells = (str(r.low[s]) if r.low[s] == r.high[s] else f"{r.low[s]}～{r.high[s]}" for s in STATS)
            out.append(f"| {r.level} | " + " | ".join(cells) + " |")
    return out


def main() -> int:
    out = ["# 成長數值抽樣（最小～最大，不含裝備）", ""]
    for c in gen_growth.load().characters:
        if c.name in CHARACTERS:
            out += [f"## {c.name}（{c.race_name}，{c.join_level} 級加入）", ""]
            for f in c.forms:
                out += [f"### {f.job_name}" + (f"（需要{f.key_item}）" if f.key_item else ""), "", *table(f), ""]
    gen_growth.OUT.mkdir(parents=True, exist_ok=True)
    path = gen_growth.OUT / "spot_check.md"
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"寫出 {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
