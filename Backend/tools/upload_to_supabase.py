"""Embed chunks.jsonl and sync it to Supabase. Safe to re-run.
pip install supabase sentence-transformers python-dotenv
.env: SUPABASE_URL=...  SUPABASE_SECRET_KEY=...
"""
import hashlib, json, os, sys
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from supabase import create_client

load_dotenv()
TABLE, BATCH = "hdfc_chunks", 100
db = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SECRET_KEY"])

with open(sys.argv[1] if len(sys.argv) > 1 else "chunks.jsonl", encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f if line.strip()]
if not chunks:
    sys.exit("chunks.jsonl is empty, nothing changed")

def embed(model, text):
    """Embed long text in parts and average them. E5 needs the "passage: " prefix."""
    head, words = " ".join(text.split("\n")[:2]), text.split()
    parts = [text] if len(words) <= 140 else [
        head + " " + " ".join(words[i:i + 120]) for i in range(0, len(words), 100)]
    v = model.encode(["passage: " + p for p in parts], normalize_embeddings=True).mean(axis=0)
    return (v / np.linalg.norm(v)).tolist()

rows = {}
for c in chunks:
    row = {
        "chunk_id": c["chunk_id"], "doc_id": c["doc_id"], "category": c["category"],
        "section_type": c["section_type"], "content": c["text"],
        "spoken_answer": c.get("spoken_answer"),
        "metadata": {k: c.get(k) for k in ("title", "product", "section", "source_urls",
                     "last_verified", "status", "has_unverified_fact")},
    }
    row["content_hash"] = hashlib.sha256(("intfloat/multilingual-e5-small" + json.dumps(row, sort_keys=True)).encode()).hexdigest()
    rows[c["chunk_id"]] = row

existing, start = {}, 0
while True:  # Supabase returns at most 1000 rows per request
    page = (db.table(TABLE).select("chunk_id,content_hash").order("chunk_id")
            .range(start, start + 999).execute().data)
    existing.update({r["chunk_id"]: r["content_hash"] for r in page})
    if len(page) < 1000:
        break
    start += 1000

todo = [r for r in rows.values() if existing.get(r["chunk_id"]) != r["content_hash"]]
stale = [i for i in existing if i not in rows]
print(f"{len(rows)} chunks | {len(todo)} to upload | {len(stale)} to delete")

if todo:
    model = SentenceTransformer("intfloat/multilingual-e5-small")
    for i in range(0, len(todo), BATCH):
        batch = todo[i:i + BATCH]
        for r in batch:
            r["embedding"] = embed(model, r["content"])
        db.table(TABLE).upsert(batch).execute()
        print(f"uploaded {i + len(batch)}/{len(todo)}")

for i in range(0, len(stale), BATCH):
    db.table(TABLE).delete().in_("chunk_id", stale[i:i + BATCH]).execute()
print("done")