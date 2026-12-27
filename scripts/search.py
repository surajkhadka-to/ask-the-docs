# Search the ChromaDB index for any question.
# Run it from the project folder:   python scripts/search.py "your question here"
import sys
import chromadb

# 1. Get the question you typed after the script name
if len(sys.argv) < 2:
    print('Usage: python scripts/search.py "your question"')
    sys.exit()
question = sys.argv[1]

# 2. Open the database that build_index.py made
collection = chromadb.PersistentClient(path="chroma_db").get_collection("docs")

# 3. Find the 3 chunks closest in meaning to the question
results = collection.query(query_texts=[question], n_results=3)

# 4. Print each one with its file, page, source link and a preview of the text
print(f"Question: {question}\n")
for text, meta, distance in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
    page = f" (page {meta['page']})" if "page" in meta else ""
    print(f"--- {meta['file']}{page} · distance {distance:.2f}")
    print(f"Source: {meta['source']} · Fetched: {meta['fetched']}")
    print(text[:500] + "...\n")