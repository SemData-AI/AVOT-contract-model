#!/usr/bin/env python3
"""AVOT helper script. Needs Python 3.8+.

Word files are written with the Python standard library alone: no pandoc, no Word.
PDF files need one small Python package, ReportLab:  python -m pip install --user reportlab
Works on Windows, macOS and Linux. Where the command is python3, use that instead of python.

Usage:
  python scripts/avot.py build-templates          rebuild fi/*.docx and en/*.docx from the .md files
  python scripts/avot.py strip [--force] <in.md> <out.md>
                                                  copy a template without its removable usage notes
  python scripts/avot.py docx <file.md|folder> [...]   convert the .md files to .docx next to them
  python scripts/avot.py pdf <file.md|folder> [...]    convert the .md files to .pdf next to them
  python scripts/avot.py pdf-check                print "reportlab <version>" if PDF output works, else "none"
  python scripts/avot.py check                    check that the templates are consistent

strip, docx and pdf are for filled contracts. They never write into the template folders
(fi, en, scripts, .claude), and strip does not overwrite an existing file without --force.
"""
import os
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
MARKERS = {
    "fi": ("## Käyttöohje", "**Poistettava osio päättyy.**"),
    "en": ("## Usage notes", "**Removable section ends.**"),
}
PROTECTED = ("fi", "en", "scripts", ".claude")


def refuse_protected(path: Path) -> None:
    """Stop if the path is in a folder that holds the templates or the tooling."""
    resolved = path.resolve()
    for name in PROTECTED:
        folder = (ROOT / name).resolve()
        if resolved == folder or folder in resolved.parents:
            raise SystemExit(
                f"Refused: {path} is in the protected folder '{name}'. "
                "Contracts are written to a separate output folder, never over the templates."
            )


def strip_usage_notes(text: str) -> str:
    """Remove the removable usage-notes section (heading through end marker)."""
    for start, end in MARKERS.values():
        i = text.find(start)
        if i == -1:
            continue
        j = text.find(end, i)
        if j == -1:
            raise SystemExit(f"Start marker '{start}' found but end marker '{end}' is missing.")
        text = text[:i] + text[j + len(end):].lstrip("\n")
    return text


# ---------------------------------------------------------------------------
# Markdown. Only the subset the AVOT documents use: headings, paragraphs,
# bullet and numbered lists, pipe tables, **bold** and [links](url).
# ---------------------------------------------------------------------------
_HEADING = re.compile(r"(#{1,6}) +(.*)")
_ITEM = re.compile(r"\s*([-*]|\d+\.) +(.*)")
_INLINE = re.compile(r"\*\*(.+?)\*\*|\[([^\]]+)\]\(([^)\s]+)\)|<(https?://[^>\s]+)>")


def _cells(line: str):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]


def parse_markdown(text: str):
    """Return blocks: ("h", level, text), ("p", text), ("ul"/"ol", [text]), ("table", header, rows)."""
    blocks, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip() or re.fullmatch(r"\s*-{3,}\s*", line):
            i += 1
            continue
        m = _HEADING.match(line)
        if m:
            blocks.append(("h", len(m.group(1)), m.group(2).strip()))
            i += 1
            continue
        if line.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            header = rows[0]
            body = rows[1:]
            if body and all(re.fullmatch(r":?-{3,}:?", c) for c in body[0]):
                body = body[1:]
            n = len(header)
            body = [(r + [""] * n)[:n] for r in body]
            blocks.append(("table", header, body))
            continue
        m = _ITEM.match(line)
        if m:
            ordered = m.group(1)[0].isdigit()
            items = []
            while i < len(lines):
                m = _ITEM.match(lines[i])
                if m and m.group(1)[0].isdigit() == ordered:
                    items.append(m.group(2).strip())
                    i += 1
                elif lines[i].startswith("  ") and lines[i].strip():
                    items[-1] += " " + lines[i].strip()
                    i += 1
                elif not lines[i].strip():
                    # A blank line continues the list only if another item of the same kind follows.
                    j = i
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    nxt = _ITEM.match(lines[j]) if j < len(lines) else None
                    if nxt and nxt.group(1)[0].isdigit() == ordered:
                        i = j
                    else:
                        break
                else:
                    break
            blocks.append(("ol" if ordered else "ul", items))
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not (
            _HEADING.match(lines[i]) or lines[i].lstrip().startswith("|") or _ITEM.match(lines[i])
        ):
            para.append(lines[i].strip())
            i += 1
        blocks.append(("p", " ".join(para)))
    return blocks


def inlines(text: str):
    """Split text into runs: (text, bold, url)."""
    out, pos = [], 0
    for m in _INLINE.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False, None))
        if m.group(1) is not None:
            out.extend((t, True, u) for t, _, u in inlines(m.group(1)))
        elif m.group(2) is not None:
            out.append((m.group(2), False, m.group(3)))
        else:
            out.append((m.group(4), False, m.group(4)))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False, None))
    return out


def _title(blocks, fallback: str) -> str:
    for b in blocks:
        if b[0] == "h":
            return "".join(t for t, _, _ in inlines(b[2]))
    return fallback


# Column shares (per cent of the text width) for the tables of the forms.
_REF_SHARES = {5: [8, 32, 16, 22, 22], 4: [8, 44, 22, 26]}


def column_shares(header):
    n = len(header)
    if header and header[0] in ("Viite", "Ref") and n in _REF_SHARES:
        return _REF_SHARES[n]
    if n == 2 and header[0] in ("Liite", "Annex"):
        return [12, 88]
    if n == 2:
        return [40, 60]
    if n == 3 and not header[0]:
        return [30, 35, 35]
    return [100 / n] * n


_SIGNATURE_ROWS = ("Allekirjoitus", "Signature")


def _row_room(row) -> int:
    """Minimum height in points for a row that is filled in by hand, else 0.

    A row whose cells after the first are all empty gets room for handwriting,
    and the signature row gets room for a signature.
    """
    if len(row) > 1 and row[0] in _SIGNATURE_ROWS:
        return 48
    if len(row) > 1 and not any(row[1:]):
        return 17
    return 0


# ---------------------------------------------------------------------------
# Word (.docx). A .docx file is a zip archive of XML files.
# ---------------------------------------------------------------------------
_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PKG = "http://schemas.openxmlformats.org/package/2006"
_FONT = "Arial"
_TEXT_WIDTH = 11906 - 2 * 1134  # A4 minus 2 cm margins, in twentieths of a point

_CONTENT_TYPES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="{_PKG}/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
</Types>"""

_ROOT_RELS = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="{_PKG}/relationships">
<Relationship Id="rId1" Type="{_REL}/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="{_PKG}/relationships/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>"""


def _style(style_id, name, size=None, bold=False, before=None, after=None, keep=False, level=None, center=False):
    ppr = ""
    if keep:
        ppr += "<w:keepNext/><w:keepLines/>"
    if before is not None or after is not None:
        ppr += f'<w:spacing w:before="{before or 0}" w:after="{after or 0}"/>'
    if center:
        ppr += '<w:jc w:val="center"/>'
    if level is not None:
        ppr += f'<w:outlineLvl w:val="{level}"/>'
    rpr = ("<w:b/><w:bCs/>" if bold else "") + (f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>' if size else "")
    based = "" if style_id == "Normal" else '<w:basedOn w:val="Normal"/>'
    default = ' w:default="1"' if style_id == "Normal" else ""
    return (
        f'<w:style w:type="paragraph"{default} w:styleId="{style_id}"><w:name w:val="{name}"/>{based}'
        f'<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>'
    )


_STYLES = (
    f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="{_W}">'
    f'<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="{_FONT}" w:hAnsi="{_FONT}" w:cs="{_FONT}" w:eastAsia="{_FONT}"/>'
    '<w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr></w:rPrDefault>'
    '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="264" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
    + _style("Normal", "Normal")
    + _style("Heading1", "heading 1", size=36, bold=True, before=0, after=160, keep=True, level=0)
    + _style("Heading2", "heading 2", size=26, bold=True, before=320, after=120, keep=True, level=1)
    + _style("Heading3", "heading 3", size=22, bold=True, before=240, after=100, keep=True, level=2)
    + _style("ListItem", "List Item", after=60)
    + _style("TableText", "Table Text", size=19, before=0, after=0)
    + _style("Footer", "footer", size=17, before=0, after=0, center=True)
    + '<w:style w:type="character" w:styleId="Hyperlink"><w:name w:val="Hyperlink"/>'
    '<w:rPr><w:color w:val="0563C1"/><w:u w:val="single"/></w:rPr></w:style>'
    "</w:styles>"
)


def _field(code: str) -> str:
    return (
        '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
        f'<w:r><w:instrText xml:space="preserve"> {code} </w:instrText></w:r>'
        '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
    )


_FOOTER = (
    f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="{_W}">'
    '<w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr>'
    + _field("PAGE")
    + '<w:r><w:t xml:space="preserve"> (</w:t></w:r>'
    + _field("NUMPAGES")
    + "<w:r><w:t>)</w:t></w:r></w:p></w:ftr>"
)


class _Docx:
    def __init__(self):
        self.body = []
        self.links = []  # external hyperlink targets; relationship id is rIdL<n>
        self.ordered_lists = 0

    def _runs(self, text: str) -> str:
        out = []
        for chunk, bold, url in inlines(text):
            if not chunk:
                continue
            rpr = ('<w:rStyle w:val="Hyperlink"/>' if url else "") + ("<w:b/><w:bCs/>" if bold else "")
            run = f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(chunk)}</w:t></w:r>'
            if url:
                self.links.append(url)
                run = f'<w:hyperlink r:id="rIdL{len(self.links)}" w:history="1">{run}</w:hyperlink>'
            out.append(run)
        return "".join(out)

    def paragraph(self, text: str, style: str = "", extra: str = "") -> str:
        ppr = (f'<w:pStyle w:val="{style}"/>' if style else "") + extra
        return f"<w:p><w:pPr>{ppr}</w:pPr>{self._runs(text)}</w:p>"

    def table(self, header, rows) -> str:
        shares = column_shares(header)
        widths = [int(_TEXT_WIDTH * s / 100) for s in shares]
        widths[-1] += _TEXT_WIDTH - sum(widths)
        border = "".join(
            f'<w:{side} w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
            for side in ("top", "left", "bottom", "right", "insideH", "insideV")
        )
        out = [
            f'<w:tbl><w:tblPr><w:tblW w:w="{_TEXT_WIDTH}" w:type="dxa"/><w:tblBorders>{border}</w:tblBorders>'
            '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
            '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
            + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
            + "</w:tblGrid>"
        ]
        for n, row in enumerate([header] + rows):
            head = n == 0
            trpr = "<w:cantSplit/>"
            if head:
                trpr += "<w:tblHeader/>"
            elif _row_room(row):
                trpr += f'<w:trHeight w:val="{_row_room(row) * 20 + 140}" w:hRule="atLeast"/>'
            out.append(f"<w:tr><w:trPr>{trpr}</w:trPr>")
            for width, cell in zip(widths, row):
                shade = '<w:shd w:val="clear" w:color="auto" w:fill="EDEDED"/>' if head else ""
                text = f"**{cell}**" if head and cell and "**" not in cell else cell
                out.append(
                    f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{shade}</w:tcPr>'
                    f'{self.paragraph(text, "TableText")}</w:tc>'
                )
            out.append("</w:tr>")
        out.append("</w:tbl>")
        # Word needs a paragraph between two tables and after a table at the end of the document.
        out.append('<w:p><w:pPr><w:spacing w:after="0" w:line="120" w:lineRule="exact"/></w:pPr></w:p>')
        return "".join(out)

    def add(self, blocks) -> None:
        for block in blocks:
            kind = block[0]
            if kind == "h":
                self.body.append(self.paragraph(block[2], f"Heading{min(block[1], 3)}"))
            elif kind == "p":
                self.body.append(self.paragraph(block[1]))
            elif kind in ("ul", "ol"):
                if kind == "ol":
                    self.ordered_lists += 1
                    num = 1 + self.ordered_lists
                else:
                    num = 1
                extra = f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr>'
                self.body.extend(self.paragraph(item, "ListItem", extra) for item in block[1])
            elif kind == "table":
                self.body.append(self.table(block[1], block[2]))

    def numbering(self) -> str:
        def abstract(i, fmt, text):
            return (
                f'<w:abstractNum w:abstractNumId="{i}"><w:multiLevelType w:val="singleLevel"/>'
                f'<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="{text}"/>'
                '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="567" w:hanging="340"/></w:pPr></w:lvl></w:abstractNum>'
            )

        nums = ['<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>']
        for n in range(self.ordered_lists):
            nums.append(
                f'<w:num w:numId="{n + 2}"><w:abstractNumId w:val="1"/>'
                '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'
            )
        return (
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering xmlns:w="{_W}">'
            + abstract(0, "bullet", "•")
            + abstract(1, "decimal", "%1.")
            + "".join(nums)
            + "</w:numbering>"
        )

    def document(self) -> str:
        return (
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="{_W}" xmlns:r="{_R}"><w:body>'
            + "".join(self.body)
            + '<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/>'
            '<w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0"/>'
            "</w:sectPr></w:body></w:document>"
        )

    def rels(self) -> str:
        out = [
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{_PKG}/relationships">',
            f'<Relationship Id="rIdStyles" Type="{_REL}/styles" Target="styles.xml"/>',
            f'<Relationship Id="rIdNumbering" Type="{_REL}/numbering" Target="numbering.xml"/>',
            f'<Relationship Id="rIdFooter" Type="{_REL}/footer" Target="footer1.xml"/>',
        ]
        for n, url in enumerate(self.links, 1):
            out.append(
                f'<Relationship Id="rIdL{n}" Type="{_REL}/hyperlink" Target="{escape(url, {chr(34): "&quot;"})}" TargetMode="External"/>'
            )
        out.append("</Relationships>")
        return "".join(out)


def _write(out: Path, write) -> None:
    try:
        write()
    except PermissionError:
        raise SystemExit(f"Cannot write {out}. Close the file if it is open in another program and try again.")


def to_docx(md: Path) -> Path:
    blocks = parse_markdown(md.read_text(encoding="utf-8"))
    doc = _Docx()
    doc.add(blocks)
    core = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<cp:coreProperties xmlns:cp="{_PKG}/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f"<dc:title>{escape(_title(blocks, md.stem))}</dc:title></cp:coreProperties>"
    )
    parts = [
        ("[Content_Types].xml", _CONTENT_TYPES),
        ("_rels/.rels", _ROOT_RELS),
        ("docProps/core.xml", core),
        ("word/document.xml", doc.document()),
        ("word/_rels/document.xml.rels", doc.rels()),
        ("word/styles.xml", _STYLES),
        ("word/numbering.xml", doc.numbering()),
        ("word/footer1.xml", _FOOTER),
    ]
    out = md.with_suffix(".docx")

    def write():
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in parts:
                # A fixed timestamp keeps the file identical when the content is.
                z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), data.encode("utf-8"), zipfile.ZIP_DEFLATED)

    _write(out, write)
    return out


# ---------------------------------------------------------------------------
# PDF, with ReportLab.
# ---------------------------------------------------------------------------
PDF_INSTALL = f"{Path(sys.executable).name} -m pip install --user reportlab"

# A regular and a bold font file that cover more than Western European letters.
# The first pair found is embedded in the PDF. Without one, the built-in Helvetica is used.
_FONT_FILES = [
    (r"%WINDIR%\Fonts\arial.ttf", r"%WINDIR%\Fonts\arialbd.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    ("/usr/share/fonts/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/liberation/LiberationSans-Bold.ttf"),
    ("/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf", "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"),
]


def reportlab_version():
    try:
        import reportlab
    except ImportError:
        return None
    return reportlab.Version


def _pdf_fonts(text: str):
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    for regular, bold in _FONT_FILES:
        regular, bold = os.path.expandvars(regular), os.path.expandvars(bold)
        if os.path.exists(regular) and os.path.exists(bold):
            try:
                pdfmetrics.registerFont(TTFont("AvotSans", regular))
                pdfmetrics.registerFont(TTFont("AvotSans-Bold", bold))
                pdfmetrics.registerFontFamily("AvotSans", normal="AvotSans", bold="AvotSans-Bold")
                return "AvotSans", "AvotSans-Bold"
            except Exception:
                continue
    try:
        text.encode("cp1252")
    except UnicodeEncodeError as e:
        print(
            f"Warning: no Unicode font was found and the built-in font cannot show '{text[e.start]}'. "
            "Check the PDF for missing characters.",
            file=sys.stderr,
        )
    return "Helvetica", "Helvetica-Bold"


def to_pdf(md: Path) -> Path:
    if reportlab_version() is None:
        raise SystemExit(f"PDF output needs the Python package ReportLab. Install it with:  {PDF_INSTALL}")
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    text = md.read_text(encoding="utf-8")
    blocks = parse_markdown(text)
    regular, bold = _pdf_fonts(text)
    margin = 2 * cm
    width = A4[0] - 2 * margin

    base = ParagraphStyle("base", fontName=regular, fontSize=10.5, leading=14, spaceAfter=6)
    styles = {
        1: ParagraphStyle("h1", parent=base, fontName=bold, fontSize=18, leading=22, spaceAfter=8, keepWithNext=1),
        2: ParagraphStyle("h2", parent=base, fontName=bold, fontSize=13, leading=16, spaceBefore=16, spaceAfter=6, keepWithNext=1),
        3: ParagraphStyle("h3", parent=base, fontName=bold, fontSize=11, leading=14, spaceBefore=12, spaceAfter=5, keepWithNext=1),
    }
    item = ParagraphStyle("item", parent=base, leftIndent=28, bulletIndent=11, spaceAfter=3)
    cell = ParagraphStyle("cell", parent=base, fontSize=9.5, leading=12, spaceAfter=0)
    head = ParagraphStyle("head", parent=cell, fontName=bold)

    def markup(s: str) -> str:
        out = []
        for chunk, is_bold, url in inlines(s):
            piece = escape(chunk)
            if url:
                piece = f'<a href="{escape(url, {chr(34): "&quot;"})}" color="#0563C1"><u>{piece}</u></a>'
            if is_bold:
                piece = f'<font name="{bold}">{piece}</font>'
            out.append(piece)
        return "".join(out)

    story = []
    for block in blocks:
        kind = block[0]
        if kind == "h":
            story.append(Paragraph(markup(block[2]), styles[min(block[1], 3)]))
        elif kind == "p":
            story.append(Paragraph(markup(block[1]), base))
        elif kind in ("ul", "ol"):
            for n, text_ in enumerate(block[1], 1):
                story.append(Paragraph(markup(text_), item, bulletText=f"{n}." if kind == "ol" else "•"))
            story.append(Spacer(1, 3))
        elif kind == "table":
            header, rows = block[1], block[2]
            data = [[Paragraph(markup(c), head) for c in header]]
            for row in rows:
                line = [Paragraph(markup(c), cell) for c in row]
                if _row_room(row) and not row[1]:
                    line[1] = Spacer(1, _row_room(row))  # a minimum height; the row still grows with a long label
                data.append(line)
            table = Table(data, colWidths=[width * s / 100 for s in column_shares(header)], repeatRows=1)
            table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#808080")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EDEDED")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(table)
            story.append(Spacer(1, 8))

    class NumberedCanvas(canvas.Canvas):
        """Writes "page (pages)" at the foot of every page, like the Word file."""

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._pages = []

        def showPage(self):
            self._pages.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._pages)
            for state in self._pages:
                self.__dict__.update(state)
                self.setFont(regular, 8.5)
                self.drawCentredString(A4[0] / 2, 1 * cm, f"{self._pageNumber} ({total})")
                super().showPage()
            super().save()

    out = md.with_suffix(".pdf")
    doc = SimpleDocTemplate(
        str(out), pagesize=A4, leftMargin=margin, rightMargin=margin, topMargin=margin, bottomMargin=margin,
        title=_title(blocks, md.stem), author="", creator="AVOT",
    )
    _write(out, lambda: doc.build(story, canvasmaker=NumberedCanvas))
    return out


def build_templates() -> None:
    for lang in ("fi", "en"):
        for md in sorted((ROOT / lang).glob("*.md")):
            print("built", to_docx(md).relative_to(ROOT))


def check() -> None:
    """Light consistency check between language versions and the Contract Card."""
    problems = []
    pairs = [
        ("fi/02-yleiset-toimitusehdot.md", "en/02-general-delivery-terms.md", "Y", 34, "fi/01-sopimuskortti.md", "en/01-contract-card.md"),
        ("fi/03-asiantuntijapalvelusopimus.md", "en/03-expert-services-agreement.md", "A", 29, "fi/01-sopimuskortti.md", "en/01-contract-card.md"),
        ("fi/04-henkilotietojen-kasittelyn-ehdot.md", "en/04-data-processing-terms.md", "H", 6, "fi/01-sopimuskortti.md", "en/01-contract-card.md"),
    ]
    for fi, en, letter, count, card_fi, card_en in pairs:
        expected = {f"{letter}{n}" for n in range(1, count + 1)}
        for terms, card in ((fi, card_fi), (en, card_en)):
            body = strip_usage_notes((ROOT / terms).read_text(encoding="utf-8"))
            in_terms = set(re.findall(rf"\(({letter}\d+)\)", body))
            in_card = set(re.findall(rf"^\| ({letter}\d+) \|", (ROOT / card).read_text(encoding="utf-8"), re.M))
            if in_terms != expected:
                problems.append(f"{terms}: references differ from {letter}1–{letter}{count}: {sorted(in_terms ^ expected)}")
            if in_card != expected:
                problems.append(f"{card}: rows differ from {letter}1–{letter}{count}: {sorted(in_card ^ expected)}")
        num = lambda p: re.findall(r"^(\d+\.\d+) ", strip_usage_notes((ROOT / p).read_text(encoding="utf-8")), re.M)
        n_fi, n_en = num(fi), num(en)
        # The English versions end with one extra clause (language precedence).
        if n_fi != [c for c in n_en if c in n_fi] or len(n_en) - len(n_fi) != 1:
            problems.append(f"{fi} / {en}: clause numbering differs beyond the English language clause")
    for lang in ("fi", "en"):
        for md in (ROOT / lang).glob("*.md"):
            if "{{" in md.read_text(encoding="utf-8"):
                problems.append(f"{md.relative_to(ROOT)}: unresolved placeholder")
    if problems:
        print("\n".join(problems))
        raise SystemExit(1)
    print("OK: references, card rows and clause numbering are consistent.")


def _contract_files(args):
    """The .md files to convert. They must exist and lie outside the protected folders.

    An argument may be a file, a folder (all .md files in it) or a pattern such as
    folder/*.md. Patterns are expanded here because not every shell expands them.
    """
    files = []
    for arg in args:
        path = Path(arg)
        if path.is_dir():
            found = sorted(path.glob("*.md"))
        elif any(c in path.name for c in "*?["):
            found = sorted(path.parent.glob(path.name))
        else:
            found = [path]
        if not found:
            raise SystemExit(f"No .md files found: {arg}")
        files.extend(found)
    for f in files:
        refuse_protected(f)
        if f.suffix.lower() != ".md" or not f.is_file():
            raise SystemExit(f"Not an existing .md file: {f}")
    return files


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    cmd = argv[1]
    if cmd == "build-templates":
        build_templates()
    elif cmd == "strip" and len([a for a in argv[2:] if a != "--force"]) == 2:
        force = "--force" in argv[2:]
        src, dst = (Path(a) for a in argv[2:] if a != "--force")
        refuse_protected(dst)
        if dst.exists() and not force:
            raise SystemExit(f"Refused: {dst} already exists. Choose another target or pass --force to replace it.")
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(strip_usage_notes(src.read_text(encoding="utf-8")), encoding="utf-8")
        print("wrote", dst)
    elif cmd == "docx" and len(argv) >= 3:
        for f in _contract_files(argv[2:]):
            print("built", to_docx(f))
    elif cmd == "pdf" and len(argv) >= 3:
        for f in _contract_files(argv[2:]):
            print("built", to_pdf(f))
    elif cmd == "pdf-check":
        version = reportlab_version()
        print(f"reportlab {version}" if version else "none")
    elif cmd == "check":
        check()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
