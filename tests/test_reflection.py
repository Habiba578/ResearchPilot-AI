
from reflection.reflection_engine import ReflectionEngine


def test_valid_research_results():
    engine = ReflectionEngine()

    result = {
        "papers": [
            {
                "title": "Artificial Intelligence in Healthcare",
                "year": 2024
            },
            {
                "title": "Machine Learning Applications",
                "year": 2023
            }
        ]
    }

    response = engine.review_search_results(result)

    assert response["passed"] is True
    assert response["issues"] == []


def test_empty_research_results():
    engine = ReflectionEngine()

    result = {"papers": []}

    response = engine.review_search_results(result)

    assert response["passed"] is False
    assert "No research papers found." in response["issues"]


def test_missing_title_and_year():
    engine = ReflectionEngine()

    result = {
        "papers": [
            {
                "title": "",
                "year": None
            }
        ]
    }

    response = engine.review_search_results(result)

    assert response["passed"] is False
    assert "A paper has a missing title." in response["issues"]
    assert any(
        "Publication year missing" in issue
        for issue in response["issues"]
    )


def test_duplicate_paper_titles():
    engine = ReflectionEngine()

    result = {
        "papers": [
            {
                "title": "Artificial Intelligence",
                "year": 2024
            },
            {
                "title": " artificial intelligence ",
                "year": 2023
            }
        ]
    }

    response = engine.review_search_results(result)

    assert response["passed"] is False
    assert "Duplicate research papers detected." in response["issues"]
