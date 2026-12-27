# Ask the Docs

A RAG assistant that answers questions about Canadian personal finance
(TFSA, RRSP, FHSA, credit cards, mortgages) using ONLY official public
documents from canada.ca.

## Answer rules (most important)
- Answer ONLY from the files in `Docs/`. Never use outside knowledge.
- Every answer must cite its source: the file name and the `source:` link.
- If the documents don't contain the answer, say:
  "I don't know — that isn't covered in my documents."
- No financial advice. Explain the rules; never recommend what someone should
  buy, invest in or choose. If asked, say it's outside the project's scope.
- If documents disagree or may be out of date (e.g. yearly limits), say so and
  give the `fetched:` date of the file.
- End every answer with:
  "Not affiliated with the Government of Canada. Not financial advice."

## Documents
- `Docs/RRSP.pdf` — CRA guide T4040 (RRSPs and other registered plans)
- `Docs/credit card.pdf` — FCAC Financial Basics participant handbook
- `Docs/pdf-text/*.md` — searchable text copies of the two PDFs, made by
  `scripts/pdf_to_text.py`. Line 2 has the canada.ca source link and fetched date;
  pages are marked "--- Page N ---".
- `Docs/web/<topic>/*.md` — canada.ca pages collected by `scripts/fetch_canada.py`
  Topics: tfsa, fhsa, credit-cards, mortgages.
  Each file starts with: title, source, topic, page_modified, fetched.
- `Docs/web/manifest.json` — list of all collected pages.

## Search index (ChromaDB)
- `scripts/build_index.py` cuts all documents into chunks and saves them in `chroma_db/`.
- `scripts/search.py "question"` finds the 3 chunks closest in meaning.
  The retriever runs it first, with grep as a backup.
- Whenever anything in `Docs/` changes, rerun `python scripts/build_index.py`.

## Collecting documents
- canada.ca only (CRA and FCAC). No bank sites, blogs or forums.
- Personal, non-commercial use: keep text accurate and always keep the source link.
- Be polite: small number of pages, pause between requests, download once.
- Never auto-download from `/content/dam/cra-arc/formspubs/` (blocked in robots.txt).

## Testing
- `/eval` runs every question in `eval/questions.md`, saves `eval/results-YYYY-MM-DD.md`
  and adds a row to `eval/history.md`.
- `python scripts/plot_accuracy.py` redraws the chart `eval/accuracy.png` from the history.
