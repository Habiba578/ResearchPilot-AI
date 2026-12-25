
import requests
import os
from dotenv import load_dotenv

load_dotenv()

OPENALEX_URL = "https://api.openalex.org/works"

def reconstruct_abstract(inverted_index):
    """Reconstruct abstract text from OpenAlex inverted index."""

    if not inverted_index:
        return "Abstract unavailable"

    words = {}

    for word, positions in inverted_index.items():
        for position in positions:
            words[position] = word

    return " ".join(
        words[position]
        for position in sorted(words)
    )

def search_academic_papers(query, per_page=5):
    """
    Search academic papers using OpenAlex API.
    """

    if not query or not query.strip():
        return []

    params = {
        "search": query,
        "per-page": per_page,
        "select": "id,doi,title,publication_year,authorships,cited_by_count,abstract_inverted_index"
    }

    api_key = os.getenv("OPENALEX_API_KEY")

    if api_key:
        params["api_key"] = api_key
    else:
        print("Warning: OpenAlex API key not found.")

    try:
        response = requests.get(
            OPENALEX_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        papers = []

        for item in data.get("results", []):
            authors = []

            for author in item.get("authorships", []):
                name = author.get("author", {}).get("display_name")

                if name:
                    authors.append(name)

            papers.append({
                "title": item.get("title") or "Title unavailable",
                "authors": authors,
                "year": item.get("publication_year"),
                "doi": item.get("doi"),
                "citations": item.get("cited_by_count", 0),
                "openalex_id": item.get("id"),
                "abstract": reconstruct_abstract(
                   item.get("abstract_inverted_index")
)
            })

        return papers

    except requests.RequestException as error:
        print(f"OpenAlex API error: {error}")
        return []
