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
from collections import Counter
from html.parser import HTMLParser

log = logging.getLogger("datasquint.convert")

HTML_DEFAULT = os.getenv("HTML_ATTACHMENTS", "markdown").strip().lower()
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


def pdf_to_markdown(path):
    """Returns (markdown with [Page N] markers, converter name)."""
    if PDF_CONVERTER in ("auto", "pymupdf4llm"):
        try:
            import contextlib
            import io
            import pymupdf4llm
            # no OCR (slow, and a text PDF doesn't need it); let its layout engine drop page headers and footers.
            # It prints notes about OCR engines to the console: keep those out of the server window.
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    chunks = pymupdf4llm.to_markdown(path, page_chunks=True, show_progress=False, use_ocr=False,
                                                     header=False, footer=False)
                except TypeError:       # older pymupdf4llm without those options
                    chunks = pymupdf4llm.to_markdown(path, page_chunks=True, show_progress=False)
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
    pages = _drop_repeats([p.extract_text() or "" for p in reader.pages])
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
