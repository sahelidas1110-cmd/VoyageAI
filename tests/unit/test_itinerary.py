
from unittest.mock import MagicMock, patch

import pytest

from voyageai.agents.itinerary import itinerary_node
from voyageai.schemas.agent_outputs import (
    ItineraryDay,
    ItineraryResult,
)


def test_itinerary_node_updates_workflow_state():
    """Verify that itinerary results are written to shared state."""

    mock_result = ItineraryResult(
        destination="Kyoto, Japan",
        total_days=2,
        daily_plans=[
            ItineraryDay(
                day_number=1,
                location="Central Kyoto",
                activities=["Visit Nishiki Market"],
                estimated_daily_cost=100,
            ),
            ItineraryDay(
                day_number=2,
                location="Eastern Kyoto",
                activities=["Visit Kiyomizu-dera"],
                estimated_daily_cost=120,
            ),
        ],
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": mock_result
    }

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {"destination": "Kyoto, Japan"},
        "research_results": [
            {"destination": "Kyoto, Japan", "attractions": ["Kinkaku-ji"]}
        ],
        "current_task": "Create a two-day Kyoto itinerary.",
    }

    with patch(
        "voyageai.agents.itinerary.create_itinerary_agent",
        return_value=mock_agent,
    ):
        result = itinerary_node(state)

    assert result["itinerary"]["destination"] == "Kyoto, Japan"
    assert result["itinerary"]["total_days"] == 2
    assert len(result["itinerary"]["daily_plans"]) == 2
    assert result["completed_agents"] == ["itinerary"]
    assert result["execution_log"][0]["agent"] == "itinerary"

    mock_agent.invoke.assert_called_once()

    agent_input = mock_agent.invoke.call_args.args[0]
    user_message = agent_input["messages"][0]["content"]

    assert "Kinkaku-ji" in user_message
    assert "Create a two-day Kyoto itinerary." in user_message


def test_itinerary_node_rejects_missing_travel_request():
    """Verify that itinerary generation requires travel requirements."""

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
    }

    with pytest.raises(ValueError, match="Travel request is missing"):
        itinerary_node(state)

def test_itinerary_node_preserves_existing_state():
    """Verify that existing workflow information is preserved."""

    mock_result = ItineraryResult(
        destination="Kyoto, Japan",
        total_days=1,
        daily_plans=[
            ItineraryDay(
                day_number=1,
                location="Central Kyoto",
                activities=["Visit Nishiki Market"],
            )
        ],
    )

    mock_agent = MagicMock()
    mock_agent.invoke.return_value = {
        "structured_response": mock_result
    }

    state = {
        "travel_request_id": 1,
        "workflow_status": "running",
        "travel_request": {"destination": "Kyoto, Japan"},
        "research_results": [{"destination": "Kyoto, Japan"}],
        "completed_agents": ["supervisor", "research"],
        "execution_log": [
            {"agent": "supervisor"},
            {"agent": "research"},
        ],
    }

    with patch(
        "voyageai.agents.itinerary.create_itinerary_agent",
        return_value=mock_agent,
    ):
        result = itinerary_node(state)

    assert result["completed_agents"] == [
        "supervisor",
        "research",
        "itinerary",
    ]
    assert len(result["execution_log"]) == 3
    assert result["execution_log"][0]["agent"] == "supervisor"
    assert result["execution_log"][1]["agent"] == "research"
    assert result["itinerary"]["destination"] == "Kyoto, Japan"


def test_itinerary_agent_registers_google_maps_tools():
    """Verify that the Itinerary Agent registers both Google Maps tools."""

    from voyageai.agents.itinerary import create_itinerary_agent
    from voyageai.integrations.google_maps.tools import (
        search_attractions,
        calculate_travel_route,
    )

    with patch(
        "voyageai.agents.itinerary.get_itinerary_model"
    ) as mock_model, patch(
        "voyageai.agents.itinerary.create_agent"
    ) as mock_create_agent:

        mock_create_agent.return_value = MagicMock()

        create_itinerary_agent()

    mock_create_agent.assert_called_once()

    agent_arguments = mock_create_agent.call_args.kwargs
    registered_tools = agent_arguments["tools"]

    assert search_attractions in registered_tools
    assert calculate_travel_route in registered_tools


def test_itinerary_day_calculates_daily_cost_from_categories():
    """Verify that daily cost is the sum of all five expense categories."""

    day = ItineraryDay(
        day_number=1,
        location="Zurich",
        accommodation_cost=100,
        transportation_cost=20,
        food_cost=40,
        activities_cost=30,
        miscellaneous_cost=10,
    )

    assert day.estimated_daily_cost == 200


def test_itinerary_day_daily_cost_is_none_when_category_is_unavailable():
    """Verify that incomplete expense data does not produce a misleading total."""

    day = ItineraryDay(
        day_number=1,
        location="Zurich",
        accommodation_cost=100,
        transportation_cost=20,
        food_cost=40,
        activities_cost=None,
        miscellaneous_cost=10,
    )

    assert day.estimated_daily_cost is None


def test_itinerary_day_does_not_trust_llm_daily_total():
    """Verify that the calculated total overrides an inconsistent LLM estimate."""

    day = ItineraryDay(
        day_number=1,
        location="Zurich",
        accommodation_cost=100,
        transportation_cost=20,
        food_cost=40,
        activities_cost=30,
        miscellaneous_cost=10,
        estimated_daily_cost=999,
    )

    assert day.estimated_daily_cost == 200
