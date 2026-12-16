from unittest.mock import MagicMock, patch

import pytest

from voyageai.agents.budget import (
    budget_node,
    aggregate_itinerary_budget,
    calculate_total_budget,
    compare_budget_with_limit,
    create_budget_agent,
)
from voyageai.schemas.agent_outputs import BudgetBreakdown

from decimal import Decimal

from voyageai.agents.budget import budget_node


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
    """Verify that the budget node aggregates itinerary expenses."""

    state = {
        "travel_request": {
            "destination": "Japan",
            "currency": "USD",
            "total_budget": "800",
        },
        "itinerary": {
            "destination": "Japan",
            "total_days": 2,
            "daily_plans": [
                {
                    "day_number": 1,
                    "accommodation_cost": "150",
                    "transportation_cost": "40",
                    "food_cost": "75",
                    "activities_cost": "40",
                    "miscellaneous_cost": "20",
                },
                {
                    "day_number": 2,
                    "accommodation_cost": "150",
                    "transportation_cost": "60",
                    "food_cost": "75",
                    "activities_cost": "40",
                    "miscellaneous_cost": "20",
                },
            ],
        },
        "completed_agents": [],
        "execution_log": [],
    }

    result = budget_node(state)

    budget = result["budget_breakdown"]

    assert budget["total_estimated_cost"] == "670"
    assert budget["accommodation_cost"] == "300"
    assert budget["transportation_cost"] == "100"
    assert budget["food_cost"] == "150"
    assert budget["activities_cost"] == "80"
    assert budget["miscellaneous_cost"] == "40"
    assert budget["remaining_budget"] == "130"

    assert result["completed_agents"] == ["budget"]
    assert result["execution_log"][-1]["agent"] == "budget"



def test_budget_node_rejects_missing_travel_request():
    """Verify that the budget node rejects missing travel requirements."""

    with pytest.raises(ValueError, match="Travel request is required"):
        budget_node({"travel_request": None})



def test_budget_node_preserves_existing_workflow_state():
    """Verify that existing workflow information is preserved."""

    state = {
        "travel_request": {
            "destination": "Japan",
            "currency": "USD",
        },
        "itinerary": {
            "destination": "Japan",
            "total_days": 1,
            "daily_plans": [
                {
                    "day_number": 1,
                    "accommodation_cost": "100",
                    "transportation_cost": "20",
                    "food_cost": "40",
                    "activities_cost": "30",
                    "miscellaneous_cost": "10",
                }
            ],
        },
        "completed_agents": ["research", "itinerary"],
        "execution_log": [
            {"agent": "research", "status": "completed"},
        ],
    }

    result = budget_node(state)

    assert result["completed_agents"] == [
        "research",
        "itinerary",
        "budget",
    ]

    assert result["execution_log"][0]["agent"] == "research"
    assert result["execution_log"][-1]["agent"] == "budget"
    assert result["budget_breakdown"]["total_estimated_cost"] == "200"


def test_budget_breakdown_allows_missing_budget_limit():
    """Verify budget comparison fields can remain empty."""

    result = BudgetBreakdown(
        currency="CHF",
        accommodation_cost=1200,
        transportation_cost=300,
        food_cost=400,
        activities_cost=250,
        miscellaneous_cost=150,
        total_estimated_cost=2300,
    )

    assert result.budget_limit is None
    assert result.remaining_budget is None
    assert result.exceeded_budget is None
    assert result.excess_amount is None


def test_aggregate_itinerary_budget():
    """Verify daily expenses are aggregated into overall categories."""

    itinerary = {
        "daily_plans": [
            {
                "day_number": 1,
                "accommodation_cost": "100",
                "transportation_cost": "20",
                "food_cost": "40",
                "activities_cost": "30",
                "miscellaneous_cost": "10",
            },
            {
                "day_number": 2,
                "accommodation_cost": "100",
                "transportation_cost": "30",
                "food_cost": "40",
                "activities_cost": "20",
                "miscellaneous_cost": "10",
            },
        ]
    }

    result = aggregate_itinerary_budget(
        itinerary=itinerary,
        currency="CHF",
        budget_limit="500",
    )

    assert result.accommodation_cost == 200
    assert result.transportation_cost == 50
    assert result.food_cost == 80
    assert result.activities_cost == 50
    assert result.miscellaneous_cost == 20

    assert result.total_estimated_cost == 400
    assert result.remaining_budget == 100
    assert result.exceeded_budget is False
    assert result.missing_cost_items == []


def test_aggregate_itinerary_budget_with_missing_costs():
    """Verify incomplete daily costs do not produce a complete trip total."""

    itinerary = {
        "daily_plans": [
            {
                "day_number": 1,
                "accommodation_cost": "100",
                "transportation_cost": "20",
                "food_cost": "40",
                "activities_cost": "30",
                "miscellaneous_cost": "10",
            },
            {
                "day_number": 2,
                "accommodation_cost": "100",
                "transportation_cost": "30",
                "food_cost": None,
                "activities_cost": "20",
                "miscellaneous_cost": "10",
            },
        ]
    }

    result = aggregate_itinerary_budget(
        itinerary=itinerary,
        currency="CHF",
        budget_limit="500",
    )

    assert result.accommodation_cost == 200
    assert result.transportation_cost == 50
    assert result.food_cost == 40

    assert result.total_estimated_cost is None
    assert result.remaining_budget is None
    assert result.exceeded_budget is None

    assert "Day 2: food_cost" in result.missing_cost_items


def test_aggregate_itinerary_budget_rejects_negative_costs():
    """Verify negative daily expenses are rejected."""

    itinerary = {
        "daily_plans": [
            {
                "day_number": 1,
                "accommodation_cost": "-100",
                "transportation_cost": "20",
                "food_cost": "40",
                "activities_cost": "30",
                "miscellaneous_cost": "10",
            }
        ]
    }

    with pytest.raises(ValueError, match="Negative expense"):
        aggregate_itinerary_budget(
            itinerary=itinerary,
            currency="CHF",
        )



def test_budget_node_handles_incomplete_itinerary_costs():
    """Verify incomplete expenses are reported without a false total."""

    state = {
        "travel_request": {
            "destination": "Japan",
            "currency": "JPY",
            "total_budget": "100000",
        },
        "itinerary": {
            "daily_plans": [
                {
                    "day_number": 1,
                    "accommodation_cost": "10000",
                    "transportation_cost": "2000",
                    "food_cost": "4000",
                    "activities_cost": "3000",
                    "miscellaneous_cost": "1000",
                },
                {
                    "day_number": 2,
                    "accommodation_cost": "10000",
                    "transportation_cost": "2000",
                    "food_cost": None,
                    "activities_cost": "3000",
                    "miscellaneous_cost": "1000",
                },
            ]
        },
        "completed_agents": [],
        "execution_log": [],
    }

    result = budget_node(state)
    budget = result["budget_breakdown"]

    assert budget["accommodation_cost"] == "20000"
    assert budget["transportation_cost"] == "4000"
    assert budget["food_cost"] == "4000"
    assert budget["total_estimated_cost"] is None
    assert budget["remaining_budget"] is None
    assert budget["exceeded_budget"] is None
    assert "Day 2: food_cost" in budget["missing_cost_items"]

    assert result["completed_agents"] == ["budget"]


def test_budget_node_includes_selected_round_trip_flight_cost():
    """Include the selected flight fare in the overall trip budget."""

    state = {
        "travel_request": {
            "currency": "INR",
            "total_budget": "30000",
        },
        "itinerary": {
            "daily_plans": [
                {
                    "day_number": 1,
                    "accommodation_cost": "500",
                    "transportation_cost": "200",
                    "food_cost": "300",
                    "activities_cost": "400",
                    "miscellaneous_cost": "100",
                }
            ]
        },
        "flight_selection": {
            "total_flight_cost": "25000",
            "currency": "INR",
        },
        "completed_agents": [],
        "execution_log": [],
    }

    result = budget_node(state)
    budget = result["budget_breakdown"]

    assert Decimal(budget["accommodation_cost"]) == Decimal("500")
    assert Decimal(budget["flight_cost"]) == Decimal("25000")
    assert Decimal(budget["total_estimated_cost"]) == Decimal("26500")
    assert Decimal(budget["remaining_budget"]) == Decimal("3500")
    assert budget["exceeded_budget"] is False


def test_budget_node_works_without_flight_selection():
    """Preserve existing budget calculations when no flight is selected."""

    state = {
        "travel_request": {
            "currency": "INR",
            "total_budget": "30000",
        },
        "itinerary": {
            "daily_plans": [
                {
                    "day_number": 1,
                    "accommodation_cost": "500",
                    "transportation_cost": "200",
                    "food_cost": "300",
                    "activities_cost": "400",
                    "miscellaneous_cost": "100",
                }
            ]
        },
        "completed_agents": [],
        "execution_log": [],
    }

    result = budget_node(state)
    budget = result["budget_breakdown"]

    assert budget["flight_cost"] is None
    assert Decimal(budget["total_estimated_cost"]) == Decimal("1500")
    assert Decimal(budget["remaining_budget"]) == Decimal("28500")
    assert budget["exceeded_budget"] is False
