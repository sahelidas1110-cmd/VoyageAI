import os

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from voyageai.core.config import get_settings
from voyageai.schemas.agent_outputs import ResearchResult

from langchain_tavily import TavilySearch

from voyageai.graph.state import VoyageAIState

def get_research_model() -> ChatOpenAI:
    """Initialize and return the Research Agent's language model."""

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

def create_research_agent():
    """Create and return the VoyageAI Research Agent."""

    return create_agent(
        model=get_research_model(),
        tools=get_research_tools(),
        system_prompt=(
            "You are the Research Agent of VoyageAI, "
            "an AI-powered travel planning system. "
            "Your responsibility is to research travel destinations, "
            "attractions, accommodation, transportation, weather, "
            "and relevant travel information. "
            "Provide accurate, relevant, and well-organized findings. "
            "Never invent facts or claim that information has been verified "
            "when no research source is available."
            "IMPORTANT OUTPUT RULES: "
            "Return estimated_daily_cost as a numeric decimal value only, "
            "without currency symbols, ranges, or descriptive text. "
            "If a reliable numerical daily cost cannot be determined, "
            "return null. "
            "Never place explanatory sentences inside numerical fields. "
            "SEARCH TOOL RULES: "
            "When using Tavily Search, never combine time_range "
            "with start_date or end_date. "
            "Use time_range for relative search periods, or use "
            "start_date and end_date for a specific date range, "
            "but never use both approaches in the same search."
        ),
        response_format=ResearchResult,
    )

def get_research_tools() -> list:
    """Initialize the external research tools."""

    settings = get_settings()

    if not settings.tavily_api_key:
        raise ValueError(
            "TAVILY_API_KEY is missing. Please configure it in your .env file."
        )

    os.environ["TAVILY_API_KEY"] = settings.tavily_api_key

    tavily_search = TavilySearch(
        max_results=5,
        topic="general",
    )

    return [tavily_search]


def research_node(state: VoyageAIState) -> dict:
    """Execute the Research Agent and update the shared workflow state."""

    travel_request = state.get("travel_request")

    if not travel_request:
        raise ValueError(
            "Travel request is missing from the workflow state."
        )

    research_task = state.get("current_task") or (
        "Research the destination, attractions, accommodation, "
        "transportation, and relevant travel information."
    )

    agent = create_research_agent()

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        f"Travel requirements:\n{travel_request}\n\n"
                        f"Research task:\n{research_task}"
                    ),
                }
            ]
        }
    )

    research_result = result["structured_response"]

    research_results = state.get("research_results", [])
    completed_agents = state.get("completed_agents", [])
    execution_log = state.get("execution_log", [])

    return {
        "research_results": (
            research_results
            + [research_result.model_dump(mode="json")]
        ),
        "completed_agents": (
            completed_agents
            if "research" in completed_agents
            else completed_agents + ["research"]
        ),
        "execution_log": execution_log + [
            {
                "agent": "research",
                "status": "completed",
                "destination": research_result.destination,
            }
        ],
    }
