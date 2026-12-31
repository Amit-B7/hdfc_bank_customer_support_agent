"""
agent.py
Customer support agent with multi-query parallel RAG retrieval.
"""

import os
import json
import logging
import re
import warnings

from pathlib import Path
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import AIMessageChunk, HumanMessage, ToolMessage

from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver

from tools.retriever import retrieve_documents

import uuid
from groq import APIError

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

warnings.filterwarnings("ignore")

# Print Groq's retry messages, so rate-limit waits show in the terminal
logging.basicConfig(level=logging.WARNING)
logging.getLogger("groq").setLevel(logging.INFO)
load_dotenv()

memory = InMemorySaver()

system_prompt = Path("./system prompt/system_prompt.txt").read_text(encoding="utf-8")

llm = ChatGroq(
    model="openai/gpt-oss-120b", groq_api_key=os.getenv("GROQ_API_KEY"), temperature=0,
    max_retries=6,  # wait out rate limits instead of failing the reply
)

# --------------------------------------------------
# 2. Clean the search queries written by the agent LLM
# --------------------------------------------------


def clean_queries(queries: list[str]) -> list[str]:
    """Drop blank and repeated queries, keeping the order."""

    return list(dict.fromkeys(q.strip() for q in queries if q.strip()))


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


# Sample customer phrasings stored inside FAQ chunks
CALLER_PHRASINGS = re.compile(r"Callers say:\n(?:- .+\n?)+\s*")


@tool
def search_bank_related_queries(queries: list[str]) -> str:
    """
    Retrieve verified banking information from the knowledge base.

    MUST be used whenever a customer message contains
    at least one banking-related question or issue.

    This includes mixed messages containing greetings,
    personal introductions, casual conversation AND banking
    questions.

    Supports multiple independent banking intents:
    accounts, cards, payments, fees, loans, policies,
    transactions, fraud, disputes and bank updates.

    Args:
        queries: One search query for each independent banking
            intent in the customer's message. Cover every intent.
            Every question about HDFC Bank counts, including
            jobs and hiring, even if the knowledge base may not
            cover it.
            If there is only one intent, give only one query.
            No duplicates.

            Each query must be standalone: replace words like
            "that", "it" or "this" with what they refer to in
            the conversation, including the product and action.
            Preserve the meaning and add nothing else.

            Always write in clear English, even if the customer
            writes in Hindi or Hinglish. Make each query specific
            and suitable for vector search. Keep words like
            debit or credit and product names, and mention
            HDFC Bank.

            Example: "I lost my debit card and want to know the
            charges for opening a savings account" becomes
            ["HDFC Bank procedure for reporting a lost or stolen
            debit card", "HDFC Bank savings account opening
            charges and fees"]
    """

    queries = clean_queries(queries)

    if not queries:
        return "No search query was given. Call the tool again with one."

    print("\n--- SEARCH QUERIES ---")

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

    # Plain text keeps the prompt small. Each chunk already starts with
    # its title and section, and the list is in reranked order.
    # "Callers say" lines only help search and reranking, which are done
    # by now, so the LLM does not need them.
    return "\n\n---\n\n".join(
        CALLER_PHRASINGS.sub("", doc["content"]) for doc in documents
    )


# --------------------------------------------------
# 6. Create LangGraph agent
# --------------------------------------------------

MAX_TURNS = 6  # customer messages the LLM sees, including the current one


def trim_history(state):
    """Shrink what the LLM reads. The saved conversation is not changed."""

    messages = state["messages"]
    turns = [i for i, m in enumerate(messages) if isinstance(m, HumanMessage)]

    first = turns[-MAX_TURNS] if len(turns) > MAX_TURNS else 0
    current = turns[-1] if turns else 0

    return {
        "llm_input_messages": [
            m.model_copy(update={"content": "[old search result removed]"})
            if isinstance(m, ToolMessage) and i < current
            else m
            for i, m in enumerate(messages)
            if i >= first
        ]
    }


agent = create_react_agent(
    llm,
    tools=[search_bank_related_queries],
    prompt=system_prompt,
    checkpointer=memory,
    pre_model_hook=trim_history,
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

    # Same id on every attempt, so a retry doesn't save the message twice
    message = HumanMessage(content=user_message, id=str(uuid.uuid4()))

    for attempt in range(1, 4):
        last_message_id = None

        try:
            for chunk, metadata in agent.stream(
                {"messages": [message]}, config=config, stream_mode="messages"
            ):
                if metadata.get("langgraph_node") != "agent":
                    continue
                if not isinstance(chunk, AIMessageChunk):
                    continue
                if not isinstance(chunk.content, str) or not chunk.content:
                    continue

                if last_message_id and chunk.id != last_message_id:
                    yield "\n\n"

                last_message_id = chunk.id
                yield chunk.content

            return

        except APIError as e:
            # Don't retry other errors, or a reply the user has partly seen
            if "tool call" not in str(e).lower() or last_message_id or attempt == 3:
                raise

            logging.warning("Bad tool call from model, retrying (attempt %s)", attempt)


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
