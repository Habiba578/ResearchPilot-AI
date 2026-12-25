
import re
from collections import Counter


def generate_research_insights(papers):
    """Generate an extractive summary and keyword insights."""

    abstracts = []

    for paper in papers:
        abstract = paper.get("abstract", "")

        if abstract and abstract != "Abstract unavailable":
            abstracts.append(abstract.strip())

    if not abstracts:
        return {
            "summary": "No abstracts are available to generate a research summary.",
            "key_findings": [],
            "limitations": [
                "Research limitations cannot be identified because abstracts are unavailable."
            ]
        }

    sentences = []

    for abstract in abstracts:
        parts = re.split(r"(?<=[.!?])\s+", abstract)

        for sentence in parts:
            sentence = sentence.strip()

            if len(sentence.split()) >= 5:
                sentences.append(sentence)

    summary = " ".join(sentences[:3])

    if not summary:
        summary = abstracts[0][:500]

    stop_words = {
        "the", "and", "for", "with", "that", "this", "from",
        "are", "was", "were", "has", "have", "into", "their",
        "they", "which", "using", "can", "its", "also", "such",
        "these", "those", "than", "more", "paper", "study",
        "research", "results", "based", "about"
    }

    words = []

    for abstract in abstracts:
        tokens = re.findall(r"\b[a-zA-Z]{3,}\b", abstract.lower())
        words.extend(
            word for word in tokens if word not in stop_words
        )

    common_words = Counter(words).most_common(5)

    key_findings = [
        f"Frequently mentioned research topic: {word}"
        for word, count in common_words
        if count >= 2
    ]

    if not key_findings:
        key_findings = [
            f"Topic identified in the abstracts: {word}"
            for word, count in common_words[:3]
        ]

    limitations = [
        "The summary is based only on retrieved abstracts, not full papers.",
        "Keyword frequency indicates recurring topics, not proven findings.",
        "Detailed methodological limitations require full-text paper analysis."
    ]

    return {
        "summary": summary,
        "key_findings": key_findings,
        "limitations": limitations
    }
