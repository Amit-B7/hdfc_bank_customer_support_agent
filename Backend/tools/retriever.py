import os

from dotenv import load_dotenv

from psycopg_pool import ConnectionPool

from pgvector import Vector
from pgvector.psycopg import register_vector

from sentence_transformers import SentenceTransformer, CrossEncoder


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

load_dotenv()

DATABASE_URL = os.getenv("SUPABASE_DB_URL")

# Must match the model used by upload_to_supabase.py
MODEL_NAME = "intfloat/multilingual-e5-small"

# --------------------------------------------------
# 2. Create connection pool
# --------------------------------------------------

connection_pool = ConnectionPool(
    conninfo=DATABASE_URL,
    min_size=4,
    max_size=10,
    kwargs={"options": "-c search_path=public,extensions"},
    configure=register_vector,
    open=True,
)

print("Database connection pool initialized.")


# --------------------------------------------------
# 3. Load embedding model and reranker
# --------------------------------------------------

print("Loading embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("Loading reranker...")

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


# --------------------------------------------------
# 4. Retrieval function
# --------------------------------------------------


def retrieve_documents(question: str, limit: int = 15, top_k: int = 5):

    # E5 models need the "query: " prefix
    query_vector = model.encode(
        "query: " + question, normalize_embeddings=True
    ).tolist()

    # Hybrid search (vector + keyword) on the HDFC knowledge base
    with connection_pool.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT chunk_id, doc_id, content, metadata, score
                FROM match_hdfc_chunks(%s, %s, %s)
                """,
                (Vector(query_vector), question, limit),
            )
            results = cursor.fetchall()

    retrieved_docs = [
        {
            "chunk_id": chunk_id,
            "doc_id": doc_id,
            "title": f"{metadata.get('title', '')} | {metadata.get('section', '')}",
            "content": content,
            "hybrid_score": float(score),
        }
        for chunk_id, doc_id, content, metadata, score in results
    ]

    if not retrieved_docs:
        return []

    # Rerank against the (English) search query
    rerank_scores = reranker.predict(
        [(question, doc["content"]) for doc in retrieved_docs]
    )

    for doc, score in zip(retrieved_docs, rerank_scores):
        doc["rerank_score"] = float(score)

    retrieved_docs.sort(key=lambda d: d["rerank_score"], reverse=True)

    return retrieved_docs[:top_k]
