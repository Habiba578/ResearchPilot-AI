
def analyze_citations(papers):
    """
    Analyze citation statistics for a list of research papers.

    Expected paper fields:
    title, authors, year, citations
    """

    if not isinstance(papers, list):
        raise TypeError("papers must be a list")

    if not papers:
        return {
            "total_papers": 0,
            "total_citations": 0,
            "average_citations": 0,
            "highest_citations": 0,
            "top_papers": []
        }

    valid_papers = []

    for paper in papers:
        if not isinstance(paper, dict):
            continue

        try:
            citations = max(0, int(paper.get("citations") or 0))
        except (TypeError, ValueError):
            citations = 0

        valid_papers.append({
            **paper,
            "citations": citations
        })

    if not valid_papers:
        return {
            "total_papers": 0,
            "total_citations": 0,
            "average_citations": 0,
            "highest_citations": 0,
            "top_papers": []
        }

    ranked_papers = sorted(
        valid_papers,
        key=lambda paper: paper["citations"],
        reverse=True
    )

    total_citations = sum(
        paper["citations"] for paper in valid_papers
    )

    return {
        "total_papers": len(valid_papers),
        "total_citations": total_citations,
        "average_citations": round(
            total_citations / len(valid_papers), 2
        ),
        "highest_citations": ranked_papers[0]["citations"],
        "top_papers": ranked_papers[:5]
    }
