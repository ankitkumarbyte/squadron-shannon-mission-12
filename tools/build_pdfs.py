#!/usr/bin/env python3
"""Build the Moodle PDFs (Moodle accepts PDFs only).

  submission/mission-NN-doc.pdf                            mission-NN-doc.md (the required Moodle document)
  submission/MissionNN_SquadronShannon_2_Code_Tests.pdf    every module + tests + test run + experiment logs

Headless Google Chrome renders HTML -> PDF (mermaid diagrams and KaTeX maths included).
Needs: pip install markdown pygments      (plus Google Chrome)
Run from the repo root:  python tools/build_pdfs.py
"""

import html
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_for_filename

ROOT = Path(__file__).resolve().parents[1]
NN = re.search(r"mission-(\d+)", ROOT.name).group(1)
OUT = ROOT / "submission"
REPO = f"https://github.com/ankitkumarbyte/squadron-shannon-mission-{NN}"
PS_REL = f"docs/weeks/week-{NN}/problem_set/"
PS = ROOT / PS_REL
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.11/dist"
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", "submission", ".git", ".claude"}
CODE_EXT = {".py", ".yaml", ".yml"}
EXTRA_MD = {"SKILL.md"}          # markdown files that are deliverables in their own right (printed as source)

CSS = """
@page { size: A4; margin: 16mm 15mm 18mm; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111; }
h1 { font-size: 20pt; border-bottom: 2px solid #0369a1; padding-bottom: 4px; margin-top: 0; }
h2 { font-size: 14pt; color: #0b3b66; margin-top: 18px; }
h3 { font-size: 12pt; }
h1, h2, h3, h4 { page-break-after: avoid; break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9.2pt; page-break-inside: avoid; }
th, td { border: 1px solid #c9d3e3; padding: 4px 6px; vertical-align: top; text-align: left; }
th { background: #eef3fb; }
code { font-family: Menlo, Consolas, monospace; font-size: 8.8pt; background: #f2f5fa; padding: 0 3px; border-radius: 3px; }
pre { background: #f6f8fb; border: 1px solid #dfe5ef; border-radius: 6px; padding: 8px 10px; white-space: pre-wrap; font-size: 8.4pt; }
pre code { background: none; padding: 0; }
pre.mermaid { background: #fff; border: 0; text-align: center; page-break-inside: avoid; }
pre.mermaid svg { max-height: 120mm; width: auto !important; }
blockquote { border-left: 3px solid #0369a1; margin: 8px 0; padding: 2px 12px; color: #333; background: #f4f8fd; }
a { color: #0369a1; text-decoration: none; }
hr { border: 0; border-top: 1px solid #ccd6e6; margin: 14px 0; }
img { max-width: 100%; display: block; margin: 6px auto; page-break-inside: avoid; }
.doc { page-break-before: always; }
.src { font-size: 7.6pt; }
.src pre { font-size: 7.6pt; line-height: 1.35; }
.src .highlight pre { white-space: pre-wrap; }
"""


def _loosen_lists(text: str) -> str:
    out, fence, prev = [], False, ""
    for line in text.split("\n"):
        if line.startswith("```"):
            fence = not fence
        is_item = bool(re.match(r"\s*(?:[-*]|\d+\.) ", line))
        prev_item = bool(re.match(r"\s*(?:[-*]|\d+\.) ", prev))
        if not fence and is_item and prev.strip() and not prev_item and not prev.startswith(("|", ">", "    ")):
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def md_to_html(text: str, base: str = "") -> str:
    text = _loosen_lists(text)
    text = re.sub(r"```mermaid\n(.*?)```", lambda m: '<pre class="mermaid">' + html.escape(m.group(1)) + "</pre>",
                  text, flags=re.S)
    maths: list = []

    def keep(m):
        maths.append(m.group(0))
        return f"MATHTOKEN{len(maths) - 1}X"

    parts = re.split(r"(```.*?```)", text, flags=re.S)
    text = "".join(pt if pt.startswith("```") else
                   re.sub(r"\$\$.+?\$\$|(?<![\\$])\$(?!\s)[^$\n]+?(?<!\s)\$", keep, pt, flags=re.S) for pt in parts)
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    body = re.sub(r"MATHTOKEN(\d+)X", lambda m: html.escape(maths[int(m.group(1))]), body)
    body = re.sub(r'href="(?!https?:|#|mailto:)([^"]+)"', lambda m: f'href="{REPO}/blob/main/{base}{m.group(1)}"', body)
    body = re.sub(r'src="(?!https?:|data:|file:)([^"]+)"', lambda m: f'src="{(ROOT / base / m.group(1)).as_uri()}"', body)
    return body


def page(title: str, body: str, extra_css: str = "") -> str:
    script = ""
    if 'class="mermaid"' in body:
        script += (f'<script src="{MERMAID}"></script><script>mermaid.initialize({{startOnLoad:true,'
                   f' flowchart:{{useMaxWidth:true}}}});</script>')
    if "$" in body:
        script += (f'<link rel="stylesheet" href="{KATEX}/katex.min.css"><script src="{KATEX}/katex.min.js"></script>'
                   f'<script src="{KATEX}/contrib/auto-render.min.js"></script><script>document.addEventListener('
                   '"DOMContentLoaded",()=>renderMathInElement(document.body,{delimiters:[{left:"$$",right:"$$",display:true},'
                   '{left:"$",right:"$",display:false}],ignoredTags:["pre","code","script"],throwOnError:false}));</script>')
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{CSS}{extra_css}</style>{script}</head><body>{body}</body></html>")


def chrome_pdf(html_text: str, out: Path, timeout: float = 120) -> None:
    out.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "doc.html"
        src.write_text(html_text, encoding="utf-8")
        proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/profile",
                                 "--no-pdf-header-footer", "--virtual-time-budget=15000", "--allow-file-access-from-files",
                                 f"--print-to-pdf={out}", src.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        start, last = time.time(), -1
        try:
            while time.time() - start < timeout:
                time.sleep(1.0)
                if out.exists():
                    size = out.stat().st_size
                    if size > 0 and size == last:
                        return
                    last = size
                if proc.poll() is not None and out.exists():
                    return
            raise TimeoutError(f"Chrome did not produce {out.name}")
        finally:
            if proc.poll() is None:
                proc.terminate()


def source_files() -> list:
    files = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or set(p.relative_to(ROOT).parts) & SKIP_DIRS:
            continue
        if p.suffix in CODE_EXT or p.name in EXTRA_MD or (p.suffix == ".md" and p.parent.name == "references"):
            if p.parent.name == "tools":
                continue
            files.append(p)
    ps_files = [f for f in files if PS in f.parents]
    return ps_files + [f for f in files if f not in ps_files]


def build_doc() -> Path:
    out = OUT / f"mission-{NN}-doc.pdf"
    md = (ROOT / f"mission-{NN}-doc.md").read_text(encoding="utf-8")
    chrome_pdf(page(f"mission-{NN}-doc — Squadron Shannon", md_to_html(md)), out)
    return out


def build_code() -> Path:
    out = OUT / f"Mission{NN}_SquadronShannon_2_Code_Tests.pdf"
    fmt = HtmlFormatter(linenos="inline", style="friendly")
    import os
    test_run = subprocess.run([os.environ.get("TEST_PY", sys.executable), "-m", "pytest", "-q"], cwd=ROOT, capture_output=True, text=True).stdout
    parts = [f"<h1>Mission {NN} — Code &amp; Tests</h1><p>Squadron Shannon · source as in "
             f"<a href='{REPO}'>{REPO.replace('https://', '')}</a>. Test run (<code>python -m pytest -q</code>):</p>"
             f"<pre>{html.escape(test_run[-3000:])}</pre>"]
    logs = sorted((PS / "results").glob("*.txt")) if (PS / "results").exists() else []
    for lg in logs:
        parts.append(f"<h3>results/{lg.name}</h3><pre>{html.escape(lg.read_text()[:12000])}</pre>")
    for f in source_files():
        rel = f.relative_to(ROOT).as_posix()
        code = f.read_text(encoding="utf-8")
        try:
            lexer = get_lexer_for_filename(f.name)
        except Exception:
            from pygments.lexers import TextLexer
            lexer = TextLexer()
        parts.append(f'<section class="doc src"><h2>{html.escape(rel)}</h2>{highlight(code, lexer, fmt)}</section>')
    chrome_pdf(page(f"Mission {NN} Code — Squadron Shannon", "".join(parts), fmt.get_style_defs(".highlight")), out)
    return out


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for p in (build_doc(), build_code()):
        try:
            from pypdf import PdfReader
            n = len(PdfReader(str(p)).pages)
        except Exception:
            n = "?"
        print(f"{p.relative_to(ROOT)}  {p.stat().st_size // 1024} KB  {n} pages")
    import shutil
    shutil.copy(OUT / f"mission-{NN}-doc.pdf", ROOT / f"mission-{NN}-doc.pdf")
