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
    """Execute the Budget Agent and update the shared workflow state."""

    travel_request = state.get("travel_request")

    if not travel_request:
        raise ValueError("Travel request is required for budget analysis.")

    research_results = state.get("research_results", [])
    itinerary = state.get("itinerary")
    current_task = state.get("current_task") or (
        "Estimate the travel expenses using the research findings "
        "and itinerary. Calculate the total using the budget tools."
    )

    agent = create_budget_agent()

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        f"Task: {current_task}\n\n"
                        f"Travel requirements: {travel_request}\n\n"
                        f"Research findings: {research_results}\n\n"
                        f"Proposed itinerary: {itinerary}\n\n"
                        "Use the calculation tool for all expense totals. "
                        "If a numerical budget limit is provided, use the "
                        "comparison tool. Do not confuse a budget preference "
                        "with a numerical budget limit. Do not invent a "
                        "currency or budget limit when either is missing."
                    ),
                }
            ]
        }
    )

    budget_result = response["structured_response"]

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
                "total_estimated_cost": str(budget_result.total_estimated_cost),
                "currency": budget_result.currency,
            }
        ],
    }
