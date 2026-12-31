"""
agent.py
Customer support agent with multi-query parallel RAG retrieval.
"""

import os
import json
import warnings

from pathlib import Path
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import AIMessageChunk

from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver

from tools.retriever import retrieve_documents

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

warnings.filterwarnings("ignore")
load_dotenv()

memory = InMemorySaver()

system_prompt = Path("./system prompt/system_prompt.txt").read_text(encoding="utf-8")

llm = ChatGroq(
    model="openai/gpt-oss-120b", groq_api_key=os.getenv("GROQ_API_KEY"), temperature=0
)

# Separate LLM for generating search queries
query_llm = ChatGroq(
    model="openai/gpt-oss-20b", groq_api_key=os.getenv("GROQ_API_KEY"), temperature=0
)


# --------------------------------------------------
# 2. Generate multiple search queries
# --------------------------------------------------


def generate_search_queries(user_question: str) -> list[str]:

    prompt = f"""
You are a search query generation system for a banking
customer support knowledge base.

Your task is to identify all independent banking intents
in the user's message.

Generate one search query for each independent intent.

Rules:
1. Preserve the original meaning.
   Always write the queries in clear English, even if
   the user writes in Hindi or Hinglish. Keep words like
   debit or credit and product names, and mention HDFC Bank.
2. Make queries specific and suitable for vector search.
3. Include relevant product names and banking terms.
4. Do not generate duplicate queries.
5. If the message contains only one intent, generate
   only one query.
6. Do not answer the user's question.
7. Return ONLY a valid JSON array of strings.

Example:

User:
I lost my debit card and want to know the charges
for opening a savings account.

Output:
[
    "Procedure for reporting a lost or stolen debit card",
    "Savings account opening charges and fees"
]

User question:
{user_question}
"""

    response = query_llm.invoke(prompt)

    try:
        content = response.content

        # Handle models returning structured content
        if isinstance(content, list):
            content = "".join(
                item.get("text", "") if isinstance(item, dict) else str(item)
                for item in content
            )

        content = str(content).strip()

        # Handle JSON inside markdown fences
        if content.startswith("```"):  # START READING FROM HERE...
            content = content.replace("```json", "")
            content = content.replace("```", "").strip()

        queries = json.loads(content)

        if not isinstance(queries, list):
            raise ValueError("Expected a JSON array")

        queries = [q.strip() for q in queries if isinstance(q, str) and q.strip()]

        if not queries:
            return [user_question]

        return queries

    except (ValueError, TypeError, json.JSONDecodeError):
        print("Query generation failed. Using original query.")
        return [user_question]


# --------------------------------------------------
# 3. Search database for each query concurrently
# --------------------------------------------------


def parallel_retrieval(queries: list[str]) -> list[dict]:

    all_documents = []

    def search_single_query(query):

        print(f"\nSearching: {query}")

        documents = retrieve_documents(query, limit=15)

        return documents or []

    with ThreadPoolExecutor(max_workers=min(len(queries), 4)) as executor:
        futures = {
            executor.submit(search_single_query, query): query for query in queries
        }

        for future in as_completed(futures):
            query = futures[future]

            try:
                documents = future.result()

                for doc in documents:
                    doc = doc.copy()
                    doc["search_query"] = query

                    all_documents.append(doc)

            except Exception as e:
                print(f"Search failed for '{query}': {e}")

    return all_documents


# --------------------------------------------------
# 4. Merge and remove duplicate documents
# --------------------------------------------------
def merge_documents(documents: list[dict]) -> list[dict]:

    unique_documents = {}

    for doc in documents:
        # One document has many chunks, so de-duplicate by chunk
        chunk_id = doc.get("chunk_id")

        if not chunk_id:
            continue

        if chunk_id not in unique_documents:
            doc["search_queries"] = [doc.get("search_query")]

            unique_documents[chunk_id] = doc

        else:
            existing = unique_documents[chunk_id]

            # Preserve all queries that retrieved this document
            query = doc.get("search_query")

            if query and query not in existing["search_queries"]:
                existing["search_queries"].append(query)

            # Keep the highest reranking score
            if doc.get("rerank_score", float("-inf")) > existing.get(
                "rerank_score", float("-inf")
            ):
                existing["content"] = doc["content"]
                existing["title"] = doc["title"]
                existing["rerank_score"] = doc["rerank_score"]

    return list(unique_documents.values())


# --------------------------------------------------
# 5. Main RAG retrieval tool
# --------------------------------------------------


@tool
def search_bank_related_queries(question: str) -> str:
    """
    Retrieve verified banking information from the knowledge base.

    MUST be used whenever a customer message contains
    at least one banking-related question or issue.

    This includes mixed messages containing greetings,
    personal introductions, casual conversation AND banking
    questions.

    Pass a standalone question that someone new to the chat
    would understand. Replace words like "that", "it" or
    "this" with what they refer to in the conversation,
    including the product and the action. Keep every question
    the customer asked and add nothing else.

    Supports multiple independent banking intents:
    accounts, cards, payments, fees, loans, policies,
    transactions, fraud, disputes and bank updates.

    Automatically generates multiple search queries,
    performs parallel retrieval, reranks results,
    and merges duplicate documents.
    """

    print(f"\nTOOL INPUT: {question}")

    # Generate independent queries
    queries = generate_search_queries(question)

    print("\n--- GENERATED SEARCH QUERIES ---")

    for i, query in enumerate(queries, 1):
        print(f"{i}. {query}")

    # Search all queries concurrently
    documents = parallel_retrieval(queries)

    # Remove duplicates
    documents = merge_documents(documents)

    # Sort documents by reranking score
    documents.sort(key=lambda doc: doc.get("rerank_score", float("-inf")), reverse=True)

    if not documents:
        return "No relevant information found in the banking knowledge base."

    results = []

    for index, doc in enumerate(documents, 1):
        results.append(
            {
                "document_number": index,
                "document_id": doc.get("doc_id"),
                "title": doc.get("title"),
                "relevance_score": round(doc.get("rerank_score", 0), 4),
                "search_queries": doc.get("search_queries", []),
                "content": doc.get("content"),
            }
        )

    return json.dumps(
        {"total_documents": len(results), "documents": results},
        indent=2,
        ensure_ascii=False,
    )


# --------------------------------------------------
# 6. Create LangGraph agent
# --------------------------------------------------

agent = create_react_agent(
    llm, tools=[search_bank_related_queries], prompt=system_prompt, checkpointer=memory
)

# --------------------------------------------------
# 7. Chat function
# --------------------------------------------------


def chat(user_message: str, thread_id: str = "customer_1") -> str:

    config = {"configurable": {"thread_id": thread_id}}

    result = agent.invoke({"messages": [("user", user_message)]}, config=config)

    return result["messages"][-1].content


def stream_chat(user_message: str, thread_id: str = "customer_1") -> Iterator[str]:
    """Yield the agent's reply piece by piece as the model writes it."""

    config = {"configurable": {"thread_id": thread_id}}

    last_message_id = None

    for chunk, metadata in agent.stream(
        {"messages": [("user", user_message)]},
        config=config,
        stream_mode="messages",
    ):
        # Only the main agent's words. This skips the tool results and the
        # search-query LLM, which runs inside the "tools" node.
        if metadata.get("langgraph_node") != "agent":
            continue

        if not isinstance(chunk, AIMessageChunk):
            continue

        # Tool-call chunks have empty content
        if not isinstance(chunk.content, str) or not chunk.content:
            continue

        # Keep text from separate model turns apart
        if last_message_id and chunk.id != last_message_id:
            yield "\n\n"

        last_message_id = chunk.id

        yield chunk.content


# --------------------------------------------------
# 8. Run agent
# --------------------------------------------------

# if __name__ == "__main__":

#     print("Banking Customer Support Agent Started")

#     while True:

#         user_input = input("\nYou: ").strip()

#         if user_input.lower() in ["exit", "quit"]:
#             break

#         if not user_input:
#             continue

#         try:
#             response = chat(user_input)

#             print("\nAgent:", response)

#         except Exception as e:
#             print("\nError:", e)
