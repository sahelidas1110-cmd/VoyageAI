from decimal import Decimal

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool
from langchain_openai import ChatOpenAI

from voyageai.core.config import get_settings
from voyageai.graph.state import VoyageAIState
from voyageai.schemas.agent_outputs import BudgetBreakdown


@tool
def calculate_total_budget(
    accommodation_cost: str,
    transportation_cost: str,
    food_cost: str,
    activities_cost: str,
    miscellaneous_cost: str,
) -> dict:
    """Calculate total travel expenses from five expense categories.

    All input amounts must be non-negative decimal strings.
    """

    costs = {
        "accommodation_cost": Decimal(accommodation_cost),
        "transportation_cost": Decimal(transportation_cost),
        "food_cost": Decimal(food_cost),
        "activities_cost": Decimal(activities_cost),
        "miscellaneous_cost": Decimal(miscellaneous_cost),
    }

    if any(cost < 0 for cost in costs.values()):
        raise ValueError("Travel expenses cannot be negative.")

    total = sum(costs.values(), Decimal("0"))

    return {
        **{name: str(value) for name, value in costs.items()},
        "total_estimated_cost": str(total),
    }


@tool
def compare_budget_with_limit(
    total_estimated_cost: str,
    budget_limit: str,
) -> dict:
    """Compare estimated travel expenses against the user's budget limit."""

    estimated = Decimal(total_estimated_cost)
    limit = Decimal(budget_limit)

    if estimated < 0 or limit < 0:
        raise ValueError("Budget amounts cannot be negative.")

    difference = limit - estimated

    return {
        "total_estimated_cost": str(estimated),
        "budget_limit": str(limit),
        "remaining_budget": str(max(difference, Decimal("0"))),
        "exceeded_budget": estimated > limit,
        "excess_amount": str(max(-difference, Decimal("0"))),
    }


def aggregate_itinerary_budget(
    itinerary: dict,
    currency: str,
    budget_limit: Decimal | str | None = None,
    flight_cost: Decimal | str | None = None,
) -> BudgetBreakdown:
    """Aggregate daily itinerary expenses into an overall budget.

    Known daily expenses are aggregated by category.
    Missing expenses are identified explicitly.
    The overall total is calculated only when all daily
    expense categories are available.
    """

    categories = {
        "accommodation_cost": [],
        "transportation_cost": [],
        "food_cost": [],
        "activities_cost": [],
        "miscellaneous_cost": [],
    }

    missing_cost_items = []

    daily_plans = itinerary.get("daily_plans", [])

    if not daily_plans:
        missing_cost_items.append("No daily itinerary is available.")

    for day in daily_plans:
        day_number = day.get("day_number", "Unknown")

        for category in categories:
            value = day.get(category)

            if value is None:
                missing_cost_items.append(
                    f"Day {day_number}: {category}"
                )
                continue

            amount = Decimal(str(value))

            if amount < 0:
                raise ValueError(
                    f"Negative expense found for Day {day_number}: "
                    f"{category}"
                )

            categories[category].append(amount)

    category_totals = {
        category: (
            sum(values, Decimal("0"))
            if values
            else None
        )
        for category, values in categories.items()
    }

    is_complete = (
        bool(daily_plans)
        and not missing_cost_items
    )

    total_estimated_cost = None

    if is_complete:
        total_estimated_cost = sum(
            category_totals.values(),
            Decimal("0"),
        )

    parsed_flight_cost = (
        Decimal(str(flight_cost))
        if flight_cost is not None
        else None
    )

    if parsed_flight_cost is not None and parsed_flight_cost < 0:
        raise ValueError("Flight cost cannot be negative.")

    if total_estimated_cost is not None and parsed_flight_cost is not None:
        total_estimated_cost += parsed_flight_cost

    parsed_budget_limit = (
        Decimal(str(budget_limit))
        if budget_limit is not None
        else None
    )

    if (
        parsed_budget_limit is not None
        and parsed_budget_limit < 0
    ):
        raise ValueError("Budget limit cannot be negative.")

    remaining_budget = None
    exceeded_budget = None
    excess_amount = None

    if (
        is_complete
        and total_estimated_cost is not None
        and parsed_budget_limit is not None
    ):
        difference = parsed_budget_limit - total_estimated_cost

        remaining_budget = max(difference, Decimal("0"))
        exceeded_budget = total_estimated_cost > parsed_budget_limit
        excess_amount = max(-difference, Decimal("0"))

    return BudgetBreakdown(
        currency=currency,
        **category_totals,
        flight_cost=parsed_flight_cost,
        total_estimated_cost=total_estimated_cost,
        budget_limit=parsed_budget_limit,
        remaining_budget=remaining_budget,
        exceeded_budget=exceeded_budget,
        excess_amount=excess_amount,
        missing_cost_items=missing_cost_items,
    )


def get_budget_model() -> ChatOpenAI:
    """Initialize and return the Budget Agent's language model."""

    settings = get_settings()

    if not settings.openai_api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing. Please configure it in your .env file."
        )

    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0,
    )


def create_budget_agent():
    """Create and return the VoyageAI Budget Agent."""

    return create_agent(
        model=get_budget_model(),
        tools=[
            calculate_total_budget,
            compare_budget_with_limit,
        ],
        system_prompt=(
            "You are the Budget Agent of VoyageAI, "
            "an AI-powered travel planning system. "
            "Your responsibility is to estimate and analyze "
            "travel expenses. "
            "Analyze the travel requirements, research findings, "
            "and itinerary before estimating costs. "
            "Use calculate_total_budget to calculate the total "
            "expenses across all five categories. "
            "Use compare_budget_with_limit when the user has "
            "provided a budget limit. "
            "Never calculate totals mentally or invent the result "
            "of a Python calculation. "
            "Use the tool results as the source of truth for "
            "all arithmetic. "
            "Provide a clear expense breakdown and use the "
            "requested travel currency. "
            "Do not claim that estimated prices are verified "
            "market prices."
        ),
        response_format=ToolStrategy(BudgetBreakdown),
    )



def budget_node(state: VoyageAIState) -> dict:
    """Aggregate itinerary expenses and update the shared workflow state."""

    travel_request = state.get("travel_request")

    if not travel_request:
        raise ValueError("Travel request is required for budget analysis.")

    itinerary = state.get("itinerary")

    if not itinerary:
        raise ValueError("Itinerary is required for budget aggregation.")

    currency = travel_request.get("currency")

    if not currency:
        raise ValueError("Travel currency is required for budget analysis.")

    budget_limit = travel_request.get("total_budget")

    flight_selection = state.get("flight_selection")
    flight_cost = None

    if flight_selection:
        flight_currency = flight_selection.get("currency")

        if flight_currency != currency:
            raise ValueError(
                "Selected flight currency must match travel request currency."
            )

        flight_cost = flight_selection.get("total_flight_cost")

    budget_result = aggregate_itinerary_budget(
        itinerary=itinerary,
        currency=currency,
        budget_limit=budget_limit,
        flight_cost=flight_cost,
    )

    completed_agents = state.get("completed_agents", [])

    if "budget" not in completed_agents:
        completed_agents = completed_agents + ["budget"]

    return {
        "budget_breakdown": budget_result.model_dump(mode="json"),
        "completed_agents": completed_agents,
        "execution_log": state.get("execution_log", [])
        + [
            {
                "agent": "budget",
                "status": "completed",
                "total_estimated_cost": (
                    str(budget_result.total_estimated_cost)
                    if budget_result.total_estimated_cost is not None
                    else None
                ),
                "currency": budget_result.currency,
                "missing_cost_count": len(
                    budget_result.missing_cost_items
                ),
            }
        ],
    }

