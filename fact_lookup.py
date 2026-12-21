"""TS2888 - Build fact lookup.

Search only APPROVED documents and return a fact only when an approved
source supports it. Unapproved material is never treated as a source.
"""
import re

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
        "title": "SAMPLE: Annual Report",
        "date": "2024-11-02",
        "url": "https://example.org/docs/annual-report.pdf",
        "approved": True,
        "facts": ["The archive holds photographs from fieldwork across several states."],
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

MIN_MATCH = 0.6  # share of the query's keywords a fact must contain
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "of", "in", "on", "at", "to",
    "for", "and", "or", "how", "what", "which", "who", "did", "do", "does",
    "many", "much", "long", "has", "have", "had", "it", "its", "this", "that",
}


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if w not in STOPWORDS}


def approved_documents(documents=None):
    """Only documents explicitly marked approved can be a source."""
    documents = DOCUMENTS if documents is None else documents
    return [d for d in documents if d.get("approved") is True]


def find_facts(query, documents=None):
    """Return facts supported by an approved document, best match first."""
    wanted = tokenize(query)
    if not wanted:
        return []
    results = []
    for doc in approved_documents(documents):
        for fact in doc.get("facts", []):
            score = len(wanted & tokenize(fact)) / len(wanted)
            if score >= MIN_MATCH:
                results.append({"fact": fact, "doc": doc, "score": round(score, 2)})
    return sorted(results, key=lambda r: r["score"], reverse=True)


if __name__ == "__main__":
    import sys
    for r in find_facts(" ".join(sys.argv[1:])):
        print(r["fact"])
