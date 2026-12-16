
from langchain_openai import ChatOpenAI

from voyageai.core.config import get_settings

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy

from voyageai.schemas.agent_outputs import ItineraryResult

from voyageai.graph.state import VoyageAIState

from voyageai.integrations.google_maps.tools import (
    search_attractions,
    calculate_travel_route,
)

def get_itinerary_model() -> ChatOpenAI:
    """Initialize and return the Itinerary Agent's language model."""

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


def create_itinerary_agent():
    """Create and return the VoyageAI Itinerary Agent."""

    return create_agent(
        model=get_itinerary_model(),
        tools=[
            search_attractions,
            calculate_travel_route,
        ],
                
        system_prompt=(
            "You are the Itinerary Agent of VoyageAI, "
            "an AI-powered travel planning system. "
            "Your responsibility is to create practical, "
            "personalized, day-wise travel itineraries. "

            "Analyze the travel requirements and available "
            "research findings before planning. "
            "Organize activities logically and avoid "
            "overloading each day. "
            "Consider travel duration, traveler preferences, "
            "travel pace, accommodation, and transportation. "

            "Do not invent verified travel information. "
            "If information is unavailable, make reasonable "
            "suggestions and clearly distinguish assumptions. "

            "Use the search_attractions tool when you need to "
            "identify real attractions or obtain their geographic "
            "coordinates. "
            "ROUTE CALCULATION RULES: "

            "For every itinerary day containing two or more "
            "locations or activities that require movement, "
            "calculate routes between consecutive locations. "

            "First, use search_attractions to obtain the actual "
            "coordinates of the selected locations. "

            "Then call calculate_travel_route using the coordinates "
            "returned by search_attractions. "

            "Do not skip route calculation simply because the "
            "locations are in the same city or within walking distance. "

            "Include every successfully calculated route in the "
            "route_details field of the corresponding itinerary day. "

            "Preserve the actual distance_km, duration, travel_mode, "
            "origin, destination, and route_found values returned "
            "by the tool. "

            "If a route cannot be calculated, set route_found to False "
            "and leave distance_km and duration null. "
            "Never invent route measurements. "
            "Use coordinates returned by search_attractions "
            "rather than inventing coordinates. "
            "Always pass the exact attraction names returned "
            "by search_attractions as the origin and destination "
            "when calling calculate_travel_route. "
            "Avoid unnecessary repeated searches and route calls. "
            "Include available route information in the "
            "route_details field for the relevant travel day. "
            "If a route cannot be calculated, do not invent "
            "distance or duration information. "

            "DAILY EXPENSE ESTIMATION RULES: "

            "For every itinerary day, estimate expenses using "
            "the following five separate categories: "
            "accommodation_cost, transportation_cost, food_cost, "
            "activities_cost, and miscellaneous_cost. "

            "Use the traveler's requested currency. "
            "Base estimates on available research, itinerary "
            "activities, transportation arrangements, and "
            "reasonable assumptions. "

            "Do not invent exact or verified market prices. "
            "If a category cannot be reasonably estimated, "
            "leave its value null rather than inventing a number. "

            "The estimated_daily_cost must equal the sum of all "
            "five expense categories when all five are available. "
            "Do not include unavailable costs as zero. "
            "Do not invent a daily total when any category is unknown. "

            "Accommodation expenses must represent the actual "
            "overnight accommodation cost allocated to that day. "
            "Avoid counting the same accommodation night twice. "

            "When the user explicitly clarifies that overnight "
            "accommodation is not required for a particular itinerary day, "
            "set accommodation to null and accommodation_cost to Decimal zero "
            "for that day. Treat this as a confirmed zero expense, not "
            "as an unknown cost. Apply this instruction only to the "
            "day or days identified by the user's clarification. "

            "Return the itinerary in the required structured format. "
            "Ensure the number of planned days matches the "
            "requested trip duration."
        ),

        response_format=ToolStrategy(ItineraryResult),
    )


def itinerary_node(state: VoyageAIState) -> dict:
    """Execute the Itinerary Agent and update the shared workflow state."""

    travel_request = state.get("travel_request")

    if not travel_request:
        raise ValueError(
            "Travel request is missing from the workflow state."
        )

    research_results = state.get("research_results", [])

    user_response = state.get("user_response")

    itinerary_instructions = state.get("itinerary_instructions", {})
    clarification_questions = state.get("clarification_questions", [])

    research_context = (
        research_results
        if research_results
        else "No research findings are available yet."
    )

    itinerary_task = state.get("current_task") or (
        "Create a practical, personalized, day-wise travel itinerary."
    )

    agent = create_itinerary_agent()

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        f"Travel requirements:\n{travel_request}\n\n"
                        f"Research findings:\n{research_context}\n\n"
                        f"User clarifications:\n{user_response or 'No additional clarifications.'}\n\n"
                        f"Itinerary-specific instructions:\n{itinerary_instructions or 'None.'}\n\n"
                        f"Clarification questions:\n{clarification_questions or 'None.'}\n\n"
                        f"Itinerary task:\n{itinerary_task}"
                    ),
                }
            ]
        }
    )

    itinerary_result = result["structured_response"]

    completed_agents = state.get("completed_agents", [])
    execution_log = state.get("execution_log", [])

    return {
        "itinerary": itinerary_result.model_dump(mode="json"),
        "completed_agents": (
            completed_agents
            if "itinerary" in completed_agents
            else completed_agents + ["itinerary"]
        ),
        "execution_log": execution_log + [
            {
                "agent": "itinerary",
                "status": "completed",
                "destination": itinerary_result.destination,
                "total_days": itinerary_result.total_days,
            }
        ],
    }
