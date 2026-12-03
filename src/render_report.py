"""Render a Markdown report to a single self-contained HTML file (images embedded as base64).

Usage: python -m src.render_report results/oracle_report.md [out.html]
"""
from __future__ import annotations

import base64
import re
import sys
from pathlib import Path

import markdown

CSS = """
:root { --bg:#fbfaf7; --fg:#1f2328; --muted:#5b6370; --line:#e3e0d8; --accent:#2a6f97; --card:#ffffff; --hl:#eef5fa; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#16181c; --fg:#e6e6e3; --muted:#a2a8b3; --line:#2e3239; --accent:#7cb8dc; --card:#1d2025; --hl:#1f2a33; }
  img { background:#fff; border-radius:6px; }
}
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--fg);
       font: 16px/1.6 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
main { max-width: 980px; margin: 0 auto; padding: 40px 20px 80px; }
h1 { font-size: 1.9rem; line-height:1.25; margin: 0 0 .4em; }
h2 { font-size: 1.3rem; margin: 2.2em 0 .6em; padding-bottom:.3em; border-bottom:1px solid var(--line); color:var(--accent); }
p, li { max-width: 75ch; }
strong { font-weight: 650; }
code { font-family: ui-monospace, Consolas, monospace; font-size: .88em; background:var(--hl); padding:.1em .35em; border-radius:4px; }
.table-wrap { overflow-x:auto; margin: 1em 0 1.4em; border:1px solid var(--line); border-radius:8px; background:var(--card); }
table { border-collapse: collapse; width:100%; font-size:.92rem; font-variant-numeric: tabular-nums; }
th, td { padding: 8px 12px; border-bottom:1px solid var(--line); text-align:left; vertical-align:top; }
th { background:var(--hl); font-weight:600; white-space:nowrap; }
tr:last-child td { border-bottom:none; }
img { max-width:100%; height:auto; display:block; margin: 1em auto; border:1px solid var(--line); }
.meta { color:var(--muted); font-size:.95rem; }
footer { margin-top:3em; color:var(--muted); font-size:.85rem; border-top:1px solid var(--line); padding-top:1em; }
"""


def embed_images(html: str, base: Path) -> str:
    def repl(m):
        src = m.group(2)
        p = (base / src)
        if src.startswith(("http", "data:")) or not p.exists():
            return m.group(0)
        mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
        data = base64.b64encode(p.read_bytes()).decode()
        return f'{m.group(1)}data:{mime};base64,{data}{m.group(3)}'
    return re.sub(r'(<img[^>]*src=")([^"]+)(")', repl, html)


def render(md_path: Path, out_path: Path) -> Path:
    text = md_path.read_text(encoding="utf-8")
    title = next((l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("# ")), md_path.stem)
    # Python-Markdown needs 4-space indents for nested lists; the reports use 2
    text = re.sub(r"(?m)^((?:  )+)(?=[-*] |\d+\. )", lambda m: m.group(1) * 2, text)
    body = markdown.markdown(text, extensions=["tables", "sane_lists"])
    body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    # first paragraph after the title is the metadata line
    body = re.sub(r"(</h1>\s*<p>)", r'</h1>\n<p class="meta">', body, count=1)
    body = embed_images(body, md_path.parent)
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{CSS}</style></head>
<body><main>
{body}
<footer>Generated from <code>{md_path.as_posix()}</code>. All numbers come from logged runs in <code>results/</code>.</footer>
</main></body></html>
"""
    out_path.write_text(html, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".html")
    print(render(src, out))
