
from agent.react_agent import ResearchAgent


def test_agent_math_success():

    agent = ResearchAgent()

    result = agent.run("25 * 4 + 10")

    assert result["success"] is True
    assert result["result"]["calculation"]["answer"] == 110
    assert result["reflection"]["passed"] is True
    assert result["validation"] is None

    activity_types = [
        item["type"] for item in result["activity"]
    ]

    assert "Decision" in activity_types
    assert "Action" in activity_types
    assert "Observation" in activity_types
    assert "Reflection" in activity_types


def test_agent_math_failure():

    agent = ResearchAgent()

    result = agent.run("100 / 0")

    assert result["success"] is False
    assert result["reflection"]["passed"] is False
    assert result["result"]["calculation"]["success"] is False
