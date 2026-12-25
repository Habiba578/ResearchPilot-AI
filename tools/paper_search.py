
from services.openalex_service import search_academic_papers


def search_papers(query, limit=5):

    results = search_academic_papers(
        query=query,
        per_page=limit
    )

    return {
        "query": query,
        "total_found": len(results),
        "papers": results,
        "success": len(results) > 0
    }
