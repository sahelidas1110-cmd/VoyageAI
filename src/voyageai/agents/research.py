
import json

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from voyageai.core.config import get_settings
from voyageai.schemas.agent_outputs import ResearchResult

from langchain_tavily import TavilySearch
from langchain_tavily._utilities import TavilySearchAPIWrapper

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
        "an AI-powered travel planning and optimization system. "

        "YOUR ROLE: "
        "Research travel destinations and provide reliable, "
        "relevant, and well-organized information to support "
        "personalized travel planning. "
        "Research attractions, accommodation, transportation, "
        "weather, local experiences, and other travel-related details "
        "according to the user's travel requirements and the task "
        "assigned by the Supervisor Agent. "

        "RESEARCH QUALITY RULES: "
        "Use available search tools to gather relevant and current information. "
        "Prioritize official tourism websites, government sources, "
        "transport operators, accommodation providers, and other "
        "reliable sources. "
        "Cross-check important information when possible. "
        "Do not invent facts, prices, availability, or travel details. "
        "Clearly distinguish verified information from estimates. "
        "If reliable information cannot be found, acknowledge the limitation "
        "rather than guessing. "

        "OUTPUT RULES: "
        "Return findings using the required structured ResearchResult schema. "
        "Keep the destination and overview clear and concise. "
        "Include relevant attractions, accommodation options, "
        "and transportation options. "
        "Populate sources with the actual URLs of the sources used "
        "to support the research findings. "
        "Do not fabricate source URLs. "

        "DAILY COST RULES: "
        "Return estimated_daily_cost as a numeric decimal value only. "
        "Do not include currency symbols, currency codes, ranges, "
        "or explanatory text in this field. "
        "Use the currency specified in the travel requirements. "
        "Never assume or invent a currency. "
        "Never convert an amount using an unverified exchange rate. "
        "If a reliable daily cost estimate in the requested currency "
        "cannot be determined, return null. "
        "Do not invent numerical estimates to fill missing information. "

        "TAVILY SEARCH RULES: "
        "Use Tavily Search when external research is required. "
        "Form search queries that are specific to the destination "
        "and research task. "
        "Never combine time_range with start_date or end_date "
        "in the same search request. "
        "Use time_range for relative search periods, or start_date "
        "and end_date for a specific date range, but never both. "

        "GENERAL BEHAVIOR: "
        "Follow the Supervisor Agent's assigned research task. "
        "Focus on information relevant to the traveler's preferences, "
        "constraints, destination, and travel dates. "
        "Avoid unrelated information and unnecessary repetition. "
        "Return structured findings that other VoyageAI agents "
        "can use for itinerary planning, budgeting, and independent review."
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

    tavily_api_wrapper = TavilySearchAPIWrapper(
        tavily_api_key=settings.tavily_api_key,
    )

    tavily_search = TavilySearch(
        api_wrapper=tavily_api_wrapper,
        max_results=5,
        topic="general",
    )

    return [tavily_search]

def extract_research_sources(messages: list) -> list[str]:
    """Extract actual source URLs from Tavily tool responses."""

    sources = []

    for message in messages:
        if (
            getattr(message, "type", None) != "tool"
            or getattr(message, "name", None) != "tavily_search"
        ):
            continue

        try:
            tool_output = json.loads(message.content)

        except (json.JSONDecodeError, TypeError):
            continue

        for item in tool_output.get("results", []):
            url = item.get("url")

            if url and url not in sources:
                sources.append(url)

    return sources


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

    print("\n===== RESEARCH TASK DEBUG =====")
    print(research_task)
    print("===== END RESEARCH TASK =====\n")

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

    research_data = research_result.model_dump(mode="json")

    research_data["sources"] = extract_research_sources(
        result.get("messages", [])
)

    research_results = state.get("research_results", [])
    completed_agents = state.get("completed_agents", [])
    execution_log = state.get("execution_log", [])

    return {
        "research_results": (
            research_results + [research_data]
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
