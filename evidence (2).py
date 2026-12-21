"""TS2889 - Show evidence and handle unknowns (standalone).

Searches approved documents and shows the evidence beside each fact:
source document, document date and link to the original.
If the query is not supported, or required evidence is missing,
it answers "I do not know" instead of filling the gap.

Example 1 - fact with source document, date and original link
  Query: how long did the camera trap survey run
  The camera trap survey ran for 45 days in the study area.
    Source: SAMPLE: Field Survey Report
    Date:   2025-03-14
    Link:   https://example.org/docs/field-survey-report.pdf

Example 2 - unsupported query returns "I do not know"
  Query: who is the prime minister
  I do not know
"""
import re

UNKNOWN = "I do not know"
REQUIRED_EVIDENCE = ("title", "date", "url")
MIN_MATCH = 0.6  # share of the query's keywords a fact must contain
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "of", "in", "on", "at", "to",
    "for", "and", "or", "how", "what", "which", "who", "did", "do", "does",
    "many", "much", "long", "has", "have", "had", "it", "its", "this", "that",
}

# SAMPLE DATA: replace with your team's real documents.
DOCUMENTS = [
    {
        "id": "doc-001",
        "title": "SAMPLE: Field Survey Report",
        "date": "2025-03-14",
        "url": "https://example.org/docs/field-survey-report.pdf",
        "approved": True,
        "facts": [
            "The camera trap survey ran for 45 days in the study area.",
            "The survey recorded images of leopards at three of the twelve camera sites.",
        ],
    },
    {
        "id": "doc-002",
        "title": "SAMPLE: Draft Note With Missing Date",
        "date": "",
        "url": "https://example.org/docs/draft-note",
        "approved": True,
        "facts": ["The archive was started in 1998."],
    },
    {
        "id": "doc-003",
        "title": "SAMPLE: Unapproved Blog Post",
        "date": "2025-01-10",
        "url": "https://example.org/blog/unapproved",
        "approved": False,
        "facts": ["The camera trap survey recorded tigers at every site."],
    },
]


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if w not in STOPWORDS}


def has_evidence(doc):
    return all(str(doc.get(key, "")).strip() for key in REQUIRED_EVIDENCE)


def search_with_evidence(query, documents=None):
    """Facts from approved documents, each with source, date and link."""
    documents = DOCUMENTS if documents is None else documents
    wanted = tokenize(query)
    if not wanted:
        return []
    results = []
    for doc in documents:
        if doc.get("approved") is not True or not has_evidence(doc):
            continue  # unapproved source, or evidence missing
        for fact in doc.get("facts", []):
            score = len(wanted & tokenize(fact)) / len(wanted)
            if score >= MIN_MATCH:
                results.append({
                    "fact": fact,
                    "source": doc["title"],
                    "date": doc["date"],
                    "link": doc["url"],
                    "score": score,
                })
    return sorted(results, key=lambda r: r["score"], reverse=True)


def answer(query, documents=None):
    results = search_with_evidence(query, documents)
    if not results:
        return UNKNOWN
    return "\n\n".join(
        f"{r['fact']}\n  Source: {r['source']}\n  Date:   {r['date']}\n  Link:   {r['link']}"
        for r in results
    )


if __name__ == "__main__":
    for q in (
        "how long did the camera trap survey run",   # supported -> fact + evidence
        "who is the prime minister",                 # unsupported -> I do not know
        "when was the archive started",              # evidence missing -> I do not know
    ):
        print(f"Query: {q}\n{answer(q)}\n")
