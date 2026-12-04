#!/usr/bin/env python3
"""Build an ATS-friendly one-column CV (DOCX + PDF) from simple markdown.
Usage: build_cv.py <cv.md> <out_basename>   e.g. build_cv.py cv/x.md cv/Your_Name_SRE_CV
Markdown: '# NAME', next line = headline, next line = contact line, '## SECTION', '### Title | Company, City | Mon YYYY - Mon YYYY', '- bullet', '**Label:** text'."""
import re, subprocess, sys, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def border_bottom(p):
    pPr = p._p.get_or_add_pPr(); b = OxmlElement("w:pBdr"); e = OxmlElement("w:bottom")
    for k,v in (("w:val","single"),("w:sz","6"),("w:space","1"),("w:color","444444")): e.set(qn(k), v)
    b.append(e); pPr.append(b)

def add_runs(p, text, size=10.5, bold=False):
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if not part: continue
        r = p.add_run(part[2:-2] if part.startswith("**") else part)
        r.bold = bold or part.startswith("**"); r.font.size = Pt(size)

def main(md, out):
    lines = open(md, encoding="utf-8").read().splitlines()
    d = Document()
    for s in d.sections:
        # Irish/EU applications use A4; the python-docx default is US Letter.
        s.page_width = Cm(21.0); s.page_height = Cm(29.7)
        s.top_margin = s.bottom_margin = Cm(1.5); s.left_margin = s.right_margin = Cm(1.8)
    # Arial, not Calibri: Calibri is absent on this box, so LibreOffice was
    # substituting a much wider font and the PDF page count did not match what
    # Word shows. Arial maps to metric-compatible Liberation Sans here.
    st = d.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    pf = st.paragraph_format; pf.space_after = Pt(1); pf.space_before = Pt(0); pf.line_spacing = 1.0
    width = d.sections[0].page_width - d.sections[0].left_margin - d.sections[0].right_margin
    i = 0; header_done = 0; gap = False
    while i < len(lines):
        l = lines[i].rstrip(); i += 1
        if not l.strip():
            gap = True; continue
        if l.startswith("# "):
            p = d.add_paragraph(); r = p.add_run(l[2:].strip()); r.bold = True; r.font.size = Pt(18); header_done = 1; continue
        if header_done in (1, 2) and not l.startswith("#"):
            p = d.add_paragraph(); add_runs(p, l.strip(), size=11 if header_done == 1 else 10, bold=(header_done == 1))
            header_done = 2 if header_done == 1 else 3; continue
        if l.startswith("## "):
            p = d.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2)
            r = p.add_run(l[3:].strip().upper()); r.bold = True; r.font.size = Pt(11.5); r.font.color.rgb = RGBColor(0x22,0x22,0x22)
            border_bottom(p); continue
        if l.startswith("### "):
            parts = [x.strip() for x in l[4:].split("|")]
            p = d.add_paragraph(); p.paragraph_format.space_before = Pt(3)
            # A right tab stop exactly at the text width makes Word wrap the date
            # onto its own line; back it off a hair so title and date share a line.
            p.paragraph_format.tab_stops.add_tab_stop(width - Cm(0.05), WD_TAB_ALIGNMENT.RIGHT)
            r = p.add_run(parts[0]); r.bold = True; r.font.size = Pt(10.5)
            if len(parts) > 2:
                p.add_run(" | " + parts[1]).font.size = Pt(10.5); p.add_run("\t" + parts[2]).font.size = Pt(10.5)
            elif len(parts) == 2:
                p.add_run("\t" + parts[1]).font.size = Pt(10.5)
            continue
        if l.lstrip().startswith(("- ", "* ")):
            # Plain bullet character, not Word's Symbol-font list style: the
            # List Bullet style embeds U+F0B7, which ATS parsers read as junk.
            p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            add_runs(p, "\u2022  " + l.lstrip()[2:].strip())
            p.paragraph_format.space_after = Pt(1); continue
        p = d.add_paragraph(); add_runs(p, l.strip())
        if gap: p.paragraph_format.space_before = Pt(8)
        gap = False
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    d.save(out + ".docx")
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", os.path.dirname(out) or ".", out + ".docx"],
                   capture_output=True, timeout=120, env=dict(os.environ, HOME="/tmp"))
    pages = subprocess.run(["pdfinfo", out + ".pdf"], capture_output=True, text=True).stdout
    m = re.search(r"Pages:\s+(\d+)", pages)
    print(f"built {out}.docx and {out}.pdf ({m.group(1) if m else '?'} page(s))")

if __name__ == "__main__":
    if len(sys.argv) < 3: print(__doc__); sys.exit(2)
    main(sys.argv[1], sys.argv[2])
