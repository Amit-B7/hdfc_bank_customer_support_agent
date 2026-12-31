"""Split the knowledge base into retrieval chunks.

Usage (from anywhere, Python 3.9+, no extra packages):

    python chunk.py            write chunks.jsonl next to this script
    python chunk.py --check    also check format rules; exit code 1 on any error

How files are split
    * Every "## Section" becomes one chunk.
    * Under "## FAQs", every "### Question" becomes its own chunk.
    * "Source: S1, S3" lines are removed from the text. They are turned into the
      chunk's source_urls, using the numbered order of source_urls in frontmatter.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_FILE = ROOT / "chunks.jsonl"

REQUIRED_KEYS = ["id", "category", "product", "title", "source_urls", "last_verified", "status"]
STATUSES = {"verified", "partially_verified"}
SECTION_TYPES = [
    "Summary", "Eligibility", "Documents", "Steps", "Fees and limits",
    "Exceptions", "FAQs", "When to escalate to a human",
]
SOURCE_LINE = re.compile(r"^Source: (S\d+(?:, S\d+)*)\s*$", re.MULTILINE)
AMBIGUOUS_START = re.compile(r"^(It|This card|This account|They|These)\b")
MIN_WORDS, MAX_WORDS = 150, 400


def parse_frontmatter(raw, path):
    match = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.DOTALL)
    if not match:
        raise ValueError(f"{path}: frontmatter block missing")
    meta, key = {}, None
    for line in match.group(1).split("\n"):
        if line.startswith("  - "):
            meta[key].append(line[4:].strip().strip('"'))
        elif ":" in line:
            key, value = (part.strip() for part in line.split(":", 1))
            meta[key] = [] if value in ("", "[]") else value.strip('"')
    return meta, match.group(2)


def split_on(text, marker):
    """Return [(heading, body)] for each heading that starts with the marker."""
    parts = re.split(rf"^{re.escape(marker)} (.+)$", text, flags=re.MULTILINE)
    return [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts), 2)]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def section_type(heading):
    base = heading.split(":", 1)[0].strip()
    return base if base in SECTION_TYPES else None


def take_sources(body, meta):
    """Remove the Source line. Return (clean body, urls, bad references)."""
    found = SOURCE_LINE.search(body)
    if not found:
        return body.strip(), [], ["missing Source line"]
    urls, bad = [], []
    for ref in found.group(1).split(", "):
        index = int(ref[1:]) - 1
        if 0 <= index < len(meta["source_urls"]):
            urls.append(meta["source_urls"][index])
        else:
            bad.append(f"{ref} is not in source_urls")
    return SOURCE_LINE.sub("", body).strip(), urls, bad


def parse_faq(body):
    says = re.search(r"Callers say:\n((?:- .+\n?)+)", body)
    answer = re.search(r"^Answer: (.+)$", body, re.MULTILINE)
    phrasings = [line[2:].strip() for line in says.group(1).strip().split("\n")] if says else []
    return phrasings, answer.group(1).strip() if answer else ""


def build(paths):
    chunks, errors, warnings = [], [], []
    seen_docs, seen_chunks = {}, {}

    for path in paths:
        name = path.relative_to(ROOT).as_posix()
        try:
            meta, body = parse_frontmatter(path.read_text(encoding="utf-8"), name)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        for key in REQUIRED_KEYS:
            if not meta.get(key):
                errors.append(f"{name}: frontmatter '{key}' is missing or empty")
        if meta.get("status") not in STATUSES:
            errors.append(f"{name}: status must be one of {sorted(STATUSES)}")
        if meta.get("id") in seen_docs:
            errors.append(f"{name}: id already used by {seen_docs[meta['id']]}")
        seen_docs[meta.get("id")] = name
        if meta.get("status") == "verified" and "NOT VERIFIED" in body:
            errors.append(f"{name}: status is verified but the text says NOT VERIFIED")

        used_sources = set()

        def add(chunk_id, heading, kind, text, urls, bad, extra):
            for problem in bad:
                errors.append(f"{name} > {heading}: {problem}")
            if chunk_id in seen_chunks:
                errors.append(f"{name}: duplicate chunk id {chunk_id}")
            seen_chunks[chunk_id] = name
            used_sources.update(urls)
            chunks.append({
                "chunk_id": chunk_id,
                "doc_id": meta["id"],
                "category": meta["category"],
                "product": meta["product"],
                "title": meta["title"],
                "section": heading,
                "section_type": kind,
                **extra,
                "text": f"{meta['title']}\n{heading}\n\n{text}",
                "source_urls": urls,
                "last_verified": meta["last_verified"],
                "status": meta["status"],
                "has_unverified_fact": "NOT VERIFIED" in text,
                "word_count": len(text.split()),
                "file": name,
            })

        sections = split_on(body, "##")
        for heading, section in sections:
            kind = section_type(heading)
            if kind is None:
                errors.append(f"{name}: unknown section '{heading}'")
                continue

            if kind == "FAQs":
                for question, faq in split_on(section, "###"):
                    text, urls, bad = take_sources(faq, meta)
                    phrasings, answer = parse_faq(text)
                    if not 3 <= len(phrasings) <= 5:
                        errors.append(f"{name} > {question}: {len(phrasings)} phrasings, need 3 to 5")
                    sentences = len(re.findall(r"[.!?](?:\s|$)", answer))
                    if not answer:
                        errors.append(f"{name} > {question}: Answer line missing")
                    elif sentences > 3:
                        errors.append(f"{name} > {question}: answer has {sentences} sentences, max 3")
                    if "₹" in answer:
                        errors.append(f"{name} > {question}: use the word rupees in spoken answers")
                    if "HDFC" not in question:
                        warnings.append(f"{name} > {question}: question does not name HDFC Bank")
                    add(f"{meta['id']}.faq.{slug(question)}", question, "FAQ", text, urls, bad,
                        {"phrasings": phrasings, "spoken_answer": answer})
                continue

            text, urls, bad = take_sources(section, meta)
            words = len(text.split())
            if words > MAX_WORDS:
                errors.append(f"{name} > {heading}: {words} words, max {MAX_WORDS}")
            elif words < MIN_WORDS:
                warnings.append(f"{name} > {heading}: {words} words, under {MIN_WORDS}")
            if "HDFC Bank" not in text:
                errors.append(f"{name} > {heading}: product or bank is not named in the section")
            first_sentence = re.split(r"[.!?\n]\s", text, maxsplit=1)[0]
            if AMBIGUOUS_START.match(text) and "HDFC Bank" not in first_sentence:
                errors.append(f"{name} > {heading}: starts with an unclear pronoun")
            add(f"{meta['id']}.{slug(heading)}", heading, kind, text, urls, bad, {})

        kinds = {section_type(heading) for heading, _ in sections}
        for needed in ("Summary", "FAQs", "When to escalate to a human"):
            if needed not in kinds:
                errors.append(f"{name}: section '{needed}' is missing")
        for url in meta.get("source_urls") or []:
            if url not in used_sources:
                warnings.append(f"{name}: source is listed but never used: {url}")

    return chunks, errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Split the knowledge base into chunks.jsonl")
    parser.add_argument("--check", action="store_true", help="print format errors and warnings")
    args = parser.parse_args()

    paths = sorted(ROOT.glob("[0-9][0-9]_*/**/*.md"))
    if not paths:
        sys.exit(f"No topic files found under {ROOT}")
    chunks, errors, warnings = build(paths)

    with OUT_FILE.open("w", encoding="utf-8", newline="\n") as handle:
        for chunk in chunks:
            handle.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    faqs = sum(chunk["section_type"] == "FAQ" for chunk in chunks)
    print(f"{len(paths)} files -> {len(chunks)} chunks ({faqs} FAQs) in {OUT_FILE.name}")
    if args.check:
        for line in errors:
            print("ERROR  ", line)
        for line in warnings:
            print("WARNING", line)
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    if args.check and errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
