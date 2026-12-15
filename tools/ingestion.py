
import re
import os

from pathlib import Path
from dotenv import load_dotenv

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg.types.json import Jsonb

from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

KB_PATH = (
    BASE_DIR
    / "RAG_data"
    / "nivara_demo_bank_rag_knowledge_base.txt"
)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

DATABASE_URL = os.getenv("SUPABASE_DB_URL")

BATCH_SIZE = 100


# --------------------------------------------------
# 2. Load knowledge base documents
# --------------------------------------------------

def load_documents():

    text = KB_PATH.read_text(encoding="utf-8")

    blocks = re.findall(
        r"\[DOCUMENT\](.*?)END_DOCUMENT",
        text,
        re.DOTALL
    )

    documents = []

    for block in blocks:

        metadata = {}

        # Extract metadata
        header = block.split("CONTENT:")[0]

        for line in header.strip().splitlines():

            if ":" in line:

                key, value = line.split(":", 1)

                metadata[key.strip()] = value.strip()

        # Extract actual document content
        content_match = re.search(
            r"CONTENT:\s*(.*)",
            block,
            re.DOTALL
        )

        if not content_match:
            continue

        content = content_match.group(1).strip()

        metadata["content"] = content

        if not metadata.get("doc_id"):
            print("Skipping document without doc_id")
            continue

        documents.append(metadata)

    return documents


# --------------------------------------------------
# 3. Generate embeddings
# --------------------------------------------------

def generate_embeddings(documents, model):

    texts = []

    for doc in documents:

        embedding_text = f"""
        Title: {doc.get('title', '')}
        Category: {doc.get('category', '')}
        Keywords: {doc.get('keywords', '')}
        Content: {doc['content']}
        """

        texts.append(embedding_text)

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=32,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings


# --------------------------------------------------
# 4. Upload documents to Supabase
# --------------------------------------------------

def upload_to_supabase(documents, embeddings):

    print("Connecting to Supabase...")

    with psycopg.connect(
        DATABASE_URL,
        options="-c search_path=public,extensions"
    ) as conn:

        # Register pgvector
        register_vector(conn)

        print("Connected to Supabase!")

        for start in range(0, len(documents), BATCH_SIZE):

            batch_docs = documents[start:start + BATCH_SIZE]

            batch_embeddings = embeddings[
                start:start + BATCH_SIZE
            ]

            rows = []

            for doc, embedding in zip(
                batch_docs,
                batch_embeddings
            ):

                # Preserve remaining metadata
                metadata = {
                    key: value
                    for key, value in doc.items()
                    if key != "content"
                }

                rows.append((
                    doc["doc_id"],
                    doc.get("title", ""),
                    doc.get("category", ""),
                    doc.get("keywords", ""),
                    doc["content"],
                    Jsonb(metadata),
                    Vector(embedding.tolist())
                ))

            # Insert or update documents
            with conn.cursor() as cursor:

                cursor.executemany(
                    """
                    INSERT INTO bank_knowledge (
                        doc_id,
                        title,
                        category,
                        keywords,
                        content,
                        metadata,
                        embedding
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)

                    ON CONFLICT (doc_id)
                    DO UPDATE SET

                        title = EXCLUDED.title,
                        category = EXCLUDED.category,
                        keywords = EXCLUDED.keywords,
                        content = EXCLUDED.content,
                        metadata = EXCLUDED.metadata,
                        embedding = EXCLUDED.embedding
                    """,
                    rows
                )

            print(
                f"Uploaded: {min(start + BATCH_SIZE, len(documents))}"
                f"/{len(documents)}"
            )

    print("\nSuccessfully uploaded all documents to Supabase!")


# --------------------------------------------------
# 5. Main
# --------------------------------------------------

def main():

    if not DATABASE_URL:
        raise ValueError(
            "SUPABASE_DB_URL missing in .env"
        )

    print("Loading knowledge base...")

    documents = load_documents()

    print(f"Loaded {len(documents)} documents.")

    if not documents:
        print("No documents found.")
        return

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    embeddings = generate_embeddings(
        documents,
        model
    )

    print("Embeddings generated successfully.")

    upload_to_supabase(
        documents,
        embeddings
    )


# --------------------------------------------------
# 6. Run ingestion
# --------------------------------------------------

if __name__ == "__main__":

    main()
