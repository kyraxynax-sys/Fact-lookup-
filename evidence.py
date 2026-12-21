"""TS2889 - Show evidence and handle unknowns.

Builds on TS2888 (fact_lookup.py). Every returned fact shows its source
document, document date and link to the original. If the query is not
supported, or required evidence is missing, answer "I do not know".
"""
from fact_lookup import find_facts

UNKNOWN = "I do not know"
REQUIRED_EVIDENCE = ("title", "date", "url")


def has_evidence(doc):
    return all(str(doc.get(key, "")).strip() for key in REQUIRED_EVIDENCE)


def search_with_evidence(query, documents=None):
    """Facts from approved sources, each with source, date and link."""
    results = []
    for r in find_facts(query, documents):
        doc = r["doc"]
        if not has_evidence(doc):
            continue  # missing evidence: do not fill the gap
        results.append({
            "fact": r["fact"],
            "source": doc["title"],
            "date": doc["date"],
            "link": doc["url"],
        })
    return results


def answer(query, documents=None):
    results = search_with_evidence(query, documents)
    if not results:
        return UNKNOWN
    return "\n\n".join(
        f"{r['fact']}\n  Source: {r['source']}\n  Date:   {r['date']}\n  Link:   {r['link']}"
        for r in results
    )


if __name__ == "__main__":
    import sys
    print(answer(" ".join(sys.argv[1:])))
