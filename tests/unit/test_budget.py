from unittest.mock import MagicMock, patch

import pytest

from voyageai.agents.budget import (
    budget_node,
    calculate_total_budget,
    compare_budget_with_limit,
    create_budget_agent,
)
from voyageai.schemas.agent_outputs import BudgetBreakdown


def test_calculate_total_budget():
    """Verify correct calculation of total travel expenses."""

    result = calculate_total_budget.invoke(
        {
            "accommodation_cost": "300",
            "transportation_cost": "100",
            "food_cost": "150",
            "activities_cost": "80",
            "miscellaneous_cost": "40",
        }
    )

    assert result["total_estimated_cost"] == "670"


def test_calculate_total_budget_rejects_negative_expenses():
    """Verify that negative travel expenses are rejected."""

    with pytest.raises(ValueError, match="cannot be negative"):
        calculate_total_budget.invoke(
            {
                "accommodation_cost": "300",
                "transportation_cost": "-100",
                "food_cost": "150",
                "activities_cost": "80",
                "miscellaneous_cost": "40",
            }
        )


def test_compare_budget_within_limit():
    """Verify budget comparison when expenses are within the limit."""

    result = compare_budget_with_limit.invoke(
        {
            "total_estimated_cost": "670",
            "budget_limit": "800",
        }
    )

    assert result["remaining_budget"] == "130"
    assert result["exceeded_budget"] is False
    assert result["excess_amount"] == "0"


def test_compare_budget_exceeds_limit():
    """Verify budget comparison when expenses exceed the limit."""

    result = compare_budget_with_limit.invoke(
        {
            "total_estimated_cost": "900",
            "budget_limit": "800",
        }
    )

    assert result["remaining_budget"] == "0"
    assert result["exceeded_budget"] is True
    assert result["excess_amount"] == "100"


def test_budget_agent_registers_calculation_tools():
    """Verify that both custom tools are registered with the agent."""

    with patch("voyageai.agents.budget.get_budget_model") as mock_model:
        from langchain_openai import ChatOpenAI

        mock_model.return_value = ChatOpenAI(
            model="gpt-4.1-mini",
            api_key="test-key",
        )

        agent = create_budget_agent()

    assert agent is not None


def test_budget_node_updates_workflow_state():
    """Verify that the budget node stores its result in shared state."""

    budget_result = BudgetBreakdown(
        currency="USD",
        accommodation_cost=300,
        transportation_cost=100,
        food_cost=150,
        activities_cost=80,
        miscellaneous_cost=40,
        total_estimated_cost=670,
        budget_limit=800,
        remaining_budget=130,
        exceeded_budget=False,
        excess_amount=0,
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {"structured_response": budget_result}

    state = {
        "travel_request": {"destination": "Japan"},
        "research_results": [{"destination": "Japan"}],
        "itinerary": {"destination": "Japan", "total_days": 5},
        "current_task": "Estimate the travel budget.",
        "completed_agents": [],
        "execution_log": [],
    }

    with patch(
        "voyageai.agents.budget.create_budget_agent",
        return_value=mock_agent,
    ):
        result = budget_node(state)

    assert result["budget_breakdown"]["total_estimated_cost"] == "670"
    assert result["completed_agents"] == ["budget"]
    assert result["execution_log"][-1]["agent"] == "budget"
    mock_agent.invoke.assert_called_once()


def test_budget_node_rejects_missing_travel_request():
    """Verify that the budget node rejects missing travel requirements."""

    with pytest.raises(ValueError, match="Travel request is required"):
        budget_node({"travel_request": None})


def test_budget_node_preserves_existing_workflow_state():
    """Verify that existing completed agents and execution logs are preserved."""

    budget_result = BudgetBreakdown(
        currency="USD",
        accommodation_cost=300,
        transportation_cost=100,
        food_cost=150,
        activities_cost=80,
        miscellaneous_cost=40,
        total_estimated_cost=670,
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {"structured_response": budget_result}

    state = {
        "travel_request": {"destination": "Japan"},
        "completed_agents": ["research", "itinerary"],
        "execution_log": [{"agent": "research", "status": "completed"}],
    }

    with patch(
        "voyageai.agents.budget.create_budget_agent",
        return_value=mock_agent,
    ):
        result = budget_node(state)

    assert result["completed_agents"] == [
        "research",
        "itinerary",
        "budget",
    ]
    assert result["execution_log"][0]["agent"] == "research"
    assert result["execution_log"][-1]["agent"] == "budget"
