"""Check that the right document shows up in the top 5. Run from the KB folder."""
import json, os, random, sys
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from supabase import create_client

load_dotenv()
db = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SECRET_KEY"])
model = SentenceTransformer("intfloat/multilingual-e5-small")

total = hits = 0
by_lang = {}
by_action = {}
with open("eval_questions.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f if line.strip()]
questions = [q for q in questions if q.get("expected_source_id")]
if len(sys.argv) > 1:  # quick run: python eval_retrieval.py 100
    random.seed(1)  # same sample every run, so scores can be compared
    questions = random.sample(questions, min(int(sys.argv[1]), len(questions)))

for i, q in enumerate(questions, 1):
    if i % 20 == 0:
        print(f"... {i}/{len(questions)}, hit@5 so far {hits}/{total}", flush=True)
    res = db.rpc("match_hdfc_chunks", {
        "query_embedding": model.encode("query: " + q["question"], normalize_embeddings=True).tolist(),
        "query_text": q["question"], "match_count": 10}).execute().data
    found = [r["doc_id"] for r in res]
    total += 1
    ok = q["expected_source_id"] in found
    hits += ok
    h, n = by_lang.get(q["language"], (0, 0))
    by_lang[q["language"]] = (h + ok, n + 1)
    h, n = by_action.get(q["expected_action"], (0, 0))
    by_action[q["expected_action"]] = (h + ok, n + 1)
    if not ok:
        print(f"MISS {q['id']}: {q['question']}\n     want {q['expected_source_id']}, got {found}")
print(f"hit@5: {hits}/{total}")
for lang, (h, n) in [*by_lang.items(), *by_action.items()]:
    print(f"  {lang}: {h}/{n}")