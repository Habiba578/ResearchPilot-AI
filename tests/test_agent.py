
from agent.react_agent import ResearchAgent


def valid_paper():
    return {
        "title": "Artificial Intelligence in Healthcare",
        "authors": ["Ali Khan"],
        "year": 2024,
        "doi": "https://doi.org/10.1234/example",
        "citations": 100,
        "openalex_id": "https://openalex.org/W123"
    }


def test_agent_success(monkeypatch):
    agent = ResearchAgent()

    # Planning ka predictable result
    monkeypatch.setattr(
        agent.planner,
        "plan",
        lambda task: {
            "action": "search",
            "reason": "Search academic papers.",
            "parameters": {
                "query": "Artificial Intelligence",
                "limit": 5
            }
        }
    )

    # Real API ki bajaye mock search result
    monkeypatch.setattr(
        agent.registry,
        "execute",
        lambda *args, **kwargs: {
            "success": True,
            "result": {
                "papers": [valid_paper()]
            }
        }
    )

    result = agent.run("Find AI research papers")

    assert result["success"] is True
    assert len(result["result"]["papers"]) == 1
    assert result["reflection"]["passed"] is True
    assert result["validation"]["valid_count"] == 1
    assert result["retries"] == 0

    activity_types = [
        item["type"] for item in result["activity"]
    ]
    assert "Decision" in activity_types
    assert "Action" in activity_types
    assert "Observation" in activity_types
    assert "Reflection" in activity_types
    assert "Validation" in activity_types


def test_agent_finishes_when_task_is_empty(monkeypatch):
    agent = ResearchAgent()

    monkeypatch.setattr(
        agent.planner,
        "plan",
        lambda task: {
            "action": "finish",
            "reason": "No research task was provided."
        }
    )

    result = agent.run("")

    assert result["success"] is False
    assert result["result"] is None
    assert result["retries"] == 0
    assert result["reflection"] is None
    assert result["validation"] is None


def test_agent_stops_after_reflection_failure(monkeypatch):
    agent = ResearchAgent()

    monkeypatch.setattr(
        agent.planner,
        "plan",
        lambda task: {
            "action": "search",
            "reason": "Search academic papers.",
            "parameters": {
                "query": "Test research",
                "limit": 5
            }
        }
    )

    monkeypatch.setattr(
        agent.registry,
        "execute",
        lambda *args, **kwargs: {
            "success": True,
            "result": {
                "papers": [valid_paper()]
            }
        }
    )

    monkeypatch.setattr(
        agent.reflection,
        "review_search_results",
        lambda result: {
            "passed": False,
            "issues": ["Test reflection issue."],
            "message": "Reflection failed for testing."
        }
    )

    monkeypatch.setattr(
        agent.recovery,
        "recover_search",
        lambda **kwargs: {
            "retry": False,
            "query": kwargs["original_query"],
            "message": "No more recovery attempts."
        }
    )

    result = agent.run("Test research")

    assert result["success"] is False
    assert result["reflection"]["passed"] is False
    assert result["retries"] == 0

    activity_types = [
        item["type"] for item in result["activity"]
    ]
    assert "Recovery" in activity_types
    assert "Validation" in activity_types
def test_agent_handles_malformed_tool_arguments(monkeypatch):

    agent = ResearchAgent()

    # Force a search plan
    monkeypatch.setattr(
        agent.planner,
        "plan",
        lambda task: {
            "action": "search_papers",
            "reason": "Search academic papers.",
            "parameters": {
                "query": "Test research",
                "limit": 5
            }
        }
    )

    # Fake Granite response with invalid JSON arguments
    responses = [
        {
            "message": {
                "tool_calls": [
                    {
                        "function": {
                            "name": "search_papers",
                            "arguments": "{invalid json"
                        }
                    }
                ]
            }
        },
        {
            "message": {
                "content": "Search could not be completed."
            }
        }
    ]

    monkeypatch.setattr(
        agent.llm,
        "chat",
        lambda **kwargs: responses.pop(0)
    )

    # Prevent actual API calls
    monkeypatch.setattr(
        agent.registry,
        "execute",
        lambda *args, **kwargs: {
            "success": False,
            "error": "Missing required query argument."
        }
    )

    monkeypatch.setattr(
        agent.recovery,
        "recover_search",
        lambda **kwargs: {
            "retry": False,
            "query": kwargs["original_query"],
            "message": "Recovery stopped for testing."
        }
    )

    result = agent.run("Find test research papers")

    assert result["success"] is False

    activity_types = [
        item["type"] for item in result["activity"]
    ]

    assert "Action" in activity_types
    assert "Observation" in activity_types
    assert "Reflection" in activity_types
    assert "Recovery" in activity_types