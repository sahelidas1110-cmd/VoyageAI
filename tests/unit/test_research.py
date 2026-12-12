
from unittest.mock import MagicMock, patch

import pytest

from voyageai.agents.research import research_node
from voyageai.schemas.agent_outputs import ResearchResult


def test_research_node_updates_workflow_state():
    """Verify that research results are written to shared state."""

    mock_result = ResearchResult(
        destination="Kyoto, Japan",
        overview="A historic cultural destination.",
        attractions=["Kinkaku-ji", "Fushimi Inari Taisha"],
        estimated_daily_cost=150,
        sources=["https://www.japan.travel/"],
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": mock_result
    }

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {"destination": "Kyoto, Japan"},
        "current_task": "Research Kyoto attractions.",
    }

    with patch(
        "voyageai.agents.research.create_research_agent",
        return_value=mock_agent,
    ):
        result = research_node(state)

    assert len(result["research_results"]) == 1
    assert result["research_results"][0]["destination"] == "Kyoto, Japan"
    assert result["completed_agents"] == ["research"]
    assert result["execution_log"][0]["agent"] == "research"

    mock_agent.invoke.assert_called_once()


def test_research_node_rejects_missing_travel_request():
    """Verify that research cannot run without travel requirements."""

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
    }

    with pytest.raises(ValueError, match="Travel request is missing"):
        research_node(state)


def test_research_node_preserves_existing_state():
    """Verify that existing results, agents, and logs are preserved."""

    mock_result = ResearchResult(
        destination="Kyoto, Japan",
        overview="A historic cultural destination.",
        attractions=["Kinkaku-ji"],
        sources=["https://www.japan.travel/"],
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": mock_result
    }

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {"destination": "Kyoto, Japan"},
        "research_results": [{"destination": "Tokyo, Japan"}],
        "completed_agents": ["supervisor"],
        "execution_log": [
            {"agent": "supervisor", "decision": "research"}
        ],
    }

    with patch(
        "voyageai.agents.research.create_research_agent",
        return_value=mock_agent,
    ):
        result = research_node(state)

    assert len(result["research_results"]) == 2
    assert result["research_results"][0]["destination"] == "Tokyo, Japan"
    assert result["completed_agents"] == ["supervisor", "research"]
    assert len(result["execution_log"]) == 2
    assert result["execution_log"][0]["agent"] == "supervisor"
