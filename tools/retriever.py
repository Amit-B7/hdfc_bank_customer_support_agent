
import os

from pathlib import Path
from dotenv import load_dotenv

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

from sentence_transformers import SentenceTransformer, CrossEncoder


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

load_dotenv()

DATABASE_URL = os.getenv("SUPABASE_DB_URL")

TABLE_NAME = "bank_knowledge"

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


# --------------------------------------------------
# 2. Load embedding model
# --------------------------------------------------

print("Loading embedding model...")

model = SentenceTransformer(MODEL_NAME)


# --------------------------------------------------
# 3. Load reranker
# --------------------------------------------------

print("Loading reranker...")

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


# --------------------------------------------------
# 4. Retrieval function
# --------------------------------------------------

def retrieve_documents(question: str, limit: int = 3):

    # 1. Generate query embedding

    query_vector = model.encode(
        question,
        normalize_embeddings=True
    ).tolist()


    # 2. Connect to Supabase

    with psycopg.connect(
        DATABASE_URL,
        options="-c search_path=public,extensions"
    ) as conn:

        register_vector(conn)

        # 3. Retrieve similar documents using pgvector

        with conn.cursor() as cursor:

            cursor.execute(
                f"""
                SELECT
                    doc_id,
                    title,
                    content,
                    1 - (embedding <=> %s) AS similarity_score

                FROM {TABLE_NAME}

                ORDER BY embedding <=> %s

                LIMIT %s
                """,
                (
                    Vector(query_vector),
                    Vector(query_vector),
                    limit
                )
            )

            results = cursor.fetchall()


    # 4. Extract retrieved documents

    retrieved_docs = []

    for result in results:

        retrieved_docs.append({

            "doc_id": result[0],

            "title": result[1],

            "content": result[2],

            "qdrant_score": float(result[3])

        })


    # Stop if no documents were retrieved

    if not retrieved_docs:
        return []


    # 5. Prepare question-document pairs

    pairs = [
        (question, doc["content"])
        for doc in retrieved_docs
    ]


    # 6. Calculate reranking scores

    rerank_scores = reranker.predict(pairs)


    # 7. Attach reranking scores

    for doc, score in zip(retrieved_docs, rerank_scores):

        doc["rerank_score"] = float(score)


    # 8. Sort by reranking score

    reranked_docs = sorted(
        retrieved_docs,
        key=lambda x: x["rerank_score"],
        reverse=True
    )


    return reranked_docs


# --------------------------------------------------
# 5. Test retrieval
# --------------------------------------------------

# if __name__ == "__main__":

#     if not DATABASE_URL:
#         raise ValueError("SUPABASE_DB_URL missing in .env")


#     question = "My debit card has been stolen. What should I do?"

#     print("\nCustomer question:", question)


#     documents = retrieve_documents(
#         question,
#         limit=3
#     )


#     print("\nRetrieved documents:\n")


#     for doc in documents:

#         print("Document:", doc["doc_id"])

#         print("Title:", doc["title"])

#         print(
#             "Rerank score:",
#             round(doc["rerank_score"], 4)
#         )

#         print(
#             "Retrieved score:",
#             round(doc["qdrant_score"], 4)
#         )

#         print("Content:", doc["content"])

#         print("-" * 60)


#     print("\nRetrieval completed successfully.")
