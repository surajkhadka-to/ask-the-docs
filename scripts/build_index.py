# Step 6a: build a search index of all documents using embeddings + ChromaDB.
# Run it from the project folder:   python scripts/build_index.py
from pathlib import Path
import chromadb

DOCS = Path("Docs")
DB_FOLDER = "chroma_db"   # ChromaDB saves its data in this folder
CHUNK_WORDS = 200         # how many words go in one chunk
OVERLAP = 40              # words shared by neighbouring chunks, so no sentence gets lost at a cut


def split_into_chunks(text):
    """Cut a long text into pieces of about CHUNK_WORDS words."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + CHUNK_WORDS]))
        start += CHUNK_WORDS - OVERLAP
    return chunks


def read_web_page(path):
    """Web pages start with a header (title, source, fetched...) between two '---' lines."""
    text = path.read_text(encoding="utf-8")
    _, header, body = text.split("---", 2)
    info = {}
    for line in header.strip().splitlines():
        key, value = line.split(":", 1)
        info[key.strip()] = value.strip().strip('"')
    return info, body


def read_pdf_text(path):
    """PDF text copies have a 'Source: ... · Fetched: ...' line and '--- Page N ---' markers."""
    text = path.read_text(encoding="utf-8")
    second_line = text.splitlines()[1]
    source = second_line.split("·")[0].replace("Source:", "").strip()
    fetched = second_line.split("Fetched:")[1].strip()
    pages = []
    for part in text.split("--- Page ")[1:]:
        number, page_text = part.split(" ---", 1)
        pages.append((int(number), page_text))
    return source, fetched, pages


# --- 1. Collect all chunks ---
ids, texts, metadatas = [], [], []

for path in sorted(DOCS.glob("web/*/*.md")):
    info, body = read_web_page(path)
    for n, chunk in enumerate(split_into_chunks(body)):
        ids.append(f"{path.as_posix()}#{n}")
        texts.append(chunk)
        metadatas.append({
            "file": path.as_posix(),
            "source": info.get("source", ""),
            "fetched": info.get("fetched", ""),
        })

for path in sorted(DOCS.glob("pdf-text/*.md")):
    source, fetched, pages = read_pdf_text(path)
    for page_number, page_text in pages:
        for n, chunk in enumerate(split_into_chunks(page_text)):
            ids.append(f"{path.as_posix()}#p{page_number}-{n}")
            texts.append(chunk)
            metadatas.append({
                "file": path.as_posix(),
                "source": source,
                "fetched": fetched,
                "page": page_number,
            })

print(f"Collected {len(texts)} chunks.")

# --- 2. Store them in ChromaDB (it makes the embeddings for us) ---
client = chromadb.PersistentClient(path=DB_FOLDER)
try:
    client.delete_collection("docs")   # start fresh so the index matches the files
except Exception:
    pass                               # first run: nothing to delete yet
collection = client.create_collection("docs")

print("Making embeddings... (the first run downloads the model, please wait)")
collection.add(ids=ids, documents=texts, metadatas=metadatas)
print(f"Saved {collection.count()} chunks in '{DB_FOLDER}/'.")

# --- 3. Quick test search ---
question = "What happens if I over-contribute to my TFSA?"
results = collection.query(query_texts=[question], n_results=3)
print(f"\nTest question: {question}")
for meta, distance in zip(results["metadatas"][0], results["distances"][0]):
    page = f" (page {meta['page']})" if "page" in meta else ""
    print(f"  {distance:.2f}  {meta['file']}{page}")