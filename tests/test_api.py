
import requests
from services import openalex_service


def test_empty_query_does_not_call_api(monkeypatch):
    def fake_get(*args, **kwargs):
        raise AssertionError("API should not be called")

    monkeypatch.setattr(
        openalex_service.requests,
        "get",
        fake_get
    )

    result = openalex_service.search_academic_papers("")

    assert result == []


def test_successful_api_response(monkeypatch):
    mock_data = {
        "results": [
            {
                "id": "https://openalex.org/W123",
                "doi": "https://doi.org/10.1234/test",
                "title": "Artificial Intelligence in Healthcare",
                "publication_year": 2024,
                "authorships": [
                    {
                        "author": {
                            "display_name": "Ali Khan"
                        }
                    },
                    {
                        "author": {
                            "display_name": "Sara Ahmed"
                        }
                    }
                ],
                "cited_by_count": 100
            }
        ]
    }

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return mock_data

    def fake_get(url, params, timeout):
        assert url == openalex_service.OPENALEX_URL
        assert params["search"] == "Artificial Intelligence"
        assert params["per-page"] == 5
        return MockResponse()

    monkeypatch.setattr(
        openalex_service.requests,
        "get",
        fake_get
    )

    result = openalex_service.search_academic_papers(
        "Artificial Intelligence"
    )

    assert len(result) == 1
    assert result[0]["title"] == "Artificial Intelligence in Healthcare"
    assert result[0]["authors"] == ["Ali Khan", "Sara Ahmed"]
    assert result[0]["year"] == 2024
    assert result[0]["citations"] == 100
    assert result[0]["doi"] == "https://doi.org/10.1234/test"


def test_empty_api_results(monkeypatch):
    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"results": []}

    monkeypatch.setattr(
        openalex_service.requests,
        "get",
        lambda *args, **kwargs: MockResponse()
    )

    result = openalex_service.search_academic_papers(
        "Unknown Research Topic"
    )

    assert result == []


def test_api_request_error(monkeypatch):
    def fake_get(*args, **kwargs):
        raise requests.RequestException("Simulated API error")

    monkeypatch.setattr(
        openalex_service.requests,
        "get",
        fake_get
    )

    result = openalex_service.search_academic_papers(
        "Machine Learning"
    )

    assert result == []
