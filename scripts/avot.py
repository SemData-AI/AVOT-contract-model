#!/usr/bin/env python3
"""AVOT helper script. Needs Python 3.8+ and, for Word output, pandoc (https://pandoc.org).

Usage:
  python scripts/avot.py build-templates          rebuild fi/*.docx and en/*.docx from the .md files
  python scripts/avot.py strip <in.md> <out.md>   copy a template without its removable usage notes
  python scripts/avot.py docx <file.md> [...]     convert the given .md files to .docx next to them
  python scripts/avot.py check                    check that the templates are consistent
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKERS = {
    "fi": ("## Käyttöohje", "**Poistettava osio päättyy.**"),
    "en": ("## Usage notes", "**Removable section ends.**"),
}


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


def to_docx(md: Path) -> Path:
    if shutil.which("pandoc") is None:
        raise SystemExit("pandoc was not found. Install it from https://pandoc.org/installing.html")
    out = md.with_suffix(".docx")
    subprocess.run(
        ["pandoc", str(md), "-f", "gfm", "-t", "docx", "-o", str(out),
         "--reference-doc", str(ROOT / "scripts" / "reference.docx")],
        check=True,
    )
    _full_width_tables(out)
    return out


def _full_width_tables(docx: Path) -> None:
    """Make every table span the page width so the forms are easy to fill in."""
    import zipfile

    tmp = docx.with_suffix(".tmp")
    with zipfile.ZipFile(docx) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                xml = data.decode("utf-8")
                xml = re.sub(r"<w:tblW [^>]*/>", '<w:tblW w:type="pct" w:w="5000"/>', xml)
                xml = re.sub(r"<w:tbl>.*?</w:tbl>", _set_column_widths, xml, flags=re.S)
                data = xml.encode("utf-8")
            zout.writestr(item, data)
    tmp.replace(docx)


# Column shares (fiftieths of a percent, total 5000) for the value tables,
# chosen by number of columns when the first header cell is a reference column.
_WIDTHS = {5: [400, 1800, 600, 1100, 1100], 4: [400, 2200, 1100, 1300]}


def _set_column_widths(match):
    tbl = match.group(0)
    first_cell = re.search(r"<w:t [^>]*>([^<]*)</w:t>", tbl)
    cols = len(re.findall(r"<w:gridCol ", tbl))
    if not first_cell or first_cell.group(1) not in ("Viite", "Ref") or cols not in _WIDTHS:
        return tbl
    widths = _WIDTHS[cols]

    def row(m):
        cells = iter(widths)
        return re.sub(r"<w:tcPr ?/>", lambda _: f'<w:tcPr><w:tcW w:type="pct" w:w="{next(cells)}"/></w:tcPr>', m.group(0))

    tbl = re.sub(r"<w:tr>.*?</w:tr>", row, tbl, flags=re.S)
    grid = "".join(f'<w:gridCol w:w="{int(w * 1.9)}"/>' for w in widths)
    return re.sub(r"<w:tblGrid>.*?</w:tblGrid>", f"<w:tblGrid>{grid}</w:tblGrid>", tbl, flags=re.S)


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


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    cmd = argv[1]
    if cmd == "build-templates":
        build_templates()
    elif cmd == "strip" and len(argv) == 4:
        src, dst = Path(argv[2]), Path(argv[3])
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(strip_usage_notes(src.read_text(encoding="utf-8")), encoding="utf-8")
        print("wrote", dst)
    elif cmd == "docx" and len(argv) >= 3:
        for f in argv[2:]:
            print("built", to_docx(Path(f)))
    elif cmd == "check":
        check()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
