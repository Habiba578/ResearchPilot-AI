
import re


def extract_sentences(abstract):
    """
    Split an abstract into individual sentences.
    """

    if not abstract or not isinstance(abstract, str):
        return []

    sentences = re.split(
        r'(?<=[.!?])\s+',
        abstract.strip()
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def extract_information(sentences, keywords):
    """
    Extract sentences matching specific research keywords.
    """

    matches = []

    for sentence in sentences:

        sentence_lower = sentence.lower()

        if any(
            keyword in sentence_lower
            for keyword in keywords
        ):
            matches.append(sentence)

    if matches:
        return " ".join(matches)

    return "Not specified in abstract."


def compare_papers(papers):
    """
    Generate an abstract-based comparison
    of selected research papers.
    """

    comparison_results = []

    categories = {
        "Research Objective": [
            "aim", "objective", "purpose",
            "this study", "this research",
            "we propose"
        ],

        "Methodology": [
            "methodology", "method", "approach",
            "framework", "model", "experiment",
            "we used", "using"
        ],

        "Dataset": [
         "dataset", "datasets", "benchmark dataset",
         "training data", "testing data",
         "evaluation data", "corpus",
         "data collection", "data source"
        ],

        "Key Findings": [
            "results show", "findings show",
            "we found", "demonstrate",
            "demonstrated", "results indicate",
            "outperformed", "improved"
        ],

        "Limitations": [
            "limitation", "limitations",
            "challenge", "however",
            "restricted", "constraint"
        ],

        "Future Directions": [
            "future work", "future research",
            "further research", "future studies",
            "in the future"
        ]
    }

    for paper in papers:

        abstract = paper.get("abstract", "")

        sentences = extract_sentences(abstract)

        paper_comparison = {
            "Paper Title": paper.get(
                "title", "Untitled"
            )
        }

        for category, keywords in categories.items():

            paper_comparison[category] = (
                extract_information(
                    sentences,
                    keywords
                )
            )

        comparison_results.append(
            paper_comparison
        )

    return comparison_results
