from unittest.mock import MagicMock, patch

import pytest
from langchain_openai import ChatOpenAI

from voyageai.agents.review import create_review_agent, review_node
from voyageai.schemas.agent_outputs import ReviewResult


def test_review_agent_initializes():
    """Verify that the Review Agent can be initialized."""

    with patch("voyageai.agents.review.get_review_model") as mock_model:
        mock_model.return_value = ChatOpenAI(
            model="gpt-4.1-mini",
            api_key="test-key",
        )

        agent = create_review_agent()

    assert agent is not None


def test_review_node_updates_workflow_state():
    """Verify that the review node stores its structured review."""

    review_result = ReviewResult(
        is_approved=True,
        review_status="approved",
        overall_feedback="The travel plan meets the requirements.",
        issues=[],
        recommendations=[],
        budget_within_limit=True,
        itinerary_feasible=True,
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {"structured_response": review_result}

    state = {
        "travel_request": {"destination": "Japan"},
        "research_results": [{"destination": "Japan"}],
        "itinerary": {"destination": "Japan", "total_days": 5},
        "budget_breakdown": {"total_estimated_cost": "670"},
        "completed_agents": [],
        "execution_log": [],
    }

    with patch(
        "voyageai.agents.review.create_review_agent",
        return_value=mock_agent,
    ):
        result = review_node(state)

    assert result["review_feedback"]["review_status"] == "approved"
    assert result["completed_agents"] == ["review"]
    assert result["execution_log"][-1]["agent"] == "review"
    mock_agent.invoke.assert_called_once()


def test_review_node_rejects_missing_travel_request():
    """Verify that the review node rejects missing travel requirements."""

    with pytest.raises(ValueError, match="Travel request is required"):
        review_node({"travel_request": None})


def test_review_node_preserves_existing_workflow_state():
    """Verify that existing workflow information is preserved."""

    review_result = ReviewResult(
        is_approved=False,
        review_status="revision_required",
        overall_feedback="Some improvements are required.",
        issues=["The itinerary is too intensive."],
        recommendations=["Reduce the number of daily activities."],
        budget_within_limit=True,
        itinerary_feasible=False,
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {"structured_response": review_result}

    state = {
        "travel_request": {"destination": "Japan"},
        "completed_agents": ["research", "itinerary", "budget"],
        "execution_log": [{"agent": "research", "status": "completed"}],
    }

    with patch(
        "voyageai.agents.review.create_review_agent",
        return_value=mock_agent,
    ):
        result = review_node(state)

    assert result["completed_agents"] == [
        "research",
        "itinerary",
        "budget",
        "review",
    ]
    assert result["execution_log"][0]["agent"] == "research"
    assert result["execution_log"][-1]["review_status"] == "revision_required"
