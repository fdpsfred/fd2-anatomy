"""Build the character growth page from page_template.html and the game data.

    python tools/growth_table/build_page.py [--check] [--out FILE]

Needs Ghidra with FD2.LE open (127.0.0.1:8089).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_growth  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
TEMPLATE = Path(__file__).resolve().parent / "page_template.html"
PUBLISHED = REPO / "docs" / "character-stat-comparison" / "fd2_growth_tables.html"


def render() -> str:
    """The template with /*__DATA__*/ and every {{address:<Ghidra name>}} filled in."""
    game = gen_growth.load()
    data = json.dumps(gen_growth.page_data(game.characters), ensure_ascii=False, indent=1)
    html = re.sub(r"\{\{address:(\w+)\}\}", lambda m: f"0x{game.address(m.group(1)):05X}",
                  TEMPLATE.read_text(encoding="utf-8"))
    return html.replace("/*__DATA__*/", data.replace("</", "<\\/"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--out", type=Path, default=PUBLISHED, help="the page to write; the published one by default")
    ap.add_argument("--check", action="store_true", help="only compare the page with what would be built")
    args = ap.parse_args(argv)
    html = render()
    if args.check:
        # git may check the page out with CRLF, which read_text turns back
        same = args.out.is_file() and args.out.read_text(encoding="utf-8") == html
        print(f"{args.out}：" + ("和重新產生的相同" if same else "和重新產生的不同，請重跑 build_page.py"))
        return 0 if same else 1
    args.out.write_text(html, encoding="utf-8", newline="\n")
    print(f"寫出 {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
