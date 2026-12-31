# HDFC Bank voice agent: knowledge base

This is a demo knowledge base for a customer support voice agent that answers questions about HDFC Bank (India). It is not an official HDFC Bank product. Facts were checked on 28 December 2026. Rates, fees and offers change, so check them again before any real use.

## What is inside

| Item | What it is for |
|---|---|
| Folders `01_` to `13_` | The topic files, one topic per file. `index.md` lists them all. |
| `agent_rules.md` | Standing rules for the agent: never ask for an OTP, PIN, CVV or password, say so when it does not know, and hand over fraud and account questions to a person. |
| `chunks.jsonl` | The topic files cut into ready-to-load pieces, one JSON object per line |
| `chunk.py` | Rebuilds `chunks.jsonl` and checks the files |
| `eval_questions.jsonl` | Test questions with the expected source, action and answer |
| `gaps.md` | Facts that could not be confirmed, and places where official sources disagree |

## How to use it

1. **Load the chunks.** Turn the `text` field of each line in `chunks.jsonl` into an embedding, and store it in your vector database. Keep the other fields as metadata.
2. **Set the agent's rules.** Paste `agent_rules.md` into the system prompt. Do not put it, `gaps.md`, `index.md` or this file in the vector database.
3. **Answer calls.** For each question, fetch the best 5 or so chunks, and let the agent answer only from them. FAQ chunks hold a short answer that is ready to be spoken.
4. **Connect a handover.** The rules send fraud, lost cards and account questions to a person, so your phone system needs a transfer option.
5. **Test it.** Run every question in `eval_questions.jsonl`. Check that the right source is found (`expected_source_id`), the right action is taken (`expected_action`) and the answer means the same as `expected_answer`. All fraud questions should pass before a demo.

## How to update it

1. Edit the topic file and its `last_verified` date. Every fact needs an official source in `source_urls`.
2. Run this in this folder. It needs Python 3 and no other packages:

   ```
   python chunk.py --check
   ```

3. Fix any errors. Warnings only point out short or long sections.
4. Load the new `chunks.jsonl` again.

In a topic file, "NOT VERIFIED" means that no official source confirmed the fact. The agent must not guess it.

## Dates to recheck

| When | What to check |
|---|---|
| 31 December 2026 | These offers end: PIXEL Play, PIXEL Go and Micro Enterprise free offers, and the Swiggy BLCK free first year |
| 1 January 2027 | New RBI rules start on fraud liability and on loan recovery agents. Rewards change on UPI RuPay and BizBlack cards. New PPF, Sukanya Samriddhi and senior citizen scheme rates may be announced. |
| 31 January 2027 | The Tata Neu Plus lifetime free offer ends |
| 1 February 2027 | HDFC Bank's revised account charges start. The files already show both amounts. |
| Every month | Fixed deposit and loan rates, and the names and numbers of complaint officers |
