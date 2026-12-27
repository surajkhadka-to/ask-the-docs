# Turns the PDFs in Docs/ into text files the retriever can search.
# Run it from the project folder:   python scripts/pdf_to_text.py
from datetime import date
from pathlib import Path
from pypdf import PdfReader

DOCS = Path("Docs")
OUT = DOCS / "pdf-text"
OUT.mkdir(exist_ok=True)

# The official canada.ca page for each PDF, so answers can cite a real link.
# (A lookup table: PDF file name -> web page.)
SOURCES = {
    "RRSP.pdf": "https://www.canada.ca/en/revenue-agency/services/forms-publications/publications/t4040.html",
    "credit card.pdf": "https://www.canada.ca/en/financial-consumer-agency/services/financial-basics.html",
}

for pdf in DOCS.glob("*.pdf"):
    reader = PdfReader(pdf)
    fetched = date.fromtimestamp(pdf.stat().st_mtime)
    source = SOURCES.get(pdf.name, pdf.as_posix())   # use the file path if no link is listed

    parts = [f"# {pdf.stem}", f"Source: {source} · Fetched: {fetched}", ""]
    for number, page in enumerate(reader.pages, start=1):
        parts.append(f"--- Page {number} ---")
        parts.append(page.extract_text() or "")

    out_file = OUT / (pdf.stem.lower().replace(" ", "-") + ".md")
    out_file.write_text("\n".join(parts), encoding="utf-8")
    print(f"{pdf.name}: {len(reader.pages)} pages -> {out_file}")