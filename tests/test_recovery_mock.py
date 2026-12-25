
from agent.react_agent import ResearchAgent


def test_search_recovery():

    agent = ResearchAgent()

    queries_used = []
    llm_calls = []

    fake_paper = {
        "title": "Artificial Intelligence in Healthcare",
        "authors": ["Test Author"],
        "year": 2024,
        "doi": "https://doi.org/10.1234/example",
        "citations": 10,
        "openalex_id": "mock-id-001"
    }

    # Simulate Granite returning text instead of a tool call.
    def fake_chat(messages, tools):

        llm_calls.append(1)

        if len(llm_calls) == 1:
            return {
                "message": {
                    "role": "assistant",
                    "content": (
                        "I will use the search_papers tool."
                    )
                }
            }

        return {
            "message": {
                "role": "assistant",
                "content": "The search and recovery completed successfully."
            }
        }

    # Simulate first search failure and second search success.
    def fake_execute(tool_name, **kwargs):

        queries_used.append(kwargs.get("query"))

        if len(queries_used) == 1:
            return {
                "success": False,
                "error": "Simulated network failure.",
                "result": {"papers": []}
            }

        return {
            "success": True,
            "result": {
                "query": kwargs.get("query"),
                "total_found": 1,
                "papers": [fake_paper],
                "success": True
            }
        }

    agent.llm.chat = fake_chat
    agent.registry.execute = fake_execute

    result = agent.run(
        "Artificial Intelligence in Healthcare"
    )

    assert result["success"] is True
    assert result["retries"] == 1
    assert len(queries_used) == 2
    assert queries_used[0] != queries_used[1]
    assert result["reflection"]["passed"] is True
    assert len(result["result"]["papers"]) == 1

    observations = [
        item for item in result["activity"]
        if item["type"] == "Observation"
    ]

    assert len(observations) == 1

    print("\nMOCK RECOVERY TEST PASSED!")
    print("Queries:", queries_used)
    print("Retries:", result["retries"])
    print("Reflection:", result["reflection"])
