"""Turn attached HTML, PDF and Word files into Markdown before they go to the AI.

Markdown keeps what matters for answering questions (headings, lists, links, tables) in far fewer characters than
raw HTML, and keeps PDF/Word tables as tables instead of words run together. Each converter has a fallback, so a
missing optional package never stops an upload:

  HTML  markdownify + BeautifulSoup        -> built-in converter (html.parser)
  PDF   pymupdf4llm (tables, headings)      -> pypdf (plain text per page)
  DOCX  python-docx, read in document order (headings, lists, bold/italic, tables where they appear)

Settings (.env):
  HTML_ATTACHMENTS=markdown | code   default for HTML files (the Settings dialog can override it per browser)
  PDF_CONVERTER=auto | pymupdf4llm | pypdf
"""
import html
import logging
import os
import re
import threading
from collections import Counter
from html.parser import HTMLParser

log = logging.getLogger("datasquint.convert")

HTML_DEFAULT = os.getenv("HTML_ATTACHMENTS", "markdown").strip().lower()

# Progress of the conversion running in this thread, for the "please wait" note on the attachment
_local = threading.local()


def on_progress(callback):
    """Set (or clear, with None) the function told about progress in this thread: callback(stage, done, total)."""
    _local.cb = callback


def report(stage, done=None, total=None):
    cb = getattr(_local, "cb", None)
    if cb:
        try:
            cb(stage, done, total)
        except Exception:
            pass
# auto: PyMuPDF's fast converter (ruled tables, headings; ms per page), else pymupdf4llm, else pypdf.
# pymupdf4llm also finds tables without lines but takes ~0.3 s a page: PDF_CONVERTER=pymupdf4llm to prefer it.
PDF_CONVERTER = os.getenv("PDF_CONVERTER", "auto").strip().lower()

# parts of a page that are never content: scripts, styles, embedded media, form plumbing
_DROP = ("script", "style", "noscript", "template", "svg", "canvas", "iframe", "object", "embed", "head", "link",
         "meta", "button", "select", "input", "textarea", "form")


def _tidy(md):
    """Collapse the blank lines and trailing spaces converters leave behind."""
    md = "\n".join(line.rstrip() for line in md.splitlines())
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


# ------------------------------------------------------------------------------------------------------------ HTML
def html_to_markdown(text):
    """Returns (markdown, converter name)."""
    try:
        from bs4 import BeautifulSoup
        from markdownify import MarkdownConverter
    except ImportError:
        return _tidy(_SimpleHTML.convert(text)), "built-in"
    report("Converting web page to Markdown")
    soup = BeautifulSoup(text, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    for tag in soup(list(_DROP)):
        tag.decompose()
    for img in soup.find_all("img"):           # embedded images (data: URLs) would be huge and useless as text
        alt = (img.get("alt") or "").strip()
        if alt:
            img.replace_with(f"[image: {alt}]")
        else:
            img.decompose()
    for a in soup.find_all("a"):               # links to nowhere and script links add nothing
        href = (a.get("href") or "").strip()
        if not href or href.startswith(("javascript:", "#", "data:")):
            a.unwrap()
    for el in soup.find_all(style=re.compile(r"display\s*:\s*none", re.I)):
        el.decompose()
    for el in soup.find_all(attrs={"hidden": True}):
        el.decompose()
    for el in soup.find_all(attrs={"aria-hidden": "true"}):
        el.decompose()
    md = MarkdownConverter(heading_style="ATX", bullets="-", strip=["span", "font"]).convert_soup(soup)
    if title and title not in md[:500]:
        md = f"# {title}\n\n{md}"
    return _tidy(md), "markdownify"


class _SimpleHTML(HTMLParser):
    """A small HTML-to-Markdown converter for when markdownify isn't installed."""
    BLOCK = {"p", "div", "section", "article", "header", "footer", "main", "aside", "nav", "ul", "ol", "table",
             "blockquote", "pre", "figure", "dl", "dt", "dd", "address", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.href, self.lists = [], 0, [], []
        self.row, self.cell, self.rows_seen = None, None, 0

    @classmethod
    def convert(cls, text):
        p = cls()
        p.feed(text)
        p.close()
        return "".join(p.out)

    def handle_starttag(self, tag, attrs):
        if tag in _DROP:
            self.skip += 1
            return
        if self.skip:
            return
        a = dict(attrs)
        if re.match(r"h[1-6]$", tag):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in ("ul", "ol"):
            self.lists.append([tag, 0])
            self.out.append("\n")
        elif tag == "li":
            kind = self.lists[-1] if self.lists else ["ul", 0]
            kind[1] += 1
            self.out.append("\n" + "  " * max(0, len(self.lists) - 1) + (f"{kind[1]}. " if kind[0] == "ol" else "- "))
        elif tag == "br":
            self.out.append("  \n")
        elif tag in ("b", "strong"):
            self.out.append("**")
        elif tag in ("i", "em"):
            self.out.append("*")
        elif tag == "a":
            href = a.get("href") or ""
            self.href.append(href if href and not href.startswith(("javascript:", "#", "data:")) else "")
            if self.href[-1]:
                self.out.append("[")
        elif tag == "img" and a.get("alt"):
            self.out.append(f"[image: {a['alt']}]")
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cell = []
        elif tag in self.BLOCK:
            self.out.append("\n\n")

    def handle_endtag(self, tag):
        if tag in _DROP:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if re.match(r"h[1-6]$", tag):
            self.out.append("\n\n")
        elif tag in ("ul", "ol"):
            if self.lists:
                self.lists.pop()
            self.out.append("\n")
        elif tag in ("b", "strong"):
            self.out.append("**")
        elif tag in ("i", "em"):
            self.out.append("*")
        elif tag == "a":
            href = self.href.pop() if self.href else ""
            if href:
                self.out.append(f"]({href})")
        elif tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()).replace("|", "\\|"))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.row:
                self.out.append("\n| " + " | ".join(self.row) + " |")
                if self.rows_seen == 0:
                    self.out.append("\n|" + " --- |" * len(self.row))
                self.rows_seen += 1
            self.row = None
        elif tag == "table":
            self.rows_seen = 0
            self.out.append("\n\n")
        elif tag in self.BLOCK:
            self.out.append("\n\n")

    def handle_data(self, data):
        if self.skip:
            return
        if self.cell is not None:
            self.cell.append(data)
            return
        self.out.append(re.sub(r"\s+", " ", data))


# ------------------------------------------------------------------------------------------------------------- PDF
def _drop_repeats(pages):
    """Remove header/footer lines that repeat on most pages (company name, "Page 3 of 9", confidentiality notes):
    they cost tokens on every page and break up sentences that run over a page break."""
    if len(pages) < 3:
        return pages
    norm = lambda s: " ".join(s.split()).lower()
    page_no = re.compile(r"^\W*(page\s*)?\d{1,4}(\s*(of|/)\s*\d{1,4})?\W*$", re.I)
    edges = Counter()
    for p in pages:
        lines = [l for l in p.splitlines() if l.strip()]
        for l in set(norm(x) for x in lines[:1] + lines[-1:]):
            edges[l] += 1
    # the exact same line at the top or bottom of most pages; table rows and headings are never touched
    repeated = {k for k, n in edges.items() if n >= max(3, int(len(pages) * 0.6)) and 0 < len(k) < 150
                and not k.startswith(("|", "#"))}
    out = []
    for p in pages:
        lines = p.splitlines()
        nonblank = [i for i, l in enumerate(lines) if l.strip()]
        edge = set(nonblank[:1] + nonblank[-1:])         # only the first and last line: data rows stay
        out.append("\n".join(l for i, l in enumerate(lines)
                             if not (i in edge and (norm(l) in repeated or page_no.match(l.strip())))))
    return out


# Fast PDF to Markdown with PyMuPDF: text in reading order, headings from font size, and ruled tables (the ones
# with lines between cells, as in most POs, datasheets and reports) rebuilt from the drawn lines. A few
# milliseconds a page, against about 0.3 s a page (several minutes for a long report) for pymupdf4llm's table finder.
def _clusters(values, tol=2.0):
    out = []
    for v in sorted(values):
        if out and v - out[-1][-1] <= tol:
            out[-1].append(v)
        else:
            out.append([v])
    return [sum(c) / len(c) for c in out]


def _ruled_tables(page):
    """Tables drawn with lines (or cell rectangles): [(bbox, rows of cell texts)]."""
    hs, vs = [], []
    for d in page.get_drawings():
        for it in d.get("items", []):
            if it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 1 and abs(a.x - b.x) > 8:
                    hs.append((min(a.x, b.x), max(a.x, b.x), (a.y + b.y) / 2))
                elif abs(a.x - b.x) < 1 and abs(a.y - b.y) > 4:
                    vs.append((min(a.y, b.y), max(a.y, b.y), (a.x + b.x) / 2))
            elif it[0] == "re":
                r = it[1]
                if r.height < 2 and r.width > 8:            # a line drawn as a thin rectangle
                    hs.append((r.x0, r.x1, (r.y0 + r.y1) / 2))
                elif r.width < 2 and r.height > 4:
                    vs.append((r.y0, r.y1, (r.x0 + r.x1) / 2))
                elif r.width > 8 and r.height > 4:          # a cell box: its four edges
                    hs += [(r.x0, r.x1, r.y0), (r.x0, r.x1, r.y1)]
                    vs += [(r.y0, r.y1, r.x0), (r.y0, r.y1, r.x1)]
    if len(hs) < 3 or len(vs) < 3:
        return []
    # group lines that touch into table regions
    boxes = []
    for x0, x1, y in hs:
        boxes.append([x0 - 2, y - 2, x1 + 2, y + 2])
    for y0, y1, x in vs:
        boxes.append([x - 2, y0 - 2, x + 2, y1 + 2])
    merged = True
    while merged:
        merged, out = False, []
        for b in boxes:
            for o in out:
                if b[0] <= o[2] and o[0] <= b[2] and b[1] <= o[3] and o[1] <= b[3]:
                    o[0], o[1], o[2], o[3] = min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3])
                    merged = True
                    break
            else:
                out.append(list(b))
        boxes = out
    words = page.get_text("words")
    tables = []
    for bx in boxes:
        x0, y0, x1, y1 = bx
        cols = _clusters([x for a, b, x in vs if y0 <= (a + b) / 2 <= y1 and x0 <= x <= x1])
        rows = _clusters([y for a, b, y in hs if x0 <= (a + b) / 2 <= x1 and y0 <= y <= y1])
        if len(cols) < 3 or len(rows) < 3:                   # needs at least 2 columns and 2 rows
            continue
        grid = [["" for _ in range(len(cols) - 1)] for _ in range(len(rows) - 1)]
        used = 0
        for w in words:
            cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
            if not (cols[0] <= cx <= cols[-1] and rows[0] <= cy <= rows[-1]):
                continue
            ci = next(i for i in range(len(cols) - 1) if cx <= cols[i + 1])
            ri = next(i for i in range(len(rows) - 1) if cy <= rows[i + 1])
            grid[ri][ci] = (grid[ri][ci] + " " + w[4]).strip()
            used += 1
        grid = [r for r in grid if any(c for c in r)]
        if used and len(grid) >= 2:
            tables.append(((cols[0], rows[0], cols[-1], rows[-1]), grid))
    return tables


def _pdf_page_fast(page, body_size):
    tables = _ruled_tables(page)
    inside = lambda bb: any(t[0][0] - 1 <= (bb[0] + bb[2]) / 2 <= t[0][2] + 1 and
                            t[0][1] - 1 <= (bb[1] + bb[3]) / 2 <= t[0][3] + 1 for t in tables)
    items = []                                   # (y, markdown) in reading order
    for b in page.get_text("dict", sort=True)["blocks"]:
        if b.get("type") != 0:
            continue
        lines = []
        for ln in b["lines"]:
            spans = [s for s in ln["spans"] if s["text"].strip()]
            if not spans or inside(ln["bbox"]):
                continue
            text = "".join(s["text"] for s in ln["spans"]).strip()
            size = max(s["size"] for s in spans)
            if lines and abs(ln["bbox"][1] - lines[-1][0]) < 3:      # same row (a list number and its text)
                lines[-1] = (lines[-1][0], lines[-1][1] + " " + text, max(size, lines[-1][2]))
            else:
                lines.append((ln["bbox"][1], text, size))
        if not lines:
            continue
        size = max(l[2] for l in lines)
        text = " ".join(l[1] for l in lines)
        if body_size and size >= body_size * 1.6 and len(text) < 150:
            items.append((lines[0][0], "# " + text))
        elif body_size and size >= body_size * 1.2 and len(text) < 150:
            items.append((lines[0][0], "## " + text))
        else:
            items.append((lines[0][0], "\n".join(l[1] for l in lines)))
    for (bb, grid) in tables:
        width = max(len(r) for r in grid)
        rows = ["| " + " | ".join(c.replace("|", "\\|") for c in r + [""] * (width - len(r))) + " |" for r in grid]
        items.append((bb[1], "\n".join([rows[0], "|" + " --- |" * width] + rows[1:])))
    items.sort(key=lambda x: x[0])
    merged = []                                  # side-by-side blocks on one row (a table without lines): one line
    for y, t in items:
        if merged and abs(y - merged[-1][0]) < 3 and "\n" not in t and "\n" not in merged[-1][1] \
                and not t.startswith(("#", "|")) and not merged[-1][1].startswith(("#", "|")):
            merged[-1] = (merged[-1][0], merged[-1][1] + "  " + t)
        else:
            merged.append((y, t))
    return "\n\n".join(t for _, t in merged), len(tables)


def _pdf_fast(path):
    import pymupdf
    doc = pymupdf.open(path)
    sizes = Counter()
    for page in list(doc)[:min(len(doc), 10)]:   # the body text size, from the first pages
        for b in page.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                for s in ln["spans"]:
                    sizes[round(s["size"])] += len(s["text"].strip())
    body = sizes.most_common(1)[0][0] if sizes else 0
    pages, ntables = [], 0
    for i, page in enumerate(doc):
        if i % 5 == 0:
            report("Converting PDF to Markdown", i, len(doc))
        text, n = _pdf_page_fast(page, body)
        pages.append(text)
        ntables += n
    return pages, ntables


def pdf_to_markdown(path):
    """Returns (markdown with [Page N] markers, converter name)."""
    if PDF_CONVERTER in ("auto", "fast"):
        try:
            pages, ntables = _pdf_fast(path)
            pages = _drop_repeats(pages)
            return _tidy("\n\n".join(f"[Page {i + 1}]\n{t.strip()}" for i, t in enumerate(pages))), "PyMuPDF"
        except ImportError:
            pass                    # no PyMuPDF: pypdf below
        except Exception as e:
            log.warning("Fast PDF conversion failed for %s (%s); trying the next converter", os.path.basename(path), e)
    if PDF_CONVERTER in ("auto", "pymupdf4llm"):
        try:
            import contextlib
            import io
            import pymupdf4llm
            import pymupdf
            # no OCR (slow, and a text PDF doesn't need it); let its layout engine drop page headers and footers.
            # It prints notes about OCR engines to the console: keep those out of the server window.
            # Ten pages at a time, so the page can say how far it has got.
            total = pymupdf.open(path).page_count
            chunks, opts = [], dict(page_chunks=True, show_progress=False, use_ocr=False, header=False, footer=False)
            for start in range(0, total, 10):
                report("Converting PDF to Markdown, finding tables", start, total)
                batch = list(range(start, min(total, start + 10)))
                with contextlib.redirect_stdout(io.StringIO()):
                    try:
                        chunks += pymupdf4llm.to_markdown(path, pages=batch, **opts)
                    except TypeError:       # older pymupdf4llm without those options
                        opts = dict(page_chunks=True, show_progress=False)
                        chunks += pymupdf4llm.to_markdown(path, pages=batch, **opts)
            pages = [c.get("text", "") for c in chunks]
            pages = _drop_repeats(pages)
            return _tidy("\n\n".join(f"[Page {i + 1}]\n{t.strip()}" for i, t in enumerate(pages))), "pymupdf4llm"
        except ImportError:
            if PDF_CONVERTER == "pymupdf4llm":
                log.warning("PDF_CONVERTER=pymupdf4llm but it isn't installed (pip install pymupdf4llm); using pypdf")
        except Exception as e:      # a PDF it can't handle: the simpler reader may still manage
            log.warning("pymupdf4llm couldn't convert %s (%s); using pypdf", os.path.basename(path), e)
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ValueError("PDF support needs 'pip install pypdf' (or pymupdf4llm)")
    reader = PdfReader(path)
    raw = []
    for i, p in enumerate(reader.pages):
        if i % 5 == 0:
            report("Reading PDF text", i, len(reader.pages))
        raw.append(p.extract_text() or "")
    pages = _drop_repeats(raw)
    return "\n\n".join(f"[Page {i + 1}]\n{t}" for i, t in enumerate(pages)), "pypdf"


# ------------------------------------------------------------------------------------------------------------ DOCX
def _md_escape_cell(s):
    return " ".join(s.split()).replace("|", "\\|")


def _runs_md(p):
    """A paragraph's text with **bold** and *italic* kept."""
    out = []
    for r in p.runs:
        t = r.text
        if not t:
            continue
        if t.strip() and r.bold and r.italic:
            t = f"***{t.strip()}*** " if t.endswith(" ") else f"***{t.strip()}***"
        elif t.strip() and r.bold:
            t = f"**{t.strip()}** " if t.endswith(" ") else f"**{t.strip()}**"
        elif t.strip() and r.italic:
            t = f"*{t.strip()}* " if t.endswith(" ") else f"*{t.strip()}*"
        out.append(t)
    text = "".join(out)
    return text if text.strip() else p.text


def docx_to_markdown(path):
    """Returns (markdown, converter name). Reads the body in order, so tables stay where they are in the text."""
    try:
        import docx
        from docx.table import Table
        from docx.text.paragraph import Paragraph
    except ImportError:
        raise ValueError("Word support needs 'pip install python-docx'")
    report("Converting Word document to Markdown")
    d = docx.Document(path)
    out, numbered = [], {}
    for child in d.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            p = Paragraph(child, d)
            style = (p.style.name if p.style is not None else "") or ""
            text = _runs_md(p).strip()
            if not text:
                out.append("")
                continue
            m = re.match(r"Heading (\d)", style)
            if style == "Title":
                out.append(f"# {p.text.strip()}")
            elif m:
                out.append("#" * min(6, int(m.group(1)) + (1 if any(s.startswith("# ") for s in out) else 0)) + " " + p.text.strip())
            elif "List Number" in style:
                numbered[style] = numbered.get(style, 0) + 1
                out.append(f"{numbered[style]}. {text}")
            elif "List" in style or child.find(".//{*}numPr") is not None:
                level = child.find(".//{*}numPr/{*}ilvl")
                depth = int(level.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val", 0)) if level is not None else 0
                out.append("  " * depth + f"- {text}")
            else:
                numbered.clear()
                out.append(text)
        elif tag == "tbl":
            t = Table(child, d)
            rows = []
            for row in t.rows:
                cells, prev = [], None
                for c in row.cells:                   # a merged cell is repeated per column: show it once
                    cells.append("" if c._tc is prev else _md_escape_cell(c.text))
                    prev = c._tc
                rows.append(cells)
            if rows:
                width = max(len(r) for r in rows)
                rows = [r + [""] * (width - len(r)) for r in rows]
                out.append("")
                out.append("| " + " | ".join(rows[0]) + " |")
                out.append("|" + " --- |" * width)
                out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
                out.append("")
    return _tidy("\n\n".join(s for s in "\n".join(out).split("\n\n"))), "python-docx"
