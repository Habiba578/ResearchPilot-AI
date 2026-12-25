import re
from collections import Counter


def analyze_research_gaps(papers):
    """
    Identify preliminary research gaps from paper abstracts
    and explicitly mentioned limitations.
    """

    if not papers:
        return {
            "research_gaps": ["No research papers available for analysis."],
            "future_directions": ["Retrieve relevant research papers first."],
            "evidence": []
        }

    abstracts = []
    evidence = []

    # Collect abstracts and limitations
    for paper in papers:
        abstract = paper.get("abstract", "")

        if abstract and abstract != "Abstract unavailable":
            abstracts.append(abstract.lower())

        title = paper.get("title", "Untitled paper")

        text = (abstract or "").lower()

        limitation_patterns = [
            "limited dataset",
            "small sample",
            "future research",
            "future work",
            "further research",
            "limitation",
            "limitations",
            "lack of",
            "not addressed",
            "remains unclear"
        ]

        found = [
            phrase for phrase in limitation_patterns
            if phrase in text
        ]

        if found:
            evidence.append({
                "paper": title,
                "mentioned_areas": found
            })

    if not abstracts:
        return {
            "research_gaps": [
                "Abstracts are unavailable, so research gaps cannot be identified reliably."
            ],
            "future_directions": [
                "Retrieve papers with accessible abstracts."
            ],
            "evidence": evidence
        }

    # Identify recurring research themes
    combined_text = " ".join(abstracts)

    keywords = [
        "artificial intelligence",
        "machine learning",
        "deep learning",
        "generative ai",
        "education",
        "healthcare",
        "privacy",
        "security",
        "explainability",
        "bias",
        "evaluation",
        "dataset",
        "real-world applications"
    ]

    theme_counts = Counter()

    for keyword in keywords:
        count = len(re.findall(
            r"\b" + re.escape(keyword) + r"\b",
            combined_text
        ))

        if count > 0:
            theme_counts[keyword] = count

    research_gaps = []

    if not evidence:
        research_gaps.append(
            "The retrieved abstracts do not explicitly mention clear limitations. "
            "Full-text analysis is needed to identify stronger research gaps."
        )
    else:
        for item in evidence:
            research_gaps.append(
                f"{item['paper']}: mentions "
                + ", ".join(item["mentioned_areas"])
            )

    if theme_counts:
        top_themes = [
            theme for theme, count in theme_counts.most_common(5)
        ]

        research_gaps.append(
            "The retrieved abstracts frequently discuss: "
            + ", ".join(top_themes)
            + ". Further investigation can explore less-studied aspects."
        )

    future_directions = [
        "Investigate limitations using the full text of relevant papers.",
        "Compare research methods and datasets across studies.",
        "Evaluate underexplored topics using additional recent literature."
    ]

    return {
        "research_gaps": research_gaps,
        "future_directions": future_directions,
        "evidence": evidence
    }

def identify_gap_categories(papers):
    """
    Identify preliminary research gap categories
    using keyword matching in paper abstracts.
    """

    category_keywords = {
        "Methodological Gaps": [
            "methodology", "research method",
            "experimental design", "approach"
        ],
        "Dataset Gaps": [
            "limited dataset", "small dataset",
            "sample size", "data availability"
        ],
        "Evaluation Gaps": [
            "evaluation", "benchmark",
            "performance metrics", "assessment"
        ],
        "Generalization Gaps": [
            "generalization", "real-world",
            "different environments", "unseen data"
        ],
        "Explainability Gaps": [
            "explainability", "interpretability",
            "black box", "transparency"
        ]
    }

    results = {}

    for category, keywords in category_keywords.items():

        matched_papers = []

        for paper in papers:

            abstract = paper.get("abstract", "")
            title = paper.get("title", "Untitled paper")

            text = abstract.lower() if abstract else ""

            matched_keywords = [
                keyword for keyword in keywords
                if keyword in text
            ]

            if matched_keywords:
                matched_papers.append({
                    "paper": title,
                    "keywords": matched_keywords
                })

        results[category] = {
            "paper_count": len(matched_papers),
            "evidence": matched_papers
        }

    return results

def calculate_opportunity_scores(category_analysis):
    """
    Calculate preliminary opportunity scores.
    Higher scores indicate lower coverage in retrieved papers.
    These scores are heuristic, not scientifically validated.
    """

    scores = {}

    for category, details in category_analysis.items():

        paper_count = details["paper_count"]

        # Lower paper coverage gives a higher preliminary score
        score = max(0, 100 - (paper_count * 20))

        if score >= 70:
            level = "High"
        elif score >= 40:
            level = "Medium"
        else:
            level = "Low"

        scores[category] = {
            "score": score,
            "level": level,
            "paper_count": paper_count,
            "reason": (
                f"{paper_count} retrieved papers matched this category."
            )
        }

    return scores
