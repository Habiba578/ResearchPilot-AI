
def extract_paper_details(paper):
    """
    Extract and clean details from a paper returned by OpenAlex.
    """

    if not isinstance(paper, dict):
        raise TypeError("paper must be a dictionary")

    authors = paper.get("authors") or []

    if not isinstance(authors, list):
        authors = []

    try:
        citations = max(0, int(paper.get("citations") or 0))
    except (TypeError, ValueError):
        citations = 0

    return {
        "title": paper.get("title") or "Title unavailable",
        "authors": authors,
        "year": paper.get("year") or "Year unavailable",
        "doi": paper.get("doi") or "DOI unavailable",
        "citations": citations,
        "openalex_id": paper.get("openalex_id") or "ID unavailable"
    }


def format_paper_details(paper):
    """
    Format paper details into readable text.
    """

    details = extract_paper_details(paper)

    authors = ", ".join(details["authors"]) if details["authors"] else "Authors unavailable"

    return (
        f"Title: {details['title']}\n"
        f"Authors: {authors}\n"
        f"Year: {details['year']}\n"
        f"DOI: {details['doi']}\n"
        f"Citations: {details['citations']}\n"
        f"OpenAlex ID: {details['openalex_id']}"
    )
