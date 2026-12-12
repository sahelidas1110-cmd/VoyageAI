
from langchain_openai import ChatOpenAI

from voyageai.core.config import get_settings

from langchain.agents import create_agent
from voyageai.schemas.agent_outputs import ItineraryResult

from voyageai.graph.state import VoyageAIState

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
        tools=[],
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
            "Return the itinerary in the required structured format. "
            "Ensure the number of planned days matches the "
            "requested trip duration."
        ),
        response_format=ItineraryResult,
    )


def itinerary_node(state: VoyageAIState) -> dict:
    """Execute the Itinerary Agent and update the shared workflow state."""

    travel_request = state.get("travel_request")

    if not travel_request:
        raise ValueError(
            "Travel request is missing from the workflow state."
        )

    research_results = state.get("research_results", [])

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
