
from tools import paper_search


def test_search_papers_success(monkeypatch):

    mock_papers = [
        {
            "title": "Artificial Intelligence in Healthcare",
            "year": 2024,
            "authors": ["Ali Khan"],
            "citations": 100
        },
        {
            "title": "Machine Learning Applications",
            "year": 2023,
            "authors": ["Sara Ahmed"],
            "citations": 50
        }
    ]

    def mock_search(query, per_page):
        return mock_papers

    monkeypatch.setattr(
        paper_search,
        "search_academic_papers",
        mock_search
    )

    result = paper_search.search_papers(
        "Artificial Intelligence",
        limit=5
    )

    assert result["success"] is True
    assert result["total_found"] == 2
    assert len(result["papers"]) == 2


def test_search_papers_no_results(monkeypatch):

    def mock_search(query, per_page):
        return []

    monkeypatch.setattr(
        paper_search,
        "search_academic_papers",
        mock_search
    )

    result = paper_search.search_papers(
        "Unknown Research Topic"
    )

    assert result["success"] is False
    assert result["total_found"] == 0
    assert result["papers"] == []


def test_search_papers_passes_limit(monkeypatch):

    captured = {}

    def mock_search(query, per_page):
        captured["query"] = query
        captured["per_page"] = per_page
        return []

    monkeypatch.setattr(
        paper_search,
        "search_academic_papers",
        mock_search
    )

    paper_search.search_papers(
        "Deep Learning",
        limit=10
    )

    assert captured["query"] == "Deep Learning"
    assert captured["per_page"] == 10
