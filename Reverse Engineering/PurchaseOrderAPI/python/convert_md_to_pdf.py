"""Convert a Markdown file to PDF, written next to the source file.

Usage:
    python python/convert_md_to_pdf.py <path/to/file.md> [more.md ...]

Pure-Python (markdown + xhtml2pdf) so it works on Windows without pandoc or
a browser engine. Each output PDF is written alongside its source .md file
with the same base name (e.g. docs/scoring/Foo.scoring.md -> docs/scoring/Foo.scoring.pdf).
"""
import sys
from pathlib import Path

import markdown
from xhtml2pdf import pisa

CSS = """
<style>
body { font-family: Helvetica, Arial, sans-serif; font-size: 10pt; }
h1 { font-size: 18pt; }
h2 { font-size: 14pt; margin-top: 16pt; }
h3 { font-size: 12pt; margin-top: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; }
th, td { border: 1px solid #999; padding: 4pt 6pt; font-size: 9pt; }
th { background-color: #eee; }
code, pre { font-family: Consolas, monospace; font-size: 9pt; }
</style>
"""


def convert(md_path: Path) -> Path:
    text = md_path.read_text(encoding="utf-8-sig")  # tolerate a leading BOM
    body = markdown.markdown(text, extensions=["tables", "fenced_code"])
    html = f"<html><head>{CSS}</head><body>{body}</body></html>"
    pdf_path = md_path.with_suffix(".pdf")
    with pdf_path.open("wb") as f:
        result = pisa.CreatePDF(html, dest=f)
    if result.err:
        raise RuntimeError(f"Failed to convert {md_path} to PDF ({result.err} error(s))")
    return pdf_path


def main(argv: list[str]) -> int:
    if not argv:
        print("Usage: python convert_md_to_pdf.py <file.md> [more.md ...]", file=sys.stderr)
        return 1
    for arg in argv:
        md_path = Path(arg)
        if not md_path.is_file():
            print(f"Not found: {md_path}", file=sys.stderr)
            return 1
        pdf_path = convert(md_path)
        print(f"Wrote {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
